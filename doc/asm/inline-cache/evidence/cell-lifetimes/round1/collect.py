from pathlib import Path
import hashlib,itertools,json,subprocess
R=Path.cwd();O=R/'.obj-cell-diag';B=R.parent/'quickjs-llvm-ic-metadata/.obj-ic-metadata/plain/bytecode'
reference=R.parent/'quickjs-llvm-ic-sparse/.obj-sparse/tos/libquickjs.a';candidate=O/'libquickjs.a';members=[]
names=subprocess.check_output(['ar','-t',str(reference)],text=True).splitlines()
assert names==subprocess.check_output(['ar','-t',str(candidate)],text=True).splitlines()
for name in names:
    if name.startswith('__.SYMDEF'):continue
    a=subprocess.check_output(['ar','-p',str(reference),name]);b=subprocess.check_output(['ar','-p',str(candidate),name])
    row=dict(member=name,reference_sha256=hashlib.sha256(a).hexdigest(),diagnostic_sha256=hashlib.sha256(b).hexdigest(),identical=a==b);members.append(row)
    assert name=='quickjs.o' or a==b,name
(O/'member-comparison.json').write_text(json.dumps(members,indent=2)+'\n')
def run(command,log):
    p=subprocess.run(list(map(str,command)),capture_output=True,text=True,timeout=240)
    log.write_text(p.stdout+p.stderr);assert p.returncode==0,p.stdout+p.stderr
    values=[json.loads(line[len('CELL_LIFETIME '):]) for line in p.stderr.splitlines() if line.startswith('CELL_LIFETIME ')]
    assert len(values)==1;return values[0]
rows=[]
for purpose,depth,watch,owners,invalidate,release in itertools.product([0,1],[0,1,3],[0,1],[1,6],[0,1],[0,1,2]):
    key=f'{purpose}-{depth}-{watch}-{owners}-{invalidate}-{release}'
    data=run([O/'calibrate',purpose,depth,watch,owners,invalidate,release],O/('calibration-'+key+'.log'))
    groups=data['groups'];chosen=groups[2+purpose]
    assert sum(g['allocated'] for g in groups)==1 and chosen['allocated']==1
    assert chosen['dependencies']==depth+watch and chosen['bytes']==24+(depth+watch)*32
    freed=int(release!=0 and (owners==1 or release==2))
    assert chosen['freed']==freed and chosen['live']==1-freed
    assert chosen['invalidated']==int(invalidate and depth+watch>0)
    assert chosen['depths'][min(depth+watch,7)]==1
    rows.append(dict(purpose=purpose,depth=depth,watch=watch,owners=owners,invalidate=invalidate,release=release,data=data))
    (O/'calibration.json').write_text(json.dumps(rows,indent=2)+'\n')
print('CELL CALIBRATION PASS',len(rows),'cases; exact allocation/dependency/invalidation/free counts; unique owner enumeration',flush=True)
rows=[]
for round_,suite in itertools.product(range(1,4),['Typescript','Splay','CodeLoad','Gameboy','Richards','DeltaBlue','Crypto','RegExp']):
    data=run([O/'fixed','--run',B,'--suite',suite],O/(str(round_)+'-work-'+suite+'.log'))
    rows.append(dict(round=round_,suite=suite,data=data,binary_sha256=hashlib.sha256((O/'fixed').read_bytes()).hexdigest()))
    (O/'workloads.json').write_text(json.dumps(rows,indent=2)+'\n')
    print('CELL WORK',round_,suite,[{k:g[k] for k in ['cohort','purpose','allocated','bytes','freed','live','invalidated']} for g in data['groups']],flush=True)
print('CELL LIFETIME STUDY COMPLETE; UNSCORED',flush=True)
