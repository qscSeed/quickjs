"""Audit the emitted object, including actual terminal code and relocations."""
import re
import subprocess
from objectfile import ObjectFile


def normalize(s):
    s=s.split(';')[0].split('//')[0].strip().lower()
    s=re.sub(r'#(-?)0x([0-9a-f]+)',lambda m:'#'+m[1]+str(int(m[2],16)),s)
    return re.sub(r'\s+',' ',s)


def audit_object(path,manifest,objdump,profile=False):
    obj=ObjectFile(path.read_bytes())
    symbols=obj.symbols
    functions=[]
    apple=obj.format=='macho'
    for function in manifest:
        if function.get('native_role') and function.get('dispatch_opcode') not in ('w9','w23'):raise ValueError('invalid native dispatch register ABI')
        name=('_' if apple else '')+function['name']
        if name not in symbols or not (symbols[name][1]=='__text' or symbols[name][1].startswith('.text')):
            raise ValueError('missing native handler '+name)
        address,section=symbols[name]
        functions.append((section,address,function))
    functions.sort(key=lambda x:(x[0],x[1]))
    if len({(s,a) for s,a,_ in functions})!=len(functions):
        raise ValueError('aliased native handlers')
    output=subprocess.check_output([objdump,'-d','-r','--no-show-raw-insn',str(path)],text=True)
    instructions={}
    relocations={}
    section=None
    for line in output.splitlines():
        header=re.match(r'Disassembly of section (.+):$',line)
        if header:
            section=header[1].split(',')[-1];continue
        m=re.match(r'^\s*([0-9a-f]+):\s+(.+)$',line)
        if not m:
            continue
        addr=(section,int(m[1],16));text=m[2].strip()
        if 'RELOC_ADDEND' in text:
            continue
        if 'RELOC' in text or text.startswith('R_AARCH64_'):
            relocations.setdefault(addr,[]).append(text.split()[-1])
        elif re.match(r'[a-z]',text):
            instructions[addr]=normalize(text)
    # Functions are independent symbol atoms. Module-generated profiling helper
    # functions follow the last handler and have their own standard C ABI.
    all_functions=[(s,a) for n,(a,s) in symbols.items() if
                   (n.startswith(('_qjs_asm_handler_','_qjs_bc_cached_','qjs_asm_handler_','qjs_bc_cached_',
                                  '_qjs_bc_resume_','qjs_bc_resume_')) or
                    n.startswith(('___llvm_profile_runtime_user','__llvm_profile_runtime_user')))]
    private_dispatch=0
    native_returns=0
    native_boundary_returns=0
    for section,start,function in functions:
        ends=sorted({a for s,a in all_functions if s==section}|
                    {obj.sections[section].address+obj.sections[section].size})
        end=next(a for a in ends if a>start)
        body={a:i for (s,a),i in instructions.items() if s==section and start<=a<end}
        relocs={a:r for (s,a),r in relocations.items() if s==section and start<=a<end}
        tails={}
        composite_decoders=[]
        for exit in function['exits']:
            from native_entry import audit_boundary
            native_boundary_returns+=audit_boundary(function,exit)
            from native_control import audit_boundary as audit_root
            audit_root(function,exit)
            if exit['kind']=='native_frame_return':
                from generate import C
                from native_backend import restore_instructions
                expected=restore_instructions(C)
                if function.get('native_role') not in ('frame_return_start','frame_return_init','frame_return_range','root_exit') or exit['instructions']!=expected:
                    raise ValueError('invalid native parent-frame restoration')
                native_returns+=1
            if function.get('protocol_frame_bytes'):
                size=function['protocol_frame_bytes']
                native_sp=[x for x in exit['instructions'] if re.search(r'\bsp\b',x)]
                expected=([f'sub sp, sp, #{size}','mov x2, sp'] if exit['kind']=='protocol_enter' else [f'add sp, sp, #{size}'] if exit['kind'] in ('dispatch','exception') else [])
                if size%16 or not 16<=size<=4096 or native_sp!=expected:raise ValueError('invalid protocol scratch frame boundary')
            commit=exit.get('stack_commit')
            if commit is not None:
                size=function['value_size']
                registers=commit.get('registers',[])
                if (exit['kind']!='dispatch' or function['output_cached'] or
                    function['push']-function['pop']!=1 or
                    commit.get('offset')!=0 or commit.get('bytes')!=size or commit.get('sp_delta')!=size or
                    not {0,8}<=set(function['vm_writes']) or
                    len(registers)!=2 or registers[0] not in ('x0','xzr') or registers[1] not in ('x1','xzr') or
                    any(r not in exit['bindings'] for r in registers if r!='xzr') or
                    exit['instructions'][0]!=f'stp {registers[0]}, {registers[1]}, [x21], #{size}'):
                    raise ValueError('invalid post-index stack commit '+function['name'])
            matches=[(a,n) for n,(a,s) in symbols.items() if n.startswith(exit['symbol']) and s==section and start<=a<end]
            if not matches:
                # LLVM can prove a semantic exit unreachable; no code is needed.
                continue
            for address,symbol in matches:
                expected=exit['instructions']
                for j,source in enumerate(expected):
                    pc=address+4*j
                    actual=body.get(pc,'')
                    if re.match(r'^b(?:\.[a-z]+)? ',source):
                        target=source.split()[1]
                        local=re.fullmatch(r'\.\+(\d+)',target)
                        actual_target=re.search(r'\b0x([0-9a-f]+)',actual)
                        if local:
                            if not actual_target or int(actual_target[1],16)!=pc+int(local[1]):
                                raise ValueError(f'{symbol}: invalid local dispatch branch')
                        elif target not in relocs.get(pc,[]):
                            raise ValueError(f'{symbol}: jump relocation does not target {target}')
                        if not actual or actual.split()[0]!=source.split()[0]:
                            raise ValueError(f'{symbol}: exit is not a direct jump')
                    elif normalize(source)!=actual:
                        raise ValueError(f'{symbol}: terminal mismatch: {actual} != {source}')
                    tails[pc]=symbol
                if exit['kind'] in ('dispatch','native_dispatch','native_frame_commit','native_root_rebase'):
                    private_dispatch+=1
        if not tails:
            raise ValueError('handler has no verified exit '+function['name'])
        for pc,ins in body.items():
            if not start<=pc<end or pc in tails:
                continue
            mnemonic=ins.split()[0]
            if mnemonic in ('bl','blr','ret','retaa','retab'):
                raise ValueError(f'{function["name"]}: unexpected call/return: {ins}')
            if re.search(r'\b(?:sp|wsp|fp|lr|[xw](?:18|19|2[0-9]|30)|[bhsdqv](?:[89]|1[0-5]))\b',ins):
                if function.get('family')=='flow' and re.fullmatch(r'(?:ldr|str) w(?:[0-9]|1[0-7]), \[x28, #552\]',ins):continue
                native_read=re.fullmatch(r'mov x(?:[0-9]|1[0-7]), (sp|x(?:19|2[0-8]))',ins)
                if native_read and native_read[1] in function.get('native_registers',[]):continue
                if function.get('protocol_frame_bytes'):
                    address=re.fullmatch(r'(sub|add) x(?:[0-9]|1[0-7]), x21, #(\d+)',ins)
                    if address and int(address[2])*(-1 if address[1]=='sub' else 1) in function.get('protocol_vm_addresses',[]):continue
                if function.get('protocol_frame_bytes') and re.fullmatch(r'mov x(?:[0-9]|1[0-7]), (?:x19|x25|x26|x27)',ins):
                    continue
                # Read/write only declared operand cells through the live VM SP.
                load=re.fullmatch(r'(ldur\w*|ldr\w*|ldp|stur\w*|str\w*|stp) (.+), \[x21(?:, #(-?\d+))?\]',ins)
                if load:
                    opcode,registers,offset=load[1],load[2],int(load[3] or 0)
                    # Do not hide a protected register used as a destination.
                    if re.search(r'\b(?:[xw](?:18|19|2[0-9]|30)|[bhsdqv](?:[89]|1[0-5]))\b',registers):
                        raise ValueError('protected register in VM load/store '+ins)
                    widths={'x':8,'w':4,'d':8,'s':4,'q':16,'h':2,'b':1}
                    regs=re.findall(r'\b([xwdsqhb])(?:\d+|zr)\b',registers)
                    width=sum(widths[r] for r in regs)
                    if opcode=='ldursw':width=4
                    if opcode.startswith(('ld','ldr')):
                        if not -function['value_size']*function.get('vm_read_depth',function['pop'])<=offset or offset+width>0:
                            raise ValueError('VM load exceeds operand cells '+ins)
                        slots=function.get('vm_read_slots')
                        if slots is not None and any((-byte-1)//function['value_size'] not in slots for byte in range(offset,offset+width)):
                            raise ValueError('VM load touches a consumed/nondeclared stack owner '+ins)
                    elif offset not in function['vm_writes'] or offset+width>max(function['vm_writes'])+8:
                        raise ValueError('undeclared VM operand store '+ins)
                    continue
                decoder=re.fullmatch(r'(ldr|ldrb|ldrh|ldrsb|ldrsh) w\d+, \[x20\], #(1|2|4)',ins)
                expected={'u8':'ldrb','u16':'ldrh','u32':'ldr','i8':'ldrsb','i16':'ldrsh','i32':'ldr'}
                if decoder and function.get('decoder_parts'):
                    part=(decoder[1],int(decoder[2]))
                    if part not in [tuple(p) for p in function['decoder_parts']]:raise ValueError('invalid composite operand decoder '+ins)
                    composite_decoders.append((pc,part))
                    continue
                if decoder and int(decoder[2])==function['pc_advance'] and decoder[1]==expected.get(function.get('decoder'),'ldr'):
                    continue
                peek=re.fullmatch(r'(ldr|ldrsb|ldrsh|ldrsw) ([wx])\d+, \[x20\]',ins)
                peek_op='ldrsw' if function.get('branch_offset_bits')==64 and function.get('decoder')=='i32' else expected.get(function.get('decoder'))
                if peek and function.get('decoder_mode')=='peek' and peek[1]==peek_op and peek[2]==('x' if function.get('branch_offset_bits')==64 else 'w'):
                    continue
                state_slot=re.fullmatch(r'add x(?:[0-9]|1[0-7]), x19, #(\d+)',ins)
                if state_slot and int(state_slot[1]) in function.get('state_slot_offsets',[]):
                    continue
                if function.get('stack_selection') and re.fullmatch(r'(?:sub|add) x(?:[0-9]|1[0-7]), x21, (?:w(?:[0-9]|1[0-7]), (?:uxtw|sxtw) #4|x(?:[0-9]|1[0-7])(?:, lsl #4)?)',ins):
                    continue
                if function.get('call_argv'):
                    dynamic=re.fullmatch(r'sub x(?:[0-9]|1[0-7]), x21, (?:w(?:[0-9]|1[0-7]), uxtw #4|x(?:[0-9]|1[0-7]), lsl #4)',ins)
                    fixed=re.fullmatch(r'sub x(?:[0-9]|1[0-7]), x21, #(\d+)',ins)
                    same=re.fullmatch(r'mov x(?:[0-9]|1[0-7]), x21',ins)
                    if dynamic or fixed and function.get('call_fixed_argc') is not None and int(fixed[1])==16*function['call_fixed_argc'] or same:
                        continue
                if function.get('vm_top') and re.fullmatch(r'mov x(?:[0-9]|1[0-7]), x21',ins):
                    continue
                if function.get('binding_index') and re.fullmatch(r'ldurh w(?:[0-9]|1[0-7]), \[x20, #-2\]',ins):
                    continue
                if function.get('current_opcode') and re.fullmatch(r'ldurb w(?:[0-9]|1[0-7]), \[x20, #-1\]',ins):
                    continue
                if function.get('pc_snapshot') and re.fullmatch(r'mov x(?:[0-9]|1[0-7]), x20',ins):
                    continue
                indexed_bank=re.fullmatch(r'(ldr|str) ([xwdsqhb](?:[0-9]|1[0-7])|[xw]zr), \[(x(?:25|26|27)), x(?:[0-9]|1[0-7])(?:, lsl #(4))?\]',ins)
                if indexed_bank and not re.search(r'\b[bhsdqv](?:[89]|1[0-5])\b',indexed_bank[2]) and any(bank['register']==indexed_bank[3] and bank.get('indexed') and bank['fixed_index'] is None and (indexed_bank[1]=='ldr' or bank.get('writable')) for bank in function.get('bank_reads',[])):
                    continue
                bank_access=re.fullmatch(r'(ldr|ldur|ldp|str|stur|stp) (.+), \[(x(?:19|25|26|27))(?:, #(-?\d+))?\]',ins)
                if bank_access:
                    opcode,registers,base,offset=bank_access[1],bank_access[2],bank_access[3],int(bank_access[4] or 0)
                    if re.search(r'\b(?:[xw](?:18|19|2[0-9]|30)|[bhsdqv](?:[89]|1[0-5]))\b',registers):
                        raise ValueError('protected destination in frame read '+ins)
                    widths={'x':8,'w':4,'d':8,'s':4,'q':16,'h':2,'b':1}
                    width=sum(widths[r] for r in re.findall(r'\b([xwdsqhb])(?:\d+|zr)\b',registers))
                    for bank in function.get('bank_reads',[]):
                        if base!=bank['register']:continue
                        if opcode.startswith('st') and not bank.get('writable'):continue
                        if bank['root_offset'] is not None:
                            valid=offset==bank['root_offset'] and width==bank.get('width',8)
                        elif bank['fixed_index'] is not None:
                            start=bank['fixed_index']*function['value_size']
                            valid=start<=offset and offset+width<=start+function['value_size']
                        else:
                            valid=0<=offset and offset+width<=function['value_size']
                        if valid:break
                    else:raise ValueError('undeclared frame bank read '+ins)
                    continue
                bank_address=re.fullmatch(r'add x(?:[0-9]|1[0-7]), (x(?:25|26|27)), (?:x(?:[0-9]|1[0-7])(?:, lsl #4)?|w(?:[0-9]|1[0-7]), uxtw #4)',ins)
                if bank_address and any(b['register']==bank_address[1] and b['fixed_index'] is None for b in function.get('bank_reads',[])):
                    continue
                raise ValueError(f'{function["name"]}: touches protected register/stack: {ins}')
            if mnemonic in ('svc','hvc','smc','msr','mrs','eret','sys','dc','ic','tlbi'):
                raise ValueError('unexpected system instruction '+ins)
            if mnemonic in ('b','cbz','cbnz','tbz','tbnz') or mnemonic.startswith('b.'):
                if pc in relocs:
                    raise ValueError('undeclared external jump '+ins)
                target=re.search(r'\b0x([0-9a-f]+)',ins)
                if not target or not start<=int(target[1],16)<end:
                    raise ValueError('branch escapes handler outside a declared exit '+ins)
            if mnemonic=='br':
                raise ValueError('undeclared indirect dispatch '+ins)
            if mnemonic=='brk' and pc-4 not in tails:
                raise ValueError('unexpected trap '+ins)
        if function.get('decoder_parts') and [part for _,part in sorted(composite_decoders)]!=[tuple(p) for p in function['decoder_parts']]:
            raise ValueError('composite operand decoder order/width differs from descriptor '+function['name'])
        # A release build may contain only explicit bridge relocations. Profiling
        # data accesses are accepted only in a separately audited training build.
        declared={x.split()[1] for e in function['exits'] for x in e['instructions'] if re.match(r'^b(?:\.[a-z]+)? ',x)}
        for pc,targets in relocs.items():
            if start<=pc<end:
                for target in targets:
                    constant=False
                    section_name=symbols[target][1] if target in symbols else re.sub(r'\+0x[0-9a-f]+$','',target)
                    if section_name in ('__literal8','__literal16','.rodata.cst8','.rodata.cst16'):
                        constant=body.get(pc,'').split()[0] in ('adrp','adr','add','ldr','ldur')
                    if target not in declared and not constant and not (profile and ('__profc_' in target or '__profd_' in target or re.fullmatch(r'__llvm_prf_(?:cnts|data)(?:[+-]0x[0-9a-f]+)?',target))):
                        raise ValueError('unexpected handler relocation '+target)
    return {'format':obj.format,'handlers':len(functions),'dispatch_sites':private_dispatch,
            'normal_calls':0,'returns':0,'native_frame_return_sites':native_returns,'native_boundary_return_sites':native_returns+native_boundary_returns,'profile_instrumentation':profile}
