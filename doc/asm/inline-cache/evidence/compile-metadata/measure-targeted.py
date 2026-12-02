from pathlib import Path
import subprocess,hashlib,json,statistics,datetime,time,os,re,signal
R=Path.cwd();O=R/'.obj-ic-metadata';P=R.parent/'quickjs-llvm-ic';D=O/'targeted';(D/'logs').mkdir(parents=True,exist_ok=True)
names=[m+'-'+v for m in ('plain','tos') for v in ('parent','metadata')]
bins={n:(P/'.obj-ic-primary-publication' if n.endswith('parent') else O)/n.split('-')[0]/'octane' for n in names}
inputs={n:P/'.obj-ic-vector/plain/bytecode' if n.endswith('parent') else O/'plain/bytecode' for n in names}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
files=[p for p in R.glob('quickjs*') if p.is_file() and p.suffix in ('.c','.h','.inc')]+list((R/'tools/asmgen').glob('*.py'))+[R/'tools/asmgen/contract.json']
sources={str(p.relative_to(R)):sha(p) for p in files}
def state():return dict(power=subprocess.check_output(['pmset','-g','batt'],text=True),thermal=subprocess.check_output(['pmset','-g','therm'],text=True),processes=subprocess.check_output(['ps','-Ao','pid,ppid,pcpu,comm'],text=True))
watch=[]
def run(command):
 p=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True);start=time.monotonic()
 while True:
  try:
   out,err=p.communicate(timeout=3);return subprocess.CompletedProcess(command,p.returncode,out,err)
  except subprocess.TimeoutExpired:
   text=subprocess.check_output(['ps','-Ao','pid,ppid,pcpu,comm'],text=True);table=[l.split(maxsplit=3) for l in text.splitlines()[1:]];rg=[r for r in table if '/Visual Studio Code.app/' in r[3] and r[3].endswith('/rg')];watch.append(dict(time=time.strftime('%Y-%m-%dT%H:%M:%S%z'),rg_count=len(rg),rg_cpu=sum(float(r[2]) for r in rg)));(D/'watch.json').write_text(json.dumps(watch,indent=2)+'\n')
   if len(rg)>16 or time.monotonic()-start>240:
    owned={p.pid}
    while True:
     more=owned|{int(r[0]) for r in table if int(r[1]) in owned}
     if more==owned:break
     owned=more
    for pid in sorted(owned,reverse=True):
     try:os.kill(pid,signal.SIGTERM)
     except ProcessLookupError:pass
    out,err=p.communicate();(D/'aborted.log').write_text(out+err);raise RuntimeError('Timing interrupted: competing VS Code searches or timeout; no cohort accepted')
start=datetime.datetime.now().astimezone();meta=dict(started=start.isoformat(),parent_commit='78b282a',scope='3 rotating rounds of isolated standard non-PGO Octane; unchanged original 21 workloads; schema V6 parent vs V7 compiler metadata',pgo=False,lto=False,source=sources,binaries={n:dict(path=str(p),sha256=sha(p)) for n,p in bins.items()},state_start=state());assert "'AC Power'" in meta['state_start']['power'];(D/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n');rows=[]
for n in names:
 p=run([str(bins[n]),'--run',str(inputs[n]),'--suite','Richards']);assert p.returncode==0;(D/'logs'/('warmup-'+n+'.log')).write_text(p.stdout+p.stderr)
for rnd,order in enumerate([names,names[::-1],names[2:]+names[:2]],1):
 for suite in ('CodeLoad','Typescript','Gameboy'):
  for n in order:
   before=state();assert "'AC Power'" in before['power'];assert sha(bins[n])==meta['binaries'][n]['sha256'];print('BEGIN',rnd,n,suite,flush=True);command=['/usr/bin/time','-l',str(bins[n]),'--run',str(inputs[n]),'--suite',suite];tick=time.monotonic();p=run(command);(D/'logs'/f'{rnd}-{n}-{suite}.log').write_text(p.stdout+p.stderr)
   scores={m[1]:float(m[2]) for m in re.finditer(r'^(.+): ([0-9]+(?:\.[0-9]+)?)\s*$',p.stdout,re.M)};assert p.returncode==0 and suite in scores and 'bytecode_files_loaded=21 source_files_loaded=0' in p.stderr,p.stdout+p.stderr
   after=state();assert "'AC Power'" in after['power'];rows.append(dict(round=rnd,suite=suite,variant=n,command=command,scores=scores,seconds=time.monotonic()-tick,before=before,after=after));(D/'runs.json').write_text(json.dumps(rows,indent=2)+'\n');print('END',rnd,n,suite,scores[suite],flush=True)
end=datetime.datetime.now().astimezone();events=[]
for line in subprocess.check_output(['pmset','-g','log'],text=True).splitlines():
 if re.search(r'\b(?:Sleep|DarkWake|Wake)\s{2,}',line):
  try:t=datetime.datetime.strptime(line[:25],'%Y-%m-%d %H:%M:%S %z')
  except ValueError:continue
  if start.replace(microsecond=0)<=t<=end:events.append(line)
assert not events,events;assert sources=={str(p.relative_to(R)):sha(p) for p in files};meta.update(finished=end.isoformat(),sleep_wake_events=events);summary={}
for suite in ('CodeLoad','Typescript','Gameboy'):
 summary[suite]={}
 for mode in ('plain','tos'):
  a=[r['scores'][suite] for r in rows if r['suite']==suite and r['variant']==mode+'-parent'];b=[r['scores'][suite] for r in rows if r['suite']==suite and r['variant']==mode+'-metadata'];ratios=[y/x for x,y in zip(a,b)];summary[suite][mode]=dict(parent=a,metadata=b,change_percent=100*(statistics.geometric_mean(ratios)-1),paired_changes_percent=[100*(x-1) for x in ratios])
(D/'results.json').write_text(json.dumps(dict(metadata=meta,summary=summary,samples=rows),indent=2)+'\n');print('TARGETED COMPLETE',json.dumps(summary),flush=True)
