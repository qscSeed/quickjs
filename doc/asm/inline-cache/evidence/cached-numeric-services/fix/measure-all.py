from pathlib import Path
import subprocess,datetime,re,json,hashlib
R=Path.cwd();O=R/'.obj-keyed-bridge';source={str(p.relative_to(R)):hashlib.sha256(p.read_bytes()).hexdigest() for p in R.glob('quickjs*') if p.is_file() and p.suffix in ['.c','.h','.inc']};start=datetime.datetime.now().astimezone()
for script,log in [('phase.py','phase.log'),('measure-targeted.py','targeted.log')]:
 with (O/log).open('w') as out:subprocess.run(['python3',str(O/script)],stdout=out,stderr=subprocess.STDOUT,check=True)
 print(script,'PASS',flush=True)
end=datetime.datetime.now().astimezone();events=[]
for line in subprocess.check_output(['pmset','-g','log'],text=True).splitlines():
 if re.search(r'\b(?:Sleep|DarkWake|Wake)\s{2,}',line):
  try:t=datetime.datetime.strptime(line[:25],'%Y-%m-%d %H:%M:%S %z')
  except ValueError:continue
  if start.replace(microsecond=0)<=t<=end:events.append(line)
assert not events;assert all(hashlib.sha256((R/n).read_bytes()).hexdigest()==h for n,h in source.items());(O/'measurement-environment.json').write_text(json.dumps(dict(started=start.isoformat(),finished=end.isoformat(),source=source,sleep_wake_events=events,source_unchanged=True),indent=2)+'\n');print('FIXED PHASE AND TARGETED SCORES COMPLETE',flush=True)
