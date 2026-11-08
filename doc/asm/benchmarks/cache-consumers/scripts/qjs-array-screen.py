from pathlib import Path
import subprocess,json,hashlib,time,statistics,os
root=Path('/Users/wangyimin/workspace/meituan/quickjs');r=root.parent/'quickjs-ic-bench/arm64-cached-fields-20261109';out=r/'array-screen';out.mkdir();(out/'logs').mkdir()
variants=['off','field','all'];bc=root.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode'
meta={'mode':'fixed work, original serialized Octane functions; original Setup/TearDown and ResetRNG; not official scores','rounds':5,'source_files_loaded':0,'bytecode_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in bc.glob('*.qbc')},'binary_sha256':{v:hashlib.sha256((r/f'bin/property-focus-{v}').read_bytes()).hexdigest() for v in variants},'started':time.strftime('%Y-%m-%dT%H:%M:%S%z')}
(out/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n');rows=[]
for suite,count,warmup in [('navier-stokes',80,5),('box2d',40,5)]:
 for i in range(5):
  order=variants[i%3:]+variants[:i%3]
  for v in order:
   cmd=[str(r/f'bin/property-focus-{v}'),str(bc),suite,str(count),str(warmup)];p=subprocess.run(cmd,capture_output=True,text=True,env={**os.environ,'TZ':'UTC'},timeout=180)
   (out/f'logs/{suite}-{i+1}-{v}.log').write_text(p.stdout+p.stderr);fields=dict(x.split('=',1) for x in p.stdout.split());assert p.returncode==0 and fields['success']=='1' and fields['bytecode_files_loaded']=='2' and fields['source_files_loaded']=='0',p
   row={'suite':suite,'round':i+1,'variant':v,'ns_per_iteration':float(fields['ns_per_iteration']),'command':cmd};rows.append(row);(out/'runs.json').write_text(json.dumps(rows,indent=2)+'\n');print(suite,i+1,v,fields['ns_per_iteration'],flush=True)
summary={}
for suite in ['navier-stokes','box2d']:
 values={v:[x['ns_per_iteration'] for x in rows if x['suite']==suite and x['variant']==v] for v in variants};med={v:statistics.median(a) for v,a in values.items()};summary[suite]={'values':values,'median_ns':med,'native_time_change':{v:med['all']/med[v]-1 for v in variants}}
(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2),flush=True)
