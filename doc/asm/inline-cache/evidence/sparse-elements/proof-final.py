from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,'tools/asmgen')
from objectfile import ObjectFile
R=Path.cwd();O=R/'.obj-sparse';rows=[]
for mode in ['plain','tos']:
 old=O/mode/'gen';new=O/mode/'gen-final';a=ObjectFile((old/'handlers.o').read_bytes());b=ObjectFile((new/'handlers.o').read_bytes());sections=[]
 for name,s in a.sections.items():
  if name.startswith('__debug') or name.startswith('__apple'):continue
  t=b.sections[name];raw=bytes(a.data[s.offset:s.offset+s.size]);assert raw==bytes(b.data[t.offset:t.offset+t.size]),name
  reloc=bytes(a.data[s.relocations:s.relocations+s.relocation_count*8]);assert reloc==bytes(b.data[t.relocations:t.relocations+t.relocation_count*8]),name+' relocations'
  sections.append(dict(section=name,sha256=hashlib.sha256(raw).hexdigest(),relocations_sha256=hashlib.sha256(reloc).hexdigest()))
 assert a.symbols==b.symbols
 assert (old/'quickjs-asm-generated.S.inc').read_bytes()==(new/'quickjs-asm-generated.S.inc').read_bytes()
 rows.append(dict(mode=mode,emitted_code_data_unwind_relocations_symbols_and_bridges_identical=True,sections=sections))
(O/'proof-final.json').write_text(json.dumps(dict(scope='Post-measurement verifier-only hardening forbids offsetting a certified property slot; generated executable sections, bindings, unwind and bridges unchanged; measured production archives retained',results=rows),indent=2)+'\n');print('VERIFIER-ONLY FINALIZATION: production code/data/unwind/relocations/symbols/bridges byte-identical in both ABIs',flush=True)
