from pathlib import Path
import subprocess,json,datetime,re,hashlib
R=Path.cwd();O=R/'.obj-ic-guard-snapshot'
files=[*sorted((R/'tools/asmgen').glob('*.py')),R/'quickjs.c',R/'quickjs.h',R/'quickjs-ic.h',R/'tests/test_ic_feedback.c']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
sources={str(p.relative_to(R)):sha(p) for p in files};start=datetime.datetime.now().astimezone()
state=lambda: {k:subprocess.check_output(['pmset','-g',k],text=True) for k in ('batt','therm')}
meta={'started':start.isoformat(),'source_sha256':sources,'power_start':state(),'assertions_start':subprocess.check_output(['pmset','-g','assertions'],text=True)}
assert "'AC Power'" in meta['power_start']['batt']
(O/'source-before-micro-warm.json').write_text(json.dumps(sources,indent=2)+'\n')
(O/'micro-warm-environment.json').write_text(json.dumps(meta,indent=2)+'\n')
subprocess.run(['python3',str(O/'micro-warm.py')],check=True)
end=datetime.datetime.now().astimezone();events=[]
for line in subprocess.check_output(['pmset','-g','log'],text=True).splitlines():
 if re.search(r'\b(?:Sleep|DarkWake|Wake)\s{2,}',line):
  try:t=datetime.datetime.strptime(line[:25],'%Y-%m-%d %H:%M:%S %z')
  except ValueError:continue
  if start.replace(microsecond=0)<=t<=end:events.append(line)
meta.update(finished=end.isoformat(),power_end=state(),sleep_wake_events=events,accepted_environment=not events)
assert "'AC Power'" in meta['power_end']['batt'];assert {str(p.relative_to(R)):sha(p) for p in files}==sources
(O/'micro-warm-environment.json').write_text(json.dumps(meta,indent=2)+'\n');assert not events
print('MICRO AND ENVIRONMENT PASS',flush=True)
