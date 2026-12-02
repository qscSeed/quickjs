from pathlib import Path
import subprocess,os,re,json,time,statistics,hashlib,datetime
R=Path.cwd();O=R/'.obj-ic-shrink';D=O/'codeload';D.mkdir(exist_ok=True);(D/'logs').mkdir(exist_ok=True)
names=[m+'-'+v for m in ('plain','tos') for v in ('original','parent','candidate')]
bins={n:(R/'.obj-ic-vector'/n.split('-')[0]/'octane-baseline' if n.endswith('-original') else (R/'.obj-ic-autoinit' if n.endswith('-parent') else O)/n.split('-')[0]/'octane') for n in names}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def now():return datetime.datetime.now().astimezone().isoformat()
def state():return {k:subprocess.check_output(['pmset','-g',k],text=True) for k in ('batt','therm')}
meta={'started':now(),'scope':'Isolated original CodeLoad, 3 serial rotating rounds; non-PGO/non-LTO; not full-suite acceptance','binaries':{n:{'path':str(p),'sha256':sha(p)} for n,p in bins.items()},'parent':'ad4e45b','candidate':'22e0cce plus byte-identical branch compaction','assertions_start':subprocess.check_output(['pmset','-g','assertions'],text=True),'power_start':state()}
(D/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n')
rows=[]
for n in names:
 bc=R.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode' if n.endswith('-original') else R/'.obj-ic-vector/plain/bytecode'
 p=subprocess.run([str(bins[n]),'--run',str(bc),'--suite','Richards'],capture_output=True,text=True,check=True,timeout=120)
 (D/'logs'/('warmup-'+n+'.log')).write_text(p.stdout+p.stderr)
for rnd,order in enumerate([names,list(reversed(names)),names[3:]+names[:3]],1):
 for n in order:
  before=state();assert "'AC Power'" in before['batt'];assert sha(bins[n])==meta['binaries'][n]['sha256']
  bc=R.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode' if n.endswith('-original') else R/'.obj-ic-vector/plain/bytecode'
  command=['/usr/bin/time','-l',str(bins[n]),'--run',str(bc),'--suite','CodeLoad']
  start=now();t=time.monotonic();p=subprocess.run(command,capture_output=True,text=True,timeout=120,env={**os.environ,'TZ':'UTC'});after=state()
  log=p.stdout+p.stderr;(D/'logs'/f'{rnd}-{n}.log').write_text(log)
  scores={m[1]:float(m[2]) for m in re.finditer(r'^(.+): ([0-9]+(?:\.[0-9]+)?)\s*$',p.stdout,re.M)}
  valid=p.returncode==0 and set(scores)=={'CodeLoad','Score (version 9)'} and 'bytecode_files_loaded=21 source_files_loaded=0' in p.stderr
  rows.append({'round':rnd,'variant':n,'started':start,'finished':now(),'before':before,'after':after,'command':command,'scores':scores,'valid':valid,'returncode':p.returncode,'seconds':time.monotonic()-t})
  (D/'runs.json').write_text(json.dumps(rows,indent=2)+'\n');print('RESULT',rnd,n,scores,'valid',valid,flush=True)
  assert valid,log;assert "'AC Power'" in after['batt']
meta.update(finished=now(),power_end=state())
summary={}
for n in names:
 ss=[r['scores']['CodeLoad'] for r in rows if r['variant']==n]
 summary[n]={'scores':ss,'geometric_mean':statistics.geometric_mean(ss)}
contrasts={}
for m in ('plain','tos'):
 contrasts[m]={}
 for ref in ('parent','original'):
  a=summary[m+'-'+ref]['scores'];b=summary[m+'-candidate']['scores'];ratios=[y/x for x,y in zip(a,b)]
  contrasts[m][ref]={'percent':100*(statistics.geometric_mean(ratios)-1),'pairs_percent':[100*(r-1) for r in ratios]}
start=datetime.datetime.fromisoformat(meta['started']);end=datetime.datetime.fromisoformat(meta['finished']);events=[]
powerlog=subprocess.check_output(['pmset','-g','log'],text=True)
for line in powerlog.splitlines():
 if re.search(r'\b(?:Sleep|DarkWake|Wake)\s{2,}',line):
  try:t=datetime.datetime.strptime(line[:25],'%Y-%m-%d %H:%M:%S %z')
  except ValueError:continue
  if start.replace(microsecond=0)<=t<=end:events.append(line)
meta['sleep_wake_events']=events;meta['accepted_environment']=not events
(D/'results.json').write_text(json.dumps({'metadata':meta,'summary':summary,'contrasts':contrasts,'samples':rows},indent=2)+'\n')
print('COMPLETE',json.dumps(summary),json.dumps(contrasts),flush=True);assert not events,events
