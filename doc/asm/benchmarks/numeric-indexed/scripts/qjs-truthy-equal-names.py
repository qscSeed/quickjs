from pathlib import Path
import subprocess,os,json,statistics,hashlib,shutil,re
root=Path('/Users/wangyimin/workspace/meituan/quickjs');r=root.parent/'quickjs-ic-bench/arm64-numeric-paths-20261109';d=r/'truthy-inline';out=d/'equal-name-navier';(out/'bin').mkdir(parents=True);(out/'logs').mkdir();mapping={'previous':'aaaa','before':'bbbb','off':'cccc','on':'dddd'}
for n,label in mapping.items():shutil.copy2(d/f'bin/focus-{n}',out/f'bin/{label}')
rows=[];meta={'mode':'diagnostic only; fixed equal-length executable paths and canonical argv[0] in every arm; original workload/warmup/stack/GC unchanged','rounds':10,'case':['navier-stokes',60,5],'mapping':mapping,'binaries':{n:hashlib.sha256((out/f'bin/{label}').read_bytes()).hexdigest() for n,label in mapping.items()}};(out/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n')
for i in range(10):
 labels=list(mapping);shift=i%4
 for n in labels[shift:]+labels[:shift]:
  cmd=['qjs-fixed-bench',str(r.parent/'arm64-bytecode-20261108/bytecode'),'navier-stokes','60','5'];p=subprocess.run(cmd,executable=str(out/'bin'/mapping[n]),capture_output=True,text=True,env={**os.environ,'TZ':'UTC'},timeout=120);output=p.stdout+p.stderr;(out/f'logs/{i+1}-{n}.log').write_text(output);m=re.search(r'ns_per_iteration=([0-9.]+)',output);assert p.returncode==0 and m and 'source_files_loaded=0 success=1' in output,(n,output);rows.append({'round':i+1,'variant':n,'ns_per_iteration':float(m[1])});(out/'runs.json').write_text(json.dumps(rows,indent=2)+'\n');print(i+1,n,m[1],flush=True)
values={n:[a['ns_per_iteration'] for a in rows if a['variant']==n] for n in mapping};med={n:statistics.median(v) for n,v in values.items()};(out/'summary.json').write_text(json.dumps({'values':values,'median_ns':med,'on_over_off':med['on']/med['off'],'on_over_before':med['on']/med['before'],'on_over_previous':med['on']/med['previous']},indent=2)+'\n');print('medians',med,flush=True)
