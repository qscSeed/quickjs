from pathlib import Path
import subprocess,json,os,re
R=Path.cwd();O=R/'.obj-ic-decoder-counts';D=O/'calibration';D.mkdir(exist_ok=True)
prof=subprocess.check_output(['xcrun','--find','llvm-profdata'],text=True).strip()
def counts(path,mode):
 mapping=json.loads((O/mode/'mapping.json').read_text());out={}
 for part in path.read_text().split('\n\n'):
  lines=part.strip().splitlines()
  if not lines:continue
  values=[int(x) for x in lines[6:]];assert len(values)==1
  out[mapping[lines[0]]['function']]=values[0]
 return out
cases={
 'mono':('const a={x:1};function read(o){return o.x;}let s=0;for(let i=0;i<1001;i++)s+=read(a);if(s!==1001)throw Error(s);','get_field',1000),
 'poly':('const a={x:1},b={p:0,x:1};function read(o){return o.x;}let s=0;for(let i=0;i<1002;i++)s+=read(i&1?b:a);if(s!==1002)throw Error(s);','get_field',1001),
 'mega':('const a=[{x:1},{p:0,x:1},{p:0,q:0,x:1},{p:0,q:0,r:0,x:1},{p:0,q:0,r:0,s:0,x:1},{p:0,q:0,r:0,s:0,t:0,x:1}];function read(o){return o.x;}let s=0;for(let i=0;i<606;i++)s+=read(a[i%6]);if(s!==606)throw Error(s);','get_field',605),
 'method':('const a={m:function(){return 1;}};function read(o){return o.m();}let s=0;for(let i=0;i<1001;i++)s+=read(a);if(s!==1001)throw Error(s);','get_field2',1000),
 'length':('const a={length:1};function read(o){return o.length;}let s=0;for(let i=0;i<1001;i++)s+=read(a);if(s!==1001)throw Error(s);','get_length',1000),
 'store':('const a={x:0};function put(o,v){o.x=v;}for(let i=0;i<1001;i++)put(a,i);if(a.x!==1000)throw Error(a.x);','put_field',1000),
 'primitive':('function read(o){return o.length;}let s=0;for(let i=0;i<1001;i++)s+=read("x");if(s!==1001)throw Error(s);','get_length',0),
 'object_miss':('const a={x:1};function read(o){return o.x;}if(read(a)!==1)throw Error();','get_field',0),
}
rows=[]
for mode in ('plain','tos'):
 for name,(source,op,expected) in cases.items():
  base=D/(mode+'-'+name);base.with_suffix('.js').write_text(source)
  raw=base.with_suffix('.profraw');data=base.with_suffix('.profdata');text=base.with_suffix('.txt')
  p=subprocess.run([str(O/mode/'qjs'),str(base.with_suffix('.js'))],capture_output=True,text=True,env={**os.environ,'LLVM_PROFILE_FILE':str(raw)});assert p.returncode==0,p.stderr
  subprocess.run([prof,'merge','-o',str(data),str(raw)],check=True)
  with text.open('w') as f:subprocess.run([prof,'show','--all-functions','--counts','--text',str(data)],stdout=f,check=True)
  c=counts(text,mode);observed=sum(c.get(prefix+op,0) for prefix in ('qjs_asm_handler_','qjs_bc_cached_'))
  assert observed==expected,(mode,name,observed,expected)
  rows.append(dict(mode=mode,case=name,expected=expected,observed=observed,counts=c));(D/'results.json').write_text(json.dumps(rows,indent=2)+'\n');print(mode,name,observed,'PASS',flush=True)
