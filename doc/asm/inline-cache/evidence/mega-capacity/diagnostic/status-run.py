"""Run one heavy job while holding the shared performance coordination file."""
from pathlib import Path
import argparse,datetime,fcntl,json,os,signal,subprocess,sys
p=argparse.ArgumentParser();p.add_argument('state',choices=['performance','build','validation']);p.add_argument('command',nargs=argparse.REMAINDER);a=p.parse_args();command=a.command[1:] if a.command[:1]==['--'] else a.command
if not command:p.error('missing command')
status=Path('/Users/wangyimin/workspace/meituan/PERF_STATUS.json')
with status.open('r+') as f:
 try:fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
 except BlockingIOError:print('DEFER: PERF_STATUS.json is locked',flush=True);sys.exit(75)
 try:data=json.load(f)
 except (ValueError,TypeError):print('DEFER: PERF_STATUS.json has no readable status',flush=True);sys.exit(75)
 if data.get('state')!='idle':print('DEFER:',json.dumps(data,ensure_ascii=False),flush=True);sys.exit(75)
 def write():
  data['updated_at']=datetime.datetime.now().astimezone().isoformat();f.seek(0);json.dump(data,f,ensure_ascii=False,indent=2);f.write('\n');f.truncate();f.flush();os.fsync(f.fileno())
 owner='codex /root perf/ic-mega-capacity diagnostic';data.update(state=a.state,activity=' '.join(command),owner=owner,pid=os.getpid(),child_pid=None);write();child=None
 def stop(signum,frame):raise KeyboardInterrupt
 signal.signal(signal.SIGTERM,stop)
 try:
  child=subprocess.Popen(command,start_new_session=True);data['child_pid']=child.pid;write();code=child.wait()
 except BaseException:
  if child and child.poll() is None:
   os.killpg(child.pid,signal.SIGTERM)
   try:child.wait(timeout=15)
   except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);child.wait()
  raise
 finally:
  if not child or child.poll() is not None:
   data.update(state='idle',activity=None,owner=None,pid=None,child_pid=None,last_completed=dict(owner=owner,state=a.state,returncode=child.returncode if child else None));write()
 sys.exit(code)
