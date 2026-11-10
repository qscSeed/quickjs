#!/usr/bin/env python3
"""Reproduce the two final plain-mode diagnostic controls from repository root.

These process-local compiler overrides are experiments, not production changes.
Fresh output directories prevent the compiler's normal source cache from masking
an override. Both controls keep default LLVM tail duplication and no PGO/LTO.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / 'tools/asmgen'))
import backend
from compiler import compile_handlers
from operations import operations

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('variant', choices=['paired', 'order_last'])
parser.add_argument('--output-root', type=Path, default=Path('.obj-handlerc-indexed-diagnosis/reproduce'))
args = parser.parse_args()
output = args.output_root.resolve() / args.variant
output.mkdir(parents=True, exist_ok=False)

if args.variant == 'paired':
    original_read = backend.Function.read
    original_assign = backend.Function.assign

    def read(self, operand, kind, lhs=None):
        captured = getattr(self, 'captured_operands', {}).get(operand.slot)
        if captured is None:
            return original_read(self, operand, kind, lhs)
        if kind in captured:
            return captured[kind]
        expression = ('bitcast i64 ' + captured['bits'] + ' to double' if kind == 'float'
                      else 'trunc i64 ' + captured['bits'] + ' to i32')
        return original_assign(self, lhs or self.temp(), expression)

    def assign(self, lhs, expression):
        result = original_assign(self, lhs, expression)
        if lhs == '%vmsp' and self.spec.family == 'indexed':
            self.captured_operands = {}
            for operand in self.p.inputs:
                offset = -(operand.slot + 1) * self.m.c['JS_ASM_VALUE_SIZE']
                pair = original_assign(self, self.temp(),
                    f'call {{i64,i64}} asm sideeffect "ldp ${{0:x}}, $1, [x21, #{offset}]", "=r,=r,~{{memory}}"()')
                bits = original_assign(self, self.temp(), f'extractvalue {{i64,i64}} {pair}, 0')
                tag = original_assign(self, self.temp(), f'extractvalue {{i64,i64}} {pair}, 1')
                self.captured_operands[operand.slot] = {'bits': bits, 'tag': tag}
        return result

    backend.Function.read = read
    backend.Function.assign = assign

specs = operations()
if args.variant == 'order_last':
    specs = [op for op in specs if op.family != 'indexed'] + [op for op in specs if op.family == 'indexed']
contract = json.loads((ROOT / 'tools/asmgen/contract.json').read_text())
manifest = compile_handlers('clang', output / 'generated', specs, contract, cached=False)
manifest['diagnostic_transformation'] = args.variant
manifest['reproducer_sha256'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
(output / 'diagnostic-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')

objects = ROOT / '.obj-handlerc-indexed-plain'
files = [objects / (name + '.o') for name in
         ['quickjs', 'dtoa', 'libregexp', 'libunicode', 'cutils', 'quickjs-libc', 'quickjs-asm-aarch64']]
files += [output / 'generated/handlers.o']
files += sorted((objects / 'intl').glob('*.o')) + sorted((objects / 'temporal').glob('*.o'))
library = output / 'libquickjs.a'
subprocess.run(['ar', 'rcs', str(library), *map(str, files)], check=True)
subprocess.run(['clang', '-O2', '-Wall', '-Wextra', '-Wno-unused-parameter', '-Werror', '-I.',
                'tools/octane-bytecode.c', str(library), '-lm', '-lpthread', '-ldl',
                '-o', str(output / 'runner')], check=True)
print(args.variant, manifest['object_audit'])
