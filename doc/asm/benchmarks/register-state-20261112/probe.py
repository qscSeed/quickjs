#!/usr/bin/env python3
"""Compile-only probes for named-register reads, pressure and LLVM #111379."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('output',type=Path)
p.add_argument('--clang',default='clang')
a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
results={'compiler':subprocess.check_output([a.clang,'--version'],text=True).splitlines()[0],
         'references':['https://github.com/llvm/llvm-project/issues/111379',
                       'https://github.com/llvm/llvm-project/issues/60740',
                       'https://github.com/llvm/llvm-project/issues/241605'], 'cases':{}}

def compile(name,source,language,flags=()):
    path=a.output/(name+('.ll' if language=='ir' else '.c'));path.write_text(source)
    output=a.output/(name+'.s')
    cmd=[a.clang,'-fno-crash-diagnostics','-O3','-S','-x',language,*flags,str(path),'-o',str(output)]
    r=subprocess.run(cmd,capture_output=True,text=True)
    result={'command':cmd,'returncode':r.returncode,'stderr':r.stderr,
            'source_sha256':hashlib.sha256(source.encode()).hexdigest()}
    if r.returncode==0:result['assembly']=output.read_text()
    results['cases'][name]=result
    return result

for number in range(20,29):
    reg='x'+str(number)
    source='''declare i64 @llvm.read_register.i64(metadata)
define i64 @probe() "target-features"="+reserve-REG" {
 %base = call i64 @llvm.read_register.i64(metadata !0)
 %ptr = inttoptr i64 %base to ptr
 %field = getelementptr i8, ptr %ptr, i64 72
 %value = load i64, ptr %field, align 8
 ret i64 %value
}
!0 = !{!"REG"}
'''.replace('REG',reg)
    r=compile('read-'+reg,source,'ir',['-Wno-override-module'])
    assert r['returncode']==0 and re.search(r'ldr\s+x0, \['+reg+r', #72\]',r['assembly'])
    assert not re.search(r'\b(?:mov|stp|str)\b',r['assembly'])

for width,t in [(64,'unsigned long'),(32,'unsigned')]:
    source='extern void boundary(void);\nvoid pressure(volatile '+t+' *p) {\n'
    source+=''.join(t+f' a{i}=p[{i}];\n' for i in range(32))
    source+='boundary();\n'+''.join(f'p[{i}]=a{i};\n' for i in range(32))+'}\n'
    before=compile('pressure'+str(width)+'-unreserved',source,'c')
    after=compile('pressure'+str(width)+'-reserved',source,'c',['-ffixed-x28'])
    assert before['returncode']==after['returncode']==0
    assert re.search(r'\b[xw]28\b',before['assembly']), 'pressure probe must exercise x28'
    assert not re.search(r'\b[xw]28\b',after['assembly']), 'x28 or its w28 alias was allocated'

r=compile('issue111379','void f(void) {\n register long r asm("x28")=238;\n asm volatile("" : "+r"(r));\n}\n',
          'c',['-ffixed-x28'])
assert r['returncode']==0
r['unexpected_save_restore']=bool(re.search(r'\b(?:stp|str|ldp|ldr)\s+[^\n]*\bx28\b',r['assembly']))
(a.output/'result.json').write_text(json.dumps(results,indent=2)+'\n')
print(json.dumps({'named_register_direct_loads':9,'pressure_checks':2,
                  'issue111379_unexpected_save_restore':r['unexpected_save_restore']},indent=2))
