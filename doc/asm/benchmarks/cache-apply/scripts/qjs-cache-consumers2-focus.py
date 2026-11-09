from pathlib import Path
import subprocess,json,hashlib,os,time,statistics,re
root=Path('/Users/wangyimin/workspace/meituan/quickjs');d=root.parent/'quickjs-ic-bench/arm64-cache-consumers2-20261109';out=d/'focus';(out/'logs').mkdir(parents=True);bc=root.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode';variants=['c___','befr','prev','base','lnot','stor','both'];cases=[('raytrace',100,5),('navier-stokes',60,5)];rows=[]
meta={'rounds':7,'mode':'fixed original serialized functions, elapsed diagnostic only; full-suite acceptance still required','variants':variants,'cases':cases,'canonical_argv0':'qjs-fixed-bench','equal_length_executable_paths':True,'binary_sha256':{n:hashlib.sha256((d/f'bin/focus-{n}').read_bytes()).hexdigest() for n in variants},'bytecode_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in bc.glob('*.qbc')},'started':time.strftime('%Y-%m-%dT%H:%M:%S%z')};(out/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n')
for i in range(7):
 for ci,(case,n,w) in enumerate(cases):
  k=(i+ci)%7
  for name in variants[k:]+variants[:k]:
   exe=d/f'bin/focus-{name}';assert hashlib.sha256(exe.read_bytes()).hexdigest()==meta['binary_sha256'][name];cmd=['qjs-fixed-bench',str(bc),case,str(n),str(w)];p=subprocess.run(cmd,executable=str(exe),capture_output=True,text=True,env={**os.environ,'TZ':'UTC'},timeout=120);output=p.stdout+p.stderr;(out/f'logs/{i+1}-{case}-{name}.log').write_text(output);m=re.search(r'ns_per_iteration=([0-9.]+)',output);assert p.returncode==0 and m and 'source_files_loaded=0 success=1' in output,(name,case,output);rows.append({'round':i+1,'case':case,'variant':name,'ns_per_iteration':float(m[1])});(out/'runs.json').write_text(json.dumps(rows,indent=2)+'\n')
  print('round',i+1,case,{x['variant']:round(x['ns_per_iteration']/1e6,5) for x in rows if x['round']==i+1 and x['case']==case},flush=True)
summary={}
for case,_,_ in cases:
 values={name:[x['ns_per_iteration'] for x in rows if x['case']==case and x['variant']==name] for name in variants};med={name:statistics.median(v) for name,v in values.items()};summary[case]={'values':values,'median_ns':med,**{f'both_over_{name}':med['both']/med[name] for name in variants if name!='both'}}
(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary),flush=True)
