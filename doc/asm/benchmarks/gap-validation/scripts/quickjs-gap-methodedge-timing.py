from pathlib import Path
import subprocess,json,statistics,time,hashlib,os
r=Path('/Users/wangyimin/workspace/meituan/quickjs-ic-bench/arm64-gap-validation-20261108');out=r/'methodedge-timing';out.mkdir();(out/'logs').mkdir();variants=['c','base','entry','lean'];runs=[]
meta={'kind':'same serialized caller, fixed holder, native/JS method target; zero/one argument; 1000 unrolled calls and sum checksum','iterations':10000,'inner_calls':1000,'warmup':100,'rounds':12,'binary_sha256':{v:hashlib.sha256((r/f'bin/methodedge-{v}').read_bytes()).hexdigest() for v in variants},'started':time.strftime('%Y-%m-%dT%H:%M:%S%z'),'power_start':subprocess.check_output(['pmset','-g','batt'],text=True)};(out/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n')
for suite in ['method0','method1']:
 conditions=[(v,k) for v in variants for k in ['js','native']]
 for i in range(12):
  off=i%len(conditions)
  for v,kind in conditions[off:]+conditions[:off]:
   env={**os.environ,'TZ':'UTC'}
   if kind=='native':env['QJS_DIAG_NATIVE_CALLEE']='1'
   else:env.pop('QJS_DIAG_NATIVE_CALLEE',None)
   cmd=[str(r/f'bin/methodedge-{v}'),str(r/(suite+'-fixture')),'richards','10000','100',str(out/'ready')]
   p=subprocess.run(cmd,capture_output=True,text=True,env=env,timeout=180);(out/f'logs/{suite}-{i+1}-{v}-{kind}.log').write_text(p.stdout+p.stderr)
   f=dict(x.split('=',1) for x in p.stdout.strip().split());assert p.returncode==0 and f['success']=='1' and f['source_files_loaded']=='0'
   runs.append({'suite':suite,'variant':v,'kind':kind,'round':i+1,'ns_per_inner_call':float(f['ns_per_iteration'])/1000,'command':cmd});(out/'runs.json').write_text(json.dumps(runs,indent=2)+'\n');print(suite,i+1,v,kind,runs[-1]['ns_per_inner_call'],flush=True)
summary={}
for suite in ['method0','method1']:
 d={v:{k:statistics.median(x['ns_per_inner_call'] for x in runs if x['suite']==suite and x['variant']==v and x['kind']==k) for k in ['js','native']} for v in variants}
 for v,a in d.items():a['js_minus_native_ns']=a['js']-a['native']
 d['difference_in_differences_ns']={v:d[v]['js_minus_native_ns']-d['c']['js_minus_native_ns'] for v in variants if v!='c'};summary[suite]=d
(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');meta.update(finished=time.strftime('%Y-%m-%dT%H:%M:%S%z'),power_end=subprocess.check_output(['pmset','-g','batt'],text=True),thermal_end=subprocess.check_output(['pmset','-g','therm'],text=True));(out/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n')
