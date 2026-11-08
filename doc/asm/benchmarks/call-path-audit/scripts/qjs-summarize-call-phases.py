from pathlib import Path
from collections import Counter
import json,re
r=Path('/Users/wangyimin/workspace/meituan/quickjs-ic-bench/arm64-call-path-audit-20261108');out={}
for suite in ['richards','typescript']:
 out[suite]={}
 for variant in ['asm','slow']:
  p=r/f'profiles/{suite}-{variant}.txt'
  if not p.exists():continue
  text=p.read_text();tree=text.split('Call graph:\n',1)[1].split('Total number in stack',1)[0];stack=[];nodes=[];started=False;total=0
  for line in tree.splitlines():
   m=re.match(r'^([ +!:|]*)(\d+) (.*)$',line)
   if not m:continue
   depth,count,desc=len(m[1]),int(m[2]),m[3]
   if 'Thread_' in desc:
    if started:break
    if 'main-thread' not in desc:continue
    started=True;total=count
   if not started:continue
   while stack and stack[-1]['depth']>=depth:stack.pop()
   node=dict(depth=depth,count=count,children=0,desc=desc,ancestors=[x['desc'] for x in stack])
   if stack:stack[-1]['children']+=count
   stack.append(node);nodes.append(node)
  phases=Counter();c_lines=Counter();c_cleanup=0
  for n in nodes:
   own=n['count']-n['children']
   if not own:continue
   m=re.search(r'qjs_asm_handler_phase_(\w+)',n['desc'])
   if m:phases[m[1]]+=own
   if n['desc'].startswith('JS_CallInternal '):
    m=re.search(r'quickjs.c:(\d+)',n['desc']);c_lines[m[1] if m else '?']+=own
   if any(x.startswith('JS_CallInternal ') and re.search(r'quickjs.c:1828[4-9]\b',x) for x in n['ancestors']+[n['desc']]):c_cleanup+=own
  out[suite][variant]=dict(total_samples=total,phase_self_counts=dict(phases),phase_self_percent={k:round(v/total*100,3) for k,v in phases.items()},c_call_internal_self_lines=dict(c_lines.most_common()),c_cleanup_inclusive_samples=c_cleanup,c_cleanup_inclusive_percent=round(c_cleanup/total*100,3))
(r/'phase-summary.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
