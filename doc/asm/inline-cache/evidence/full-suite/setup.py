from pathlib import Path
import subprocess,json,hashlib,shutil
R=Path.cwd();O=R/'.obj-ic-acceptance-20261201';B=R.parent/'quickjs-llvm-builtins';V=B/'.obj-validation-20261201';N=R/'.obj-ic-named-v4'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(a):
 print('RUN',*map(str,a),flush=True);subprocess.run(list(map(str,a)),check=True)
proof=json.loads((R/'doc/asm/inline-cache/evidence/named/validation.json').read_text())
for file,h in proof['source_sha256'].items():
 data=subprocess.check_output(['git','show','HEAD:'+file]);assert hashlib.sha256(data).hexdigest()==h,file
for mode in ['plain','tos']:
 for file,h in proof['artifacts'][mode]['sha256'].items():assert sha(N/mode/file)==h,(mode,file)
patch=subprocess.check_output(['git','diff','--binary']);(O/'unfinished-prototype.patch').write_bytes(patch)
run(['clang','-O2','-I.', '-c','tools/octane-bytecode.c','-o',O/'octane-bytecode.o'])
meta={'current_executable_commit':subprocess.check_output(['git','rev-parse','cc50979'],text=True).strip(),'documentation_head':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'baseline_commit':subprocess.check_output(['git','rev-parse','68a1166'],text=True).strip(),'upstream_commit':subprocess.check_output(['git','-C',V/'upstream','rev-parse','HEAD'],text=True).strip(),'unfinished_prototype_excluded':True,'unfinished_patch_sha256':sha(O/'unfinished-prototype.patch'),'optimization':{'C':'O2','handlers':'O3','PGO':False,'LTO':False},'source_proof':proof,'variants':{}}
for mode in ['plain','tos']:
 for kind,lib,runner in [('baseline',B/'.obj-validation-fixed'/mode/'libquickjs.a',V/(mode+'-fixed')/'run-test262'),('current',N/mode/'libquickjs.a',N/mode/'run-test262')]:
  name=mode+'-'+kind;p=O/name;p.mkdir(exist_ok=True)
  shutil.copy2(lib,p/'libquickjs.a');shutil.copy2(runner,p/'run-test262')
  run(['clang',O/'octane-bytecode.o',p/'libquickjs.a','-lm','-lpthread','-ldl','-o',p/'octane'])
  backend=subprocess.check_output([p/'octane','--backend'],text=True).strip();assert backend==('aarch64-asm-tos' if mode=='tos' else 'aarch64-asm'),backend
  meta['variants'][name]={'backend':backend,'library_source':str(lib),'library_sha256':sha(p/'libquickjs.a'),'octane_sha256':sha(p/'octane'),'test262_sha256':sha(p/'run-test262')}
p=O/'upstream';p.mkdir(exist_ok=True);shutil.copy2(V/'upstream/run-test262',p/'run-test262');meta['variants']['upstream']={'test262_sha256':sha(p/'run-test262')}
meta['test262_provenance']=json.loads((V/'provenance.json').read_text())
(O/'provenance.json').write_text(json.dumps(meta,indent=2)+'\n')
print('SETUP COMPLETE',flush=True)
