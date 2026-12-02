from pathlib import Path
import subprocess,json
R=Path.cwd();O=R/'.obj-ic-slot-learning';out=[]
cases={
'mono':('const a={x:1};function read(o){return o.x;}let sum=0;for(let i=0;i<1001;i++)sum+=read(a);if(sum!==1001)throw Error(sum);',1),
'poly':('const a={x:1},b={p:0,x:1};function read(o){return o.x;}let sum=0;for(let i=0;i<1002;i++)sum+=read(i&1?b:a);if(sum!==1002)throw Error(sum);',2),
'poly4':('const a=[{x:1},{p:0,x:1},{p:0,q:0,x:1},{p:0,q:0,r:0,x:1}];function read(o){return o.x;}let sum=0;for(let i=0;i<10000;i++)sum+=read(a[i%4]);if(sum!==10000)throw Error(sum);',4),
'mega':('const a=[{x:1},{p:0,x:1},{p:0,q:0,x:1},{p:0,q:0,r:0,x:1},{p:0,q:0,r:0,s:0,x:1},{p:0,q:0,r:0,s:0,t:0,x:1}];function read(o){return o.x;}let sum=0;for(let i=0;i<606;i++)sum+=read(a[i%6]);if(sum!==606)throw Error(sum);',6),
'proto_invalidation':('const p={x:1},a={__proto__:p};function read(o){return o.x;}if(read(a)!==1)throw Error();Object.defineProperty(p,"x",{get(){return 2;}});if(read(a)!==2)throw Error();if(read(a)!==2)throw Error();',2),
}
for mode in ('plain','tos'):
 exe=O/mode/'calibrate';subprocess.run(['clang','-O2','-g','-I.',str(O/'calibrate.c'),str(O/mode/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(exe)],check=True)
 for name,(source,wanted) in cases.items():
  f=O/(name+'.js');f.write_text(source);p=subprocess.run([str(exe),str(f)],capture_output=True,text=True);(O/(mode+'-'+name+'.log')).write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr
  rows=[json.loads(l[7:]) for l in p.stderr.splitlines() if l.startswith('ICSLOT ')]
  selected=[r for r in rows if r['name']=='read' and r['key']=='x'];assert len(selected)==1,selected;r=selected[0];assert r['calls']==wanted,r
  if name=='proto_invalidation':assert r['same_guard']==r['invalid_same']==1,r
  else:assert r['same_guard']==0,r
  out.append(dict(mode=mode,case=name,slot=r));print(mode,name,'PASS',r['calls'],flush=True)
(O/'calibration.json').write_text(json.dumps(out,indent=2)+'\n')
s=(O/'fixed-driver.c').read_text().replace('ctx,2))','ctx,20))').replace('JS_NewInt32(ctx,2)','JS_NewInt32(ctx,20)').replace('fixed iterations=2','fixed iterations=20')
assert s.count('JS_NewInt32(ctx,20)')==2
(O/'driver20.c').write_text(s)
subprocess.run(['clang','-O2','-g','-I.','-c',str(O/'driver20.c'),'-o',str(O/'driver20.o')],check=True)
long=[]
for mode in ('plain','tos'):
 exe=O/mode/'fixed20-octane';subprocess.run(['clang',str(O/'driver20.o'),str(O/mode/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(exe)],check=True)
 p=subprocess.run([str(exe),'--run',str(R/'.obj-ic-vector/plain/bytecode'),'--suite','Splay'],capture_output=True,text=True,timeout=180);(O/(mode+'-Splay20.log')).write_text(p.stdout+p.stderr);assert p.returncode==0 and 'bytecode_files_loaded=21 source_files_loaded=0' in p.stderr,p.stdout+p.stderr
 rows=[json.loads(l[7:]) for l in p.stderr.splitlines() if l.startswith('ICSLOT ')];long.append(dict(mode=mode,slots=rows));print(mode,'20 bodies',len(rows),sum(r['calls'] for r in rows),'max',max(r['calls'] for r in rows),'mega',sum(r['states'][3] for r in rows),flush=True)
(O/'results20.json').write_text(json.dumps(long,indent=2)+'\n')
