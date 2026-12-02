"""Record interference without selectively removing a scored sample."""
import datetime,json,os,signal,subprocess,time

def snapshot():
    return dict(time=datetime.datetime.now().astimezone().isoformat(),
                power=subprocess.check_output(['pmset','-g','batt'],text=True),
                thermal=subprocess.check_output(['pmset','-g','therm'],text=True),
                processes=subprocess.check_output(['ps','-Ao','pid,ppid,pcpu,comm'],text=True))

def unrelated(sample,root=None):
    rows=[]
    for line in sample['processes'].splitlines()[1:]:
        fields=line.split(maxsplit=3)
        if len(fields)==4:
            rows.append((int(fields[0]),int(fields[1]),float(fields[2]),fields[3]))
    owned={os.getpid(),os.getppid()}
    if root is not None:owned.add(root)
    while True:
        expanded=owned|{pid for pid,ppid,cpu,exe in rows if ppid in owned}
        if expanded==owned:break
        owned=expanded
    return [dict(pid=pid,ppid=ppid,cpu=cpu,exe=exe) for pid,ppid,cpu,exe in rows
            if pid not in owned and not exe.endswith('/ps') and cpu>=10]

def checked_run(command,destination,watch):
    start=time.monotonic()
    before=snapshot()
    process=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    observations=[]
    while True:
        try:
            stdout,stderr=process.communicate(timeout=2)
            break
        except subprocess.TimeoutExpired:
            observation=snapshot();observation['busy']=unrelated(observation,process.pid)
            observations.append(observation)
            watch.append(dict(command=command,**observation))
            destination.parent.joinpath('watch.json').write_text(json.dumps(watch,indent=2)+'\n')
            if time.monotonic()-start>240:
                table=[line.split(maxsplit=2) for line in observation['processes'].splitlines()[1:]]
                owned={process.pid}
                while True:
                    expanded=owned|{int(row[0]) for row in table if len(row)==3 and int(row[1]) in owned}
                    if expanded==owned:break
                    owned=expanded
                for pid in owned:
                    try:os.kill(pid,signal.SIGKILL)
                    except ProcessLookupError:pass
                stdout,stderr=process.communicate()
                destination.write_text(stdout+stderr)
                raise RuntimeError('Timed process exceeded 240 seconds; cohort not accepted')
    destination.write_text(stdout+stderr)
    after=snapshot()
    # Preserve the completed run, then invalidate the entire cohort if other
    # work was observed. All raw observations and prior samples stay on disk.
    noise=[dict(time=x['time'],busy=x['busy']) for x in observations if x['busy']]
    for sample in [before,after]:
        busy=unrelated(sample,process.pid)
        if busy:noise.append(dict(time=sample['time'],busy=busy))
    assert "'AC Power'" in before['power'] and "'AC Power'" in after['power']
    return dict(returncode=process.returncode,stdout=stdout,stderr=stderr,
                seconds=time.monotonic()-start,before=before,after=after,noise=noise)
