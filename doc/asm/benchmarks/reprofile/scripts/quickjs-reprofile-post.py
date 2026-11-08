import json,subprocess,time
from pathlib import Path
root=Path('/Users/wangyimin/workspace/meituan/quickjs-ic-bench/arm64-reprofile-post-20261108')
bytecode=root.parent/'arm64-bytecode-20261108/bytecode'
meta=[]
for suite in ['richards','typescript']:
 for variant in ['c','asm']:
  ready=root/f'profiles/{suite}-{variant}.ready'
  command=[str(root/f'bin/focus-{variant}'),str(bytecode),suite,'20000' if suite=='richards' else '100','30' if suite=='richards' else '1',str(ready)]
  with (root/f'profiles/{suite}-{variant}-run.log').open('w') as log:
   p=subprocess.Popen(command,stdout=log,stderr=subprocess.STDOUT)
   deadline=time.monotonic()+60
   while not ready.exists():
    if p.poll() is not None or time.monotonic()>deadline:raise RuntimeError(command)
    time.sleep(.02)
   sample=['sample',str(p.pid),'12','1','-fullPaths','-file',str(root/f'profiles/{suite}-{variant}-sample.txt')]
   with (root/f'profiles/{suite}-{variant}-sample.log').open('w') as slog:
    result=subprocess.run(sample,stdout=slog,stderr=subprocess.STDOUT)
   p.terminate();p.wait()
   meta.append(dict(suite=suite,variant=variant,command=command,sample_command=sample,sample_returncode=result.returncode,run_returncode=p.returncode,excluded_from_timing=True,scope='12-second fixed-work diagnostic window after warmup; process intentionally terminated'))
   (root/'profiles/metadata.json').write_text(json.dumps(meta,indent=2)+'\n')
   print(suite,variant,'profile complete',flush=True)
