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
    section=obj.section('__text','.text')
    symbols=obj.symbols
    functions=[]
    apple=obj.format=='macho'
    for function in manifest:
        name=('_' if apple else '')+function['name']
        if name not in symbols or symbols[name][1]!=section.name:
            raise ValueError('missing native handler '+name)
        functions.append((symbols[name][0],function))
    functions.sort(key=lambda x:x[0])
    if len({a for a,_ in functions})!=len(functions):
        raise ValueError('aliased native handlers')
    output=subprocess.check_output([objdump,'-d','-r','--no-show-raw-insn',str(path)],text=True)
    instructions={}
    relocations={}
    for line in output.splitlines():
        m=re.match(r'^\s*([0-9a-f]+):\s+(.+)$',line)
        if not m:
            continue
        addr=int(m[1],16);text=m[2].strip()
        if 'RELOC_ADDEND' in text:
            continue
        if 'RELOC' in text or text.startswith('R_AARCH64_'):
            relocations.setdefault(addr,[]).append(text.split()[-1])
        elif re.match(r'[a-z]',text):
            instructions[addr]=normalize(text)
    # Functions are independent symbol atoms. Module-generated profiling helper
    # functions follow the last handler and have their own standard C ABI.
    all_functions=[(a,n) for n,(a,s) in symbols.items() if s==section.name and
                   (n.startswith(('_qjs_asm_handler_','_qjs_bc_cached_','qjs_asm_handler_','qjs_bc_cached_')) or
                    n.startswith(('___llvm_profile_runtime_user','__llvm_profile_runtime_user')))]
    ends=sorted({a for a,_ in all_functions}|{section.address+section.size})
    private_dispatch=0
    for start,function in functions:
        end=next(a for a in ends if a>start)
        tails={}
        for exit in function['exits']:
            matches=[(a,n) for n,(a,s) in symbols.items() if n.startswith(exit['symbol']) and s==section.name and start<=a<end]
            if not matches:
                # LLVM can prove a semantic exit unreachable; no code is needed.
                continue
            for address,symbol in matches:
                expected=exit['instructions']
                for j,source in enumerate(expected):
                    pc=address+4*j
                    actual=instructions.get(pc,'')
                    if source.startswith('b '):
                        target=source.split()[1]
                        if target not in relocations.get(pc,[]):
                            raise ValueError(f'{symbol}: jump relocation does not target {target}')
                        if actual.split()[0]!='b':
                            raise ValueError(f'{symbol}: exit is not a direct jump')
                    elif normalize(source)!=actual:
                        raise ValueError(f'{symbol}: terminal mismatch: {actual} != {source}')
                    tails[pc]=symbol
                if exit['kind']=='dispatch':
                    private_dispatch+=1
        if not tails:
            raise ValueError('handler has no verified exit '+function['name'])
        for pc,ins in instructions.items():
            if not start<=pc<end or pc in tails:
                continue
            mnemonic=ins.split()[0]
            if mnemonic in ('bl','blr','ret','retaa','retab'):
                raise ValueError(f'{function["name"]}: unexpected call/return: {ins}')
            if re.search(r'\b(?:sp|wsp|fp|lr|[xw](?:18|19|2[0-9]|30)|[bhsdqv](?:[89]|1[0-5]))\b',ins):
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
                        if not -function['value_size']*function['pop']<=offset or offset+width>0:
                            raise ValueError('VM load exceeds operand cells '+ins)
                    elif offset not in function['vm_writes'] or offset+width>max(function['vm_writes'])+8:
                        raise ValueError('undeclared VM operand store '+ins)
                    continue
                atom=re.fullmatch(r'ldr w\d+, \[x20\], #4',ins)
                if atom and function['pc_advance']==4:
                    continue
                raise ValueError(f'{function["name"]}: touches protected register/stack: {ins}')
            if mnemonic in ('svc','hvc','smc','msr','mrs','eret','sys','dc','ic','tlbi'):
                raise ValueError('unexpected system instruction '+ins)
            if mnemonic in ('b','cbz','cbnz','tbz','tbnz') or mnemonic.startswith('b.'):
                if pc in relocations:
                    raise ValueError('undeclared external jump '+ins)
                target=re.search(r'\b0x([0-9a-f]+)',ins)
                if not target or not start<=int(target[1],16)<end:
                    raise ValueError('branch escapes handler outside a declared exit '+ins)
            if mnemonic=='br':
                raise ValueError('undeclared indirect dispatch '+ins)
            if mnemonic=='brk' and pc-4 not in tails:
                raise ValueError('unexpected trap '+ins)
        # A release build may contain only explicit bridge relocations. Profiling
        # data accesses are accepted only in a separately audited training build.
        declared={x.split()[1] for e in function['exits'] for x in e['instructions'] if x.startswith('b ')}
        for pc,targets in relocations.items():
            if start<=pc<end:
                for target in targets:
                    if target not in declared and not (profile and ('__profc_' in target or '__profd_' in target)):
                        raise ValueError('unexpected handler relocation '+target)
    return {'format':obj.format,'handlers':len(functions),'dispatch_sites':private_dispatch,
            'normal_calls':0,'returns':0,'profile_instrumentation':profile}
