import subprocess
from pathlib import Path
import hashlib,json,re
ROOT=Path(subprocess.check_output(['git','rev-parse','--show-toplevel'],text=True).strip());OUT=ROOT/'.obj-validation-20261201';CORPUS=OUT/'test262'
def errors(path):
 out={};current=None
 for line in path.read_text().splitlines():
  m=re.match(r'^(.*?\.js):(\d+): (.*)$',line)
  if m:
   name=m[1].removeprefix(str(CORPUS)+'/test/');msg=m[3];strict=msg.startswith('strict mode: ')
   if strict:msg=msg.removeprefix('strict mode: ')
   current=name+(' [strict]' if strict else ' [default]');out[current]=dict(test=name,strict=strict,line=int(m[2]),message=msg)
  elif current:out[current]['message']+='\n'+line
  elif line.strip():raise ValueError(('unparsed failure',path,line))
 return out
records=json.loads((OUT/'test262-all-results.json').read_text());d={r['mode']:errors(OUT/r['mode']/'errors.txt') for r in records if r['summary']}
base=d.get('upstream',{});comparisons={}
for mode in ['plain','plain-fixed','tos-fixed']:
 if mode not in d:continue
 extra=sorted(d[mode].keys()-base.keys());fixed=sorted(base.keys()-d[mode].keys());changed=[k for k in sorted(d[mode].keys()&base.keys()) if d[mode][k]!=base[k]]
 comparisons[mode]=dict(new_failure_count=len(extra),new_failures={k:d[mode][k] for k in extra},fixed_baseline_failures=fixed,changed_failures={k:dict(upstream=base[k],current=d[mode][k]) for k in changed})
result=dict(records=records,failure_records=d,comparisons=comparisons,error_file_sha256={m:hashlib.sha256((OUT/m/'errors.txt').read_bytes()).hexdigest() for m in d})
(OUT/'test262-final-differential.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(dict(records=records,comparisons=comparisons),indent=2))
