from pathlib import Path
import subprocess,shutil,json
R=Path.cwd();O=R/'.obj-ic-suite-inventory/c-boundary';S=O/'source';S.mkdir(exist_ok=True)
def run(a,**kw):return subprocess.run(list(map(str,a)),check=True,**kw)
for p in R.iterdir():
 if p.is_file() and p.suffix in ('.c','.h','.inc'):shutil.copy2(p,S/p.name)
p=S/'quickjs.c';s=p.read_text();i=s.index('struct JSRuntime {')
s=s[:i]+'''/* Unscored C-boundary inventory. Fixed storage, no atom/value retain. */
static struct { int tag;unsigned cls;char name[64];uint64_t count; } ic_get_rows[512];
static unsigned ic_get_used;static uint64_t ic_get_overflow;
'''+s[i:]
n='void JS_FreeRuntime(JSRuntime *rt)\n{';assert s.count(n)==1
report='''
    for(unsigned row=0;row<ic_get_used;row++) {
        fprintf(stderr,"ICGET {\\"tag\\":%d,\\"class\\":%u,\\"name_hex\\":\\"",ic_get_rows[row].tag,ic_get_rows[row].cls);
        for(const unsigned char *p=(const unsigned char *)ic_get_rows[row].name;*p;p++)fprintf(stderr,"%02x",*p);
        fprintf(stderr,"\\",\\"count\\":%llu}\\n",(unsigned long long)ic_get_rows[row].count);
    }
    fprintf(stderr,"ICGETOVERFLOW %llu\\n",(unsigned long long)ic_get_overflow);
'''
s=s.replace(n,n+report);p.write_text(s)
p=S/'quickjs-asm-properties-runtime.inc';s=p.read_text();n='JSValue js_asm_rt_get(JSAsmState *s, JSValue obj, uint32_t atom, JSValue receiver)\n{';assert s.count(n)==1
s=s.replace(n,n+'''
    {
        char atom_buf[64],name[64];int tag=JS_VALUE_GET_TAG(receiver);
        unsigned cls=tag==JS_TAG_OBJECT?JS_VALUE_GET_OBJ(receiver)->class_id:0,row;
        snprintf(name,sizeof(name),"%s",JS_AtomGetStrRT(s->b->realm->rt,atom_buf,sizeof(atom_buf),atom));
        for(row=0;row<ic_get_used;row++)
            if(ic_get_rows[row].tag==tag&&ic_get_rows[row].cls==cls&&!strcmp(ic_get_rows[row].name,name))break;
        if(row<ic_get_used)ic_get_rows[row].count++;
        else if(row<countof(ic_get_rows)) {
            ic_get_rows[row].tag=tag;ic_get_rows[row].cls=cls;
            memcpy(ic_get_rows[row].name,name,sizeof(name));ic_get_rows[row].count=1;ic_get_used++;
        } else ic_get_overflow++;
    }
''');p.write_text(s)
rows=[]
for mode in ('plain','tos'):
 D=O/mode;D.mkdir(exist_ok=True)
 flags=['-O2','-g','-Wall','-Werror','-I'+str(S),'-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64']
 if mode=='tos':flags+=['-DCONFIG_ASM_TOS_CACHE']
 run(['clang',*flags,'-c',S/'quickjs.c','-o',D/'quickjs.o'])
 shutil.copy2(R/'.obj-ic-shrink'/mode/'libquickjs.a',D/'libquickjs.a');run(['ar','r',D/'libquickjs.a',D/'quickjs.o'])
 run(['clang',R/'.obj-ic-suite-inventory/fixed-driver.o',D/'libquickjs.a','-lm','-lpthread','-ldl','-o',D/'fixed-octane'])
 for suite in ('PdfJS','Splay','EarleyBoyer','Crypto','Mandreel'):
  command=[D/'fixed-octane','--run',R/'.obj-ic-vector/plain/bytecode','--suite',suite]
  p=run(command,capture_output=True,text=True,timeout=180);(D/(suite+'.log')).write_text(p.stdout+p.stderr)
  assert 'bytecode_files_loaded=21 source_files_loaded=0' in p.stderr
  cs=[json.loads(l.removeprefix('ICGET ')) for l in p.stderr.splitlines() if l.startswith('ICGET ')]
  for c in cs:c['name']=bytes.fromhex(c.pop('name_hex')).decode('utf8',errors='replace')
  assert 'ICGETOVERFLOW 0\n' in p.stderr,p.stderr
  rows.append({'mode':mode,'suite':suite,'scope':'Unscored actual js_asm_rt_get C boundary; setup plus 2 deterministic body runs, all 21 bytecodes; names truncated to 63 UTF8 bytes; no overflowing groups','command':list(map(str,command)),'total_calls':sum(c['count'] for c in cs),'groups':sorted(cs,key=lambda c:-c['count'])})
  (O/'results.json').write_text(json.dumps(rows,indent=2)+'\n')
  print(mode,suite,'C get total',rows[-1]['total_calls'],'TOP',rows[-1]['groups'][:6],flush=True)
print('C BOUNDARY INVENTORY PASS',flush=True)
