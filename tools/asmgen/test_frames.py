"""Reject frame contracts that would corrupt root saves or child headers."""
import copy
import json
from pathlib import Path
import unittest
from frames import validate

CONTRACT=json.loads(Path(__file__).with_name('contract.json').read_text())


class FrameLayout(unittest.TestCase):
    def test_frame_regions_cannot_overlap(self):
        for name,value in [('JS_ASM_ENTRY_SAVE_BASE',160),
                           ('JS_ASM_ENTRY_FRAME_SIZE',288),
                           ('JS_ASM_ENTRY_TRANSFER',256),
                           ('JS_ASM_CHILD_SF',168)]:
            with self.subTest(name=name):
                contract=copy.deepcopy(CONTRACT);contract['constants'][name]=value
                with self.assertRaises(ValueError):validate(contract)

    def test_state_prefix_has_one_canonical_base(self):
        contract=copy.deepcopy(CONTRACT)
        contract['frame_abi']['state_base']['offset']=16
        with self.assertRaisesRegex(ValueError,'state prefix'):validate(contract)
