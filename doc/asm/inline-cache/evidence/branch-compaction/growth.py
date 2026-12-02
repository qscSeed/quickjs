from pathlib import Path
import subprocess,json,statistics,hashlib
R=Path.cwd();O=R/'.obj-ic-shrink';D=O/'growth';D.mkdir(exist_ok=True)
names=[m+'-'+v for m in ('plain','tos') for v in ('parent','candidate')]
for n in names:
 m,v=n.split('-');base=R/'.obj-ic-autoinit' if v=='parent' else O
 subprocess.run(list(map(str,['clang','-O2','-g','-I.',O/'growth.c',base/m/'libquickjs.a','-lm','-lpthread','-ldl','-o',D/n])),check=True)
rows=[];hashes={}
for rnd,order in enumerate([names,list(reversed(names)),names[2:]+names[:2]],1):
 for branches,iterations in [(32,500),(256,200),(2048,32),(8192,4)]:
  for n in order:
   wire=D/f'{rnd}-{branches}-{n}.qbc'
   cmd=[str(D/n),str(branches),str(iterations),str(wire)]
   p=subprocess.run(cmd,capture_output=True,text=True,check=True,timeout=120)
   row=json.loads(p.stdout);row.update(round=rnd,variant=n,command=cmd)
   row['wire_sha256']=hashlib.sha256(wire.read_bytes()).hexdigest()
   key=(row['wire_bytes'],row['wire_sha256'])
   hashes.setdefault(branches,key);assert hashes[branches]==key,(branches,key,hashes[branches])
   rows.append(row);(D/'runs.json').write_text(json.dumps(rows,indent=2)+'\n')
   print('GROWTH',rnd,branches,n,round(row['nanoseconds']/iterations),flush=True)
summary={}
for m in ('plain','tos'):
 summary[m]={}
 for count in hashes:
  a=[r['nanoseconds']/r['iterations'] for r in rows if r['variant']==m+'-parent' and r['branches']==count]
  b=[r['nanoseconds']/r['iterations'] for r in rows if r['variant']==m+'-candidate' and r['branches']==count]
  summary[m][count]={'parent_ns':statistics.geometric_mean(a),'candidate_ns':statistics.geometric_mean(b),'elapsed_change_percent':100*(statistics.geometric_mean(y/x for x,y in zip(a,b))-1)}
(D/'results.json').write_text(json.dumps({'scope':'Directed cold-compilation scaling diagnostic, distinct from scored Octane','source_sha256':hashlib.sha256((O/'growth.c').read_bytes()).hexdigest(),'summary':summary,'samples':rows},indent=2)+'\n')
print('GROWTH COMPLETE',json.dumps(summary),flush=True)
