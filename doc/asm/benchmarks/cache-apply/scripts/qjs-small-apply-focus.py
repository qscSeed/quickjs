from pathlib import Path
import subprocess,json,hashlib,os,statistics,re
root=Path('/Users/wangyimin/workspace/meituan/quickjs');d=root.parent/'quickjs-ic-bench/arm64-small-apply-20261109';out=d/'focus';(out/'logs').mkdir(parents=True);bc=root.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode';variants=['c___','befr','prev','off_','on__'];rows=[]
(out/'metadata.json').write_text(json.dumps({'rounds':5,'mode':'fixed RayTrace diagnostic, 100 original runs/5 warmups; no original settings modified','canonical_argv0':'qjs-fixed-bench','binaries':{n:hashlib.sha256((d/f'bin/focus-{n}').read_bytes()).hexdigest() for n in variants}},indent=2)+'\n')
for i in range(5):
 for n in variants[i:]+variants[:i]:
  exe=d/f'bin/focus-{n}';p=subprocess.run(['qjs-fixed-bench',str(bc),'raytrace','100','5'],executable=str(exe),capture_output=True,text=True,env={**os.environ,'TZ':'UTC'},timeout=120);output=p.stdout+p.stderr;(out/f'logs/{i+1}-{n}.log').write_text(output);m=re.search(r'ns_per_iteration=([0-9.]+)',output);assert p.returncode==0 and m and 'source_files_loaded=0 success=1' in output,(n,output);rows.append({'round':i+1,'variant':n,'ns_per_iteration':float(m[1])});(out/'runs.json').write_text(json.dumps(rows,indent=2)+'\n')
 print(i+1,{x['variant']:x['ns_per_iteration']/1e6 for x in rows if x['round']==i+1},flush=True)
values={n:[r['ns_per_iteration'] for r in rows if r['variant']==n] for n in variants};med={n:statistics.median(v) for n,v in values.items()};summary={'values':values,'median_ns':med,**{f'on_over_{n}':med['on__']/med[n] for n in variants if n!='on__'}};(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary),flush=True)
