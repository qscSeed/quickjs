from pathlib import Path
import subprocess,json,time,datetime,hashlib,re
O=Path('.obj-ic-proto-data')
def events():
 s=subprocess.check_output(['pmset','-g','log'],text=True)
 return [x for x in s.splitlines() if re.match(r'^[0-9-]+ [0-9:]+ [+-][0-9]+ (?:Sleep|DarkWake|Wake)\s',x)]
initial=events();started=datetime.datetime.now().astimezone();assert "'AC Power'" in subprocess.check_output(['pmset','-g','batt'],text=True)
record=dict(started=started.isoformat(),command='caffeinate -i -s python3 .obj-ic-proto-data/stable-steps.py',assertions_start=subprocess.check_output(['pmset','-g','assertions'],text=True),power_profiles=subprocess.check_output(['pmset','-g','custom'],text=True))
assert 'caffeinate' in record['assertions_start']
(O/'stable-environment.json').write_text(json.dumps(record,indent=2)+'\n')
for name in ['micro-stable','octane-stable']:
 print('BEGIN',name,flush=True)
 with (O/(name+'.log')).open('w') as log:subprocess.run(['python3',str(O/(name+'.py'))],stdout=log,stderr=subprocess.STDOUT,check=True)
 print('END',name,flush=True)
new=[x for x in events() if datetime.datetime.strptime(x[:25],'%Y-%m-%d %H:%M:%S %z')>=started]
record.update(finished=datetime.datetime.now().astimezone().isoformat(),new_sleep_wake_events=new,assertions_end=subprocess.check_output(['pmset','-g','assertions'],text=True),power_end=subprocess.check_output(['pmset','-g','batt'],text=True),accepted_environment=not new)
(O/'stable-environment.json').write_text(json.dumps(record,indent=2)+'\n')
assert not new,new
assert "'AC Power'" in record['power_end']
for name,sha in json.loads((O/'source-before.json').read_text()).items():assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==sha,name
