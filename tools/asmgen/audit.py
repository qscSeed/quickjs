"""Audit the emitted object, including actual terminal code and relocations."""
import re
import subprocess
import json
from pathlib import Path
from collections import deque
from objectfile import ObjectFile

ABI=json.loads(Path(__file__).with_name('contract.json').read_text())


def realm_bank(function):
    if not function.get('realm_string_prototype'):return None
    if function.get('family')!='field' or function.get('opcode') not in ('get_field','get_field2'):
        raise ValueError('realm prototype permission requires a named field handler')
    expected={'register':ABI['registers']['context'],'bank':'realm.string_prototypes',
              'fixed_index':None,'root_offset':ABI['constants']['JS_ASM_CTX_CLASS_PROTO'],'width':8,'writable':False}
    actual=[b for b in function.get('bank_reads',[]) if b['register']==expected['register']]
    if actual!=[expected]:raise ValueError('invalid readonly realm prototype bank')
    return expected


def megamorphic_bank(function):
    if not function.get('runtime_megacache'):return None
    if not (function.get('family')=='field' and function.get('opcode') in ('get_field','get_field2','get_length') or
            function.get('family')=='service_plan' and function.get('opcode') in ('put_field','put_array_el') or
            function.get('family')=='indexed' and function.get('opcode') in ('get_array_el','get_array_el2','get_array_el3')):
        raise ValueError('shared cache permission requires a property handler')
    expected={'register':ABI['registers']['runtime'],'bank':'feedback.megamorphic',
              'fixed_index':None,'root_offset':ABI['constants']['JS_ASM_RT_IC_MEGA'],'width':8,'writable':False}
    if [b for b in function.get('bank_reads',[]) if b['bank']=='feedback.megamorphic']!=[expected]:
        raise ValueError('invalid readonly runtime cache bank')
    return expected


def atom_bank(function):
    if not (function.get('key_lookup') or function.get('key_compare')):return None
    if not (function.get('family')=='indexed' and function.get('opcode') in ('get_array_el','get_array_el2','get_array_el3') or
            function.get('family')=='service_plan' and function.get('opcode')=='put_array_el'):
        raise ValueError('atom table permission requires a keyed property handler')
    phase='lookup' if function.get('key_lookup') else 'compare'
    if (function.get('entry_abi')!='keyed' or function.get('phase')!=phase or
        bool(function.get('key_lookup'))==bool(function.get('key_compare'))):
        raise ValueError('atom table permission requires its keyed phase')
    from keyed_backend import atom_banks
    register=ABI['registers']['runtime']
    expected=[{'register':register,'bank':bank,'fixed_index':None,'root_offset':ABI['constants'][offset],
               'width':width,'writable':False} for bank,offset,width in atom_banks('key_lookup' if function.get('key_lookup') else 'key_compare')]
    if [b for b in function.get('bank_reads',[]) if b['bank'].startswith('atoms.')]!=expected:
        raise ValueError('invalid readonly atom table bank')
    return {'register':register}


def feedback_operand_bank(function):
    if function.get('transition_atom'):
        if (function.get('entry_abi')!='transition' or function.get('phase')!='fallback' or
            function.get('family')!='service_plan' or function.get('opcode')!='put_field'):
            raise ValueError('transition atom permission requires its named fallback')
        expected={'register':'x20','bank':'transition.atom','fixed_index':None,'root_offset':-8,'width':4,'writable':False}
        if [b for b in function.get('bank_reads',[]) if b['register']=='x20']!=[expected]:
            raise ValueError('invalid readonly transition atom bank')
        return expected
    if not function.get('feedback_snapshot'):return None
    if (function.get('entry_abi')!='keyed' or function.get('phase')!='probe' or
        function.get('opcode') not in ('get_array_el','get_array_el2','get_array_el3','put_array_el')):
        raise ValueError('feedback operand permission requires a keyed handler')
    expected={'register':'x20','bank':'feedback.operand','fixed_index':None,'root_offset':-4,'width':4,'writable':False}
    if [b for b in function.get('bank_reads',[]) if b['register']=='x20']!=[expected]:
        raise ValueError('invalid readonly feedback operand bank')
    return expected


def feedback_vector_bank(function):
    if not function.get('frame_feedback'):return None
    if (function.get('opcode') not in ('get_field','get_field2','get_length','get_array_el',
                                      'get_array_el2','get_array_el3','put_field','put_array_el') or
        function.get('family') not in ('field','indexed','service_plan') or
        function.get('entry_abi') not in ('stack','keyed')):
        raise ValueError('feedback prefix permission requires a property probe')
    expected={'register':ABI['registers']['constants'],'bank':'feedback.vector','fixed_index':None,
              'root_offset':ABI['constants']['JS_ASM_CPOOL_FEEDBACK'],'width':8,'writable':False}
    if [b for b in function.get('bank_reads',[]) if b['register']==expected['register']]!=[expected]:
        raise ValueError('invalid readonly feedback prefix bank')
    return expected


def fusion_bank(function):
    size=function.get('fusion_window')
    if size is None:return None
    fixed={f'get_var_ref{i}' for i in range(4)}
    variable={'get_var_ref','get_var_ref_check'}
    name=function.get('opcode');expected_size=3 if name in fixed else 5 if name in variable else None
    if (function.get('family')!='fusion' or function.get('entry_abi')!='fusion' or not function.get('inbound_cached') or
        function.get('pop')!=1 or function.get('push')!=0 or function.get('output_cached') or size!=expected_size or
        function.get('vm_writes')!=[] or function.get('vm_read_slots')!=[] or function.get('pc_advance')!=0 or function.get('decoder_parts')!=[]):
        raise ValueError('invalid captured branch bytecode permission')
    expected={'register':'x20','bank':'fusion.bytecode','fixed_index':None,'root_offset':0,'width':size,'writable':False}
    if [b for b in function.get('bank_reads',[]) if b['register']=='x20']!=[expected]:
        raise ValueError('invalid readonly fusion bytecode bank')
    return expected


def normalize(s):
    s=s.split(';')[0].split('//')[0].strip().lower()
    s=re.sub(r'#(-?)0x([0-9a-f]+)',lambda m:'#'+m[1]+str(int(m[2],16)),s)
    return re.sub(r'\s+',' ',s)


def audit_snapshot_memory(body,relocs,function,tails=()):
    """Follow state/PC capabilities through GPR aliases and CFG joins.

    Loading a field ends the root-pointer provenance, as with the old direct
    bank load. Ordinary headers are readonly; native algorithms may write their
    fixed header and protocol regions may use their declared temporary area.
    Initialization writes and cleanup reads the variable owned-value area. Its dynamic upper
    bound remains the typed algorithm's responsibility, as for heap pointers.
    This checks frame/PC authority, not arbitrary memory safety.
    """
    snapshots=set(function.get('register_snapshots',[]))
    native=bool(function.get('native_role'))
    protocol=function.get('entry_abi')=='protocol'
    fusion=fusion_bank(function);feedback=feedback_operand_bank(function);vector=feedback_vector_bank(function)
    mega=megamorphic_bank(function);atoms=atom_bank(function);runtime=mega or atoms
    if native and 'sp' in function.get('native_registers',[]):snapshots.add('sp')
    if protocol:snapshots.add('sp')
    runtime_banks=[bank for bank in function.get('bank_reads',[]) if bank['register']==ABI['registers']['runtime']]
    if any(bank['bank'] not in ({'feedback.megamorphic'} if mega else set()) | ({'atoms.hash_size','atoms.hash','atoms.array'} if atoms else set()) for bank in runtime_banks):
        raise ValueError('undeclared readonly runtime bank')
    if not snapshots:return set()
    approved=set()
    allowed={r:set() for r in snapshots}
    for bank in function.get('bank_reads',[]):
        if bank['register'] in allowed and bank.get('root_offset') is not None:
            allowed[bank['register']].update(range(bank['root_offset'],bank['root_offset']+bank.get('width',8)))
    if 'x20' in snapshots:allowed['x20'].add(-1)
    for offset in function.get('state_slot_offsets',[]):
        allowed['sp'].update(range(offset,offset+16))
    debt=function.get('native_stack_bytes',0)
    if 'sp' in snapshots and (native or protocol):
        size=272 if native else 176
        allowed['sp'].update(range(0 if protocol else debt,debt+size))
    cleanup=function.get('native_role') in ('frame_return_start','frame_return_init','frame_return_range','root_exit')
    initializing=function.get('native_role') in ('frame_init_call','frame_init_ctor','frame_init_getter') or function.get('inline_frame',False)
    inline=function.get('inline_frame',False)
    if inline:
        snapshots.add('parent_state');allowed['parent_state']=set(range(272))
    owned_area=cleanup or initializing
    if owned_area:snapshots.add('frame_values');allowed['frame_values']=set()

    def compact(values):
        values=list(values);out=set()
        for bank in snapshots:
            offsets={o for r,o in values if r==bank}
            out.update({(bank,None)} if None in offsets or len(offsets)>4 else {(bank,o) for o in offsets})
        return frozenset(out)

    def shifted(values,delta):
        out=[]
        for bank,start in values:
            offset=None if start is None else start+delta
            if owned_area and bank=='sp' and (offset is not None and offset>=272 or
                                               initializing and offset is None and delta>=272):
                bank,offset='frame_values',None if offset is None else offset-272
            out.append((bank,offset))
        return compact(out)
    def reg(name):return 'x'+name[1:] if re.fullmatch(r'[xw](?:[0-9]|1[0-7])',name) else None
    def aliases(state,name):return state.get(reg(name),frozenset())
    incoming={min(body):{}};pending=deque(incoming)
    while pending:
        pc=pending.popleft();state=incoming[pc];out=dict(state);ins=body[pc];op,_,args=ins.partition(' ')
        if pc in tails:
            if inline and ins=='mov x0, x30':out.pop('x0',None)
            if inline and ins=='mov sp, x8':
                # Values derived from entry SP still name the parent. Only
                # the allocation result acquires the newly committed child.
                out={r:frozenset(('parent_state' if bank=='sp' else bank,offset) for bank,offset in values)
                     for r,values in out.items()}
                out['x8']=frozenset({('sp',0)})
            # Canonical boundaries are checked separately against exact machine
            # instructions. Protocol PC/VM-SP checkpoints can fall through.
            if op in ('br','b','ret'):continue
            # A local link jumps over its future return stub. That stub only
            # runs after the child has restored its parent frame/registers.
            successor=pc+8 if inline and op=='bl' else pc+4
            previous=incoming.get(successor,{})
            joined={r:compact(previous.get(r,frozenset())|out.get(r,frozenset())) for r in previous.keys()|out.keys()}
            if successor in body and (successor not in incoming or incoming[successor]!=joined):
                incoming[successor]=joined;pending.append(successor)
            continue
        memory=re.search(r'\[(sp|x(?:[0-9]|[12][0-9]|30))\b([^\]]*)\](!)?(.*)$',args)
        if op.startswith(('ld','st')) and memory:
            base,suffix,pre,post=memory.groups()
            roots=frozenset({(base,0)}) if base in snapshots else aliases(state,base)
            immediate=re.fullmatch(r'(?:, #(-?\d+))?',suffix)
            if roots:
                if base=='sp' and (pre or post):raise ValueError('noncanonical native SP writeback '+ins)
                writable=(native or protocol) and all(bank=='sp' or initializing and bank=='frame_values' for bank,_ in roots)
                if op.startswith('st') and not writable:raise ValueError('store through readonly register snapshot '+ins)
                indexed=initializing and all(bank=='frame_values' for bank,_ in roots) and re.fullmatch(r', x(?:[0-9]|1[0-7])(?:, lsl #[34])?',suffix)
                if not immediate and not indexed:raise ValueError('unbounded register snapshot load '+ins)
                offset=int(immediate[1] or 0) if immediate else 0
                widths={'x':8,'w':4,'d':8,'s':4,'q':16,'h':2,'b':1}
                width=sum(widths[r] for r in re.findall(r'\b([xwdsqhb])(?:\d+|zr)\b',args[:memory.start()]))
                if op.endswith(('b','h','sw')):width=1 if op.endswith('b') else 2 if op.endswith('h') else 4
                if not width or any(bank=='x20' for bank,_ in roots) and op not in (('ldrb','ldurb','ldrh','ldurh','ldrsb','ldursb') if fusion else ('ldr','ldur','ldrb','ldurb') if feedback else ('ldrb','ldurb')):
                    raise ValueError('invalid register snapshot load '+ins)
                if vector and any(bank==vector['register'] for bank,_ in roots):
                    if (op not in ('ldr','ldur') or width!=8 or pre or post or
                        any(start is None or start+offset!=vector['root_offset'] for bank,start in roots)):
                        raise ValueError('invalid feedback prefix load '+ins)
                if any(not (bank=='frame_values' and (initializing or op.startswith('ld')) and (start is None or start+offset>=0) or
                            owned_area and bank=='sp' and start is not None and start+offset>=272 and (initializing or op.startswith('ld'))) and
                       (start is None or not set(range(start+offset,start+offset+width))<=allowed[bank]) for bank,start in roots):
                    raise ValueError('undeclared register snapshot load '+ins)
                targets=args[:memory.start()]
                if re.search(r'\b(?:[xw](?:18|19|2[0-9]|30)|[bhsdqv](?:[89]|1[0-5]))\b',targets):
                    raise ValueError('protected register in frame access '+ins)
                if base=='sp' or (fusion or feedback) and all(bank=='x20' for bank,_ in roots) or runtime and all(bank==runtime['register'] for bank,_ in roots) or vector and all(bank==vector['register'] for bank,_ in roots):
                    approved.add(pc)
            if pre or post:
                if pre and immediate:delta=int(immediate[1] or 0)
                else:
                    update=re.fullmatch(r', #(-?\d+)',post)
                    if roots and not update:raise ValueError('unbounded snapshot writeback '+ins)
                    delta=int(update[1]) if update else 0
                out[base]=shifted(roots,delta)
            if op.startswith('ld'):
                for target in args[:memory.start()].rstrip(', ').split(', '):
                    if reg(target):out.pop(reg(target),None)
        elif op=='mov':
            parts=args.split(', ');destination=reg(parts[0])
            if destination:
                source=parts[1]
                value=frozenset({(source,0)}) if source in snapshots else aliases(state,source)
                out[destination]=compact((bank,None) for bank,_ in value) if parts[0].startswith('w') else value
                if source=='sp' and 'sp' in snapshots or (fusion or feedback) and source=='x20' or runtime and source==runtime['register'] or vector and source==vector['register']:approved.add(pc)
        elif op in ('add','sub') and re.fullmatch(r'x(?:[0-9]|1[0-7]), (?:x\d+|sp), #-?\d+',args):
            destination,source,value=args.split(', ')
            roots=frozenset({(source,0)}) if source in snapshots else aliases(state,source)
            out[destination]=shifted(roots,int(value[1:])*(1 if op=='add' else -1))
            if source=='sp' and 'sp' in snapshots or (fusion or feedback) and source=='x20' or runtime and source==runtime['register'] or vector and source==vector['register']:approved.add(pc)
        elif op not in ('cmp','cmn','tst','ccmp','ccmn','fcmp','fccmp','b','br','ret','cbz','cbnz','tbz','tbnz') and not op.startswith('b.'):
            parts=args.split(', ');destination=reg(parts[0])
            if destination:
                roots=set().union(*(aliases(state,r) for r in re.findall(r'\b[xw]\d+\b',', '.join(parts[1:]))))
                out[destination]=compact((bank,None) for bank,_ in roots)
        out={r:a for r,a in out.items() if a}
        successors=[]
        if op not in ('br','ret','brk','retaa','retab'):
            if op=='b' or op.startswith('b.') or op in ('cbz','cbnz','tbz','tbnz'):
                target=re.search(r'\b0x([0-9a-f]+)',ins)
                if target and pc not in relocs:successors.append(int(target[1],16))
            if op!='b':successors.append(pc+4)
        for successor in successors:
            if successor not in body:continue
            previous=incoming.get(successor,{})
            joined={r:compact(previous.get(r,frozenset())|out.get(r,frozenset())) for r in previous.keys()|out.keys()}
            if successor not in incoming or joined!=previous:
                incoming[successor]=joined;pending.append(successor)
    return approved


def audit_object(path,manifest,objdump,profile=False):
    obj=ObjectFile(path.read_bytes())
    symbols=obj.symbols
    functions=[]
    apple=obj.format=='macho'
    for function in manifest:
        if function.get('native_role') and function.get('dispatch_opcode') not in ('w9','w23'):raise ValueError('invalid native dispatch register ABI')
        snapshots=set(function.get('register_snapshots',[]))
        allowed={'sp'} if any(b['register']=='sp' and b.get('root_offset') is not None for b in function.get('bank_reads',[])) or function.get('state_slot_offsets') or function.get('native_role') and 'sp' in function.get('native_registers',[]) else set()
        if function.get('current_opcode'):allowed.add('x20')
        if realm_bank(function):allowed.add(ABI['registers']['context'])
        if any((megamorphic_bank(function),atom_bank(function))):allowed.add(ABI['registers']['runtime'])
        if any((fusion_bank(function),feedback_operand_bank(function))):allowed.add('x20')
        if feedback_vector_bank(function):allowed.add(ABI['registers']['constants'])
        if snapshots-allowed:raise ValueError('undeclared register snapshot '+function['name'])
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
    native_links=0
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
                expected=['mov x28, x2','mov x27, x3','mov x26, x4','mov x25, x5','mov x20, x6','mov x21, x7','mov sp, x8','ret x9']
                if function.get('native_role') not in ('frame_return_start','frame_return_init','frame_return_range','root_exit') or exit['instructions']!=expected:
                    raise ValueError('invalid native parent-frame restoration')
                native_returns+=1
            if function.get('protocol_frame_bytes'):
                size=function['protocol_frame_bytes']
                if function.get('native_stack_bytes')!=(size if function['entry_abi']=='protocol' else 0):
                    raise ValueError('invalid protocol state base policy')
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
                if exit['kind']=='native_inline_link':native_links+=1
                expected=exit['instructions']
                for j,source in enumerate(expected):
                    pc=address+4*j
                    actual=body.get(pc,'')
                    if re.match(r'^b(?:l|\.[a-z]+)? ',source):
                        target=source.split()[1]
                        local=re.fullmatch(r'\.\+(\d+)',target)
                        actual_target=re.search(r'\b0x([0-9a-f]+)',actual)
                        if local:
                            if pc in relocs or not actual_target or int(actual_target[1],16)!=pc+int(local[1]):
                                raise ValueError(f'{symbol}: invalid local dispatch branch')
                        elif target not in relocs.get(pc,[]):
                            # The assembler resolves a tail jump to this exact
                            # function entry locally; no relocation remains.
                            if (target!=('_' if apple else '')+function['name'] or pc in relocs or
                                not actual_target or int(actual_target[1],16)!=start):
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
        from frames import policy
        if function.get('native_role') and (function.get('native_stack_bytes',0),function.get('state_source','current'))!=policy(function['native_role']):
            raise ValueError('invalid native state base policy')
        frame_access=audit_snapshot_memory(body,relocs,function,tails)
        for pc,ins in body.items():
            if not start<=pc<end or pc in tails or pc in frame_access:
                continue
            mnemonic=ins.split()[0]
            if mnemonic in ('bl','blr','ret','retaa','retab'):
                raise ValueError(f'{function["name"]}: unexpected call/return: {ins}')
            if re.search(r'\b(?:sp|wsp|fp|lr|[xw](?:18|19|2[0-9]|30)|[bhsdqv](?:[89]|1[0-5]))\b',ins):
                if (function.get('family')=='flow' or fusion_bank(function)) and re.fullmatch(r'(?:ldr|str) w(?:[0-9]|1[0-7]), \[x28, #552\]',ins):continue
                native_read=re.fullmatch(r'mov x(?:[0-9]|1[0-7]), (sp|x(?:19|2[0-8]))',ins)
                if native_read and native_read[1] in function.get('native_registers',[]):continue
                if native_read and native_read[1] in function.get('register_snapshots',[]):continue
                if function.get('protocol_frame_bytes'):
                    address=re.fullmatch(r'(sub|add) x(?:[0-9]|1[0-7]), x21, #(\d+)',ins)
                    if address and int(address[2])*(-1 if address[1]=='sub' else 1) in function.get('protocol_vm_addresses',[]):continue
                if function.get('protocol_frame_bytes') and re.fullmatch(r'mov x(?:[0-9]|1[0-7]), (?:x25|x26)',ins):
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
                state_slot=re.fullmatch(r'add x(?:[0-9]|1[0-7]), sp, #(\d+)',ins)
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
                indexed_bank=re.fullmatch(r'(ldr|str) ([xwdsqhb](?:[0-9]|1[0-7])|[xw]zr), \[(x(?:25|26)), x(?:[0-9]|1[0-7])(?:, lsl #(4))?\]',ins)
                if indexed_bank and not re.search(r'\b[bhsdqv](?:[89]|1[0-5])\b',indexed_bank[2]) and any(bank['register']==indexed_bank[3] and bank.get('indexed') and bank['fixed_index'] is None and (indexed_bank[1]=='ldr' or bank.get('writable')) for bank in function.get('bank_reads',[])):
                    continue
                bank_access=re.fullmatch(r'(ldr|ldur|ldp|str|stur|stp) (.+), \[(x(?:25|26|27|28))(?:, #(-?\d+))?\]',ins)
                if bank_access:
                    opcode,registers,base,offset=bank_access[1],bank_access[2],bank_access[3],int(bank_access[4] or 0)
                    if base==ABI['registers']['context'] and not realm_bank(function):
                        raise ValueError('protected register outside realm prototype read '+ins)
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
        declared={x.split()[1] for e in function['exits'] for x in e['instructions'] if re.match(r'^b(?:l|\.[a-z]+)? ',x)}
        addresses=set()
        if function.get('inline_frame'):
            from native_invocation import NAMES
            opcode=function['opcode']
            if opcode not in NAMES or function.get('native_role')!='frame_inline_'+opcode:
                raise ValueError('invalid inline invocation descriptor')
            prefix='_' if apple else ''
            addresses={prefix+'qjs_bc_invoke_slow_'+opcode}
        if function.get('intrinsic_length_identity'):
            if function.get('family')!='field' or function.get('opcode')!='get_length':
                raise ValueError('intrinsic getter identity requires get_length')
            addresses.add(('_' if apple else '')+'js_asm_typed_array_length_code')
        for pc,targets in relocs.items():
            if start<=pc<end:
                for target in targets:
                    constant=False
                    section_name=symbols[target][1] if target in symbols else re.sub(r'\+0x[0-9a-f]+$','',target)
                    if section_name in ('__literal8','__literal16','.rodata.cst8','.rodata.cst16'):
                        constant=body.get(pc,'').split()[0] in ('adrp','adr','add','ldr','ldur')
                    code_address=target in addresses and body.get(pc,'').split()[0] in ('adrp','adr','add','ldr')
                    if target not in declared and not constant and not code_address and not (profile and ('__profc_' in target or '__profd_' in target or re.fullmatch(r'__llvm_prf_(?:cnts|data)(?:[+-]0x[0-9a-f]+)?',target))):
                        raise ValueError('unexpected handler relocation '+target)
    return {'format':obj.format,'handlers':len(functions),'dispatch_sites':private_dispatch,
            'normal_calls':0,'native_local_links':native_links,'returns':0,'native_frame_return_sites':native_returns,'native_boundary_return_sites':native_returns+native_boundary_returns,'profile_instrumentation':profile}
