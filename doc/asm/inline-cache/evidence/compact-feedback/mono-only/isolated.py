from pathlib import Path
import subprocess,json,time,re,hashlib,statistics,datetime
R=Path.cwd();O=R/'.obj-ic-compact';D=O/'isolated';D.mkdir(exist_ok=True);(D/'logs').mkdir(exist_ok=True)
names=[m+'-'+v for m in ('plain','tos') for v in ('parent','candidate')]
bins={n:(R/'.obj-ic-shrink' if n.endswith('parent') else O)/n.split('-')[0]/'octane' for n in names}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def state():return {k:subprocess.check_output(['pmset','-g',k],text=True) for k in ('batt','therm')}
start=datetime.datetime.now().astimezone();meta={'started':start.isoformat(),'scope':'Preliminary isolated Splay/EarleyBoyer, original scoring/checks, non-PGO/non-LTO; full-suite acceptance pending','parent':'2cbb439 runtime db57c0d','candidate':'32-byte compact replacement; rich handler data allocated lazily','binaries':{n:{'path':str(p),'sha256':sha(p)} for n,p in bins.items()},'power_start':state()};rows=[]
for n in names:
 p=subprocess.run([str(bins[n]),'--run',str(R/'.obj-ic-vector/plain/bytecode'),'--suite','Richards'],check=True,capture_output=True,text=True,timeout=120)
 (D/'logs'/('warmup-'+n+'.log')).write_text(p.stdout+p.stderr)
for rnd,order in enumerate([names,names[::-1],names[2:]+names[:2]],1):
 for suite in ('Splay','EarleyBoyer'):
  for n in order:
   before=state();assert "'AC Power'" in before['batt'];assert sha(bins[n])==meta['binaries'][n]['sha256']
   cmd=['/usr/bin/time','-l',str(bins[n]),'--run',str(R/'.obj-ic-vector/plain/bytecode'),'--suite',suite]
   p=subprocess.run(cmd,capture_output=True,text=True,timeout=180);after=state()
   (D/'logs'/f'{rnd}-{n}-{suite}.log').write_text(p.stdout+p.stderr)
   scores={m[1]:float(m[2]) for m in re.finditer(r'^(.+): ([0-9]+(?:\.[0-9]+)?)\s*$',p.stdout,re.M)}
   expected={suite,'Score (version 9)'}|({'SplayLatency'} if suite=='Splay' else set())
   assert p.returncode==0 and set(scores)==expected and 'bytecode_files_loaded=21 source_files_loaded=0' in p.stderr,p.stdout+p.stderr
   assert "'AC Power'" in after['batt']
   rows.append({'round':rnd,'suite':suite,'variant':n,'command':cmd,'scores':scores,'power_before':before,'power_after':after})
   (D/'runs.json').write_text(json.dumps(rows,indent=2)+'\n');print('END',rnd,suite,n,scores,flush=True)
summary={}
for suite in ('Splay','EarleyBoyer'):
 summary[suite]={}
 for mode in ('plain','tos'):
  a=[r['scores'][suite] for r in rows if r['suite']==suite and r['variant']==mode+'-parent'];b=[r['scores'][suite] for r in rows if r['suite']==suite and r['variant']==mode+'-candidate']
  summary[suite][mode]={'parent_samples':a,'candidate_samples':b,'parent_mean':statistics.geometric_mean(a),'candidate_mean':statistics.geometric_mean(b),'change_percent':100*(statistics.geometric_mean(y/x for x,y in zip(a,b))-1)}
end=datetime.datetime.now().astimezone();events=[]
for line in subprocess.check_output(['pmset','-g','log'],text=True).splitlines():
 if re.search(r'\b(?:Sleep|DarkWake|Wake)\s{2,}',line):
  try:t=datetime.datetime.strptime(line[:25],'%Y-%m-%d %H:%M:%S %z')
  except ValueError:continue
  if start.replace(microsecond=0)<=t<=end:events.append(line)
meta.update(finished=end.isoformat(),sleep_wake_events=events,accepted_environment=not events)
(D/'results.json').write_text(json.dumps({'metadata':meta,'summary':summary,'samples':rows},indent=2)+'\n');assert not events
print('ISOLATED COMPLETE',json.dumps(summary),flush=True)
