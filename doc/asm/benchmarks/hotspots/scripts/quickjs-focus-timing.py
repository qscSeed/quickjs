import json,subprocess,time,hashlib,statistics,platform
from pathlib import Path
root=Path('/Users/wangyimin/workspace/meituan/quickjs-ic-bench/arm64-hotspots-20261108');bc=root.parent/'arm64-bytecode-20261108/bytecode'
variants=['c','asm','metadata','compare','combined'];records=[]
metadata=dict(started=time.strftime('%Y-%m-%dT%H:%M:%S%z'),platform=platform.platform(),power_start=subprocess.check_output(['pmset','-g','batt'],text=True),thermal_start=subprocess.check_output(['pmset','-g','therm'],text=True),mode='fixed work via JS_Call, original serialized functions; not official Octane scores',rounds=3,binary_sha256={v:hashlib.sha256((root/f'bin/focus-{v}').read_bytes()).hexdigest() for v in variants},bytecode_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in bc.glob('*.qbc')},formal_engine_commit='34bcc59',c_commit='7d1c13c5d8f8c6b32893786ed35cdcebd88194d2',instrumentation='none in timed binaries; separate count and sampling runs excluded')
(root/'timing-metadata.json').write_text(json.dumps(metadata,indent=2)+'\n')
for suite in ['richards','typescript']:
 for round_id in range(3):
  order=variants[round_id:]+variants[:round_id]
  for v in order:
   command=[str(root/f'bin/focus-{v}'),str(bc),suite,'1000' if suite=='richards' else '2','30' if suite=='richards' else '1',str(root/'logs/timing.ready')]
   result=subprocess.run(command,capture_output=True,text=True,timeout=120)
   (root/f'logs/{suite}-{round_id+1}-{v}.log').write_text(result.stdout+result.stderr)
   fields=dict(f.split('=',1) for f in result.stdout.strip().split())
   assert result.returncode==0 and fields['success']=='1' and fields['source_files_loaded']=='0',result
   records.append(dict(suite=suite,round=round_id+1,variant=v,command=command,seconds=float(fields['seconds']),ns_per_iteration=float(fields['ns_per_iteration']),bytecode_files_loaded=int(fields['bytecode_files_loaded'])))
   (root/'timing-runs.json').write_text(json.dumps(records,indent=2)+'\n')
   print(suite,round_id+1,v,fields['ns_per_iteration'],flush=True)
summary={}
for suite in ['richards','typescript']:
 med={v:statistics.median(r['ns_per_iteration'] for r in records if r['suite']==suite and r['variant']==v) for v in variants}
 summary[suite]={v:dict(ns_per_iteration=med[v],speed_over_asm=med['asm']/med[v],speed_over_c=med['c']/med[v],values=[r['ns_per_iteration'] for r in records if r['suite']==suite and r['variant']==v]) for v in variants}
(root/'timing-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
metadata.update(finished=time.strftime('%Y-%m-%dT%H:%M:%S%z'),power_end=subprocess.check_output(['pmset','-g','batt'],text=True),thermal_end=subprocess.check_output(['pmset','-g','therm'],text=True))
(root/'timing-metadata.json').write_text(json.dumps(metadata,indent=2)+'\n')
