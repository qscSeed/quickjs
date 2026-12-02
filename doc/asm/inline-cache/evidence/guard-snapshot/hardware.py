from pathlib import Path
import subprocess,json,re,os,statistics,hashlib
R=Path.cwd();O=R/'.obj-ic-guard-snapshot';D=O/'hardware';D.mkdir(exist_ok=True)
s=(R/'.obj-ic-proto-data-counts/fixed-driver.c').read_text().replace('"../quickjs.h"','"quickjs.h"').replace('"../quickjs-libc.h"','"quickjs-libc.h"')
(D/'fixed-driver.c').write_text(s)
subprocess.run(['clang','-O2','-g','-I.',str(D/'fixed-driver.c'),'-c','-o',str(D/'fixed-driver.o')],check=True)
names=[m+'-'+v for m in ('plain','tos') for v in ('parent','candidate')]
manifest={}
for n in names:
 m,v=n.split('-');base=R/'.obj-ic-shrink' if v=='parent' else O
 subprocess.run(['clang',str(D/'fixed-driver.o'),str(base/m/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(D/n)],check=True)
 manifest[n]={'binary_sha256':hashlib.sha256((D/n).read_bytes()).hexdigest(),'library_sha256':hashlib.sha256((base/m/'libquickjs.a').read_bytes()).hexdigest()}
rows=[]
for rnd,order in enumerate([names,names[::-1],names[2:]+names[:2]],1):
 for suite in ('Gameboy','Typescript'):
  for n in order:
   before=subprocess.check_output(['pmset','-g','batt'],text=True);assert "'AC Power'" in before
   command=['/usr/bin/time','-l',str(D/n),'--run',str(R/'.obj-ic-vector/plain/bytecode'),'--suite',suite]
   p=subprocess.run(command,capture_output=True,text=True,check=True,timeout=180)
   (D/f'{rnd}-{n}-{suite}.log').write_text(p.stdout+p.stderr)
   assert 'bytecode_files_loaded=21 source_files_loaded=0' in p.stderr,p.stdout+p.stderr
   counts={m[2]:int(m[1]) for m in re.finditer(r'^\s*(\d+)\s+(instructions retired|cycles elapsed|involuntary context switches|maximum resident set size)\s*$',p.stderr,re.M)}
   assert 'instructions retired' in counts and 'cycles elapsed' in counts
   rows.append({'round':rnd,'variant':n,'suite':suite,'command':command,'counts':counts,'unscored_fixed_work':True})
   (D/'runs.json').write_text(json.dumps(rows,indent=2)+'\n')
   print('HARDWARE',rnd,n,suite,counts,flush=True)
summary={}
for suite in ('Gameboy','Typescript'):
 summary[suite]={}
 for mode in ('plain','tos'):
  a=[r for r in rows if r['suite']==suite and r['variant']==mode+'-parent'];b=[r for r in rows if r['suite']==suite and r['variant']==mode+'-candidate']
  summary[suite][mode]={key:{'parent_samples':[r['counts'][key] for r in a],'candidate_samples':[r['counts'][key] for r in b],'change_percent':100*(statistics.geometric_mean(y['counts'][key]/x['counts'][key] for x,y in zip(a,b))-1)} for key in ('instructions retired','cycles elapsed')}
(D/'results.json').write_text(json.dumps({'scope':'UNSCORED fixed two original body runs, 21-file setup included; OS-reported whole-process counters, not per-handler cycles','manifest':manifest,'summary':summary,'samples':rows},indent=2)+'\n')
print('HARDWARE COMPLETE',json.dumps(summary),flush=True)
