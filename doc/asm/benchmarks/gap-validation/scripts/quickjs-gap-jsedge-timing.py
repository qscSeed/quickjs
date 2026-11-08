from pathlib import Path
import subprocess,json,statistics,time,hashlib,os
r=Path('/Users/wangyimin/workspace/meituan/quickjs-ic-bench/arm64-gap-validation-20261108');out=r/'jsedge-timing';out.mkdir();(out/'logs').mkdir();variants=['c','base','property','entry','lean','both'];runs=[]
meta={'kind':'same serialized JS caller with 1000 unrolled callee() calls; native target is control; no JS loop; fixed sum verification','iterations':10000,'inner_calls':1000,'warmup':100,'rounds':12,'binary_sha256':{v:hashlib.sha256((r/f'bin/jsedge-{v}').read_bytes()).hexdigest() for v in variants},'power_start':subprocess.check_output(['pmset','-g','batt'],text=True),'started':time.strftime('%Y-%m-%dT%H:%M:%S%z')};(out/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n')
# Interleave both target kinds within each block; rotate all twelve conditions.
conditions=[(v,k) for v in variants for k in ['js','native']]
for i in range(12):
 order=conditions[i:]+conditions[:i]
 for v,kind in order:
  env={**os.environ,'TZ':'UTC'}
  if kind=='native':env['QJS_DIAG_NATIVE_CALLEE']='1'
  else:env.pop('QJS_DIAG_NATIVE_CALLEE',None)
  cmd=[str(r/f'bin/jsedge-{v}'),str(r/'jsedge-fixture'),'richards','10000','100',str(out/'ready')]
  p=subprocess.run(cmd,capture_output=True,text=True,env=env,timeout=180);(out/f'logs/{i+1}-{v}-{kind}.log').write_text(p.stdout+p.stderr)
  f=dict(x.split('=',1) for x in p.stdout.strip().split());assert p.returncode==0 and f['success']=='1' and f['source_files_loaded']=='0'
  runs.append({'variant':v,'kind':kind,'round':i+1,'ns_per_inner_call':float(f['ns_per_iteration'])/1000,'command':cmd});(out/'runs.json').write_text(json.dumps(runs,indent=2)+'\n');print(i+1,v,kind,runs[-1]['ns_per_inner_call'],flush=True)
summary={v:{k:statistics.median(x['ns_per_inner_call'] for x in runs if x['variant']==v and x['kind']==k) for k in ['js','native']} for v in variants}
for v,d in summary.items():d['js_minus_native_ns']=d['js']-d['native']
summary['difference_in_differences_ns']={v:summary[v]['js_minus_native_ns']-summary['c']['js_minus_native_ns'] for v in variants if v!='c'}
(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');meta.update(power_end=subprocess.check_output(['pmset','-g','batt'],text=True),thermal_end=subprocess.check_output(['pmset','-g','therm'],text=True),finished=time.strftime('%Y-%m-%dT%H:%M:%S%z'));(out/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n')
