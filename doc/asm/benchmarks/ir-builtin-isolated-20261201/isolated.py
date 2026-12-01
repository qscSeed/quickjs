from pathlib import Path
import hashlib,json,re,statistics,subprocess,time
ROOT=Path(__file__).resolve().parents[4]; OUT=ROOT/'.obj-builtin-v2/isolated-suite-20261201'; OUT.mkdir(parents=True,exist_ok=True)
BC=ROOT.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode'
bins={f'{m}-{v}':ROOT/d/m/'candidate' for m in ['plain','tos'] for v,d in [('before','.obj-direct'),('current','.obj-builtin-v2')]}
hashes={k:hashlib.sha256(p.read_bytes()).hexdigest() for k,p in bins.items()}
rows=[]
for rnd in range(3):
 suites=['PdfJS','Typescript','CodeLoad'];suites=suites[rnd:]+suites[:rnd]
 for suite in suites:
  for mode in (['plain','tos'] if rnd%2==0 else ['tos','plain']):
   for v in (['before','current'] if rnd%2==0 else ['current','before']):
    cmd=[str(bins[mode+'-'+v]),'--run',str(BC),'--suite',suite]
    start=time.monotonic();p=subprocess.run(cmd,capture_output=True,text=True,timeout=150)
    log=p.stdout+p.stderr;(OUT/f'{rnd+1}-{suite}-{mode}-{v}.log').write_text(log)
    assert p.returncode==0,log
    assert 'bytecode_files_loaded=21 source_files_loaded=0' in p.stderr,log
    score=int(re.search(r'^'+suite+r': (\d+)$',p.stdout,re.M)[1])
    row=dict(round=rnd+1,suite=suite,mode=mode,variant=v,score=score,process_seconds=time.monotonic()-start,command=cmd)
    rows.append(row);(OUT/'progress.json').write_text(json.dumps(rows,indent=2)+'\n')
    print(rnd+1,suite,mode,v,score,round(row['process_seconds'],2),flush=True)
summary={}
for suite in ['PdfJS','Typescript','CodeLoad']:
 summary[suite]={}
 for mode in ['plain','tos']:
  a={v:[r['score'] for r in rows if (r['suite'],r['mode'],r['variant'])==(suite,mode,v)] for v in ['before','current']}
  summary[suite][mode]={'scores':a,'geometric_means':{v:statistics.geometric_mean(x) for v,x in a.items()},'paired_change_percent':100*(statistics.geometric_mean(n/o for o,n in zip(a['before'],a['current']))-1),'paired_changes_percent':[100*(n/o-1) for o,n in zip(a['before'],a['current'])]}
assert hashes=={k:hashlib.sha256(p.read_bytes()).hexdigest() for k,p in bins.items()}
(OUT/'measurements.json').write_text(json.dumps(dict(samples=rows,summary=summary,binary_sha256=hashes,bytecode_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in BC.glob('*.qbc')}),indent=2)+'\n')
print(json.dumps(summary,indent=2),flush=True)
