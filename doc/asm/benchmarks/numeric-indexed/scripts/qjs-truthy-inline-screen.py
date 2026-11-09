from pathlib import Path
import json,hashlib,subprocess,os,time,statistics,re,threading,struct
root=Path('/Users/wangyimin/workspace/meituan/quickjs');r=root.parent/'quickjs-ic-bench/arm64-numeric-paths-20261109';d=r/'truthy-inline';out=d/'focus-screen';out.mkdir();(out/'logs').mkdir();bc=r.parent/'arm64-bytecode-20261108/bytecode';variants=['c','before','previous','off','on'];cases=[('raytrace',100,5),('regexp',20,2),('box2d',60,5),('navier-stokes',60,5)];rows=[]
def section(path,name):
 data=path.read_bytes();pos=32
 for _ in range(struct.unpack_from('<I',data,16)[0]):
  cmd,size=struct.unpack_from('<II',data,pos)
  if cmd==0x19:
   for i in range(struct.unpack_from('<I',data,pos+64)[0]):
    a=pos+72+i*80;sect=data[a:a+16].split(b'\0')[0].decode()
    if sect==name:
     length=struct.unpack_from('<Q',data,a+40)[0];off=struct.unpack_from('<I',data,a+48)[0];return data[off:off+length]
  pos+=size
 raise RuntimeError(name)
assert section(root/'.obj-arm64/quickjs-asm-aarch64.o','__text')==section(d/'on/quickjs-asm-aarch64.o','__text')
meta={'rounds':5,'mode':'fixed original serialized workloads, diagnostic elapsed times only','cases':cases,'binaries':{n:hashlib.sha256((d/f'bin/focus-{n}').read_bytes()).hexdigest() for n in variants},'production_asm_text_matches_on':True,'started':time.strftime('%Y-%m-%dT%H:%M:%S%z')};(out/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n')
for i in range(5):
 for ci,(case,n,w) in enumerate(cases):
  shift=(i+ci)%5
  for name in variants[shift:]+variants[:shift]:
   jumps=[];stop=threading.Event()
   def monitor():
    prev=time.time()-time.monotonic()
    while not stop.wait(.05):
     cur=time.time()-time.monotonic()
     if abs(cur-prev)>.1:jumps.append(cur-prev)
     prev=cur
   t=threading.Thread(target=monitor);t.start();cmd=[str(d/f'bin/focus-{name}'),str(bc),case,str(n),str(w)]
   try:p=subprocess.run(cmd,capture_output=True,text=True,env={**os.environ,'TZ':'UTC'},timeout=120)
   finally:stop.set();t.join()
   output=p.stdout+p.stderr;(out/f'logs/{i+1}-{case}-{name}.log').write_text(output);m=re.search(r'ns_per_iteration=([0-9.]+)',output);assert p.returncode==0 and m and 'source_files_loaded=0 success=1' in output and not jumps,(name,case,output,jumps)
   row={'round':i+1,'case':case,'variant':name,'ns_per_iteration':float(m[1]),'clock_jumps':jumps};rows.append(row);(out/'runs.json').write_text(json.dumps(rows,indent=2)+'\n');print(i+1,case,name,m[1],flush=True)
summary={}
for case,_,_ in cases:
 values={name:[x['ns_per_iteration'] for x in rows if x['case']==case and x['variant']==name] for name in variants};med={name:statistics.median(x) for name,x in values.items()};summary[case]={'values':values,'median_ns':med,'on_over_off':med['on']/med['off'],'on_over_previous':med['on']/med['previous'],'on_over_c':med['on']/med['c'],'on_over_before':med['on']/med['before']}
(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary),flush=True)
