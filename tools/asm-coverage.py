#!/usr/bin/env python3
"""Audit assembly entries and optional observed execution, never infer runtime coverage."""
import argparse
import collections
import hashlib
import json
import pathlib
import re
import subprocess
import sys

root = pathlib.Path(__file__).resolve().parent.parent
p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--generated-dir', type=pathlib.Path, help='LLVM generated include directory (required for source audit)')
p.add_argument('--trace', nargs='*', default=[])
p.add_argument('--json', action='store_true')
p.add_argument('--check-cases', action='store_true', help='compatibility alias: checks assembly source, NOT the C oracle')
p.add_argument('--object', help='linked executable or root AArch64 assembly object (ELF or Mach-O)')
p.add_argument('--handler-object', help='native handlers.o, when --object is the separate assembly root')
p.add_argument('--native-object', help='production quickjs.o: reject the C opcode oracle symbol')
p.add_argument('--objdump', help='AArch64-capable objdump, for per-handler indirect-dispatch checks')
a = p.parse_args()
opcodes = [(name, str(int(size) + (4 if marker == 'IC' else 0)))
           for marker, name, size in re.findall(r'^(DEF|IC)\(\s*(\w+),\s*(\d+),',
               (root / 'quickjs-opcode.h').read_text(), re.M)]

def expand(path):
    if path.name == 'quickjs-asm-generated.S.inc':
        if not a.generated_dir or not (a.generated_dir / path.name).exists():
            if a.object:
                p.error('--generated-dir is required for handler object/source audit')
            return '/* Generated bridge source not supplied for this registry-only audit. */'
        path = a.generated_dir / path.name
    text = path.read_text()
    return re.sub(r'^#include "(quickjs-asm-[^\"]+)"\s*$',
                  lambda m: expand(root / m[1]), text, flags=re.M)

registry_text = expand(root / 'quickjs-asm-dispatch.h')
entries = re.findall(r'^ASM_NATIVE\((\w+),\s*(\w+)\)', registry_text, re.M)
counts = collections.Counter(name for name, _ in entries)
expected = set(dict(opcodes))
assert set(counts) == expected, {'missing': sorted(expected-set(counts)), 'extra': sorted(set(counts)-expected)}
assert not [n for n, c in counts.items() if c != 1], 'duplicate opcode entries'
registry = dict(entries)
assembly = expand(root / 'quickjs-asm-aarch64.S')
assert len(set(registry.values())) == len(registry), 'aliased handler labels'
macro_labels = [label for label in registry.values() if 'L' + label + ':' not in assembly]
# GAS macro labels require actual assembly/symbol validation; never use C cases.
if macro_labels:
    assert '.macro' in assembly, 'undefined labels without assembler macros'
assert not re.search(r'\b(?:bl|b|CALL_C)\s+js_asm_step\b', assembly), 'generic opcode fallback call'
assert not re.search(r'^\.?Lslow:', assembly, re.M), 'generic slow dispatch tail'
assert '.macro NEXT' in assembly and re.search(r'\bbr\s+x9\b', assembly)
generated_report = None
if a.generated_dir and (a.generated_dir/'manifest.json').exists():
    sys.path.insert(0,str(root/'tools/asmgen'))
    from compiler import tool
    from audit import audit_object
    manifest=json.loads((a.generated_dir/'manifest.json').read_text())
    if manifest.get('schema')==2:
        handler_object=a.generated_dir/'handlers.o'
        assert hashlib.sha256(handler_object.read_bytes()).hexdigest()==manifest['object_sha256'], 'native object hash mismatch'
        generated_report=audit_object(handler_object,manifest['functions'],a.objdump or tool('llvm-objdump','clang'),manifest['profile']=='generate')
object_report = None
if a.object:
    path = pathlib.Path(a.object)
    data = path.read_bytes()
    macho = data[:4] == b'\xcf\xfa\xed\xfe'
    if macho:
        assert int.from_bytes(data[4:8], 'little') == 0x100000c, 'wrong Mach-O CPU'
        symbols = subprocess.check_output(['nm', '-n', str(path)], text=True)
        rows = [(int(m[1], 16), m[2]) for m in re.finditer(
            r'^([0-9a-fA-F]+)\s+[Tt]\s+_qjs_asm_handler_(\w+)$', symbols, re.M)]
        # Catch assembler dialect errors that collapse the enum counters.
        absolutes = {m[2]: int(m[1], 16) for m in re.finditer(
            r'^([0-9a-fA-F]+)\s+[aA]\s+(\w+)$', symbols, re.M)}
        for number, (name, _) in enumerate(opcodes):
            assert absolutes.get('OP_' + name) == number, 'opcode number: ' + name
        atoms = re.findall(r'^DEF\((\w+),', (root / 'quickjs-atom.h').read_text(), re.M)
        for number, name in enumerate(atoms, 1):
            assert absolutes.get('JS_ATOM_' + name) == number, 'atom number: ' + name
        target = 'AArch64 little-endian Mach-O'
    else:
        hdr = subprocess.check_output(['readelf', '-h', str(path)], text=True)
        assert 'AArch64' in hdr and 'little endian' in hdr, 'wrong object target'
        symbols = subprocess.check_output(['readelf', '--wide', '-s', str(path)], text=True)
        rows = [(int(row[1], 16), row[-1].removeprefix('qjs_asm_handler_'))
                for line in symbols.splitlines() if 'qjs_asm_handler_' in line
                for row in [line.split()] if row[6]!='UND']
        relocs = subprocess.check_output(['readelf', '--wide', '-r', str(path)], text=True)
        assert 'js_asm_step' not in relocs
        target = 'AArch64 little-endian ELF'
    components=[path]
    if a.handler_object:
        sys.path.insert(0,str(root/'tools/asmgen'))
        from objectfile import ObjectFile
        extra=pathlib.Path(a.handler_object)
        native=ObjectFile(extra.read_bytes())
        prefix='_qjs_asm_handler_' if native.format=='macho' else 'qjs_asm_handler_'
        extra_bases={s:(1<<64)+i*(1<<48) for i,s in enumerate(native.sections) if s=='__text' or s.startswith('.text')}
        rows += [(addr+extra_bases[section],name.removeprefix(prefix)) for name,(addr,section) in native.symbols.items()
                 if name.startswith(prefix) and section in extra_bases]
        components.append(extra)
    names = {name for _, name in rows}
    assert names == expected, 'object handler symbol set differs from source'
    assert len({addr for addr, _ in rows}) == len(expected), 'object aliases handler addresses'
    assert 'js_asm_step' not in symbols
    object_report = {'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                     'target': target,
                     'distinct_handler_addresses': len(rows),
                     'generic_opcode_fallback_relocations': 0}
    if a.objdump:
        llvm = 'llvm' in pathlib.Path(a.objdump).name
        ins=[]
        for component_index,component in enumerate(components):
            dis = subprocess.check_output([a.objdump, '-d', *(['--no-show-raw-insn'] if llvm else []), str(component)], text=True)
            groups=re.split(r'^Disassembly of section (.+):$',dis,flags=re.M)
            for i in range(1,len(groups),2):
                section=groups[i].split(',')[-1]
                base=extra_bases.get(section,0) if component_index else 0
                ins += [(int(m[1],16)+base,m[2]) for m in re.finditer(
                    r'^\s*([0-9a-f]+):\s+' + ('' if llvm else r'[0-9a-f]+\s+') + r'(.*)$',groups[i+1],re.M)]
        handlers = sorted(rows)
        no_dispatch = []
        for i, (addr, name) in enumerate(handlers):
            end = handlers[i+1][0] if i+1 < len(handlers) else 1 << 128
            if not any(re.fullmatch(r'br\s+x9', text) for pc, text in ins if addr <= pc < end):
                no_dispatch.append(name)
        terminal = {'return', 'return_undef', 'invalid', 'tail_call', 'tail_call_method',
                    'throw', 'throw_error', 'return_async', 'initial_yield', 'yield',
                    'yield_star', 'async_yield_star', 'await'}
        if generated_report and manifest['trace']:
            terminal |= {f['opcode'] for f in manifest['functions']}
        assert set(no_dispatch) == terminal, 'normal handler missing its own BR: ' + str(no_dispatch)
        object_report.update({
            'normal_handlers_with_private_dispatch_site': len(handlers) - len(terminal),
            'terminal_handlers_without_normal_dispatch': sorted(terminal),
            'indirect_dispatch_sites_including_entry_and_rebase': sum(
                bool(re.fullmatch(r'br\s+x9', text)) for _, text in ins),
        })
if a.native_object:
    macho = pathlib.Path(a.native_object).read_bytes()[:4] == b'\xcf\xfa\xed\xfe'
    command = ['nm', a.native_object] if macho else ['readelf', '--wide', '-s', a.native_object]
    symbols = subprocess.check_output(command, text=True)
    assert not re.search(r'\b_?js_asm_step\b', symbols), 'production C oracle present'
hits = collections.defaultdict(collections.Counter)
for path in a.trace:
    for line in pathlib.Path(path).read_text().splitlines():
        backend, number, name, count = line.split()
        number, count = int(number), int(count)
        assert name == (opcodes[number][0] if number < len(opcodes) else 'out_of_range')
        hits[backend][name] += count
report = {
    'generated_bridge_source_audited': bool(a.generated_dir and (a.generated_dir/'quickjs-asm-generated.S.inc').exists()),
    'runtime_slots_including_invalid': len(opcodes),
    'valid_runtime_opcodes': len(opcodes) - 1,
    'compiler_only_opcodes_excluded': len(re.findall(r'^def\(', (root/'quickjs-opcode.h').read_text(), re.M)),
    'distinct_assembly_entries': len(entries),
    'unified_c_opcode_fallbacks': 0,
    'labels_requiring_assembler_expansion': macro_labels,
    'unused_byte_values_trap': 256-len(opcodes),
    'assembly_source_sha256': hashlib.sha256(assembly.encode()).hexdigest(),
    'object_validation': object_report,
    'native_handler_validation': generated_report,
    'observed': {backend: {
        'valid_opcodes_executed': len(set(c) & (expected-{'invalid'})),
        'not_observed': [n for n,_ in opcodes if n != 'invalid' and not c[n]],
        'counts': dict(c),
    } for backend,c in hits.items()},
    'routes': [{'opcode': i, 'name': n, 'size': int(size),
                'assembly_handler': registry[n]} for i,(n,size) in enumerate(opcodes)],
    'warning': 'Entry/source/object validation is not behavioral coverage. Complex runtime operations may remain in C. No execution is inferred; the host C oracle does not validate assembly.'
}
if a.json:
    print(json.dumps(report, indent=2))
else:
    for k,v in report.items():
        if k not in ('routes','observed'): print(f'{k}: {v}')
    if not hits: print('runtime execution: not supplied / not verified')
    for backend,v in report['observed'].items():
        print(f"{backend}: {v['valid_opcodes_executed']}/{len(opcodes)-1} valid opcodes observed")
        print('not observed: '+', '.join(v['not_observed']))
