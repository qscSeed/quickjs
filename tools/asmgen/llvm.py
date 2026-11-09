"""Compile and audit leaf LLVM fragments, then attach inline VM continuations."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
from operations import numeric_ir, field_ir

ROOT = Path(__file__).resolve().parents[2]


def audit(body, allowed_exits, preserved=(), vm_reads=False):
    """Fail closed. A compiler upgrade cannot silently change the VM ABI."""
    allowed = {'mov','movk','movz','movn','fmov','add','adds','sub','subs','neg',
               'negs','mvn','and','ands','orr','eor','tst','cmp','cmn','cset',
               'ccmp','ccmn','csetm','csel','csinc','csinv','csneg','sxtw','uxtw','ubfx',
               'sbfx','bfi','bfxil','lsl','lsr','asr','ror','sdiv','udiv',
               'mul','smull','umull','madd','msub','smaddl','smsubl',
               'fadd','fsub','fmul','fdiv','fneg','fcmp','fcsel','scvtf','ucvtf',
               'ldr','ldur','ldursw','ldp','ldrb','ldrh','ldrsw','ldrsb','ldrsh',
               'str','stur','stp','strb','strh','b','cbz','cbnz','tbz','tbnz','ret'}
    labels = set(re.findall(r'^(\w+):', body, re.M))
    for line in body.splitlines():
        line = line.split('//')[0].strip()
        if not line or line.endswith(':'):
            continue
        if line.startswith('.'):
            raise ValueError(f'fragment assembler directive: {line}')
        checked = line
        if vm_reads and re.search(r'\bx21\b', line):
            # LLVM may borrow VM operand cells directly. The machine SP and
            # writes/writeback to the live VM SP remain forbidden.
            if not re.fullmatch(r'(?:ldur|ldursw|ldr|ldp)\s+[^\[!]+\[x21,\s*#-(?:8|16|24|32)\]', line):
                raise ValueError(f'fragment modifies or escapes VM SP: {line}')
            if line.startswith('ldp') and re.search(r'#-(?:8|24)\]', line):
                raise ValueError(f'fragment pair load exceeds an operand cell: {line}')
            checked = re.sub(r'\[x21,\s*#-(?:8|16|24|32)\]', '[vm_operand_base]', line)
        if re.search(r'\b(?:sp|wsp|fp|lr|[xw](?:18|19|2[0-9]|30)|[bhsdqv](?:[89]|1[0-5]))\b', checked):
            raise ValueError(f'fragment touches preserved register/stack: {line}')
        if any(re.search(rf'\b[xw]{i}\b', line) for i in preserved):
            raise ValueError(f'fragment touches operation-preserved register: {line}')
        mnemonic = line.split()[0]
        if mnemonic.split('.')[0] not in allowed:
            raise ValueError(f'unsupported fragment instruction: {line}')
        if (mnemonic.startswith('b') and mnemonic not in ('bfi','bfxil')) or mnemonic in ('cbz','cbnz','tbz','tbnz'):
            target = line.split()[-1].strip(',')
            if target not in labels | set(allowed_exits):
                raise ValueError(f'undeclared fragment branch: {line}')


def extract(assembly, name, finish, exits, preserved=(), vm_reads=False):
    lines = assembly.splitlines()
    start = next(i for i,l in enumerate(lines) if l.startswith(name+':')) + 1
    end = next(i for i in range(start,len(lines)) if '.Lfunc_end' in lines[i])
    body = []
    for line in lines[start:end]:
        line = line.split('//')[0].rstrip()
        if not line.strip() or line.strip().startswith(('.cfi_', '.p2align')):
            continue
        line = line.replace('.L', f'Lgen_{name}_')
        body.append(line)
    text = '\n'.join(body) + '\n'
    audit(text, exits, preserved, vm_reads)
    # Replace only actual return instructions, never compiler prologues/epilogues.
    return re.sub(r'^\s*ret\s*$', lambda _: finish, text, flags=re.M)


def finish(op, cached):
    if op.family == 'numeric':
        adjustment = '    sub x21, x21, #16\n' if op.pop == 2 else ''
        return adjustment + '''
#ifdef JS_ASM_TOS_CACHE
    NEXT_CACHED
#else
    stp x0, x1, [x21, #-16]
    NEXT
#endif'''
    if cached:
        if op.keep:
            return '    stp x4, x5, [x21, #-16]\n    add x21, x21, #16\n    NEXT_CACHED'
        return r'''    tbz x5, #63, Lgen_release_done\@
    ldur w9, [x4, #JS_ASM_REFCOUNT]
    subs w9, w9, #1
    stur w9, [x4, #JS_ASM_REFCOUNT]
    b.gt Lgen_release_done\@
    stp x4, x5, [x21, #-16]
    stp x0, x1, [sp, #-16]!
    mov x1, x4
    mov x2, x5
    stp x20, x21, [x19, #JS_ASM_PC]
    mov x0, x19
    CALL_C js_asm_destroy_value
    ldp x0, x1, [sp], #16
Lgen_release_done\@:
    NEXT_CACHED'''
    if op.keep:
        return '    stp x0, x1, [x21], #16\n    NEXT'
    return '    PROPS_KEEP_RESULT_FREE -16\n    stp x0, x1, [x21, #-16]\n    NEXT'


def bind_numeric_operands(body, cached, pop):
    """Bind abstract typed reads to one live register top / VM operand cells.

    The operation describes semantics once; only this interface selects where
    each mode owns its inputs. No post-compilation instruction rewriting occurs.
    """
    if cached:
        inputs = ('    %live = call {i64,i64,ptr} asm sideeffect "", "={x0},={x1},={x21}"()\n'
                  '    %b = extractvalue {i64,i64,ptr} %live, 0\n'
                  '    %bt = extractvalue {i64,i64,ptr} %live, 1\n'
                  '    %vmsp = extractvalue {i64,i64,ptr} %live, 2\n')
    else:
        inputs = ('    %vmsp = call ptr asm sideeffect "", "={x21}"()\n'
                  '    %top = getelementptr i8, ptr %vmsp, i64 -16\n'
                  '    %toptag = getelementptr i8, ptr %vmsp, i64 -8\n'
                  '    %b = load i64, ptr %top, align 8\n'
                  '    %bt = load i64, ptr %toptag, align 8\n')
        # Keep each load in its guarded type path so LLVM can use
        # LDR Dn directly, rather than GPR loads plus FMOV.
    if pop == 2:
        inputs += ('    %lower = getelementptr i8, ptr %vmsp, i64 -32\n'
                   '    %lowertag = getelementptr i8, ptr %vmsp, i64 -24\n'
                   '    %at = load i64, ptr %lowertag, align 8\n')
    reads = {
        'READ_LOWER_INT': 'load i32, ptr %lower, align 4',
        'READ_LOWER_FLOAT': 'load double, ptr %lower, align 8',
        'READ_TOP_INT': 'trunc i64 %b to i32' if cached else 'load i32, ptr %top, align 4',
        'READ_TOP_FLOAT': 'bitcast i64 %b to double' if cached else 'load double, ptr %top, align 8',
    }
    return inputs + re.sub(r'\bREAD_[A-Z_]+\b', lambda m: reads[m[0]], body)


def pin_results(body):
    """Make the result ABI explicit, independent of compiler return conventions."""
    index = 0
    def replace(match):
        nonlocal index
        prefix = f'%output{index}'
        index += 1
        return (f'    {prefix}_payload = extractvalue {{i64,i64}} {match[1]}, 0\n'
                f'    {prefix}_tag = extractvalue {{i64,i64}} {match[1]}, 1\n'
                f'    call void asm sideeffect "", "{{x0}},{{x1}}"(i64 {prefix}_payload, i64 {prefix}_tag)\n'
                '    ret void')
    return re.sub(r'^    ret \{i64, i64\} (.+)$', replace, body, flags=re.M)


def compile_fragments(clang, output, ops, contract):
    modules, entries = [], []
    constants = dict(contract['constants'])
    special = constants['JS_ASM_PROP_TMASK'] << constants['JS_ASM_SHAPE_PROP_FLAGS_SHIFT']
    constants['JS_ASM_SHAPE_PROP_SPECIAL_MASK'] = special - (1 << 32) if special & (1 << 31) else special
    # Validate the semantic descriptions against QuickJS's actual stack effects.
    registry = {m[0]:(int(m[1]), int(m[2])) for m in re.findall(
        r'^DEF\(\s*(\w+),\s*\d+,\s*(\d+),\s*(\d+),', (ROOT/'quickjs-opcode.h').read_text(), re.M)}
    if len({o.name for o in ops}) != len(ops):
        raise ValueError('duplicate generated operation')
    for op in ops:
        if op.family not in ('numeric', 'field'):
            raise ValueError(f'unsupported operation family: {op.family}')
        if registry.get(op.name) != (op.pop, 1 + int(op.keep)):
            raise ValueError(f'operation stack effect differs from bytecode registry: {op.name}')
    atoms = re.findall(r'^DEF\((\w+),', (ROOT/'quickjs-atom.h').read_text(), re.M)
    atom_length = atoms.index('length')+1
    for op in ops:
        for cached in (False, True):
            name = ('cache_' if cached else 'plain_')+op.name
            target = f'Lgen_miss_{name}'
            if op.family == 'numeric':
                miss = f'    call void asm sideeffect "b {target}", "{{x0}},{{x1}}"(i64 %b, i64 %bt)\n    unreachable' if cached else f'    call void asm sideeffect "b {target}", ""()\n    unreachable'
                body = numeric_ir(op, miss)
                body = bind_numeric_operands(body, cached, op.pop)
                reserve = contract['fragment']['preserved']
                signature = ''
                entry = f'Lcache_{op.name}:\n' if cached else f'Larith_{op.name}:\n'
                slow = f'{target}:\n'
                if cached:
                    slow += '    stp x0, x1, [x21, #-16]\n'
                slow += f'    b Larith_slow_{op.name}\n'
            else:
                miss = f'    call void asm sideeffect "b {target}", ""()\n    unreachable'
                body = field_ir(op, miss, constants, atom_length)
                reserve = contract['fragment']['preserved']+[4,5]
                signature = 'i64 %a, i64 %at, i64 %b'
                entry = (f'Lcache_{op.name}:\n    mov x4, x0\n    mov x5, x1\n' if cached else f'Lprop_{op.name}:\n    ldp x0, x1, [x21, #-16]\n')
                entry += '    mov w2, #JS_ATOM_length\n' if op.length else '    ldr w2, [x20], #4\n'
                slow = f'{target}:\n'
                if cached:
                    slow += '    stp x4, x5, [x21, #-16]\n'
                slow += '    ldp x1, x2, [x21, #-16]\n    mov x4, x1\n    mov x5, x2\n'
                slow += '    mov w3, #JS_ATOM_length\n' if op.length else '    ldur w3, [x20, #-4]\n'
                slow += '    PROPS_CALL js_asm_rt_get\n    cmp x1, #6\n    b.eq Lexception\n'
                if cached:
                    slow += '    ldp x4, x5, [x21, #-16]\n'
                # Use same finish for slow and fast paths (unique assembly labels).
                slow += f'LLVM_finish_{name}\n'
            body = pin_results(body)
            body = re.sub(r'\bJS_ASM_[A-Z0-9_]+\b', lambda m: str(constants[m[0]]), body)
            # AArch64 exposes reserve-x18/x20-x28, but not x19/x29/x30.
            # All preserved registers are additionally enforced by audit().
            features = ','.join(f'+reserve-x{i}' for i in sorted(reserve) if i not in (19,29,30))
            modules.append(f'define {"preserve_nonecc " if op.family == "numeric" else ""}void @{name}({signature}) #'+str(len(entries))+' {\nentry:\n'+body+'}\n')
            entries.append((op,cached,name,entry,slow,target,features))
    ir = 'target triple = "aarch64-unknown-linux-gnu"\n'
    for op in ('add','sub','mul'):
        ir += f'declare {{i32, i1}} @llvm.s{op}.with.overflow.i32(i32, i32)\n'
    ir += '\n'.join(modules)
    ir += '!0 = !{!\"branch_weights\", i32 2000, i32 1}\n!1 = !{!\"branch_weights\", i32 1, i32 2000}\n'
    for i,entry in enumerate(entries):
        ir += f'attributes #{i} = {{ nounwind noinline "frame-pointer"="none" "target-features"="{entry[-1]}" }}\n'
    (output/'handlers.ll').write_text(ir)
    cmd = [clang,'-target','aarch64-unknown-linux-gnu','-O2','-S','-x','ir',str(output/'handlers.ll'),'-o',str(output/'handlers.s')]
    compiled = subprocess.run(cmd,capture_output=True,text=True)
    if compiled.returncode:
        raise ValueError('LLVM compilation failed: '+compiled.stderr)
    if compiled.stderr.strip():
        raise ValueError('LLVM diagnostics (unsupported compiler/features): '+compiled.stderr)
    assembly = (output/'handlers.s').read_text()
    result = ['/* Generated LLVM fragments. Do not edit. */\n']
    for op,cached,name,entry,slow,target,features in entries:
        code = extract(assembly,name,f'    LLVM_finish_{name}',[target], [4,5] if op.family == 'field' else [], vm_reads=op.family == 'numeric')
        result += [f'.macro LLVM_finish_{name}\n', finish(op,cached), '\n.endm\n']
        # Each fragment is a macro: ownership continuations use unique GAS labels.
        result += [f'.macro LLVM_{name}\n',entry,code,slow,'.endm\n']
    result.append('.macro CACHE_TABLE_ENTRY name\n')
    for i,op in enumerate(ops):
        result.append(f'    {".if" if i == 0 else ".elseif"} OP_\\name == OP_{op.name}\n    .quad Lcache_{op.name}\n')
    result.append('    .else\n    LEGACY_CACHE_TABLE_ENTRY \\name\n    .endif\n.endm\n')
    rendered = ''.join(result)
    aliases = {v:f'JS_ASM_REG_{k.upper()}' for k,v in contract['registers'].items()
               if isinstance(v,str) and re.fullmatch(r'x(?:19|2[0-8])',v)}
    rendered = re.sub(r'\bx(?:19|2[0-8])\b', lambda m: aliases[m[0]], rendered)
    (output/'quickjs-asm-generated.S.inc').write_text(rendered)
    metadata = {'compiler':subprocess.check_output([clang,'--version'],text=True).splitlines()[0],
                'target':'aarch64-unknown-linux-gnu (format-neutral audited fragments)',
                'ir_sha256':hashlib.sha256(ir.encode()).hexdigest(),
                'operations':[dict(name=o.name,family=o.family,ownership=o.ownership) for o in ops],
                'fragments':len(entries),'generated_runtime_handlers':len(ops),
                'remaining_runtime_handlers':len(registry)-len(ops),'extra_runtime_calls':0}
    (output/'manifest.json').write_text(json.dumps(metadata,indent=2)+'\n')
