from pathlib import Path
import subprocess,json,hashlib
R=Path.cwd();O=R/'.obj-ic-slot-learning';out=[]
for mode in ('plain','tos'):
 command=[str(O/mode/'fixed-octane'),'--run',str(R/'.obj-ic-vector/plain/bytecode'),'--suite','Splay']
 p=subprocess.run(command,capture_output=True,text=True,timeout=180)
 (O/(mode+'-Splay.log')).write_text(p.stdout+p.stderr)
 assert p.returncode==0 and 'bytecode_files_loaded=21 source_files_loaded=0' in p.stderr,p.stdout+p.stderr
 rows=[json.loads(l[7:]) for l in p.stderr.splitlines() if l.startswith('ICSLOT ')]
 for r in rows:
  assert r['calls']==sum(r['states'])==sum(r['changes'])==r['same_guard']+r['new_guard']==sum(r['kinds'])==r['normal']+r['transition']
 out.append(dict(mode=mode,command=command,scope='UNSCORED; fixed 2 body iterations plus suite setup/teardown, 21 original bytecodes',slots=rows))
 (O/'results.json').write_text(json.dumps(out,indent=2)+'\n')
 print(mode,'slots',len(rows),'learning',sum(r['calls'] for r in rows),'same_guard',sum(r['same_guard'] for r in rows),'invalid_same',sum(r['invalid_same'] for r in rows),'mega_records',sum(r['states'][3] for r in rows),flush=True)
 for r in sorted(rows,key=lambda r:r['calls'],reverse=True)[:15]:
  print({k:r[k] for k in ('id','name','key','pc','calls','normal','transition','same_guard','valid_same','invalid_same','unique_cap256','overflow','states','kinds')},flush=True)
for path,sha in json.loads((O/'source-before.json').read_text()).items():assert hashlib.sha256((R/path).read_bytes()).hexdigest()==sha,path
print('SOURCE UNCHANGED; PASS',flush=True)
