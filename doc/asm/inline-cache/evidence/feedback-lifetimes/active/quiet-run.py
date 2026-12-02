"""Refuse a scored cohort while unrelated CPU work is observed; never discard samples."""
import argparse,subprocess,json,time,sys,os
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--check-only',action='store_true');p.add_argument('command',nargs=argparse.REMAINDER);a=p.parse_args();samples=[]
for n in range(3):
 table=subprocess.check_output(['ps','-Ao','pid,ppid,pcpu,comm'],text=True);busy=[]
 for line in table.splitlines()[1:]:
  row=line.split(maxsplit=3)
  if len(row)!=4:continue
  pid,ppid,cpu,exe=int(row[0]),int(row[1]),float(row[2]),row[3]
  if pid in [os.getpid(),os.getppid()] or exe.endswith('/ps'):continue
  if cpu>=10:busy.append(dict(pid=pid,ppid=ppid,cpu=cpu,exe=exe))
 samples.append(dict(time=time.strftime('%Y-%m-%dT%H:%M:%S%z'),busy=busy))
 if n!=2:time.sleep(2)
payload=json.dumps(samples,indent=2)+'\n'
Path('.obj-active-guard/quiet-preflight.json').write_text(payload)
history=Path('.obj-active-guard/preflight');history.mkdir(exist_ok=True)
(history/(str(time.time_ns())+'.json')).write_text(payload)
if any(x['busy'] for x in samples):print('DEFER: unrelated CPU activity; preflight archived; no timed process started',flush=True);sys.exit(75)
print('QUIET PREFLIGHT PASS',flush=True)
if not a.check_only:
 cmd=a.command[1:] if a.command[:1]==['--'] else a.command
 if not cmd:p.error('missing command')
 sys.exit(subprocess.run(cmd).returncode)
