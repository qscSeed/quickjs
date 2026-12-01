import subprocess
from pathlib import Path
import hashlib,json,os,re,shutil,subprocess,tarfile
ROOT=Path(subprocess.check_output(['git','rev-parse','--show-toplevel'],text=True).strip());OUT=ROOT/'.obj-validation-20261201';UP=OUT/'upstream';CORPUS=OUT/'test262';CORPUS.mkdir(exist_ok=True)
def run(*args,**kw):return subprocess.run(list(map(str,args)),cwd=ROOT,check=True,**kw)
if not (CORPUS/'features.txt').exists():
 with tarfile.open(OUT/'test262-7ab7fafa.tar.gz') as t:
  members=t.getmembers();prefix=members[0].name.split('/')[0]+'/'
  for m in members:
   if m.name.startswith(prefix):m.name=m.name[len(prefix):]
  t.extractall(CORPUS,members=[m for m in members if m.name],filter='data')
 run('patch','-p1','-i',ROOT/'tests/test262.patch',cwd=CORPUS) if False else subprocess.run(['patch','-p1','-i',str(ROOT/'tests/test262.patch')],cwd=CORPUS,check=True)
(OUT/'backend.c').write_text('const char *JS_GetInterpreterBackend(void){return "c";}\n')
run('clang','-O2','-c',OUT/'backend.c','-o',OUT/'backend.o')
run('clang','-O2','-I.','tools/octane-bytecode.c',OUT/'backend.o',UP/'libquickjs.a','-lm','-lpthread','-ldl','-o',OUT/'octane-upstream')
# Harness-only crash breadcrumbs and failure checkpoints, shared by all engines.
s=(ROOT/'run-test262.c').read_text()
s=s.replace('        run_test(tls, p, i);','''        const char *marker_dir = getenv("QJS_TEST262_PROGRESS_DIR");
        if (marker_dir) {
            char marker[4096];
            snprintf(marker, sizeof(marker), "%s/thread-%d.txt", marker_dir, th->thread_index);
            FILE *mark = fopen(marker, "w");
            if (mark) { fprintf(mark, "%d\\t%s\\n", i, p); fclose(mark); }
        }
        run_test(tls, p, i);''',1)
s=s.replace('        namelist_add(&error_list, NULL, str);','''        namelist_add(&error_list, NULL, str);
        const char *checkpoint = getenv("QJS_TEST262_ERROR_LOG");
        if (checkpoint) {
            FILE *f = fopen(checkpoint, "a");
            if (f) { fputs(str, f); fclose(f); }
        }''',1)
assert s!=(ROOT/'run-test262.c').read_text();(OUT/'run-test262.c').write_text(s)
flags=['-O2','-g','-I'+str(ROOT),'-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL']
run('clang',*flags,'-c',OUT/'run-test262.c','-o',OUT/'run-test262.o')
libraries={'upstream':UP/'libquickjs.a','plain':ROOT/'.obj-getter-v3/plain/libquickjs.a','tos':ROOT/'.obj-getter-v3/tos/libquickjs.a'}
for mode,lib in libraries.items():
 p=OUT/mode;p.mkdir(exist_ok=True);(p/'markers').mkdir(exist_ok=True)
 run('clang','-rdynamic',OUT/'run-test262.o',lib,'-lm','-lpthread','-ldl','-o',p/'run-test262')
 config=(ROOT/'test262.conf').read_text().replace('test262/',str(CORPUS)+'/')
 config=config.replace('errorfile=test262_errors.txt','errorfile='+str(p/'errors.txt')).replace('reportfile=test262_report.txt','reportfile=none')
 (p/'test262.conf').write_text(config);(p/'errors.txt').write_text((ROOT/'test262_errors.txt').read_text().replace('test262/',str(CORPUS)+'/'))
# Pristine upstream reads the frozen serializer format and passes basic execution.
for binary in [OUT/'octane-upstream',ROOT/'.obj-getter-v3/plain/candidate',ROOT/'.obj-getter-v3/tos/candidate']:
 print(binary,run(binary,'--backend',capture_output=True,text=True).stdout.strip(),flush=True)
r=run(OUT/'octane-upstream','--run',ROOT.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode','--suite','Richards',capture_output=True,text=True)
(OUT/'upstream-octane-smoke.log').write_text(r.stdout+r.stderr);assert 'Richards: ' in r.stdout
provenance={'upstream_commit':run('git','-C',UP,'rev-parse','HEAD',capture_output=True,text=True).stdout.strip(),'current_commit':run('git','rev-parse','HEAD',capture_output=True,text=True).stdout.strip(),'test262_commit':'7ab7fafa0003f73fc85c1b95d88094d33f7eb8bd','archive_sha256':hashlib.sha256((OUT/'test262-7ab7fafa.tar.gz').read_bytes()).hexdigest(),'patch_sha256':hashlib.sha256((ROOT/'tests/test262.patch').read_bytes()).hexdigest(),'config_source_sha256':hashlib.sha256((ROOT/'test262.conf').read_bytes()).hexdigest(),'runner_source_sha256':hashlib.sha256((ROOT/'run-test262.c').read_bytes()).hexdigest(),'instrumented_runner_sha256':hashlib.sha256((OUT/'run-test262.c').read_bytes()).hexdigest(),'test_file_count':sum(1 for _ in (CORPUS/'test').rglob('*.js')),'optimization':{'C':'O2','handlers':'O3','PGO':False,'LTO':False},'engine_binaries':{mode:{'path':str(OUT/mode/'run-test262'),'sha256':hashlib.sha256((OUT/mode/'run-test262').read_bytes()).hexdigest()} for mode in libraries}}
(OUT/'provenance.json').write_text(json.dumps(provenance,indent=2)+'\n');print('READY',provenance['test_file_count'],flush=True)
