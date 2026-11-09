"""Safety tests for embedding compiler output in the VM's register ABI."""
import unittest
from llvm import audit, extract


class FragmentSafety(unittest.TestCase):
    def test_accept_declared_exit_and_local_control(self):
        audit('Lloop:\n adds w0, w0, w2\n b.vs Lmiss\n cbnz w0, Lloop\n ret\n', ['Lmiss'])

    def test_reject_abi_violations(self):
        for ins in ['stp x29, x30, [sp, #-16]!', 'mov x19, x0', 'ldr x0, [x18]',
                    'fmov d8, x0', 'bl helper', 'blr x9', 'br x9', 'b unknown',
                    '.quad 0', 'svc #0', 'paciasp', 'mov x4, sp']:
            with self.subTest(ins=ins), self.assertRaises(ValueError):
                audit(ins, [])

    def test_only_declared_vm_operand_reads_are_allowed(self):
        audit('ldur d0, [x21, #-32]', [], vm_reads=True)
        audit('ldp x0, x1, [x21, #-16]', [], vm_reads=True)
        with self.assertRaises(ValueError):
            audit('ldur x0, [x21, #-16]', [])
        for ins in ['ldr x21, [x21, #-8]', 'ldp x0, x21, [x21, #-16]',
                    'ldp x0, x1, [x21, #-8]', 'ldur x0, [x21, #16]',
                    'ldr x0, [x21, #-16]!', 'str x0, [x21, #-16]',
                    'sub x21, x21, #16', 'mov x0, x21']:
            with self.subTest(ins=ins), self.assertRaises(ValueError):
                audit(ins, [], vm_reads=True)

    def test_replace_each_return_with_inline_continuation(self):
        source = 'plain_add:\n.cfi_startproc\n.LBB0_0:\n mov x0, x2\n ret\n.LBB0_1:\n ret\n.Lfunc_end0:\n'
        result = extract(source, 'plain_add', '    NEXT', [])
        self.assertEqual(result.count('NEXT'), 2)
        self.assertNotIn('ret', result)
        self.assertIn('Lgen_plain_add_BB0_0:', result)


if __name__ == '__main__':
    unittest.main()
