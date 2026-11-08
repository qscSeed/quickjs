from pathlib import Path
import subprocess,shutil
root=Path('/Users/wangyimin/workspace/meituan/quickjs');out=root.parent/'quickjs-ic-bench/arm64-hotspots-20261108';src=out/'source';vdir=out/'branch';vdir.mkdir(exist_ok=True)
for name in ['quickjs-asm-aarch64.S','quickjs-asm-bindings.S.inc','quickjs-asm-arithmetic.S.inc','quickjs-asm-control.S.inc','quickjs-asm-properties.S.inc','quickjs-asm-base.S.inc']:(src/name).write_text(subprocess.check_output(['git','show','HEAD:'+name],cwd=root,text=True))
p=src/'quickjs-asm-base.S.inc';s=p.read_text()
for name,width,op in [('if_true',4,'ldrsw'),('if_false',4,'ldrsw'),('if_true8',1,'ldrsb'),('if_false8',1,'ldrsb')]:
 start=s.index('Lbase_'+name+':');end=s.find('\nLbase_',start+1)
 if end<0:end=len(s)
 old=s[start:end]; assert 'CALL_C js_asm_truthy' in old and 'POLL_NEXT' in old
 # Preserve the original borrowed-value conversion and release on the cold path.
 cold=old.split('    1:\n',1)[1].split('    2:\n',1)[0]
 branch='cbz' if 'if_true' in name else 'cbnz'
 new=f'''Lbase_{name}:
    ldp x10, x11, [x21, #-16]
    cmp x11, #3
    b.hi Ldiag_truth_slow_{name}
    sub x21, x21, #16
Ldiag_truth_ready_{name}:
    {op} x9, [x20]
    {branch} w10, Ldiag_not_taken_{name}
    add x20, x20, x9
    b Ldiag_truth_end_{name}
Ldiag_not_taken_{name}:
    add x20, x20, #{width}
Ldiag_truth_end_{name}:
    POLL_NEXT
Ldiag_truth_slow_{name}:
{cold}    b Ldiag_truth_ready_{name}
\n'''
 s=s[:start]+new+s[end:]
p.write_text(s)
r=subprocess.run(['diff','-u',str(root/p.name),str(p)],capture_output=True,text=True);(vdir/'changes.patch').write_text(r.stdout)
subprocess.run(['clang','-g','-DCONFIG_ASM_AARCH64','-DCONFIG_TEMPORAL_INTL','-c',str(src/'quickjs-asm-aarch64.S'),'-o',str(vdir/'quickjs-asm-aarch64.o')],check=True)
lib=vdir/'libquickjs.a';shutil.copyfile(root.parent/'quickjs-ic-bench/arm64-opt3-bytecode-20261108/bin/libquickjs-asm.a',lib)
subprocess.run(['ar','r',str(lib),str(vdir/'quickjs-asm-aarch64.o')],check=True)
subprocess.run(['clang','-O2','-g',str(root/'tools/octane-focus.c'),str(lib),'-lm','-lpthread','-ldl','-o',str(out/'bin/focus-branch')],check=True)
