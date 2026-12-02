from pathlib import Path
import re,json,subprocess,os,hashlib
R=Path.cwd();O=R/'.obj-ic-guard-snapshot-counts';D=O/'calibration'
prof=subprocess.check_output(['xcrun','--find','llvm-profdata'],text=True).strip()
def read_counts(path,mode):
 mapping=json.loads((O/mode/'mapping.json').read_text());result={}
 for chunk in path.read_text().split('\n\n'):
  lines=chunk.strip().splitlines()
  if not lines:continue
  name=lines[0];counts=[int(x) for x in lines[6:]];assert len(counts)==len(mapping[name]['blocks'])
  result[mapping[name]['function']]={b['block']:v for b,v in zip(mapping[name]['blocks'],counts)}
 return result
