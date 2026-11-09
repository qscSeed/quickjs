from pathlib import Path
import json,hashlib,subprocess,os,time,statistics,re,threading
root=Path('/Users/wangyimin/workspace/meituan/quickjs');r=root.parent/'quickjs-ic-bench/arm64-numeric-paths-20261109';out=r/'raytrace-screen';out.mkdir();(out/'logs').mkdir();bc=root.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode';variants=['c','before','previous','control','div','neg','both']
meta={'started':time.strftime('%Y-%m-%dT%H:%M:%S%z'),'rounds':5,'mode':'isolated suite diagnostic; original serialized base/workload, original warmup/scoring; final acceptance requires complete suite','variants':variants,'base_commit':subprocess.check_output(['git','rev-parse','HEAD'],text=True,cwd=root).strip(),'binary_sha256':{n:hashlib.sha256((r/f'bin/suite-{n}').read_bytes()).hexdigest() for n in variants},'bytecode_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in bc.glob('*.qbc')}}
(out/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n');rows=[]
for i in range(5):
 order=variants[i%len(variants):]+variants[:i%len(variants)]
 for n in order:
  cmd=[str(r/f'bin/suite-{n}'),str(bc),'RayTrace'];p=subprocess.run(cmd,capture_output=True,text=True,env={**os.environ,'TZ':'UTC'},timeout=120)
  output=p.stdout+p.stderr;(out/f'logs/{i+1}-{n}.log').write_text(output)
  m=re.search(r'^RayTrace: ([0-9.]+)$',output,re.M);assert p.returncode==0 and m and 'source_files_loaded=0' in output and 'success=1' in output,(n,output)
  row={'round':i+1,'variant':n,'score':float(m[1]),'command':cmd};rows.append(row);(out/'runs.json').write_text(json.dumps(rows,indent=2)+'\n');print(i+1,n,m[1],flush=True)
summary={n:{'values':[x['score'] for x in rows if x['variant']==n]} for n in variants}
for n,a in summary.items():a['median']=statistics.median(a['values'])
(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2),flush=True)
