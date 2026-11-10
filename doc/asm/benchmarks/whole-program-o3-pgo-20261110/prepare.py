#!/usr/bin/env python3
"""Sequential whole-program C O2 + generated-handler O3 PGO experiment.

Requires the retained .obj-handlerc-o3/{plain,tos} non-PGO libraries. Make's
top-level qjs/qjsc/library outputs are shared: never run modes concurrently.
Training uses the complete Octane corpus plus small correctness/CLI workloads.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

root = Path.cwd()
sys.path.insert(0, str(root / 'tools/asmgen'))
from compiler import tool
from objectfile import ObjectFile

def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--mode', choices=('plain', 'tos'), required=True)
p.add_argument('--bytecode-dir', type=Path, required=True)
p.add_argument('--output-root', type=Path, default=Path('.obj-handlerc-o3-full-pgo'))
a = p.parse_args()
out = a.output_root.resolve() / a.mode
out.mkdir(parents=True, exist_ok=False)
for name in ('logs', 'bin', 'bootstrap', 'aux'):
    (out / name).mkdir()
commands = []
env = {**os.environ, 'TZ': 'UTC'}
bootstrap_env = {**env, 'LLVM_PROFILE_FILE': str(out / 'bootstrap/%p-%m.profraw')}
aux_env = {**env, 'LLVM_PROFILE_FILE': str(out / 'aux/%p-%m.profraw')}

def run(label, cmd, environment=env, input=None):
    print(a.mode, label, flush=True)
    r = subprocess.run(list(map(str, cmd)), input=input, env=environment,
                       capture_output=True, text=True, timeout=1200)
    (out / 'logs' / (label + '.log')).write_text(r.stdout + r.stderr)
    commands.append({'label': label, 'command': list(map(str, cmd)), 'returncode': r.returncode,
                     'TZ': environment['TZ'], 'LLVM_PROFILE_FILE': environment.get('LLVM_PROFILE_FILE')})
    (out / 'commands.json').write_text(json.dumps(commands, indent=2) + '\n')
    if r.returncode:
        print((r.stdout + r.stderr)[-2500:], file=sys.stderr)
        raise RuntimeError(label + ' failed; inspect logs')
    return r.stdout

make_flags = ['CONFIG_CLANG=y', 'CONFIG_ASM_AARCH64=y',
              'CONFIG_ASM_TOS_CACHE=' + ('y' if a.mode == 'tos' else '')]
tests = ('raw', 'js_calls', 'refcount', 'interrupt')

def build(phase, profile_flag):
    objects = out / phase
    targets = ['qjs', 'qjsc', 'libquickjs.a',
               *[str(objects / ('test_asm_' + n)) for n in tests]]
    flags = [*make_flags, 'OBJDIR=' + str(objects), profile_flag]
    run(phase + '-make', ['make', '-j6', *flags, *targets], bootstrap_env)
    shutil.copy2(root / '.quickjs-build-config', out / (phase + '-build-config.txt'))
    for n in ('qjs', 'qjsc'):
        shutil.copy2(root / n, out / 'bin' / (phase + '-' + n))
    shutil.copy2(root / 'libquickjs.a', objects / 'libquickjs.a')
    for n in tests:
        shutil.copy2(objects / ('test_asm_' + n), out / 'bin' / (phase + '-' + n))
    recipe = '.PHONY: print-experiment-objs\nprint-experiment-objs:\n\t@printf "%s\\n" $(QJS_LIB_OBJS)\n'
    members = run(phase + '-archive-order', ['make', '-s', '--no-print-directory', '-f', 'Makefile', '-f', '-',
                                          *flags, 'print-experiment-objs'], input=recipe).splitlines()
    records = {}
    for name in members:
        obj = ObjectFile(Path(name).read_bytes())
        records[name] = {'sha256': digest(name), 'counter_sections': [n for n in obj.sections if 'prf_cnts' in n]}
    (out / (phase + '-objects.json')).write_text(json.dumps(records, indent=2) + '\n')
    library = objects / 'libquickjs.a'
    runner = out / 'bin' / (phase + '-runner')
    cflags = ['-fprofile-generate'] if phase == 'train' else ['-fprofile-use=' + str(out / 'merged.profdata'), '-Werror=profile-instr-out-of-date']
    run(phase + '-runner-build', ['clang', '-O2', '-Wall', '-Wextra', '-Wno-unused-parameter', '-Werror', '-I.',
                                  *cflags, 'tools/octane-bytecode.c', library, '-lm', '-lpthread', '-ldl', '-o', runner])
    has_counters = any('prf_cnts' in n for n in ObjectFile(runner.read_bytes()).sections)
    assert has_counters == (phase == 'train')
    return objects, runner

baseline = root / '.obj-handlerc-o3' / a.mode
base_proof = json.loads((baseline / 'proof.json').read_text())
for name, sha in base_proof['object_sha256'].items():
    assert digest(name) == sha, name
run('off-runner-build', ['clang', '-O2', '-Wall', '-Wextra', '-Wno-unused-parameter', '-Werror', '-I.',
                          'tools/octane-bytecode.c', baseline / 'libquickjs.a', '-lm', '-lpthread', '-ldl',
                          '-o', out / 'bin/off-runner'])
training, runner = build('train', 'PGO_GENERATE=y')
run('octane-training', ['python3', 'tools/handlerc.py', 'train', '--binary', runner,
                        '--manifest', training / 'generated/manifest.json', '--output', out / 'octane.profdata',
                        '--', '--run', a.bytecode_dir.resolve()])
run('training-differential', [out / 'bin/train-qjs', 'tests/test_asm_codegen.js'], aux_env)
for n in tests:
    run('training-' + n, [out / 'bin' / ('train-' + n)], aux_env)
(out / 'hello.js').write_text('print(40 + 2);\n')
run('training-qjsc', ['./qjsc', '-o', out / 'bin/training-hello', out / 'hello.js'], aux_env)
run('training-hello', [out / 'bin/training-hello'], aux_env)
profdata = tool('llvm-profdata', 'clang')
raw = sorted((out / 'aux').glob('*.profraw'))
assert raw
run('merge-profile', [profdata, 'merge', out / 'octane.profdata', *raw, '-o', out / 'merged.profdata'])
run('profile-counts', [profdata, 'show', '--all-functions', '--counts', out / 'merged.profdata'])
use, use_runner = build('use', 'PGO_USE=' + str(out / 'merged.profdata'))
run('use-qjsc', ['./qjsc', '-o', out / 'bin/use-hello', out / 'hello.js'])
run('use-hello', [out / 'bin/use-hello'])
manifest = json.loads((use / 'generated/manifest.json').read_text())
assert '-O3' in manifest['command'] and manifest['profile'] == 'use'
assert manifest['profile_sha256'] == digest(out / 'merged.profdata')
(out / 'proof.json').write_text(json.dumps({
    'mode': a.mode, 'handler_optimization': 'O3', 'C_optimization': 'O2', 'scope': 'whole-program C + handlers',
    'engine_checkpoint': subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
    'baseline_object_sha256': base_proof['object_sha256'], 'merged_profile_sha256': digest(out / 'merged.profdata'),
    'octane_profile_sha256': digest(out / 'octane.profdata'),
    'aux_raw_sha256': {f.name: digest(f) for f in raw},
    'binary_sha256': {f.name: digest(f) for f in (out / 'bin').iterdir() if f.is_file()},
    'native_audit': manifest['object_audit'], 'unwind_audit': manifest['unwind_audit'],
    'profile_compile_command': manifest['command'], 'LTO': False, 'tail_duplication': 'LLVM default'
}, indent=2) + '\n')
print(a.mode, 'prepared complete C+handler PGO comparison', flush=True)
