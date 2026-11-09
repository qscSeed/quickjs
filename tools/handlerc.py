#!/usr/bin/env python3
"""Verify, inspect, compile and profile the QuickJS bytecode-handler DSL."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'tools/asmgen'))
from compiler import compile_handlers,tool
from ir import CompileError,Value,Operand,JSValue,Block
from operations import operations,describe
from objectfile import ObjectFile


def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def programs(names,contract):
    specs=operations()
    if names:
        known={s.name for s in specs}
        unknown=set(names)-known
        if unknown:raise CompileError('unknown handlers: '+', '.join(sorted(unknown)))
        specs=[s for s in specs if s.name in names]
    atoms=re.findall(r'^DEF\((\w+),',(ROOT/'quickjs-atom.h').read_text(),re.M)
    return [(s,describe(s,contract['constants'],atoms.index('length')+1)) for s in specs]


def inspect_program(p):
    def show(arg):
        if isinstance(arg,Value):return f'{arg.type.value} '+(str(arg.literal) if arg.constant else f'%{arg.id}')
        if isinstance(arg,Operand):return f'operand[{arg.slot}]'
        if isinstance(arg,Block):return f'b{arg.id}:{arg.name}'
        if isinstance(arg,JSValue):return f'JSValue({show(arg.payload)}, {show(arg.tag)}, {arg.ownership}:{arg.token})'
        if isinstance(arg,(set,frozenset)):
            return '{'+', '.join(show(x) for x in sorted(arg))+'}'
        if isinstance(arg,(list,tuple)):
            return '['+', '.join(show(x) for x in arg)+']'
        return repr(arg)
    print(f'handler {p.spec.name}: pop={p.spec.pop}, push={1+int(p.spec.keep)}')
    print('input effects: '+', '.join(e.value for e in p.spec.input_effects))
    for b in p.blocks:
        print(f'b{b.id}:{b.name}:')
        for i in b.instructions:
            attrs=' '.join(f'{k}={show(v)}' for k,v in i.attrs.items())
            print((f'  %{i.result.id}:{i.result.type.value} = {i.op} '+', '.join(show(x) for x in i.args)+' '+attrs).rstrip())
        print(('  '+b.terminator.op+' '+', '.join(show(x) for x in b.terminator.args)).rstrip())


def train(args):
    binary=args.binary.resolve()
    obj=ObjectFile(binary.read_bytes())
    if not any('prf_cnts' in name for name in obj.sections):
        raise CompileError('training executable has no instrumentation counters; build with ASM_PGO_GENERATE=y')
    output=args.output.resolve()
    if output.exists():raise CompileError('refusing to overwrite profile '+str(output))
    directory=args.profiles_dir.resolve() if args.profiles_dir else output.with_suffix('.training')
    directory.mkdir(parents=True)  # A fresh directory prevents accidental mixing.
    output.parent.mkdir(parents=True,exist_ok=True)
    commands=[[str(binary),str(p.resolve())] for p in args.workload]
    remainder=args.arguments[1:] if args.arguments[:1]==['--'] else args.arguments
    if remainder:commands.append([str(binary),*remainder])
    if not commands:raise CompileError('supply --workload files or executable arguments after --')
    metadata={'binary':str(binary),'binary_sha256':digest(binary),'commands':commands,'runs':[]}
    if args.manifest:
        manifest=json.loads(args.manifest.read_text())
        if manifest['profile']!='generate':raise CompileError('manifest must describe a profile-generate build')
        metadata['compiler_manifest_sha256']=digest(args.manifest)
        metadata['semantics_fingerprint']=manifest['fingerprint']
    env={**os.environ,'LLVM_PROFILE_FILE':str(directory/'%p-%m.profraw'),'TZ':'UTC'}
    for n,cmd in enumerate(commands):
        result=subprocess.run(cmd,env=env,capture_output=True,text=True,timeout=args.timeout)
        (directory/f'{n+1}.log').write_text(result.stdout+result.stderr)
        metadata['runs'].append({'command':cmd,'returncode':result.returncode})
        print(result.stdout,end='')
        if result.returncode:raise CompileError('training workload failed; see '+str(directory/f'{n+1}.log'))
    raw=sorted(directory.glob('*.profraw'))
    if not raw:raise CompileError('training executable did not write a raw profile')
    profdata=args.profdata or tool('llvm-profdata','clang')
    subprocess.run([profdata,'merge',*[str(f) for f in raw],'-o',str(output)],check=True)
    info=subprocess.check_output([profdata,'show','--all-functions','--counts',str(output)],text=True)
    (directory/'counts.txt').write_text(info)
    records=re.findall(r'^  (qjs_(?:asm_handler|bc_cached)_\w+):\n(.*?)(?=^  \w+:|\Z)',info,re.M|re.S)
    hot={name:sum(int(x) for x in re.findall(r'\d+',re.search(r'Block counts: \[([^]]*)\]',body)[1]))
         for name,body in records if re.search(r'Block counts: \[([^]]*)\]',body)}
    if not hot or not any(hot.values()):raise CompileError('profile contains no executed generated handlers')
    metadata.update(profile_sha256=digest(output),generated_function_records=len(hot),executed_functions=sum(v>0 for v in hot.values()),
                    raw_sha256={p.name:digest(p) for p in raw},counts=hot)
    output.with_suffix(output.suffix+'.json').write_text(json.dumps(metadata,indent=2)+'\n')
    print(f'profile: {output}; generated records={len(hot)}, executed={sum(v>0 for v in hot.values())}')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    commands=parser.add_subparsers(dest='command',required=True)
    verify=commands.add_parser('verify',help='check types, SSA, tags and ownership without LLVM')
    verify.add_argument('handlers',nargs='*')
    show=commands.add_parser('show',help='show the verified handler IR')
    show.add_argument('handlers',nargs='+')
    compile=commands.add_parser('compile',help='emit audited native objects, bridges and source maps')
    compile.add_argument('handlers',nargs='*')
    compile.add_argument('--output-dir',type=Path,required=True)
    compile.add_argument('--target')
    compile.add_argument('--clang',default='clang')
    compile.add_argument('--objdump')
    compile.add_argument('--mode',choices=['plain','tos'],default='tos')
    compile.add_argument('--trace',action='store_true')
    profile=compile.add_mutually_exclusive_group()
    profile.add_argument('--profile-generate',action='store_true')
    profile.add_argument('--profile-use',type=Path)
    training=commands.add_parser('train',help='run an instrumented executable and merge standard LLVM profiles')
    training.add_argument('--binary',type=Path,required=True)
    training.add_argument('--manifest',type=Path)
    training.add_argument('--output',type=Path,required=True)
    training.add_argument('--profiles-dir',type=Path)
    training.add_argument('--profdata')
    training.add_argument('--timeout',type=int,default=1200)
    training.add_argument('--workload',type=Path,action='append',default=[])
    training.add_argument('arguments',nargs=argparse.REMAINDER)
    args=parser.parse_args()
    try:
        if args.command=='train':
            train(args);return
        contract=json.loads((ROOT/'tools/asmgen/contract.json').read_text())
        selected=programs(args.handlers,contract)
        if args.command=='verify':
            print(f'verified {len(selected)} handlers: types, SSA/dominance, tag guards, ownership and CFG joins')
        elif args.command=='show':
            for _,program in selected:inspect_program(program)
        else:
            result=compile_handlers(args.clang,args.output_dir,[s for s,_ in selected],contract,args.target,
                                    args.mode=='tos',args.trace,args.profile_generate,args.profile_use,args.objdump)
            print(f'{len(result["functions"])} native entries; calls={result["object_audit"]["normal_calls"]}; profile={result["profile"]}')
    except (CompileError,ValueError,OSError,subprocess.SubprocessError) as error:
        parser.exit(1,str(error)+'\n')


if __name__=='__main__':main()
