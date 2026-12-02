from pathlib import Path
import subprocess
R=Path.cwd();O=R/'.obj-ic-poly-probe';(O/'positions').mkdir(exist_ok=True)
s=(R/'.obj-ic-slot-learning/build-blocks-impl.py').read_text().replace("O=R/'.obj-ic-slot-learning/blocks'","O=R/'.obj-ic-poly-probe/positions'")
s=s.replace('  counter_count=sum(pick(b) for b in blocks)','''  ordinary_count=sum(pick(b) for b in blocks)
  counter_count=ordinary_count+(3 if ic_probe else 0)
  poly_index=re.search(r'b\\d+_ic_poly_loop:\\n    (%v\\d+) = phi i64',body)[1] if ic_probe else None
  poly_hit=[b.group(1) for b in blocks if b.group(1).endswith('_ic_direct_slot')][-1] if ic_probe else None''')
s=s.replace("   parts.append(b.group(0)+''.join(lines))",'''   if ic_probe and b.group(1)==poly_hit:
    kind='candidate' if b.group(1).endswith('_ic_poly_candidate') else 'own_hit'
    start=ordinary_count
    for pos in range(1,4):
     v='%diag_'+kind+'_'+str(pos)
     lines.insert(at,v+' = icmp eq i64 '+poly_index+', '+str(pos)+'\\n'+v+'_step = zext i1 '+v+' to i64\\n    call void @llvm.instrprof.increment.step(ptr @'+symbol+', i64 0, i32 '+str(counter_count)+', i32 '+str(start+pos-1)+', i64 '+v+'_step)\\n')
   parts.append(b.group(0)+''.join(lines))''')
s=s.replace("  mapping[profile]=dict(function=name,blocks=rows)","  if ic_probe:\n   rows.extend([dict(index=ordinary_count+i,block=kind+'_'+str(pos)) for i,(kind,pos) in enumerate((k,p) for k in ('own_hit',) for p in (1,2,3))])\n  mapping[profile]=dict(function=name,blocks=rows)")
s=s.replace('declare void @llvm.instrprof.increment(ptr, i64, i32, i32)\\n','declare void @llvm.instrprof.increment(ptr, i64, i32, i32)\\ndeclare void @llvm.instrprof.increment.step(ptr, i64, i32, i32, i64)\\n')
(O/'positions-build.py').write_text(s)
subprocess.run(['python3',str(O/'positions-build.py')],check=True)
