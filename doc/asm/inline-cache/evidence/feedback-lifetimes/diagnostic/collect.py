from pathlib import Path
import subprocess,json,hashlib,itertools
R=Path.cwd();O=R/'.obj-feedback';M=R.parent/'quickjs-llvm-ic-metadata/.obj-ic-metadata/plain/bytecode';rows=[]
def run(cmd,log):
 p=subprocess.run(list(map(str,cmd)),capture_output=True,text=True,timeout=180);log.write_text(p.stdout+p.stderr);assert p.returncode==0,p.stdout+p.stderr
 rec=[json.loads(l[len('VECTOR_LIFETIME '):]) for l in p.stderr.splitlines() if l.startswith('VECTOR_LIFETIME ')];assert len(rec)==1;return rec[0]
for kind,n,release in itertools.product(['named','two','keyed','store','keyed_store'],[0,1,2,1000],[0,1]):
 d=run([O/'calibrate',kind,n,release],O/f'calibration-{kind}-{n}-{release}.log');g=d['groups'][1];expected=n-1 if kind!='two' else 2*n-1
 assert g['allocated']==int(n>0);assert sum(x['probes'] for x in g['buckets'])==max(0,expected);assert g['freed_before_dump']==int(n>0 and release);assert g['live_before_teardown']==int(n>0 and not release)
 rows.append(dict(kind=kind,calls=n,freed=bool(release),data=d));(O/'calibration.json').write_text(json.dumps(rows,indent=2)+'\n')
for release in [0,1]:
 d=run([O/'calibrate','disabled',2,release],O/f'calibration-disabled-{release}.log');assert sum(g['allocated'] for g in d['groups'])==0;rows.append(dict(kind='disabled',calls=2,freed=bool(release),data=d))
(O/'calibration.json').write_text(json.dumps(rows,indent=2)+'\n');print('CALIBRATION PASS',len(rows),'cases; exact probes and freed/live conservation',flush=True)
rows=[]
for suite in ['Typescript','Splay','CodeLoad','Richards','DeltaBlue','Gameboy','Crypto']:
 d=run([O/'fixed','--run',M,'--suite',suite],O/('work-'+suite+'.log'));row=dict(suite=suite,data=d,binary_sha256=hashlib.sha256((O/'fixed').read_bytes()).hexdigest());rows.append(row);(O/'workloads.json').write_text(json.dumps(rows,indent=2)+'\n')
 print('WORK',suite,[dict(cohort=g['cohort'],vectors=g['allocated'],bytes=g['allocated_bytes'],unqueried_vectors=g['buckets'][0]['vectors'],unqueried_bytes=g['buckets'][0]['bytes'],total_probes=sum(b['probes'] for b in g['buckets'])) for g in d['groups']],flush=True)
print('UNSCORED LIFETIME CLASSIFICATION COMPLETE',flush=True)
