"""Reject forged sparse-array capabilities and metadata reads before a guard."""
import json,re,unittest
from dataclasses import replace
from pathlib import Path
from ir import Builder,CompileError,I1,I32,OBJECT,SLOT,Instruction,c,verify
from operations import operations,describe
ROOT=Path(__file__).resolve().parents[2]
C=json.loads((ROOT/'tools/asmgen/contract.json').read_text())['constants']
LENGTH=re.findall(r'^DEF\((\w+),',(ROOT/'quickjs-atom.h').read_text(),re.M).index('length')+1
NAMES=('get_array_el','get_array_el2','get_array_el3','put_array_el')
def program(name):return describe(next(s for s in operations() if s.name==name),C,LENGTH)
class SparseCapabilities(unittest.TestCase):
    def test_sparse_descriptor_guards_are_mandatory(self):
        for name in NAMES:
            for kind in ('class','fast','key','nonempty','atom','data','writable'):
                if kind=='writable' and name!='put_array_el':continue
                p=program(name);defs={i.result:i for b in p.blocks for i in b.instructions}
                def field(v,f):return v in defs and defs[v].op=='field' and defs[v].attrs['field']==f
                def match(v):
                    i=defs.get(v)
                    if not i or i.op!='compare':return False
                    a,z=i.args
                    if kind=='class':return field(a,'object.class') and z==c(C['JS_ASM_CLASS_ARRAY'],a.type)
                    if kind=='key':return i.attrs['predicate']=='sge' and z==c(0,I32)
                    if kind=='nonempty':return i.attrs['predicate']=='ne' and a in defs and defs[a].op=='phi'
                    if kind=='atom':return field(a,'property.atom')
                    mask=defs.get(a)
                    if not mask or mask.op!='and':return False
                    base,bits=mask.args
                    if kind=='fast':return field(base,'object.flags') and bits.literal==16
                    if kind=='data':return field(base,'property.flags') and i.attrs['predicate']=='eq'
                    return field(base,'property.flags') and i.attrs['predicate']=='ne'
                changed=0
                for b in p.blocks:
                    t=b.terminator
                    if t.op=='branch' and match(t.args[0]):t.args=(c(True,I1),*t.args[1:]);changed+=1
                with self.subTest(op=name,guard=kind):
                    self.assertGreater(changed,0)
                    with self.assertRaises(CompileError):verify(p)
    def test_sparse_slot_rejects_unrelated_index_key_or_receiver(self):
        for name in NAMES:
            for index in (2,3,4):
                p=program(name);i=next(i for b in p.blocks for i in b.instructions if i.op=='array_property_slot')
                args=list(i.args);args[index]=c(0) if index==2 else p.inputs[-1] if index==4 else p.inputs[0];i.args=tuple(args)
                with self.subTest(op=name,arg=index):
                    with self.assertRaises(CompileError):verify(p)
    def test_descriptor_access_cannot_move_before_nonempty_edge(self):
        for name in NAMES:
            p=program(name);defs={i.result:(b,i) for b in p.blocks for i in b.instructions}
            slot=next(i for b in p.blocks for i in b.instructions if i.op=='array_property_slot')
            candidate=defs[slot.args[1]][0]
            loop=next(b for b in p.blocks if b.name.endswith('hash_chain'))
            # Move through flags, leaving atom comparison in the candidate.
            n=next(n for n,i in enumerate(candidate.instructions) if i.op=='field' and i.attrs['field']=='property.flags')+1
            loop.instructions.extend(candidate.instructions[:n]);del candidate.instructions[:n]
            with self.assertRaisesRegex(CompileError,'nonempty hash chain guard'):verify(p)
    def test_checked_slots_cannot_be_offset_after_lookup(self):
        for name in NAMES:
            p=program(name)
            b=next(b for b in p.blocks if any(i.op=='array_property_slot' for i in b.instructions))
            slot=next(i for i in b.instructions if i.op=='array_property_slot')
            old=slot.result
            slot.result=replace(old,id=1+max(i.result.id for block in p.blocks for i in block.instructions))
            b.instructions.insert(b.instructions.index(slot)+1,
                Instruction('address',old,(slot.result,c(1)),dict(scale=16,offset=0),slot.source))
            with self.subTest(op=name):
                with self.assertRaisesRegex(CompileError,'checked sparse property slot|rooted in its receiver'):verify(p)
    def test_indexed_reads_cannot_forge_raw_descriptor_slots(self):
        spec=next(s for s in operations() if s.name=='get_array_el')
        g=Builder(spec);g.emit('feedback_index',I32);bad=g.block('bad');g.guard(g.tag_in(g.inputs[1],{-1}),bad)
        obj=g.pointer(g.inputs[1],OBJECT);pointer=g.load_field('object.values',obj)
        g.finish(g.retain(g.load_value(pointer,g.inputs[1])));g.at(bad).slow()
        with self.assertRaisesRegex(CompileError,'checked sparse property slot'):g.build()
if __name__=='__main__':unittest.main()
