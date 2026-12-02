from pathlib import Path
import subprocess,json,datetime,re,hashlib
R=Path.cwd();O=R/'.obj-probe-guard'
files=[str(p.relative_to(R)) for p in sorted((R/'tools/asmgen').glob('*.py'))]+[str(p.relative_to(R)) for p in sorted(R.glob('quickjs*.inc'))]+[str(p.relative_to(R)) for p in sorted(R.glob('quickjs*.h'))]+[str(p.relative_to(R)) for p in sorted((R/'tests').glob('test_ic*.c'))]+['quickjs.c','Makefile','tools/asmgen/contract.json','tests/ic-test-common.h','tests/test_asm_sparse.c']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
sources={n:sha(R/n) for n in files}
start=datetime.datetime.now().astimezone()
meta={'started':start.isoformat(),'source_sha256':sources,'assertions_start':subprocess.check_output(['pmset','-g','assertions'],text=True),'power_profiles':subprocess.check_output(['pmset','-g','custom'],text=True)}
(O/'measure-environment.json').write_text(json.dumps(meta,indent=2)+'\n')
subprocess.run(['python3',str(O/'phase.py')],check=True)
subprocess.run(['python3',str(O/'measure-targeted.py')],check=True)
end=datetime.datetime.now().astimezone();events=[]
for line in subprocess.check_output(['pmset','-g','log'],text=True).splitlines():
 if re.search(r'\b(?:Sleep|DarkWake|Wake)\s{2,}',line):
  try:t=datetime.datetime.strptime(line[:25],'%Y-%m-%d %H:%M:%S %z')
  except ValueError:continue
  if start.replace(microsecond=0)<=t<=end:events.append(line)
meta.update(finished=end.isoformat(),sleep_wake_events=events,accepted_environment=not events)
assert {n:sha(R/n) for n in files}==sources
(O/'measure-environment.json').write_text(json.dumps(meta,indent=2)+'\n');assert not events
print('FULL COHORT AND ENVIRONMENT PASS',flush=True)
