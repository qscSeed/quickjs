"""Conjunction proves both conditions; alternatives and missing leaves do not."""
import unittest
from ir import CompileError,I1,c,verify
from test_codegen import CONTRACT,ATOMS,describe,operations
from keyed_ir import describe as keyed

class ProbeConjunctions(unittest.TestCase):
    def test_layout_and_bounds_are_both_required(self):
        for name in ('get_field','get_field2','get_length','put_field','get_array_el','put_array_el'):
            for mutation in ('or','drop_layout','drop_bound','reverse_edge'):
                spec=next(s for s in operations() if s.name==name)
                p=keyed(spec,CONTRACT['constants'],'probe') if name in ('get_array_el','put_array_el') else describe(spec,CONTRACT['constants'],ATOMS.index('length')+1)
                defs={i.result:i for b in p.blocks for i in b.instructions}
                node=next(i for b in p.blocks for i in b.instructions if i.op=='and' and i.result.type==I1 and all((d:=defs.get(v)) and d.op=='compare' for v in i.args) and any(defs[v].attrs['predicate']=='ult' for v in i.args))
                if mutation=='or':node.op='or'
                elif mutation.startswith('drop_'):
                    index=0 if mutation=='drop_layout' else 1
                    args=list(node.args);args[index]=c(True,I1);node.args=tuple(args)
                else:
                    t=next(b.terminator for b in p.blocks if b.terminator.op=='branch' and b.terminator.args[0]==node.result)
                    t.args=(t.args[0],t.args[2],t.args[1])
                with self.subTest(op=name,mutation=mutation):
                    with self.assertRaisesRegex(CompileError,'cached slot requires|site cache requires'):verify(p)

if __name__=='__main__':unittest.main()
