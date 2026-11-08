from pathlib import Path
import subprocess,json,time,statistics,hashlib,os
r=Path('/Users/wangyimin/workspace/meituan/quickjs-ic-bench/arm64-gap-validation-20261108');vs=['c','base','property','entry','lean','both'];runs=[];out=r/'boundary-timing';out.mkdir();(out/'logs').mkdir()
meta={'kind':'synthetic direct C API calls to void/constant-return JS function; no inner JS loop; not Octane','iterations':50000000,'warmup':100000,'rounds':12,'binary_sha256':{v:hashlib.sha256((r/f'bin/boundary-{v}').read_bytes()).hexdigest() for v in vs},'power_start':subprocess.check_output(['pmset','-g','batt'],text=True),'thermal_start':subprocess.check_output(['pmset','-g','therm'],text=True),'started':time.strftime('%Y-%m-%dT%H:%M:%S%z')};(out/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n')
for kind in ['void','one']:
 for i in range(12):
  off=i%len(vs)
  for v in vs[off:]+vs[:off]:
   cmd=[str(r/f'bin/boundary-{v}'),str(r/f'boundary-{kind}'),'richards','50000000','100000',str(out/'ready')]
   p=subprocess.run(cmd,capture_output=True,text=True,timeout=180,env={**os.environ,'TZ':'UTC'});(out/f'logs/{kind}-{i+1}-{v}.log').write_text(p.stdout+p.stderr)
   fields=dict(x.split('=',1) for x in p.stdout.strip().split());assert p.returncode==0 and fields['success']=='1' and fields['source_files_loaded']=='0'
   runs.append({'suite':kind,'round':i+1,'variant':v,'ns_per_call':float(fields['ns_per_iteration']),'seconds':float(fields['seconds']),'command':cmd});(out/'runs.json').write_text(json.dumps(runs,indent=2)+'\n');print(kind,i+1,v,fields['ns_per_iteration'],flush=True)
summary={}
for kind in ['void','one']:
 summary[kind]={}
 for v in vs:
  a=[x['ns_per_call'] for x in runs if x['suite']==kind and x['variant']==v];summary[kind][v]={'median_ns':statistics.median(a),'values':a,'cv_percent':statistics.stdev(a)/statistics.mean(a)*100}
(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');meta.update(power_end=subprocess.check_output(['pmset','-g','batt'],text=True),thermal_end=subprocess.check_output(['pmset','-g','therm'],text=True),finished=time.strftime('%Y-%m-%dT%H:%M:%S%z'));(out/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n')
