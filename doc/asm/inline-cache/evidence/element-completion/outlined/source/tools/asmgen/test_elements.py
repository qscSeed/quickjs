"""The sparse tail boundary is a closed ABI with original operand owners."""
from dataclasses import replace
import unittest
from elements_ir import describe
from ir import Builder,CompileError,I32,Instruction,verify
from test_own_property import C,NAMES,operations

class ElementsBoundary(unittest.TestCase):
    def test_sparse_entry_rejects_a_second_feedback_decode(self):
        for name in NAMES:
            p=describe(next(s for s in operations() if s.name==name),C)
            value=next(i.result for b in p.blocks for i in b.instructions)
            value=replace(value,type=I32,id=1+max(i.result.id for b in p.blocks for i in b.instructions))
            p.entry.instructions.insert(0,Instruction('feedback_index',value))
            with self.subTest(op=name):
                with self.assertRaisesRegex(CompileError,'feedback operand must be decoded exactly once'):verify(p)

    def test_sparse_entry_cannot_change_stack_effects(self):
        for name in NAMES:
            p=describe(next(s for s in operations() if s.name==name),C)
            p.spec=replace(p.spec,pop=p.spec.pop+1)
            with self.subTest(op=name):
                with self.assertRaisesRegex(CompileError,'undeclared runtime result ABI'):verify(p)

    def test_tail_boundary_cannot_abandon_a_retained_owner(self):
        spec=next(s for s in operations() if s.name=='get_array_el')
        g=Builder(spec);g.emit('feedback_index',I32)
        g.retain(g.operand_value(g.inputs[1]));g.end('elements_start')
        with self.assertRaisesRegex(CompileError,'extended continuation must preserve its receiver'):g.build()

if __name__=='__main__':unittest.main()
