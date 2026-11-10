#!/usr/bin/env python3
"""Build matched full-suite controls without changing production codegen.

Run from repository root. Existing output directories are refused. The archive
member order is obtained from Makefile for the exact storage-mode configuration.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

root = Path.cwd()
sys.path.insert(0, str(root / 'tools/asmgen'))
import backend
from compiler import compile_handlers
from operations import operations

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('variant', choices=['control', 'paired'])
parser.add_argument('--mode', choices=['plain', 'tos'], required=True)
parser.add_argument('--output-root', type=Path, default=Path('.obj-handlerc-paired-overall'))
args = parser.parse_args()
output = args.output_root.resolve() / args.mode / args.variant
output.mkdir(parents=True, exist_ok=False)
cached = args.mode == 'tos'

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
                if self.cached and operand.slot == 0:
                    # The reserved top stack cell is stale until materialized.
                    # Incoming x0/x1 remain LLVM formal arguments, including in
                    # instrumentation-capable builds. Do not load this cell.
                    self.captured_operands[0] = {'bits': '%entry_payload', 'tag': '%entry_tag'}
                    continue
                offset = -(operand.slot + 1) * self.m.c['JS_ASM_VALUE_SIZE']
                pair = original_assign(self, self.temp(),
                    f'call {{i64,i64}} asm sideeffect "ldp ${{0:x}}, $1, [x21, #{offset}]", "=r,=r,~{{memory}}"()')
                bits = original_assign(self, self.temp(), f'extractvalue {{i64,i64}} {pair}, 0')
                tag = original_assign(self, self.temp(), f'extractvalue {{i64,i64}} {pair}, 1')
                self.captured_operands[operand.slot] = {'bits': bits, 'tag': tag}
        return result

    backend.Function.read = read
    backend.Function.assign = assign

contract = json.loads((root / 'tools/asmgen/contract.json').read_text())
manifest = compile_handlers('clang', output / 'generated', operations(), contract, cached=cached)
manifest['experiment'] = args.variant
manifest['storage_mode'] = args.mode
manifest['experiment_source_sha256'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
(output / 'experiment-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')

objects = Path('.obj-handlerc-indexed-' + args.mode)
recipe = '.PHONY: print-experiment-objs\nprint-experiment-objs:\n\t@printf "%s\\n" $(QJS_LIB_OBJS)\n'
result = subprocess.run(['make', '-s', '--no-print-directory', '-f', 'Makefile', '-f', '-',
                         'OBJDIR=' + str(objects), 'CONFIG_ASM_AARCH64=y',
                         'CONFIG_ASM_TOS_CACHE=' + ('y' if cached else ''), 'print-experiment-objs'],
                        input=recipe, text=True, capture_output=True, check=True)
files = [Path(line) for line in result.stdout.splitlines() if line]
assert files and all(p.is_file() for p in files), result.stdout
assert files[-1] == objects / 'generated/handlers.o'
files[-1] = output / 'generated/handlers.o'
(output / 'archive-order.json').write_text(json.dumps(list(map(str, files)), indent=2) + '\n')
library = output / 'libquickjs.a'
subprocess.run(['ar', 'rcs', str(library), *map(str, files)], check=True)
subprocess.run(['clang', '-O2', '-Wall', '-Wextra', '-Wno-unused-parameter', '-Werror', '-I.',
                'tools/octane-bytecode.c', str(library), '-lm', '-lpthread', '-ldl',
                '-o', str(output / 'runner')], check=True)
(output / 'binary-proof.json').write_text(json.dumps({
    'runner_sha256': hashlib.sha256((output / 'runner').read_bytes()).hexdigest(),
    'runner_source_sha256': hashlib.sha256((root / 'tools/octane-bytecode.c').read_bytes()).hexdigest(),
    'object_sha256': {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
    'engine_checkpoint': subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
    'PGO': False, 'LTO': False, 'tail_duplication': 'LLVM default'
}, indent=2) + '\n')
print(args.mode, args.variant, manifest['object_audit'])
