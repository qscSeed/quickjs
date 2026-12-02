"""A fast packed guard proves publication only under the poison ABI."""
import unittest
from ir import CompileError,verify
from test_codegen import CONTRACT,ATOMS,describe,operations
class EmptyGuard(unittest.TestCase):
    def test_nonzero_layout_cannot_be_omitted_under_a_zero_empty_guard(self):
        from generate import C
        saved=C['JS_ASM_IC_INVALID_FAST_GUARD'];C['JS_ASM_IC_INVALID_FAST_GUARD']=0
        try:
            with self.assertRaisesRegex(CompileError,'cached slot requires'):
                describe(next(s for s in operations() if s.name=='get_field'),CONTRACT['constants'],ATOMS.index('length')+1)
        finally:C['JS_ASM_IC_INVALID_FAST_GUARD']=saved
if __name__=='__main__':unittest.main()
