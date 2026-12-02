"""Compiler checks are exercised by deliberately malformed source programs and
by mutation of real emitted machine code, not replicas of the implementation.
"""
import json
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from operations import Operation,operations,describe
from ir import Builder,CompileError,JSValue,I1,I16,I32,I64,F32,F64,OBJECT,SHAPE,SLOT,FrameRoot,c
from compiler import compile_handlers,tool
from audit import audit_object,normalize
from objectfile import ObjectFile,fix_root_cfi

ROOT=Path(__file__).resolve().parents[2]
CONTRACT=json.loads((ROOT/'tools/asmgen/contract.json').read_text())
ATOMS=re.findall(r'^DEF\((\w+),',(ROOT/'quickjs-atom.h').read_text(),re.M)


class TypedSemantics(unittest.TestCase):
    def test_store_transition_guards_cannot_be_removed(self):
        from ir import verify
        for name in ('put_field','put_array_el'):
            for guard in ('kind','cell','valid','ordinary','extensible'):
                with self.subTest(opcode=name,guard=guard):
                    op=next(s for s in operations() if s.name==name)
                    if name=='put_field':p=describe(op,CONTRACT['constants'],ATOMS.index('length')+1)
                    else:
                        from keyed_ir import describe as keyed_program
                        p=keyed_program(op,CONTRACT['constants'],'probe')
                    defs={i.result:i for b in p.blocks for i in b.instructions}
                    wanted={'kind':'handler.kind','cell':'handler.validity','valid':'cell.valid','ordinary':'object.class','extensible':'object.flags'}[guard]
                    for b in p.blocks:
                        t=b.terminator;test=defs.get(t.args[0]) if t.op=='branch' else None
                        if not test or test.op!='compare':continue
                        if guard=='ordinary' and c(CONTRACT['constants']['JS_ASM_CLASS_OBJECT'],I16) not in test.args:continue
                        values=[defs.get(v) for v in test.args]
                        if guard=='extensible':values=[defs.get(v) for x in values if x and x.op=='and' for v in x.args]
                        if any(x and x.op=='field' and x.attrs['field']==wanted for x in values):
                            t.args=(c(True,I1),*t.args[1:]);break
                    else:self.fail('transition guard missing')
                    with self.assertRaises(CompileError):verify(p)

    def test_transition_slot_requires_actual_success_edges(self):
        from ir import verify
        from transition_ir import describe as transition_program
        for name in ('put_field','put_array_el'):
            for sentinel in (0,1):
                p=transition_program(next(s for s in operations() if s.name==name),CONTRACT['constants'],'result')
                defs={i.result:i for b in p.blocks for i in b.instructions}
                b=next(b for b in p.blocks if b.terminator.op=='branch' and
                       (d:=defs.get(b.terminator.args[0])) and d.op=='compare' and d.args[1]==c(sentinel))
                b.terminator.args=(c(True,I1),*b.terminator.args[1:])
                with self.assertRaisesRegex(CompileError,'non-error and non-decline'):verify(p)
        p=transition_program(next(s for s in operations() if s.name=='put_field'),CONTRACT['constants'],'result')
        slot=next(i for b in p.blocks for i in b.instructions if i.op=='transition_slot');slot.args=(c(16),slot.args[1])
        with self.assertRaisesRegex(CompileError,'allocator result'):verify(p)

    def test_transition_atom_read_has_an_exact_readonly_pc_permission(self):
        from transition_ir import describe as transition_program
        from backend import LLVMModule
        from audit import feedback_operand_bank
        p=transition_program(next(s for s in operations() if s.name=='put_field'),CONTRACT['constants'],'fallback')
        module=LLVMModule(CONTRACT,'arm64-apple-macosx',False)
        from backend import Function
        f=Function(module,p,False);f.lower();manifest=f.manifest()
        self.assertEqual(feedback_operand_bank(manifest)['root_offset'],-8)
        manifest['phase']='result'
        with self.assertRaisesRegex(ValueError,'named fallback'):feedback_operand_bank(manifest)

    def test_keyed_hits_require_exact_key_and_nonzero_normalization(self):
        from keyed_ir import describe as keyed_program
        from ir import verify
        for name in ('get_array_el','get_array_el2','get_array_el3','put_array_el'):
            for guard in ('key','nonzero'):
                with self.subTest(opcode=name,guard=guard):
                    p=keyed_program(next(s for s in operations() if s.name==name),CONTRACT['constants'],'probe')
                    defs={i.result:i for b in p.blocks for i in b.instructions}
                    for b in p.blocks:
                        t=b.terminator;test=defs.get(t.args[0]) if t.op=='branch' else None
                        if not test or test.op!='compare':continue
                        if guard=='key':
                            match=any((i:=defs.get(v)) and i.op=='field' and i.attrs['field']=='handler.key' for v in test.args)
                        else:
                            match=test.attrs['predicate']=='ne' and any((i:=defs.get(v)) and i.op=='normalized_atom' for v in test.args)
                        if match:t.args=(c(True,I1),*t.args[1:]);break
                    else:self.fail('keyed guard missing')
                    with self.assertRaisesRegex(CompileError,'keyed cache requires'):verify(p)

    def test_keyed_phases_reject_unrelated_key_or_incoming_state(self):
        from keyed_ir import describe as keyed_program
        from ir import verify
        for phase,opcode in (('hash','key_hash'),('lookup','key_lookup'),('compare','key_compare'),('probe','normalized_atom')):
            with self.subTest(phase=phase):
                p=keyed_program(next(s for s in operations() if s.name=='get_array_el'),CONTRACT['constants'],phase)
                node=next(i for b in p.blocks for i in b.instructions if i.op==opcode)
                node.args=(p.inputs[1],*node.args[1:])
                with self.assertRaisesRegex(CompileError,'original'):verify(p)
        p=keyed_program(next(s for s in operations() if s.name=='get_array_el'),CONTRACT['constants'],'lookup')
        node=next(i for b in p.blocks for i in b.instructions if i.op=='key_lookup')
        node.args=(node.args[0],c(1,I32))
        with self.assertRaisesRegex(CompileError,'incoming hash'):verify(p)

    def test_keyed_read_must_retain_its_result(self):
        from keyed_ir import describe as keyed_program
        from ir import verify
        p=keyed_program(next(s for s in operations() if s.name=='get_array_el'),CONTRACT['constants'],'probe')
        for b in p.blocks:
            if b.terminator.op!='keyed_result':continue
            retain=next(i for i in b.instructions if i.op=='retain')
            b.terminator.args=(retain.args[0],);break
        else:self.fail('keyed result missing')
        with self.assertRaisesRegex(CompileError,'retained result'):verify(p)

    def test_cache_slot_rejects_removed_layout_class_or_kind_guards(self):
        from ir import verify
        for field in ('handler.shape','handler.guard'):
            with self.subTest(field=field):
                program=describe(next(s for s in operations() if s.name=='get_field'),CONTRACT['constants'],ATOMS.index('length')+1)
                definitions={i.result:i for b in program.blocks for i in b.instructions}
                for block in program.blocks:
                    t=block.terminator
                    if t.op!='branch':continue
                    compare=definitions.get(t.args[0])
                    if not compare or compare.op!='compare':continue
                    if any((d:=definitions.get(v)) and d.op=='field' and d.attrs['field']==field for v in compare.args):
                        t.args=(c(True,I1),*t.args[1:]);break
                else:self.fail('cache guard was not generated')
                with self.assertRaisesRegex(CompileError,'cached slot requires'):
                    verify(program)

    def test_feedback_bound_cannot_be_reversed(self):
        from ir import verify
        p=describe(next(s for s in operations() if s.name=='get_field'),CONTRACT['constants'],ATOMS.index('length')+1)
        defs={i.result:i for b in p.blocks for i in b.instructions}
        for b in p.blocks:
            t=b.terminator;condition=defs.get(t.args[0]) if t.op=='branch' else None
            if condition and condition.op=='compare' and condition.attrs['predicate']=='ult' and (value:=defs.get(condition.args[0])) and value.op=='feedback_index':
                condition.args=tuple(reversed(condition.args));break
        else:self.fail('feedback guard not found')
        with self.assertRaisesRegex(CompileError,'site cache requires'):verify(p)

    def test_feedback_index_must_follow_operand_decode(self):
        from ir import verify
        program=describe(next(s for s in operations() if s.name=='get_field'),CONTRACT['constants'],ATOMS.index('length')+1)
        block=next(b for b in program.blocks if any(i.op=='feedback_index' for i in b.instructions))
        snapshot=next(i for i in block.instructions if i.op=='feedback_index');block.instructions.remove(snapshot)
        program.entry.instructions.insert(0,snapshot)
        with self.assertRaisesRegex(CompileError,'feedback index must follow'):
            verify(program)

    def test_feedback_slot_requires_decoded_index_stride_and_bounds(self):
        from ir import verify,FEEDBACK,FEEDBACK_SLOT
        for mutation in ('bounds','index','stride','base'):
            with self.subTest(mutation=mutation):
                p=describe(next(o for o in operations() if o.name=='get_field'),CONTRACT['constants'],ATOMS.index('length')+1)
                d={i.result:i for b in p.blocks for i in b.instructions}
                if mutation=='bounds':
                    for b in p.blocks:
                        t=b.terminator;check=d.get(t.args[0]) if t.op=='branch' else None
                        if check and check.op=='compare' and check.attrs['predicate']=='ult' and d.get(check.args[1]) and d[check.args[1]].op=='field' and d[check.args[1]].attrs['field']=='feedback.count':
                            t.args=(c(True,I1),*t.args[1:]);break
                else:
                    slot=next(i for b in p.blocks for i in b.instructions if i.op=='address' and i.result.type==FEEDBACK_SLOT)
                    if mutation=='index':slot.args=(slot.args[0],c(0))
                    if mutation=='stride':slot.attrs['scale']=32
                    if mutation=='base':slot.attrs['offset']+=8
                with self.assertRaisesRegex(CompileError,'site (cache|handler) requires'):verify(p)

    def test_feedback_decoder_cannot_be_removed(self):
        from ir import verify
        p=describe(next(o for o in operations() if o.name=='get_array_el'),CONTRACT['constants'],ATOMS.index('length')+1)
        p.entry.instructions=[i for i in p.entry.instructions if i.op!='feedback_index']
        with self.assertRaisesRegex(CompileError,'feedback operand must be decoded exactly once'):verify(p)

    def test_cached_tag_cannot_substitute_class_or_handler_kind(self):
        from ir import verify
        for substitute in ('class','kind'):
            with self.subTest(substitute=substitute):
                program=describe(next(s for s in operations() if s.name=='get_field'),CONTRACT['constants'],ATOMS.index('length')+1)
                definitions={i.result:i for b in program.blocks for i in b.instructions}
                check=next(i for b in program.blocks for i in b.instructions if i.op=='compare' and
                           any((d:=definitions.get(v)) and d.op=='field' and d.attrs['field']=='handler.guard' for v in i.args))
                tag=definitions[check.args[1]]
                if substitute=='kind':tag.args=(tag.args[0],c(1<<16,I32))
                else:definitions[tag.args[0]].args=(c(0,I16),)
                with self.assertRaisesRegex(CompileError,'cached slot requires'):
                    verify(program)

    def ic_continuation(self,name='get_field'):
        from native_ir import property_programs
        from field_getters import programs as getters
        from feedback_ir import programs
        op=next(o for o in operations() if o.name==name)
        property_programs(op,CONTRACT['constants'],ATOMS.index('length')+1)
        if op.family=='indexed':
            from keyed_ir import programs as keyed_programs
            keyed_programs(op,CONTRACT['constants'])
        getters(op,CONTRACT['constants'])
        return programs(op,CONTRACT['constants'])[0]

    def test_weak_ic_holder_rejects_missing_or_forged_validity_guards(self):
        from ir import verify
        from native_ir import P
        C=CONTRACT['constants']
        for name in ('get_field','get_field2','get_length','get_array_el','get_array_el2','get_array_el3'):
            template=self.ic_continuation(name)
            holders=[i for b in template.blocks for i in b.instructions if i.op=='native_ic_holder']
            for n in range(len(holders)):
                for check in ('nonnull','valid'):
                    with self.subTest(opcode=name,holder=n,guard=check):
                        p=self.ic_continuation(name)
                        cell=[i for b in p.blocks for i in b.instructions if i.op=='native_ic_holder'][n].args[0]
                        d={i.result:i for b in p.blocks for i in b.instructions}
                        def validity(v):
                            load=d.get(v);address=d.get(load.args[0]) if load and load.op=='load' else None
                            return bool(address and address.op=='address' and address.args[0]==cell and
                                        address.attrs['offset']==C['JS_ASM_IC_CELL_VALID'])
                        for b in p.blocks:
                            t=b.terminator
                            if t.op!='branch':continue
                            i=d.get(t.args[0])
                            if not i or i.op!='compare':continue
                            target=(i.attrs['predicate']=='ne' and i.args==(cell,c(0,P))) if check=='nonnull' else (
                                i.attrs['predicate']=='eq' and i.args[1]==c(1,I32) and validity(i.args[0]))
                            if target:t.args=(c(True,I1),*t.args[1:]);break
                        else:self.fail('validity guard was not generated')
                        with self.assertRaisesRegex(CompileError,'nonnull and live validity guards'):verify(p)

    def test_weak_ic_holder_cannot_use_a_forged_cell(self):
        from ir import verify
        from native_ir import P
        p=self.ic_continuation()
        i=next(i for b in p.blocks for i in b.instructions if i.op=='native_ic_holder')
        i.args=(c(0,P),)
        with self.assertRaisesRegex(CompileError,'guarded feedback handler'):verify(p)

    def test_ic_special_handoff_cannot_drop_receiver_class_guard(self):
        from ir import verify
        p=describe(next(s for s in operations() if s.name=='get_field'),CONTRACT['constants'],ATOMS.index('length')+1)
        d={i.result:i for b in p.blocks for i in b.instructions}
        for b in p.blocks:
            t=b.terminator
            i=d.get(t.args[0]) if t.op=='branch' else None
            if i and i.op=='compare' and any((x:=d.get(v)) and x.op=='field' and x.attrs['field']=='handler.class' for v in i.args):
                t.args=(c(True,I1),*t.args[1:]);break
        else:self.fail('special receiver class guard was not generated')
        with self.assertRaisesRegex(CompileError,'cached slot requires'):verify(p)

    def test_ic_special_and_cold_exits_preserve_the_decoded_atom(self):
        from ir import verify
        p=describe(next(s for s in operations() if s.name=='get_field'),CONTRACT['constants'],ATOMS.index('length')+1)
        t=next(b.terminator for b in p.blocks if b.terminator.op=='ic_special')
        t.args=(t.args[0],c(0,I32),t.args[2])
        with self.assertRaisesRegex(CompileError,'original decoded atom'):verify(p)
        for exit in ('native_ic_miss','native_ic_fallback'):
            p=self.ic_continuation();t=next(b.terminator for b in p.blocks if b.terminator.op==exit)
            t.args=(c(0,I32),)
            with self.assertRaisesRegex(CompileError,'original atom'):verify(p)

    def test_ic_entry_rejects_an_unguarded_native_jump(self):
        from native_ir import N,ROLES
        self.ic_continuation()
        p=N('property_result_get_field',CONTRACT['constants'])
        role='property_ic_get_field'
        p.jump_native(role,*(c(0,t) for t in ROLES[role][1]))
        with self.assertRaisesRegex(CompileError,'IC entry requires a guarded stack-handler handoff'):
            p.build()

    def test_shared_cache_requires_original_key_and_nonnull_cache(self):
        from ir import verify,MEGA_CACHE
        for target in ('key','nonnull'):
            with self.subTest(target=target):
                p=describe(next(s for s in operations() if s.name=='get_field'),CONTRACT['constants'],ATOMS.index('length')+1)
                d={i.result:i for b in p.blocks for i in b.instructions}
                for b in p.blocks:
                    t=b.terminator;i=d.get(t.args[0]) if t.op=='branch' else None
                    if not i or i.op!='compare':continue
                    match=any((a:=d.get(v)) and a.op=='field' and a.attrs['field']=='handler.key' for v in i.args) if target=='key' else (i.args[0].type==MEGA_CACHE and i.attrs['predicate']=='ne')
                    if match:t.args=(c(True,I1),*t.args[1:]);break
                else:self.fail('shared cache guard was not generated')
                with self.assertRaisesRegex(CompileError,'key and cache-liveness guards'):verify(p)

    def test_shared_cache_index_and_namespace_are_bounded(self):
        from ir import verify,MEGA_CACHE
        for target in ('index','namespace'):
            with self.subTest(target=target):
                p=describe(next(s for s in operations() if s.name=='get_field'),CONTRACT['constants'],ATOMS.index('length')+1)
                d={i.result:i for b in p.blocks for i in b.instructions}
                a=next(i for b in p.blocks for i in b.instructions if i.op=='address' and i.args[0].type==MEGA_CACHE)
                if target=='index':a.args=(a.args[0],c(1<<30))
                else:a.attrs['offset']=CONTRACT['constants']['JS_ASM_MEGA_STORE_PRIMARY']
                with self.assertRaisesRegex(CompileError,'bounded index and correct load/store namespace'):verify(p)

    def test_accessor_cannot_use_a_fabricated_descriptor(self):
        b=Builder(Operation('get_field','field',1));b.emit('atom',I32);b.emit('feedback_index',I32)
        b.end('field_accessor',c(16<<26,I32),c(0,SLOT))
        with self.assertRaisesRegex(CompileError,'selected descriptor'):b.build()

    def test_getter_poll_state_is_above_its_saved_ABI_lanes(self):
        from frames import policy
        self.assertEqual(policy('frame_poll_result_getter'),(64,'current'))

    def test_getter_call_cannot_add_arguments(self):
        from field_getters import programs
        from ir import verify
        op=next(o for o in operations() if o.name=='get_field')
        from native_ir import property_programs
        property_programs(op,CONTRACT['constants'],ATOMS.index('length')+1)
        p=next(p for p in programs(op,CONTRACT['constants']) if any(b.terminator.op=='native_getter_invoke' for b in p.blocks))
        t=next(b.terminator for b in p.blocks if b.terminator.op=='native_getter_invoke')
        t.args=(*t.args[:4],c(1,I32),t.args[5])
        with self.assertRaisesRegex(CompileError,'zero-argument accessor'):verify(p)

    def test_intrinsic_length_identity_is_not_a_general_symbol_escape(self):
        b=Builder(Operation('get_field','field',1));b.emit('atom',I32);b.emit('feedback_index',I32)
        b.emit('typed_array_length_code',I64);b.slow()
        with self.assertRaisesRegex(CompileError,'identity requires a length handler'):b.build()

    def test_extended_field_atom_requires_its_continuation_ABI(self):
        b=Builder(Operation('get_field','field',1));b.emit('atom',I32);b.emit('feedback_index',I32);b.emit('field_atom',I32);b.slow()
        with self.assertRaisesRegex(CompileError,'declared extended continuation'):b.build()

    def test_extended_field_handoff_cannot_change_the_decoded_atom(self):
        from ir import verify
        program=describe(next(s for s in operations() if s.name=='get_field'),CONTRACT['constants'],ATOMS.index('length')+1)
        term=next(b.terminator for b in program.blocks if b.terminator.op=='field_extended')
        term.args=(c(0,I32),)
        with self.assertRaisesRegex(CompileError,'original decoded atom'):verify(program)

    def test_realm_prototype_read_is_not_a_general_register_escape(self):
        b=Builder(Operation('test','numeric',1));b.realm_string_prototype();b.slow()
        with self.assertRaisesRegex(CompileError,'realm prototype read requires'):
            b.build()

    def test_realm_borrow_requires_a_declared_prototype_read(self):
        b=Builder(Operation('get_field','field',1));b.emit('atom',I32);b.emit('feedback_index',I32);b.borrow_roots.add('frame.realm');b.slow()
        with self.assertRaisesRegex(CompileError,'invalid frame borrow roots'):
            b.build()

    def test_fusion_cannot_use_an_unrelated_opcode_ABI(self):
        from captured_branch import describe
        with self.assertRaisesRegex(CompileError,'fusion ABI'):
            describe(next(op for op in operations() if op.name=='get_loc0'))

    def test_fusion_guards_and_signed_target_cannot_be_bypassed(self):
        from captured_branch import describe,original
        from ir import verify
        for mutation in ('window','first_edge','second_edge','captured_tag','target','cached_tag'):
            with self.subTest(mutation=mutation):
                program=describe(original('get_var_ref0'))
                probes=[i for b in program.blocks for i in b.instructions if i.op=='fusion_peek']
                if mutation=='window':probes[1].attrs['offset']=9
                elif mutation in ('first_edge','second_edge'):
                    probe=probes[int(mutation=='second_edge')]
                    condition=next(i for b in program.blocks for i in b.instructions if i.op=='compare' and i.args[0]==probe.result)
                    branch=next(b.terminator for b in program.blocks if b.terminator.op=='branch' and b.terminator.args[0]==condition.result)
                    branch.args=(branch.args[0],branch.args[1],branch.args[1])
                elif mutation=='captured_tag':
                    tag=next(i.result for b in program.blocks for i in b.instructions if i.op=='load_tag')
                    condition=next(i for b in program.blocks for i in b.instructions if i.op=='compare' and i.args[0]==tag)
                    condition.args=(tag,c(8))
                elif mutation=='target':
                    term=next(b.terminator for b in program.blocks if b.terminator.op=='fusion_branch' and not b.terminator.attrs['taken'])
                    term.args=(c(99),term.args[1])
                else:
                    tag=next(i for b in program.blocks for i in b.instructions if i.op=='tag_in')
                    tag.attrs['tags']=frozenset([0,8])
                with self.assertRaises(CompileError):verify(program)

    def numeric(self):return Builder(Operation('test','numeric',1))
    def field(self):return Builder(Operation('test','ownership',1))

    def test_stack_duplicate_requires_a_distinct_retained_owner(self):
        b=Builder(Operation('test','shuffle',1,push_count=2,stack_map=(0,0)))
        b.end('stack_commit',b.move_operand(b.inputs[0]),b.move_operand(b.inputs[0]))
        with self.assertRaisesRegex(CompileError,'distinct retained copy'):b.build()

    def test_stack_output_cannot_substitute_a_different_input(self):
        b=Builder(Operation('test','shuffle',2,push_count=2,stack_map=(1,0)))
        b.end('stack_commit',b.move_operand(b.inputs[0]),b.move_operand(b.inputs[1]))
        with self.assertRaisesRegex(CompileError,'declared input owner'):b.build()

    def test_stack_commit_cannot_leak_an_extra_retained_copy(self):
        b=Builder(Operation('test','shuffle',1,push_count=1,stack_map=(0,)))
        b.retain(b.operand_value(b.inputs[0]))
        b.end('stack_commit',b.move_operand(b.inputs[0]))
        with self.assertRaisesRegex(CompileError,'leaks or loses an owner'):b.build()

    def test_runtime_result_cannot_be_read_at_an_ordinary_entry(self):
        b=Builder(Operation('test','producer',0));b.finish(b.emit('runtime_result',I32))
        with self.assertRaisesRegex(CompileError,'declared continuation ABI'):b.build()

    def test_runtime_continuation_requires_a_declared_service(self):
        b=Builder(Operation('test','producer',0),entry_abi='int_result');b.finish(c(0,I32))
        with self.assertRaisesRegex(CompileError,'undeclared runtime result ABI'):b.build()

    def test_object_classification_service_rejects_unchecked_primitives(self):
        b=Builder(Operation('test','predicate',1,service='typeof_object'));b.slow()
        with self.assertRaisesRegex(CompileError,'object tag guard'):b.build()

    def test_return_cannot_substitute_a_borrowed_frame_value(self):
        b=Builder(Operation('return','return',1,push_count=0,bank='locals'))
        slot=b.frame_slot('locals',c(0))
        b.end('return',b.load_value(slot,FrameRoot('locals')))
        with self.assertRaisesRegex(CompileError,'original result owner'):b.build()

    def test_clear_cannot_install_an_arbitrary_value(self):
        b=Builder(Operation('set_loc_uninitialized','clear_frame',0,push_count=0,bank='locals'))
        b.write_frame(b.frame_slot('locals',c(0)),b.immediate(c(0),3))
        with self.assertRaisesRegex(CompileError,'uninitialized immediate'):b.build()

    def test_C_value_result_must_be_checked_before_stack_publication(self):
        from runtime_ir import runtime_value
        b=Builder(next(s for s in operations() if s.name=='object'),entry_abi='service_value')
        b.finish(runtime_value(b))
        with self.assertRaisesRegex(CompileError,'checked before commit'):b.build()

    def test_C_value_result_cannot_forge_its_payload_lane(self):
        from runtime_ir import runtime_value
        b=Builder(next(s for s in operations() if s.name=='object'),entry_abi='service_value')
        good=runtime_value(b);bad=JSValue(c(0),good.tag,'runtime','service.result')
        error=b.block('error');b.guard(b.emit('runtime_ok',I1),error);b.finish(bad);b.at(error).end('raise')
        with self.assertRaisesRegex(CompileError,'lanes must originate'):b.build()

    def test_service_arguments_require_the_declared_types(self):
        b=Builder(next(s for s in operations() if s.name=='object'))
        b.end('service',c(0))
        with self.assertRaisesRegex(CompileError,'undeclared C semantic service'):b.build()

    def test_suspend_cannot_substitute_a_different_resume_marker(self):
        b=Builder(next(s for s in operations() if s.name=='yield'))
        b.end('suspend',b.immediate(c(2),0))
        with self.assertRaisesRegex(CompileError,'suspension protocol'):b.build()

    def test_completed_C_service_cannot_reload_a_consumed_input(self):
        from service_plans import describe_plan
        from ir import verify
        spec=next(s for s in operations() if s.name=='put_private_field')
        program=describe_plan(spec,True,1)
        # The first C destructor has already consumed receiver slot 2.
        from ir import Instruction,Value
        v=Value(I64,10000,scope=object())
        program.entry.instructions.insert(0,Instruction('operand',v,(program.inputs[2],),{'kind':'bits'},('',1)))
        with self.assertRaisesRegex(CompileError,'read after ownership transfer'):verify(program)

    def test_native_call_requires_the_bytecode_guard(self):
        from invocation import describe_invocation
        from ir import verify
        program=describe_invocation(next(s for s in operations() if s.name=='call0'), CONTRACT['constants'])
        fast=next(b for b in program.blocks if b.name=='native_frame')
        fast.terminator.attrs['proof']=c(True,I1)
        with self.assertRaisesRegex(CompileError,'requires its function guard'):verify(program)

    def test_registered_call_rejects_an_invented_entry(self):
        from invocation import describe_invocation
        from ir import I8, verify
        program = describe_invocation(next(op for op in operations() if op.name == 'call1'), CONTRACT['constants'])
        term = next(b.terminator for b in program.blocks if b.name == 'IR_builtin')
        term.args = (*term.args[:4], c(1, I64))
        with self.assertRaisesRegex(CompileError, 'registered entry'):
            verify(program)

    def test_ir_entry_requires_the_ir_class_true_edge(self):
        from invocation import describe_invocation
        from ir import verify
        program = describe_invocation(next(op for op in operations() if op.name == 'call1'), CONTRACT['constants'])
        native = next(b for b in program.blocks if b.name == 'IR_builtin')
        entry = next(i for i in native.instructions if i.op == 'call_entry')
        entry.args = (entry.args[0], c(True, I1))
        with self.assertRaisesRegex(CompileError, 'IR builtin class guard'):
            verify(program)

    def test_shared_builtin_cannot_return_to_the_fallback_link(self):
        from builtin_ir import describe_builtin, sqrt
        from ir import verify
        program = describe_builtin('SQRT', 1, sqrt, CONTRACT['constants'])
        exits = {b.terminator.op: b.terminator for b in program.blocks}
        result = exits['native_builtin_result']
        result.args = (exits['native_builtin_fallback'].args[0], *result.args[1:])
        with self.assertRaisesRegex(CompileError, 'caller-supplied continuation'):
            verify(program)

    def test_static_builtin_slow_exit_preserves_the_original_function(self):
        from builtin_ir import describe_builtin, sqrt
        from ir import verify
        program = describe_builtin('SQRT', 1, sqrt, CONTRACT['constants'])
        term = next(b.terminator for b in program.blocks if b.terminator.op == 'native_builtin_fallback')
        term.args = (c(0), *term.args[1:])
        with self.assertRaisesRegex(CompileError, 'original call operands'):
            verify(program)

    def test_native_parameter_must_match_declared_lane(self):
        from native_ir import N,define
        define('test_lane','call',(I32,))
        p=N('test_lane',CONTRACT['constants']);p.param(0,I64);p.raise_()
        with self.assertRaisesRegex(CompileError,'differs from its ABI lane'):p.build()

    def test_array_growth_must_preserve_the_rooted_argument_span(self):
        from builtin_ir import describe_builtin, push
        from native_ir import P
        from ir import verify
        program = describe_builtin('PUSH', 1, push, CONTRACT['constants'])
        term = next(b.terminator for b in program.blocks if b.terminator.op == 'native_builtin_push_grow')
        term.args = (*term.args[:4], c(0, P), term.args[5])
        with self.assertRaisesRegex(CompileError, 'original call operands'):
            verify(program)

    def test_grown_array_must_return_through_the_saved_result_link(self):
        from builtin_ir import programs
        from ir import verify
        program = next(p for p in programs(CONTRACT['constants']) if p.spec.service == 'builtin_push_after_grow')
        term = next(b.terminator for b in program.blocks if b.terminator.op == 'native_builtin_result')
        term.args = (c(0), *term.args[1:])
        with self.assertRaisesRegex(CompileError, 'caller-supplied continuation'):
            verify(program)

    def test_native_C_service_rejects_wrong_arguments(self):
        from native_ir import N,define
        define('test_service','call')
        p=N('test_service',CONTRACT['constants']);p.service('destroy',(c(0,I32),c(0)),'test_service')
        with self.assertRaisesRegex(CompileError,'C service signature'):p.build()

    def test_native_tick_cannot_use_an_arbitrary_pointer(self):
        from native_ir import N,define,P
        define('flow_destroyed_test','if_true8')
        p=N('flow_destroyed_test',CONTRACT['constants']);p.emit('native_interrupt_tick',I1,c(0,P));p.raise_()
        with self.assertRaisesRegex(CompileError,'declared caller context'):p.build()

    def test_native_jump_rejects_wrong_continuation_lanes(self):
        from native_ir import N,define
        define('test_jump','call');define('test_target','call',(I32,))
        p=N('test_jump',CONTRACT['constants']);p.jump_native('test_target',c(0))
        with self.assertRaisesRegex(CompileError,'jump ABI mismatch'):p.build()

    def test_frame_fallback_cannot_swap_original_arguments(self):
        from native_entry import programs
        from ir import verify
        p=next(p for p in programs(CONTRACT['constants']) if p.spec.service=='frame_enter_call')
        t=next(b.terminator for b in p.blocks if b.terminator.op=='native_frame_slow')
        args=list(t.args);args[1],args[3]=args[3],args[1];t.args=tuple(args)
        with self.assertRaisesRegex(CompileError,'original ABI lanes'):verify(p)

    def test_native_frame_restore_requires_cleanup_role(self):
        from native_ir import N,define,P
        define('test_restore','return')
        p=N('test_restore',CONTRACT['constants'])
        p.end('native_frame_return',c(0),c(0),*[c(0,P)]*7,c(0))
        with self.assertRaisesRegex(CompileError,'completed cleanup'):p.build()

    def test_generic_release_cannot_assume_a_live_callee(self):
        from native_ir import N,define
        define('test_generic_release','call')
        p=N('test_generic_release',CONTRACT['constants'])
        p.dec((c(0),c(-1)),live_callee=True);p.raise_()
        with self.assertRaisesRegex(CompileError,'requires a live compact callee'):p.build()

    def test_binding_index_cannot_escape_its_declared_result_phase(self):
        from bindings_ir import describe_binding
        from ir import verify
        spec=next(s for s in operations() if s.name=='put_var')
        program=describe_binding(spec,'has')
        instruction=next(i for b in program.blocks for i in b.instructions if i.op=='binding_index')
        program.phase='set'
        with self.assertRaisesRegex(CompileError,'index is not live'):verify(program)

    def test_conversion_identity_requires_a_dominating_tag_guard(self):
        b=Builder(next(s for s in operations() if s.name=='to_object'))
        b.end('identity')
        with self.assertRaisesRegex(CompileError,'already-converted tag proof'):b.build()

    def test_ignored_prototype_requires_an_inapplicable_type(self):
        b=Builder(next(s for s in operations() if s.name=='set_proto'))
        b.end('skip_service',c(0,I32))
        with self.assertRaisesRegex(CompileError,'inapplicable value proof'):b.build()

    def test_throw_cannot_transfer_a_copy_and_leak_the_original(self):
        b=Builder(next(s for s in operations() if s.name=='throw'))
        copy=b.retain(b.operand_value(b.inputs[0]));b.end('throw_value',copy)
        with self.assertRaisesRegex(CompileError,'original exception owner'):b.build()

    def test_borrowed_environment_result_cannot_be_forged_as_owned(self):
        from environment_ir import BORROWS,result_lanes
        b=Builder(next(s for s in operations() if s.name=='push_this'),entry_abi='environment_borrow');b.phase='global'
        b.borrow_roots.add(FrameRoot(BORROWS['global']).owner)
        b.finish(JSValue(*result_lanes(b),'runtime','service.result'))
        with self.assertRaisesRegex(CompileError,'value-result entry ABI'):b.build()

    def test_atom_conversion_error_requires_a_null_handle_proof(self):
        b=Builder(next(s for s in operations() if s.name=='delete'),entry_abi='atom_result');b.phase='atom'
        b.emit('atom_result',I32);b.end('atom_raise')
        with self.assertRaisesRegex(CompileError,'null handle'):b.build()

    def test_atom_release_cannot_substitute_another_integer_handle(self):
        from atom_ir import describe_atom
        from ir import verify
        program=describe_atom(next(s for s in operations() if s.name=='in'),'property')
        term=program.entry.terminator;term.args=(c(1,I32),term.args[1])
        with self.assertRaisesRegex(CompileError,'different resource'):verify(program)

    def test_heap_store_destination_must_belong_to_receiver(self):
        from heap_ir import describe_heap
        from ir import verify,SLOT
        spec=next(op for op in operations() if op.name=='put_field')
        program=describe_heap(spec,CONTRACT['constants'])
        store=next(i for b in program.blocks for i in b.instructions if i.op=='heap_replace')
        store.args=(c(0,SLOT),*store.args[1:])
        with self.assertRaisesRegex(CompileError,'destination must be rooted'):verify(program)

    def test_existing_array_element_cannot_discard_its_replaced_owner(self):
        from heap_ir import describe_heap
        from ir import verify
        spec=next(op for op in operations() if op.name=='put_array_el')
        program=describe_heap(spec,CONTRACT['constants'])
        store=next(i for b in program.blocks for i in b.instructions if i.op=='heap_replace' and not i.attrs['initialize'])
        store.attrs['initialize']=True
        with self.assertRaisesRegex(CompileError,'guarded append'):verify(program)

    def typed_store(self,kind='FLOAT64'):
        from heap_ir import describe_heap
        program=describe_heap(next(op for op in operations() if op.name=='put_array_el'),CONTRACT['constants'])
        store=next(i for b in program.blocks for i in b.instructions if i.op=='typed_store' and i.attrs['kind']==kind)
        return program,store

    def test_typed_store_cannot_change_element_width_or_index(self):
        from ir import verify
        for mutation in ('width','index','offset','pointer'):
            with self.subTest(mutation=mutation):
                program,store=self.typed_store()
                address=next(i for b in program.blocks for i in b.instructions if i.result==store.args[0])
                if mutation=='width':address.attrs['scale']=1
                if mutation=='index':address.args=(address.args[0],c(0))
                if mutation=='offset':address.attrs['offset']=8
                if mutation=='pointer':
                    from ir import BYTES
                    store.args=(c(0,BYTES),*store.args[1:])
                with self.assertRaisesRegex(CompileError,'typed store address requires'):verify(program)

    def test_typed_store_requires_exact_class_and_unsigned_bounds(self):
        from ir import verify
        for mutation in ('class','signed_bounds','class_false_edge','bounds_false_edge'):
            with self.subTest(mutation=mutation):
                program,store=self.typed_store()
                if mutation.startswith('class'):
                    condition=next(i for b in program.blocks for i in b.instructions if i.op=='compare' and
                                   i.attrs['predicate']=='eq' and i.args[1].constant and
                                   i.args[1].literal==CONTRACT['constants']['JS_ASM_CLASS_FLOAT64_ARRAY'])
                else:
                    # There are two array bounds tests: select the typed one by
                    # its key SSA identity (the store address uses that key).
                    address=next(i for b in program.blocks for i in b.instructions if i.result==store.args[0])
                    wide=next(i for b in program.blocks for i in b.instructions if i.result==address.args[1])
                    condition=next(i for b in program.blocks for i in b.instructions if i.op=='compare' and
                                   i.attrs['predicate']=='ult' and i.args[0]==wide.args[0])
                if mutation=='class':condition.args=(condition.args[0],c(31,I16))
                elif mutation=='signed_bounds':condition.attrs['predicate']='slt'
                else:
                    branch=next(b.terminator for b in program.blocks if b.terminator.op=='branch' and b.terminator.args[0]==condition.result)
                    branch.args=(branch.args[0],branch.args[1],branch.args[1])
                with self.assertRaisesRegex(CompileError,'exact class and unsigned bounds guard edges'):verify(program)

    def test_typed_store_scalar_type_and_owner_are_checked(self):
        from ir import verify
        for mutation in ('scalar','owner'):
            program,store=self.typed_store()
            if mutation=='scalar':store.args=(*store.args[:3],c(0,I32))
            else:store.args=(store.args[0],store.args[1],program.inputs[1],store.args[3])
            with self.assertRaisesRegex(CompileError,'input value, receiver and element type'):verify(program)

    def test_typed_completion_cannot_skip_the_store(self):
        from ir import verify
        program,store=self.typed_store()
        block=next(b for b in program.blocks if store in b.instructions)
        block.terminator.args=(c(True,I1),)
        with self.assertRaisesRegex(CompileError,'committed primitive store'):verify(program)

    def test_typed_store_cannot_read_or_transfer_its_consumed_operands_again(self):
        from ir import verify
        program,store=self.typed_store()
        block=next(b for b in program.blocks if store in b.instructions)
        slow=next(b for b in program.blocks if b.name=='property_service')
        block.terminator=type(block.terminator)('jump',(slow,),{},block.terminator.source)
        with self.assertRaisesRegex(CompileError,'ownership|consumed|live input'):verify(program)

    def test_float_truncation_cannot_accept_an_integer(self):
        b=self.numeric();b.finish(b.cast('fptrunc',c(0,I32),F32))
        with self.assertRaisesRegex(CompileError,'double to float'):b.build()

    def test_append_cannot_initialize_an_unrelated_existing_slot(self):
        from heap_ir import describe_heap
        from ir import verify
        spec=next(op for op in operations() if op.name=='put_array_el')
        program=describe_heap(spec,CONTRACT['constants'])
        store=next(i for b in program.blocks for i in b.instructions if i.op=='heap_replace' and i.attrs['initialize'])
        address=next(i for b in program.blocks for i in b.instructions if i.result==store.args[0])
        address.args=(address.args[0],c(0))
        with self.assertRaisesRegex(CompileError,'guarded append'):verify(program)

    def test_array_length_store_requires_a_previous_integer_guard(self):
        from heap_ir import describe_heap
        from ir import verify
        spec=next(op for op in operations() if op.name=='put_array_el')
        program=describe_heap(spec,CONTRACT['constants'])
        store=next(i for b in program.blocks for i in b.instructions if i.op=='array_length_store')
        tag=store.args[3]
        guard=next(i for b in program.blocks for i in b.instructions if i.op=='compare' and i.attrs['predicate']=='eq' and i.args[0]==tag)
        guard.args=(tag,c(8))
        with self.assertRaisesRegex(CompileError,'previous value is an integer'):verify(program)

    def test_fresh_array_proof_rejects_a_false_edge_into_the_success_block(self):
        from heap_ir import describe_heap
        from ir import verify
        program=describe_heap(next(op for op in operations() if op.name=='put_array_el'),CONTRACT['constants'])
        branch=next(b.terminator for b in program.blocks if b.name=='append_element')
        branch.args=(branch.args[0],branch.args[1],branch.args[1])
        with self.assertRaisesRegex(CompileError,'guarded append'):verify(program)

    def test_length_proof_rejects_a_false_edge_into_the_success_block(self):
        from heap_ir import describe_heap
        from ir import verify
        program=describe_heap(next(op for op in operations() if op.name=='put_array_el'),CONTRACT['constants'])
        store=next(i for b in program.blocks for i in b.instructions if i.op=='array_length_store')
        condition=next(i.result for b in program.blocks for i in b.instructions if i.op=='compare' and i.args[0]==store.args[3])
        branch=next(b.terminator for b in program.blocks if b.terminator.op=='branch' and b.terminator.args[0]==condition)
        branch.args=(branch.args[0],branch.args[1],branch.args[1])
        with self.assertRaisesRegex(CompileError,'previous value is an integer'):verify(program)

    def test_local_numeric_update_requires_the_guard_edge(self):
        spec=next(s for s in operations() if s.name=='inc_loc')
        b=Builder(spec);idx=b.decode('u8');slot=b.frame_slot('locals',b.cast('zext',idx,I64))
        old=b.load_value(slot,FrameRoot('locals'));yes,no=b.block('yes'),b.block('no')
        b.branch(b.compare('eq',old.tag,c(0)),yes,no)
        b.at(no).jump(yes)  # True block dominates, but its false edge bypasses the proof.
        b.at(yes).end('local_number_store',slot,b.immediate(c(1,I32),0))
        with self.assertRaisesRegex(CompileError,'numeric guards'):b.build()

    def test_scratch_coercion_cannot_consume_unowned_cells(self):
        from protocol_ir import Graph,V
        spec=next(s for s in operations() if s.name=='add_loc')
        g=Graph(spec);g.declare('cell0',V);g.declare('cell1',V)
        g.cell('cell0',g.value(),False);g.cell('cell1',g.value(),False)
        g.call('local_add',g.addptr(g.fieldptr('cell0'),32),out='status');g.finish()
        with self.assertRaisesRegex(CompileError,'already consumed'):g.verify()

    def test_consumed_scratch_cells_require_a_declared_C_result(self):
        from protocol_ir import Graph,V
        spec=next(s for s in operations() if s.name=='inc_loc')
        g=Graph(spec);g.declare('cell0',V);g.cell('cell0',g.value(),True)
        g.call('local_inc',g.addptr(g.fieldptr('cell0'),16),out='status')
        g.putvm(0,g.load(g.fieldptr('cell0')));g.finish()
        with self.assertRaisesRegex(CompileError,'uninitialized scratch cell'):g.verify()

    def test_reference_continuation_cannot_reread_destroyed_left_owner(self):
        from dataclasses import replace
        spec=replace(next(s for s in operations() if s.name=='eq'),family='reference')
        b=Builder(spec,entry_abi='reference_bool');b.phase='reference_second'
        b.read(b.inputs[1],'bits');b.end('reference_finish',c(False,I1))
        with self.assertRaisesRegex(CompileError,'read after ownership transfer'):b.build()

    def test_reference_continuation_cannot_reclassify_destroyed_left_owner(self):
        from dataclasses import replace
        spec=replace(next(s for s in operations() if s.name=='eq'),family='reference')
        b=Builder(spec,entry_abi='reference_bool');b.phase='reference_second'
        result=b.tag_in(b.inputs[1],{-1});b.end('reference_finish',result)
        with self.assertRaisesRegex(CompileError,'read after ownership transfer'):b.build()

    def test_reference_completion_cannot_leak_a_retained_copy(self):
        from dataclasses import replace
        spec=replace(next(s for s in operations() if s.name=='strict_eq'),family='reference')
        b=Builder(spec,entry_abi='reference_stack');b.phase='reference'
        b.retain(b.operand_value(b.inputs[0]));b.end('reference_finish',c(False,I1))
        with self.assertRaisesRegex(CompileError,'loses or leaks'):b.build()

    def test_reference_service_cannot_consume_an_already_destroyed_operand(self):
        from dataclasses import replace
        spec=replace(next(s for s in operations() if s.name=='eq'),family='reference')
        b=Builder(spec,entry_abi='reference_bool');b.phase='reference_second';b.end('reference_service')
        with self.assertRaisesRegex(CompileError,'both original operands'):b.build()

    def test_native_layout_agrees_with_C(self):
        clang=shutil.which('clang')
        if not clang:self.skipTest('clang unavailable')
        fields={'caller_context':('JSAsmState','caller_ctx'),'frame_previous':('JSStackFrame','prev_frame'),
                'frame_function':('JSStackFrame','cur_func'),'frame_args':('JSStackFrame','arg_buf'),
                'frame_locals':('JSStackFrame','var_buf'),'frame_refs':('JSStackFrame','var_refs'),
                'frame_pc':('JSStackFrame','cur_pc'),'frame_arg_count':('JSStackFrame','arg_count'),
                'frame_mode':('JSStackFrame','js_mode')}
        source='#include "quickjs.c"\n'+''.join('_Static_assert(offsetof('+ty+','+member+')=='+str(CONTRACT['native_layout'][key])+',"'+key+'");\n' for key,(ty,member) in fields.items())
        command=[clang,'-fsyntax-only','-x','c','-I'+str(ROOT),'-D_GNU_SOURCE','-DCONFIG_ASM_AARCH64','-DCONFIG_VERSION="layout-test"','-DCONFIG_TEMPORAL_INTL','-']
        result=subprocess.run(command,input=source,text=True,capture_output=True)
        self.assertEqual(result.returncode,0,result.stderr)

    def test_protocol_layout_agrees_with_C(self):
        clang=shutil.which('clang')
        if not clang:self.skipTest('clang unavailable')
        offset=CONTRACT['protocol_layout']['stack_frame.current_function']
        source='#include "quickjs.c"\n_Static_assert(offsetof(JSStackFrame,cur_func)=='+str(offset)+',"current function offset");\n'
        command=[clang,'-fsyntax-only','-x','c','-I'+str(ROOT),'-D_GNU_SOURCE','-DCONFIG_VERSION="layout-test"','-DCONFIG_TEMPORAL_INTL','-']
        result=subprocess.run(command,input=source,text=True,capture_output=True)
        self.assertEqual(result.returncode,0,result.stderr)

    def test_protocol_owning_result_cannot_leak(self):
        from protocol_ir import Graph
        from protocol_ops import protocol_operations
        g=Graph(next(s for s in protocol_operations() if s.name=='make_loc_ref'))
        g.call('null_object',out='leaked');g.finish()
        with self.assertRaisesRegex(CompileError,'temporaries escape'):g.verify()

    def test_protocol_local_must_be_initialized_on_every_edge(self):
        from protocol_ir import Graph,W
        from protocol_ops import protocol_operations
        g=Graph(protocol_operations()[0]);v=g.declare('unset',W)
        g.call('close_slot',v,out='slot');g.finish()
        with self.assertRaisesRegex(CompileError,'uninitialized protocol local'):g.verify()

    def test_all_production_programs_verify(self):
        for spec in operations():
            with self.subTest(op=spec.name):
                describe(spec,CONTRACT['constants'],ATOMS.index('length')+1)

    def test_indexed_read_cannot_discard_an_unchecked_key(self):
        b=Builder(Operation('test','indexed'))
        b.finish(c(1,I32))
        with self.assertRaisesRegex(CompileError,'discard a reference'):b.build()

    def test_float_extension_rejects_an_integer_source(self):
        b=Builder(Operation('test','producer',0))
        b.finish(b.cast('fpext',c(0,I32),F64))
        with self.assertRaisesRegex(CompileError,'float to double'):b.build()

    def test_value_bits_cannot_cast_float32_to_a_64_bit_payload(self):
        b=Builder(Operation('test','producer',0))
        b.finish(b.immediate(b.cast('bitcast',c(0,F32),I64),8))
        with self.assertRaisesRegex(CompileError,'double bits to i64'):b.build()

    def tag_merge(self,tags):
        b=Builder(Operation('test','producer',0))
        left,right,done=b.block('left'),b.block('right'),b.block('done')
        b.branch(c(True,I1),left,right)
        b.at(left).jump(done);b.at(right).jump(done);b.at(done)
        tag=b.merge(I64,[(c(tags[0]),left),(c(tags[1]),right)])
        b.finish(b.immediate(c(0),tag))
        return b

    def test_merged_numeric_tags_are_valid_immediates(self):
        self.tag_merge([0,8]).build()

    def test_a_tag_merge_cannot_forge_a_reference_owner(self):
        with self.assertRaisesRegex(CompileError,'owned reference'):
            self.tag_merge([0,-1]).build()

    def test_cannot_discard_an_unproven_reference(self):
        b=self.numeric();b.finish(c(1,I32))
        with self.assertRaisesRegex(CompileError,'discard a reference'):b.build()

    def test_typed_read_requires_dominating_tag_guard(self):
        b=self.numeric();value=b.read(b.inputs[0],'int');b.finish(value)
        with self.assertRaisesRegex(CompileError,'lacks a tag guard'):b.build()

    def test_guard_false_edge_does_not_refine_to_integer(self):
        b=self.numeric();yes,no=b.block('yes'),b.block('no')
        b.branch(b.tag_in(b.inputs[0],{0}),yes,no)
        b.at(yes).finish(c(1,I32))
        b.at(no).finish(b.read(b.inputs[0],'int'))
        with self.assertRaisesRegex(CompileError,'lacks a tag guard'):b.build()

    def test_binary_type_mismatch(self):
        b=self.numeric();result=b.binary('add',c(1,I32),c(2,I64));b.finish(result)
        with self.assertRaisesRegex(CompileError,'type mismatch'):b.build()

    def test_missing_terminator(self):
        with self.assertRaisesRegex(CompileError,'unterminated'):self.numeric().build()

    def test_borrow_cannot_escape_as_owned_result(self):
        b=self.field();b.finish(JSValue(c(0),c(0),'borrowed',dependencies=frozenset(['input.0'])))
        with self.assertRaisesRegex(CompileError,'must be retained'):b.build()

    def test_leaked_extra_retain(self):
        b=self.field();borrow=JSValue(c(0),c(0),'borrowed',dependencies=frozenset(['input.0']))
        first=b.retain(borrow);b.retain(borrow);b.finish(first)
        with self.assertRaisesRegex(CompileError,'owned temporary escapes'):b.build()

    def test_slow_path_cannot_leak_new_owner(self):
        b=self.field();b.retain(JSValue(c(0),c(0),'borrowed'));b.slow()
        with self.assertRaisesRegex(CompileError,'original operand owners'):b.build()

    def test_branch_ownership_must_agree_at_merge(self):
        b=self.field();yes,no,join=b.block('yes'),b.block('no'),b.block('join')
        b.branch(b.tag_in(b.inputs[0],{0}),yes,no)
        b.at(yes);b.retain(JSValue(c(0),c(0),'borrowed'));b.jump(join)
        b.at(no).jump(join);b.at(join).slow()
        with self.assertRaisesRegex(CompileError,'ownership differs|original operand owners'):b.build()

    def test_immediate_cannot_forge_owned_reference(self):
        b=self.field();b.finish(b.immediate(c(0),-1))
        with self.assertRaisesRegex(CompileError,'may contain an owned reference'):b.build()

    def test_merge_checks_predecessors_and_types(self):
        b=self.field();entry=b.current;join=b.block('join');b.jump(join)
        b.at(join);v=b.merge(I64,[(c(1,I32),entry)]);b.finish(b.immediate(v,0))
        with self.assertRaisesRegex(CompileError,'merge type mismatch'):b.build()

    def test_value_must_dominate_use(self):
        b=self.field();yes,no=b.block('yes'),b.block('no');b.branch(b.tag_in(b.inputs[0],{0}),yes,no)
        b.at(yes);v=b.binary('add',c(1,I64),c(2,I64));b.finish(b.immediate(v,0))
        b.at(no).finish(b.immediate(v,0))
        with self.assertRaisesRegex(CompileError,'does not dominate'):b.build()

    def test_value_from_another_program_is_rejected(self):
        first=self.field();foreign=first.binary('add',c(1,I64),c(2,I64))
        second=self.field();second.binary('add',c(3,I64),c(4,I64));second.finish(second.immediate(foreign,0))
        with self.assertRaisesRegex(CompileError,'unknown or mistyped'):second.build()

    def test_layout_base_type_checked(self):
        b=self.field();ptr=b.pointer(b.inputs[0],OBJECT);b.load_field('shape.mask',ptr);b.slow()
        with self.assertRaisesRegex(CompileError,'layout field base'):b.build()

    def test_object_pointer_requires_tag_guard(self):
        b=self.field();b.pointer(b.inputs[0],OBJECT);b.slow()
        with self.assertRaisesRegex(CompileError,'object/string tag guard'):b.build()

    def test_instructions_after_terminator_rejected(self):
        b=self.field();b.slow()
        with self.assertRaisesRegex(CompileError,'after terminator'):b.read(b.inputs[0],'tag')

    def test_operand_read_cannot_forge_a_type(self):
        b=self.numeric();b.emit('operand',I64,b.inputs[0],kind='int');b.slow()
        with self.assertRaisesRegex(CompileError,'operand read type mismatch'):b.build()

    def test_owned_result_cannot_steal_an_input_token(self):
        b=self.field();b.finish(JSValue(c(0),c(-1),'owned','input.0'))
        with self.assertRaisesRegex(CompileError,'retain token'):b.build()

    def test_owned_result_must_match_retained_value(self):
        b=self.field();owned=b.retain(JSValue(c(0),c(0),'borrowed'))
        b.finish(JSValue(c(123),c(-1),'owned',owned.token))
        with self.assertRaisesRegex(CompileError,'retain token'):b.build()

    def test_cli_ir_dump_is_stable_and_uses_value_block_names(self):
        command=[sys.executable,str(ROOT/'tools/handlerc.py'),'show','add','get_field']
        first=subprocess.check_output(command,text=True)
        self.assertEqual(first,subprocess.check_output(command,text=True))
        self.assertNotIn('scope=',first)
        self.assertNotIn('Block(',first)
        self.assertRegex(first,r'%[0-9]+:double = phi.*b[0-9]+:')


    def test_frame_load_cannot_return_an_unretained_borrow(self):
        b=Builder(Operation('get_loc0','producer',0,bank='locals',fixed_index=0))
        b.finish(b.load_value(b.frame_slot('locals',c(0)),FrameRoot('locals')))
        with self.assertRaisesRegex(CompileError,'must be retained'):b.build()

    def test_frame_bank_must_match_descriptor(self):
        b=Builder(Operation('get_loc0','producer',0,bank='locals',fixed_index=0))
        b.frame_slot('args',c(0));b.finish(c(0,I32))
        with self.assertRaisesRegex(CompileError,'invalid frame slot'):b.build()

    def test_frame_write_cannot_copy_a_borrow_without_retain(self):
        b=Builder(Operation('set_loc0','store',1,keep=True,bank='locals',fixed_index=0))
        b.write_frame(b.frame_slot('locals',c(0)),b.operand_value(b.inputs[0]))
        with self.assertRaisesRegex(CompileError,'retained copy'):b.build()

    def test_frame_move_cannot_leak_an_extra_retain(self):
        b=Builder(Operation('put_loc0','store',1,bank='locals',fixed_index=0))
        b.retain(b.operand_value(b.inputs[0]))
        b.write_frame(b.frame_slot('locals',c(0)),b.move_operand(b.inputs[0]))
        with self.assertRaisesRegex(CompileError,'temporary escapes'):b.build()

    def test_constant_pool_is_not_a_writable_bank(self):
        b=Builder(Operation('test','store',1,bank='constants',fixed_index=0))
        b.write_frame(b.frame_slot('constants',c(0)),b.move_operand(b.inputs[0]))
        with self.assertRaisesRegex(CompileError,'not permitted'):b.build()

    def test_bytecode_operand_cannot_be_decoded_twice(self):
        b=Builder(Operation('get_loc8','producer',0,bank='locals',decoder='u8'))
        b.decode('u8');b.decode('u8');b.finish(c(0,I32))
        with self.assertRaisesRegex(CompileError,'exactly once'):b.build()


class NativeObjects(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.clang=shutil.which('clang')
        if not cls.clang:raise unittest.SkipTest('LLVM Clang not available')
        try:cls.objdump=tool('llvm-objdump',cls.clang)
        except ValueError as e:raise unittest.SkipTest(str(e))
        cls.temp=tempfile.TemporaryDirectory(prefix='qjs-handlerc-')
        cls.root=Path(cls.temp.name)
        cls.specs=[op for op in operations() if op.name in ('add','get_field')]
        target=subprocess.check_output([cls.clang,'-dumpmachine'],text=True).strip()
        if not target.startswith(('aarch64','arm64')):target='aarch64-unknown-linux-gnu'
        cls.target=target
        cls.release=compile_handlers(cls.clang,cls.root/'release',cls.specs,CONTRACT,target,cached=True,objdump=cls.objdump)
        cls.training=compile_handlers(cls.clang,cls.root/'training',cls.specs,CONTRACT,target,cached=True,profile_generate=True,objdump=cls.objdump)
        cls.push_specs=[op for op in operations() if op.name in ('push_0','get_loc8','get_var_ref0','get_field2')]
        cls.pushes=compile_handlers(cls.clang,cls.root/'pushes',cls.push_specs,CONTRACT,target,objdump=cls.objdump)

    @classmethod
    def tearDownClass(cls):cls.temp.cleanup()

    def test_keyed_phases_keep_fixed_frames_with_standard_profiles(self):
        specs=[s for s in operations() if s.name in ('get_array_el','get_array_el2','get_array_el3','put_array_el')]
        for target in (self.target,'aarch64-unknown-linux-gnu'):
            for cached in (False,True):
                for training in (False,True):
                    with self.subTest(target=target,cached=cached,training=training):
                        out=self.root/('keyed-'+target+str(cached)+str(training))
                        result=compile_handlers(self.clang,out,specs,CONTRACT,target,cached=cached,
                                                profile_generate=training,objdump=self.objdump)
                        phases=[f for f in result['functions'] if f['entry_abi']=='keyed']
                        self.assertEqual(len(phases),16)
                        self.assertTrue(all(f['continuation'] and f['pc_advance']==0 and not f['decoder_parts'] for f in phases))
                        self.assertEqual(result['unwind_audit']['root_frame_fdes'],len(result['functions']))
                        atom=next(f for f in phases if f['phase']=='lookup')
                        import copy
                        functions=copy.deepcopy(result['functions'])
                        bad=next(f for f in functions if f['name']==atom['name'])
                        bad['bank_reads'][0]['writable']=True
                        with self.assertRaisesRegex(ValueError,'atom table bank'):
                            audit_object(out/'handlers.o',functions,self.objdump,training)
                        obj=ObjectFile((out/'handlers.o').read_bytes())
                        prefix='_' if obj.format=='macho' else ''
                        function=next(f for f in phases if f['phase']=='compare')
                        start,section_name=obj.symbols[prefix+function['name']]
                        section=obj.sections[section_name];found=False
                        for exit in function['exits']:
                            if exit['instructions']!=['b '+prefix+function['name']]:continue
                            symbols=[a for n,(a,sec) in obj.symbols.items() if n.startswith(exit['symbol']) and sec==section_name]
                            for address in symbols:
                                offset=section.offset+address-section.address
                                word=struct.unpack_from('<I',obj.data,offset)[0]
                                # Redirect the actual self tail jump four bytes into its entry.
                                changed=(word&0xfc000000)|((word+1)&0x3ffffff) if obj.format=='macho' else 0x94000000|(word&0x3ffffff)
                                struct.pack_into('<I',obj.data,offset,changed);found=True
                        self.assertTrue(found,'self tail jump not emitted')
                        path=out/'bad-self-target.o';path.write_bytes(obj.data)
                        with self.assertRaisesRegex(ValueError,'jump relocation|direct jump'):
                            audit_object(path,result['functions'],self.objdump,training)

    def test_ordinary_property_does_not_classify_getters(self):
        text=(self.root/'release/handlers.ll').read_text()
        body=re.search(r'^define hidden void @qjs_bc_cached_get_field\(.*?^}',text,re.M|re.S)[0]
        self.assertIn('resume_extended_cached_get_field',body)
        self.assertNotIn('property_accessor_get_field',body)
        lookup=re.search(r'^define hidden void @qjs_bc_resume_extended_cached_get_field\(.*?^}',text,re.M|re.S)[0]
        self.assertIn('property_accessor_get_field',lookup)
        # This discriminator previously executed on every ordinary read after
        # LLVM combined the nested tests. It now belongs to a separate entry.
        self.assertNotIn(', 1073741824',body)
        cold=re.search(r'^define hidden void @qjs_bc_resume_native_property_accessor_get_field\(.*?^}',text,re.M|re.S)[0]
        self.assertIn(', 1073741824',cold)

    def test_linkable_object_and_explicit_jump_exits(self):
        a=self.release['object_audit']
        self.assertEqual(a['handlers'],20)
        self.assertEqual(a['normal_calls'],0)
        self.assertEqual(a['returns'],0)
        self.assertGreater(a['dispatch_sites'],0)
        ir=(self.root/'release/handlers.ll').read_text()
        self.assertNotRegex(ir,r'(?m)^\s*ret ')
        self.assertIn('llvm.read_register',ir)

    def mutate_runtime_cache_load(self,change,name):
        obj=ObjectFile((self.root/'release/handlers.o').read_bytes());section=obj.section('__text','.text')
        for offset in range(section.offset,section.offset+section.size,4):
            word=struct.unpack_from('<I',obj.data,offset)[0]
            if word&0xffc003e0==0xf9400300 and ((word>>10)&0xfff)*8==CONTRACT['constants']['JS_ASM_RT_IC_MEGA']:
                struct.pack_into('<I',obj.data,offset,change(word));break
        else:self.fail('expected a real readonly runtime cache load')
        path=self.root/name;path.write_bytes(obj.data);return path

    def test_feedback_index_zero_extension_requires_a_real_unsigned_word_load(self):
        # The i64 range promise is justified by LDR W, not LDR X/LDRSW.
        # Mutate the real index decoder while preserving its four-byte PC step.
        for name,opcode in [('wide',0xf8400400),('signed',0xb8800400)]:
            with self.subTest(mutation=name):
                obj=ObjectFile((self.root/'release/handlers.o').read_bytes())
                section=obj.section('__text','.text')
                symbol=('_' if obj.format=='macho' else '')+'qjs_bc_cached_get_field'
                start=section.offset+obj.symbols[symbol][0]-section.address
                loads=[]
                for offset in range(start,start+80,4):
                    word=struct.unpack_from('<I',obj.data,offset)[0]
                    if (word&0xffe00c00==0xb8400400 and (word>>5)&31==20 and (word>>12)&511==4):
                        loads.append(offset)
                self.assertEqual(len(loads),2)
                offset=loads[1];word=struct.unpack_from('<I',obj.data,offset)[0]
                # Keep Rt/Rn and imm9 from the actual post-index instruction.
                struct.pack_into('<I',obj.data,offset,opcode|(word&0x001ff3ff))
                path=self.root/('bad-feedback-'+name+'.o');path.write_bytes(obj.data)
                with self.assertRaises(ValueError):audit_object(path,self.release['functions'],self.objdump)

    def test_feedback_prefix_machine_access_is_exact_and_readonly(self):
        for name,change,message in [
            ('offset',lambda w:w+(1<<12),'invalid feedback prefix load'),
            ('narrow',lambda w:w&~(1<<30),'invalid feedback prefix load'),
            ('store',lambda w:w&~(1<<22),'readonly register snapshot'),
            ('writeback',lambda w:w|0xc00,'invalid feedback prefix load')]:
            with self.subTest(mutation=name):
                obj=ObjectFile((self.root/'release/handlers.o').read_bytes());section=obj.section('__text','.text')
                for offset in range(section.offset,section.offset+section.size,4):
                    word=struct.unpack_from('<I',obj.data,offset)[0]
                    if (word&0xffe00c00==0xf8400000 and (word>>5)&31==27 and
                        (word>>12)&0x1ff==0x1f8):
                        struct.pack_into('<I',obj.data,offset,change(word));break
                else:self.fail('expected a real 64-bit x27 minus eight feedback read')
                path=self.root/('feedback-'+name+'.o');path.write_bytes(obj.data)
                with self.assertRaisesRegex(ValueError,message):audit_object(path,self.release['functions'],self.objdump)

    def test_feedback_prefix_manifest_cannot_grant_adjacent_or_writable_memory(self):
        for key,value in [('root_offset',-16),('width',16),('writable',True)]:
            functions=json.loads(json.dumps(self.release['functions']))
            field=next(f for f in functions if f.get('frame_feedback'))
            next(b for b in field['bank_reads'] if b['bank']=='feedback.vector')[key]=value
            with self.assertRaisesRegex(ValueError,'readonly feedback prefix bank'):
                audit_object(self.root/'release/handlers.o',functions,self.objdump)

    def test_runtime_cache_cannot_read_adjacent_memory_or_write(self):
        for name,change,message in [('offset',lambda w:w+(1<<10),'undeclared register snapshot load'),
                                    ('store',lambda w:w&~(1<<22),'readonly register snapshot')]:
            with self.subTest(name=name):
                path=self.mutate_runtime_cache_load(change,'runtime-'+name+'.o')
                with self.assertRaisesRegex(ValueError,message):audit_object(path,self.release['functions'],self.objdump)

    def test_runtime_cache_bank_permissions_cannot_be_widened(self):
        functions=json.loads(json.dumps(self.release['functions']))
        field=next(f for f in functions if f.get('runtime_megacache'))
        next(b for b in field['bank_reads'] if b['bank']=='feedback.megamorphic')['writable']=True
        with self.assertRaisesRegex(ValueError,'readonly runtime cache bank'):
            audit_object(self.root/'release/handlers.o',functions,self.objdump)

    def mutate_realm_load(self,transform,name):
        obj=ObjectFile((self.root/'release/handlers.o').read_bytes());section=obj.section('__text','.text')
        for offset in range(section.offset,section.offset+section.size,4):
            word=struct.unpack_from('<I',obj.data,offset)[0]
            if word&0xffc003e0==0xf9400380 and ((word>>10)&0xfff)*8==CONTRACT['constants']['JS_ASM_CTX_CLASS_PROTO']:
                struct.pack_into('<I',obj.data,offset,transform(word));break
        else:self.fail('expected a real current-realm prototype-table load')
        path=self.root/name;path.write_bytes(obj.data);return path

    def test_current_realm_snapshot_cannot_write_context_memory(self):
        path=self.mutate_realm_load(lambda w:w&~(1<<22),'realm-store.o')
        with self.assertRaisesRegex(ValueError,'readonly register snapshot'):
            audit_object(path,self.release['functions'],self.objdump)

    def test_current_realm_snapshot_cannot_read_an_adjacent_field(self):
        path=self.mutate_realm_load(lambda w:w+(1<<10),'realm-offset.o')
        with self.assertRaisesRegex(ValueError,'undeclared register snapshot load'):
            audit_object(path,self.release['functions'],self.objdump)

    def test_current_realm_bank_permissions_cannot_be_widened(self):
        functions=json.loads(json.dumps(self.release['functions']))
        field=next(f for f in functions if f.get('realm_string_prototype'))
        next(b for b in field['bank_reads'] if b['bank']=='realm.string_prototypes')['writable']=True
        with self.assertRaisesRegex(ValueError,'readonly realm prototype bank'):
            audit_object(self.root/'release/handlers.o',functions,self.objdump)

    def test_current_realm_reads_are_audited_in_both_formats_and_modes(self):
        specs=[s for s in operations() if s.family=='field']
        for target in (self.target,'aarch64-unknown-linux-gnu'):
            for cached in (False,True):
                with self.subTest(target=target,cached=cached):
                    result=compile_handlers(self.clang,self.root/f'realm-{target}-{cached}',specs,CONTRACT,target,
                                            cached=cached,profile_generate=True,objdump=self.objdump)
                    entries=[f for f in result['functions'] if f.get('realm_string_prototype')]
                    self.assertEqual(len(entries),4 if cached else 2)
                    self.assertEqual({f['opcode'] for f in entries},{'get_field','get_field2'})
                    self.assertTrue(all('x28' in f['register_snapshots'] for f in entries))
                    self.assertTrue(all(f['entry_abi']=='field_extended' for f in entries))
                    self.assertTrue(all('x28' not in f['register_snapshots'] for f in result['functions'] if f['entry_abi']=='stack'))
                    self.assertEqual(result['object_audit']['normal_calls'],0)

    def test_captured_compositions_are_audited_with_profile_and_both_object_formats(self):
        from captured_branch import NAMES
        specs=[op for op in operations() if op.name in (*NAMES,'if_false8')]
        for target in (self.target,'aarch64-unknown-linux-gnu'):
            with self.subTest(target=target):
                result=compile_handlers(self.clang,self.root/f'fusion-{target}',specs,CONTRACT,target,
                                        cached=True,profile_generate=True,objdump=self.objdump,captured_fusion=True)
                fused=[f for f in result['functions'] if f.get('fusion_window')]
                self.assertEqual({f['opcode'] for f in fused},set(NAMES))
                self.assertTrue(all(f['vm_writes']==[] and f['vm_read_slots']==[] and not f['output_cached'] for f in fused))
                self.assertEqual(result['object_audit']['normal_calls'],0)
                for f in fused:
                    self.assertEqual({e['kind'] for e in f['exits']},{'fusion_miss','dispatch','poll'})
                # Mutate actual emitted code, rather than reproducing its
                # source guards: bytecode capabilities are readonly/bounded.
                object_path=self.root/f'fusion-{target}'/'handlers.o'
                for mutation in ('store','offset'):
                    obj=ObjectFile(object_path.read_bytes());section=obj.section('__text','.text')
                    for offset in range(section.offset,section.offset+section.size,4):
                        word=struct.unpack_from('<I',obj.data,offset)[0]
                        if word&0xffc003e0==0x39400280: # LDRB wN,[x20,#imm]
                            word=word&~(1<<22) if mutation=='store' else (word&~(0xfff<<10))|(9<<10)
                            struct.pack_into('<I',obj.data,offset,word);break
                    else:self.fail('expected an actual bounded fusion bytecode load')
                    corrupted=self.root/f'fusion-{target}-{mutation}.o';corrupted.write_bytes(obj.data)
                    with self.assertRaisesRegex(ValueError,'readonly register snapshot|undeclared register snapshot load'):
                        audit_object(corrupted,result['functions'],self.objdump,profile=True)
                functions=json.loads(json.dumps(result['functions']))
                entry=next(f for f in functions if f.get('fusion_window'))
                next(b for b in entry['bank_reads'] if b['register']=='x20')['width']+=1
                with self.assertRaisesRegex(ValueError,'readonly fusion bytecode bank'):
                    audit_object(object_path,functions,self.objdump,profile=True)

    def test_composed_dependencies_must_match_the_real_opcode_stack_effects(self):
        import captured_branch
        from unittest.mock import patch
        from dataclasses import replace
        specs=[captured_branch.original('get_var_ref0'),captured_branch.TAIL[1]]
        with patch.object(captured_branch,'TAIL',(replace(captured_branch.TAIL[0],pop=3),captured_branch.TAIL[1])):
            with self.assertRaisesRegex(CompileError,'stack effect differs from bytecode registry: lte'):
                compile_handlers(self.clang,self.root/'bad-composition',specs,CONTRACT,self.target,cached=True,objdump=self.objdump,captured_fusion=True)

    def test_truthiness_ir_continuation_preserves_register_cached_owner(self):
        specs=[op for op in operations() if op.name=='if_true8']
        out=self.root/'truthy-cache'
        result=compile_handlers(self.clang,out,specs,CONTRACT,self.target,cached=True,objdump=self.objdump)
        entries={f['name']:f for f in result['functions']}
        for name in ('qjs_bc_cached_if_true8','qjs_bc_resume_truthy_cached_if_true8'):
            self.assertEqual(entries[name]['vm_writes'],[])
            self.assertTrue(entries[name]['inbound_cached'])
        main=entries['qjs_bc_cached_if_true8']
        self.assertTrue(any(e['kind']=='IR_continuation' for e in main['exits']))
        self.assertEqual(result['object_audit']['normal_calls'],0)
        ir=(out/'handlers.ll').read_text()
        self.assertIn('ldrsb $0, [x20]',ir)
        self.assertNotIn('sext i32',ir)
        obj=ObjectFile((out/'handlers.o').read_bytes())
        prefix='_' if obj.format=='macho' else ''
        section=obj.section('__text','.text')
        for name in ('qjs_asm_handler_if_true8','qjs_bc_cached_if_true8'):
            start,sec=obj.symbols[prefix+name]
            end=min(a for n,(a,s) in obj.symbols.items() if s==sec and a>start and
                    n.lstrip('_').startswith(('qjs_asm_handler_','qjs_bc_cached_','qjs_bc_resume_')))
            first=section.offset+start-section.address
            words=struct.unpack_from('<'+'I'*((end-start)//4),obj.data,first)
            self.assertEqual(words.count(0xd61f0120),2) # distinct actual BR x9 sites
            self.assertFalse(any(w & 0x1fe00000 == 0x1a800000 for w in words)) # CSEL/CSINC

    def test_control_services_keep_result_arguments_live_during_instrumentation(self):
        specs=[o for o in operations() if o.name in ('if_false8','goto8','lnot','typeof_is_function')]
        result=compile_handlers(self.clang,self.root/'control-training',specs,CONTRACT,self.target,
                                cached=True,profile_generate=True,objdump=self.objdump)
        self.assertEqual(result['object_audit']['handlers'],19)
        self.assertEqual(result['object_audit']['normal_calls'],0)
        continuations=[f for f in result['functions'] if f.get('entry_abi')=='int_result']
        self.assertEqual(len(continuations),3)

    def test_consumed_stack_owner_is_not_a_legal_resume_load(self):
        out=self.root/'stack-resume'
        result=compile_handlers(self.clang,out,[o for o in operations() if o.name=='nip'],CONTRACT,self.target,objdump=self.objdump)
        resume=next(f for f in result['functions'] if f.get('continuation'))
        resume['vm_read_slots']=[]
        with self.assertRaisesRegex(ValueError,'consumed/nondeclared stack owner'):
            audit_object(out/'handlers.o',result['functions'],self.objdump)

    def test_input_ir_has_no_static_branch_profile_metadata(self):
        ir=(self.root/'release/handlers.ll').read_text()
        self.assertNotIn('!prof',ir)
        self.assertNotIn('branch_weights',ir)
        self.assertFalse(self.release['static_branch_hints'])

    def test_cached_numbers_use_exact_native_math_without_duplicate_pair_checks(self):
        specs=[op for op in operations() if op.name in ('add','mul','sub')]
        for target in (self.target,'aarch64-unknown-linux-gnu'):
            with self.subTest(target=target):
                out=self.root/f'double-pair-{target}'
                result=compile_handlers(self.clang,out,specs,CONTRACT,target,cached=True,
                                        profile_generate=True,objdump=self.objdump)
                direct=[f for f in result['functions'] if f.get('double_pair_fast_path')]
                self.assertEqual(direct,[])
                self.assertEqual(result['object_audit']['normal_calls'],0)
                # The compiler's input keeps exact IEEE arithmetic: no
                # reassociation, signed-zero relaxation or finite-only flags.
                ir=(out/'handlers.ll').read_text()
                self.assertNotRegex(ir,r'f(?:add|mul) (?:fast|nsz|nnan|ninf|reassoc)')

    def test_typed_stores_preserve_both_ABIs_and_profile_instrumentation(self):
        specs=[op for op in operations() if op.name=='put_array_el']
        for target in (self.target,'aarch64-unknown-linux-gnu'):
            for cached in (False,True):
                with self.subTest(target=target,cached=cached):
                    out=self.root/f'typed-stores-{target}-{cached}'
                    result=compile_handlers(self.clang,out,specs,CONTRACT,target,cached=cached,
                                            profile_generate=True,objdump=self.objdump)
                    stores=[f for f in result['functions'] if f.get('typed_store_kinds')]
                    self.assertEqual(len(stores),2 if cached else 1)
                    for store in stores:
                        self.assertEqual(set(store['typed_store_kinds']),{'UINT8C','INT8','UINT8','INT16','UINT16','INT32','UINT32','FLOAT32','FLOAT64'})
                    self.assertEqual(result['object_audit']['normal_calls'],0)
                    ir=(out/'handlers.ll').read_text()
                    self.assertIn('fptrunc double',ir)
                    for type in ('i8','i16','i32','float','double'):self.assertIn('store '+type+' ',ir)

    def test_profile_sections_are_preserved_only_in_training(self):
        release=ObjectFile((self.root/'release/handlers.o').read_bytes())
        training=ObjectFile((self.root/'training/handlers.o').read_bytes())
        self.assertFalse(any('prf_cnts' in n for n in release.sections))
        self.assertTrue(any('prf_cnts' in n for n in training.sections))
        self.assertEqual(self.training['unwind_audit']['root_frame_fdes'],20)

    def test_root_cfi_fixup_is_idempotent_and_preserves_code(self):
        obj=ObjectFile((self.root/'training/handlers.o').read_bytes());before=bytes(obj.data)
        self.assertEqual(fix_root_cfi(obj,20,CONTRACT['handler_abi']['root_frame'])['entry_pc_advances_removed'],0)
        self.assertEqual(bytes(obj.data),before)

    def mutate(self,word):
        obj=ObjectFile((self.root/'release/handlers.o').read_bytes())
        section=obj.section('__text','.text')
        struct.pack_into('<I',obj.data,section.offset,word)
        file=self.root/'mutated.o';file.write_bytes(obj.data)
        return file

    def test_actual_callee_saved_clobber_is_rejected(self):
        file=self.mutate(0xaa0003f3)  # mov x19, x0
        with self.assertRaisesRegex(ValueError,'protected register'):
            audit_object(file,self.release['functions'],self.objdump)

    def test_register_snapshot_cannot_read_another_fixed_bank(self):
        file=self.mutate_snapshot_load(lambda w:(w&~(31<<5))|(28<<5),'bad-state-snapshot.o')
        with self.assertRaisesRegex(ValueError,'protected register'):
            audit_object(file,self.pushes['functions'],self.objdump)

    def test_snapshot_metadata_cannot_grant_an_unrelated_register(self):
        functions=json.loads(json.dumps(self.pushes['functions']))
        function=next(f for f in functions if f['opcode']=='get_var_ref0')
        function['register_snapshots'].append('x28')
        with self.assertRaisesRegex(ValueError,'undeclared register snapshot'):
            audit_object(self.root/'pushes/handlers.o',functions,self.objdump)

    def mutate_snapshot_load(self,change,name):
        obj=ObjectFile((self.root/'pushes/handlers.o').read_bytes())
        function=next(f for f in self.pushes['functions'] if f['opcode']=='get_var_ref0')
        start,section=next(v for n,v in obj.symbols.items() if n.endswith(function['name']))
        section=obj.sections[section];found=False
        for offset in range(section.offset+start-section.address,section.offset+section.size,4):
            load=struct.unpack_from('<I',obj.data,offset)[0]
            if load&0xffffffe0==0xf94027e0:  # ldr xN, [sp, #72]
                struct.pack_into('<I',obj.data,offset,change(load));found=True;break
        self.assertTrue(found,'expected a direct state-root load without a MOV')
        file=self.root/name;file.write_bytes(obj.data);return file

    def test_snapshot_cannot_write_a_readonly_state_field(self):
        file=self.mutate_snapshot_load(lambda w:w&~(1<<22),'snapshot-store.o')
        with self.assertRaisesRegex(ValueError,'store through readonly register snapshot'):
            audit_object(file,self.pushes['functions'],self.objdump)

    def test_snapshot_cannot_read_an_undeclared_state_field(self):
        file=self.mutate_snapshot_load(lambda w:w+(1<<10),'snapshot-offset.o')
        with self.assertRaisesRegex(ValueError,'undeclared register snapshot load'):
            audit_object(file,self.pushes['functions'],self.objdump)

    def test_SP_based_state_reads_do_not_authorize_FP_or_SP_writes(self):
        for word in (0x910003fd, 0x910043ff, 0xf84087e8):
            # mov x29, sp; add sp, sp, #16; ldr x8, [sp], #8
            file=self.mutate_snapshot_load(lambda _:word,'bad-state-SP.o')
            with self.assertRaisesRegex(ValueError,'protected register|SP writeback'):
                audit_object(file,self.pushes['functions'],self.objdump)

    def test_readonly_snapshot_authority_survives_a_CFG_join(self):
        obj=ObjectFile((self.root/'pushes/handlers.o').read_bytes())
        function=next(f for f in self.pushes['functions'] if f['opcode']=='get_var_ref0')
        start,section=next(v for n,v in obj.symbols.items() if n.endswith(function['name']))
        section=obj.sections[section];offset=section.offset+start-section.address
        # One edge preserves the state alias in x9, the other clears it.
        # The merged store must still be rejected on the state-alias edge.
        struct.pack_into('<IIIII',obj.data,offset,
                         0x910003e8,  # mov x8, sp
                         0xaa0803e9,  # mov x9, x8
                         0x34000040,  # cbz w0, .+8
                         0xaa1f03e9,  # mov x9, xzr
                         0xf9002520)  # str x0, [x9, #72]
        file=self.root/'snapshot-CFG-store.o';file.write_bytes(obj.data)
        with self.assertRaisesRegex(ValueError,'store through readonly register snapshot'):
            audit_object(file,self.pushes['functions'],self.objdump)

    def test_actual_handler_call_is_rejected(self):
        file=self.mutate(0x94000000)  # bl .
        with self.assertRaisesRegex(ValueError,'unexpected call'):
            audit_object(file,self.release['functions'],self.objdump)

    def test_reserved_VM_registers_and_their_32_bit_aliases_cannot_be_written(self):
        for number in range(20,29):
            for base in (0xaa1f03e0,0x2a1f03e0):  # mov xN/wN, xzr/wzr
                with self.subTest(register=number,width=64 if base==0xaa1f03e0 else 32):
                    file=self.mutate(base|number)
                    with self.assertRaisesRegex(ValueError,'protected register'):
                        audit_object(file,self.release['functions'],self.objdump)

    def test_actual_undeclared_stack_store_is_rejected(self):
        file=self.mutate(0xf90002a0)  # str x0, [x21]
        with self.assertRaisesRegex(ValueError,'protected register|undeclared VM'):
            audit_object(file,self.release['functions'],self.objdump)

    def test_elf_cross_object_preserves_unwind_and_abi(self):
        result=compile_handlers(self.clang,self.root/'elf',self.specs,CONTRACT,'aarch64-unknown-linux-gnu',cached=True,objdump=self.objdump)
        self.assertEqual(result['object_audit']['format'],'elf')
        self.assertEqual(result['unwind_audit']['root_frame_fdes'],20)


    def test_plain_mode_including_push_has_audited_stores(self):
        specs=[op for op in operations() if op.name in ('add','get_field2')]
        result=compile_handlers(self.clang,self.root/'plain',specs,CONTRACT,self.target,cached=False,objdump=self.objdump)
        self.assertEqual(result['object_audit']['handlers'],16)
        self.assertFalse(result['cached'])

    def push_body(self,name):
        path=self.root/'pushes/handlers.o'
        obj=ObjectFile(path.read_bytes())
        prefix='_' if obj.format=='macho' else ''
        start,section=obj.symbols[prefix+'qjs_asm_handler_'+name]
        starts=[obj.symbols[prefix+f['name']][0] for f in self.pushes['functions']
                if obj.symbols[prefix+f['name']][1]==section]
        end=min([a for a in starts if a>start]+[obj.sections[section].address+obj.sections[section].size])
        text=subprocess.check_output([self.objdump,'-d','--no-show-raw-insn',str(path)],text=True)
        return [normalize(m[2]) for m in re.finditer(r'^\s*([0-9a-f]+):\s+(.+)$',text,re.M)
                if start<=int(m[1],16)<end]

    def test_actual_plain_pushes_use_store_writeback_without_separate_sp_add(self):
        for op in self.push_specs:
            with self.subTest(op=op.name):
                body=self.push_body(op.name)
                self.assertTrue(any(re.fullmatch(r'stp (?:x0|xzr), (?:x1|xzr), \[x21\], #16',i) for i in body))
                self.assertFalse(any(i.startswith('add x21,') for i in body))

    def test_actual_zero_push_needs_no_constant_materialization(self):
        body=self.push_body('push_0')
        self.assertIn('stp xzr, xzr, [x21], #16',body)
        self.assertFalse(any(i.startswith('mov ') for i in body))

    def test_actual_incorrect_store_writeback_is_rejected(self):
        obj=ObjectFile((self.root/'pushes/handlers.o').read_bytes())
        function=next(f for f in self.pushes['functions'] if f['opcode']=='get_loc8')
        exit=next(e for e in function['exits'] if 'stack_commit' in e)
        address,section=next(v for n,v in obj.symbols.items() if n.startswith(exit['symbol']))
        offset=obj.sections[section].offset+address-obj.sections[section].address
        word=struct.unpack_from('<I',obj.data,offset)[0]
        struct.pack_into('<I',obj.data,offset,word+(1<<15))  # STP post-index #16 -> #24.
        path=self.root/'bad-writeback.o';path.write_bytes(obj.data)
        with self.assertRaisesRegex(ValueError,'terminal mismatch'):
            audit_object(path,self.pushes['functions'],self.objdump)

    def test_commit_metadata_cannot_authorize_the_wrong_stack_effect(self):
        functions=json.loads(json.dumps(self.pushes['functions']))
        next(e for f in functions for e in f['exits'] if 'stack_commit' in e)['stack_commit']['sp_delta']=32
        with self.assertRaisesRegex(ValueError,'invalid post-index stack commit'):
            audit_object(self.root/'pushes/handlers.o',functions,self.objdump)

    def test_deleted_and_corrupted_artifacts_are_rebuilt(self):
        out=self.root/'rebuild'
        first=compile_handlers(self.clang,out,self.specs,CONTRACT,self.target,objdump=self.objdump)
        (out/'handlers.o').write_bytes(b'corrupted object')
        (out/'source-map.json').unlink()
        rebuilt=compile_handlers(self.clang,out,self.specs,CONTRACT,self.target,objdump=self.objdump)
        self.assertEqual(first['fingerprint'],rebuilt['fingerprint'])
        self.assertEqual(first['object_sha256'],rebuilt['object_sha256'])
        self.assertEqual(ObjectFile((out/'handlers.o').read_bytes()).format,rebuilt['object_audit']['format'])

    def test_failed_compile_does_not_replace_accepted_bundle(self):
        out=self.root/'preserved'
        compile_handlers(self.clang,out,self.specs,CONTRACT,self.target,objdump=self.objdump)
        before={p.name:p.read_bytes() for p in out.iterdir() if p.is_file() and p.name!='.compile.lock'}
        with self.assertRaisesRegex(CompileError,'stack effect differs'):
            compile_handlers(self.clang,out,[Operation('add','numeric',1)],CONTRACT,self.target,objdump=self.objdump)
        self.assertEqual(before,{p.name:p.read_bytes() for p in out.iterdir() if p.is_file() and p.name!='.compile.lock'})

    def test_elf_training_object_keeps_standard_counter_relocations(self):
        result=compile_handlers(self.clang,self.root/'elf-training',self.specs,CONTRACT,'aarch64-unknown-linux-gnu',cached=True,profile_generate=True,objdump=self.objdump)
        self.assertTrue(result['object_audit']['profile_instrumentation'])
        obj=ObjectFile((self.root/'elf-training/handlers.o').read_bytes())
        self.assertIn('__llvm_prf_cnts',obj.sections)

    def test_audit_handles_separate_elf_function_sections(self):
        out=self.root/'sectioned.o'
        source=self.root/'for-sections'
        manifest=compile_handlers(self.clang,source,self.specs,CONTRACT,'aarch64-unknown-linux-gnu',cached=True,objdump=self.objdump)
        subprocess.run([self.clang,'-target','aarch64-unknown-linux-gnu','-O2',
                        '-Wno-override-module','-ffunction-sections',
                        '-mllvm','-enable-machine-outliner=never','-c','-x','ir',
                        str(source/'handlers.ll'),'-o',str(out)],check=True,capture_output=True)
        result=audit_object(out,manifest['functions'],self.objdump)
        self.assertEqual(result['handlers'],20)
        sections={s for a,s in ObjectFile(out.read_bytes()).symbols.values() if s.startswith('.text.')}
        self.assertGreaterEqual(len(sections),4)

    def test_cli_training_rejects_uninstrumented_object_before_execution(self):
        result=subprocess.run([sys.executable,str(ROOT/'tools/handlerc.py'),'train',
                               '--binary',str(self.root/'release/handlers.o'),
                               '--output',str(self.root/'invalid-training.profdata'),
                               '--workload',str(ROOT/'tests/test_asm_codegen.js')],capture_output=True,text=True)
        self.assertNotEqual(result.returncode,0)
        self.assertIn('no instrumentation counters',result.stderr)
        self.assertFalse((self.root/'invalid-training.profdata').exists())


    def test_all_handlers_assemble_with_the_real_dispatch_registry(self):
        specs=operations()
        for cached in (False,True):
            with self.subTest(cached=cached):
                output=self.root/('full-tos' if cached else 'full-plain')
                result=compile_handlers(self.clang,output,specs,CONTRACT,self.target,cached=cached,objdump=self.objdump)
                root_object=output/'root.o'
                command=[self.clang,'-target',self.target,'-I'+str(output),'-DCONFIG_ASM_AARCH64']
                if cached:command.append('-DCONFIG_ASM_TOS_CACHE')
                subprocess.run([*command,'-c',str(ROOT/'quickjs-asm-aarch64.S'),'-o',str(root_object)],check=True,capture_output=True)
                objects=[ObjectFile(root_object.read_bytes()),ObjectFile((output/'handlers.o').read_bytes())]
                undefined=subprocess.check_output([tool('llvm-nm',self.clang),'--undefined-only',str(output/'handlers.o')],text=True)
                required={line.split()[-1].lstrip('_') for line in undefined.splitlines() if line.split() and line.split()[-1].lstrip('_').startswith('qjs_bc_')}
                defined={name.lstrip('_') for obj in objects for name in obj.symbols}
                self.assertFalse(required-defined,'unresolved generated/native bridge symbols: '+str(sorted(required-defined)))
                # Calls retain a distinct actual dispatch PC for each opcode,
                # even though their frame algorithms share one source template.
                native=objects[1];dispatches=[]
                prefix='_' if native.format=='macho' else ''
                for phase in ('result','cleanup'):
                    for opcode in ('call','call_method','call0','call1','call2','call3'):
                        name='qjs_bc_resume_native_invoke_'+phase+'_'+opcode
                        start,section_name=native.symbols[prefix+name]
                        section=native.sections[section_name]
                        starts=[native.symbols[prefix+f['name']][0] for f in result['functions']
                                if native.symbols[prefix+f['name']][1]==section_name]
                        end=min([a for a in starts if a>start]+[section.address+section.size])
                        pcs=[address for address in range(start,end,4) if struct.unpack_from('<I',native.data,section.offset+address-section.address)[0]==0xd61f0120]
                        self.assertGreaterEqual(len(pcs),1,(phase,opcode))
                        dispatches.extend(pcs)
                self.assertGreaterEqual(len(set(dispatches)),12)
                self.assertEqual(len(dispatches),len(set(dispatches)))
                names=[n.lstrip('_') for obj in objects for n in obj.symbols if n.lstrip('_').startswith('qjs_asm_handler_')]
                self.assertEqual(len(names),250)
                self.assertEqual(len(set(names)),250)
                continuations=[f for f in result['functions'] if f.get('continuation')]
                self.assertEqual({f['name'] for f in continuations},
                                 {'qjs_bc_resume_drop','qjs_bc_resume_nip','qjs_bc_resume_nip1',
                                  *{__import__('keyed_ir').symbol(s,phase) for s in specs if __import__('keyed_ir').keyed(s) for phase in ('hash','lookup','compare','probe')},
                                  *{__import__('transition_ir').symbol(s,phase) for s in specs if s.name in ('put_field','put_array_el') for phase in ('result','fallback')},
                                  *{__import__('native_ir').symbol(p.spec.service) for p in __import__('native_ir').programs(specs,CONTRACT['constants'],re.findall(r'^DEF\((\w+),',(ROOT/'quickjs-atom.h').read_text(),re.M).index('length')+1,cached)},
                                  *{'qjs_bc_resume_'+phase+'_'+s.name for s in specs if s.name in __import__('reference_ir').NAMES for phase in __import__('reference_ir').phases(s)},
                                  *{__import__('protocol_backend').phase_name(s,b) for s in specs if s.family=='local_numeric' for g in [__import__('local_numeric').slow_graph(s,CONTRACT['constants'])] for b in [g.entry,*[node.terminator.args[3] for node in g.calls]]},
                                  *{__import__('protocol_backend').phase_name(s,b) for s in specs if s.name=='get_array_el3' for g in [__import__('protocol_ops').describe_protocol(__import__('dataclasses').replace(s,family='protocol'),CONTRACT['constants'])] for b in [g.entry,*[node.terminator.args[3] for node in g.calls]]},
                                  *{__import__('protocol_backend').phase_name(s,b) for s in specs if s.family=='protocol' for g in [__import__('protocol_ops').describe_protocol(s,CONTRACT['constants'])] for b in [g.entry,*[node.terminator.args[3] for node in g.calls]]},
                                  *({'qjs_bc_resume_unfused_cached_'+n for n in __import__('captured_branch').NAMES} if result['captured_branch_fusion'] else set()),
                                  *{'qjs_bc_resume_int_'+n for n in ('if_true','if_false','if_true8','if_false8','lnot','typeof_is_function')},
                                  *{'qjs_bc_resume_truthy_'+mode+n for mode in (('', 'cached_') if cached else ('',))
                                    for n in ('if_true','if_false','if_true8','if_false8','lnot')},
                                  *{'qjs_bc_resume_extended_'+mode+'_'+name for mode in (('plain','cached') if cached else ('plain',))
                                    for name in ('get_field','get_field2','get_length')},
                                  *{'qjs_bc_resume_service_'+s.name for s in specs if s.family in ('runtime','runtime_stack','service_plan') and s.name not in ('invalid',)},
                                  *{'qjs_bc_resume_'+phase+'_'+s.name for s in specs if s.family=='service_plan' for phase in __import__('atom_ir').phases(__import__('service_plans').PLANS[s.name])},
                                  *{'qjs_bc_resume_environment_'+phase+'_'+s.name for s in specs if s.family=='environment' for phase in __import__('environment_ir').PHASES[s.name]},
                                  *{'qjs_bc_resume_binding_'+phase+'_'+s.name for s in specs if s.family=='binding' for phase in __import__('bindings_ir').phases(s)},
                                  *{'qjs_bc_resume_release'+str(stage)+'_'+s.name for s in specs if s.family=='service_plan'
                                    for stage in range(1,1+len(__import__('service_plans').PLANS[s.name].release))}})
                self.assertEqual(result['object_audit']['handlers'],len(specs)*(2 if cached else 1)+len(continuations))

    def test_interrupt_tick_cannot_write_another_context_field(self):
        out=self.root/'interrupt-address-mutation'
        result=compile_handlers(self.clang,out,[s for s in operations() if s.name=='goto8'],CONTRACT,self.target,objdump=self.objdump)
        obj=ObjectFile((out/'handlers.o').read_bytes());section=obj.section('__text','.text');found=False
        for offset in range(section.offset,section.offset+section.size,4):
            word=struct.unpack_from('<I',obj.data,offset)[0]
            if word&0xffc003e0==0xb9000380 and ((word>>10)&0xfff)*4==CONTRACT['constants']['JS_ASM_CTX_INTERRUPT']:
                struct.pack_into('<I',obj.data,offset,word+(1<<10));found=True;break
        self.assertTrue(found,'expected a real context-counter store')
        path=self.root/'bad-interrupt-address.o';path.write_bytes(obj.data)
        with self.assertRaisesRegex(ValueError,'protected register'):
            audit_object(path,result['functions'],self.objdump)

    def test_native_SP_permission_cannot_be_widened_by_manifest(self):
        out=self.root/'native-SP-mutation'
        result=compile_handlers(self.clang,out,[s for s in operations() if s.name=='call0'],CONTRACT,self.target,objdump=self.objdump)
        functions=json.loads(json.dumps(result['functions']))
        frame=next(f for f in functions if f.get('native_role')=='frame_enter_call')
        exit=next(e for e in frame['exits'] if e['kind']=='native_frame_allocate')
        exit['instructions'][1]='mov sp, x9'
        with self.assertRaisesRegex(ValueError,'canonical frame boundary'):
            audit_object(out/'handlers.o',functions,self.objdump)

    def test_captured_fusion_is_opt_in_and_invalidates_cached_artifacts(self):
        out=self.root/'captured-option'
        specs=[s for s in operations() if s.name in ('get_var_ref0','if_false8')]
        before=compile_handlers(self.clang,out,specs,CONTRACT,self.target,cached=True,objdump=self.objdump)
        self.assertFalse(before['captured_branch_fusion'])
        self.assertFalse(any(f.get('fusion_window') for f in before['functions']))
        enabled=compile_handlers(self.clang,out,specs,CONTRACT,self.target,cached=True,objdump=self.objdump,captured_fusion=True)
        self.assertTrue(enabled['captured_branch_fusion'])
        self.assertNotEqual(before['fingerprint'],enabled['fingerprint'])
        self.assertNotEqual(before['object_sha256'],enabled['object_sha256'])
        restored=compile_handlers(self.clang,out,specs,CONTRACT,self.target,cached=True,objdump=self.objdump)
        self.assertEqual(before['object_sha256'],restored['object_sha256'])
        for cached,trace in ((False,False),(True,True)):
            disabled=compile_handlers(self.clang,out,specs,CONTRACT,self.target,cached=cached,trace=trace,
                                      objdump=self.objdump,captured_fusion=True)
            self.assertFalse(disabled['captured_branch_fusion'])
            self.assertFalse(any(f.get('fusion_window') for f in disabled['functions']))

    def test_compact_call_inlining_is_opt_in_and_invalidates_cached_artifacts(self):
        out=self.root/'inline-option'
        specs=[s for s in operations() if s.name=='call0']
        before=compile_handlers(self.clang,out,specs,CONTRACT,self.target,objdump=self.objdump)
        self.assertFalse(before['inline_compact_calls'])
        self.assertFalse(any(f.get('inline_frame') for f in before['functions']))
        enabled=compile_handlers(self.clang,out,specs,CONTRACT,self.target,objdump=self.objdump,inline_calls=True)
        self.assertTrue(enabled['inline_compact_calls'])
        self.assertNotEqual(before['fingerprint'],enabled['fingerprint'])
        self.assertNotEqual(before['object_sha256'],enabled['object_sha256'])
        restored=compile_handlers(self.clang,out,specs,CONTRACT,self.target,objdump=self.objdump)
        self.assertEqual(before['object_sha256'],restored['object_sha256'])
        traced=compile_handlers(self.clang,out,specs,CONTRACT,self.target,trace=True,objdump=self.objdump,inline_calls=True)
        self.assertFalse(traced['inline_compact_calls'])
        self.assertFalse(any(f.get('inline_frame') for f in traced['functions']))

    def test_compact_calls_inline_the_complete_hot_frame_in_both_formats(self):
        specs=[s for s in operations() if s.name in ('call0','call1','call2','call3')]
        for target in (self.target,'aarch64-unknown-linux-gnu'):
            for cached in (False,True):
                with self.subTest(target=target,cached=cached):
                    out=self.root/f'inline-{target}-{cached}'
                    result=compile_handlers(self.clang,out,specs,CONTRACT,target,cached=cached,
                                            profile_generate=True,objdump=self.objdump,inline_calls=True)
                    entries=[f for f in result['functions'] if f.get('inline_frame')]
                    self.assertEqual(len(entries),len(specs)*(2 if cached else 1))
                    for f in entries:
                        kinds=[e['kind'] for e in f['exits']]
                        self.assertEqual(kinds.count('native_frame_inline_allocate'),1)
                        self.assertEqual(kinds.count('native_inline_link'),1)
                        self.assertIn('native_frame_commit',kinds)
                        self.assertIn('native_frame_allocate',kinds)
                        self.assertFalse(any('frame_init_call' in i or 'frame_enter_call' in i
                                             for e in f['exits'] if e['kind']!='native_frame_allocate' for i in e['instructions']))
                    self.assertEqual(result['object_audit']['normal_calls'],0)

    def test_inline_link_cannot_branch_past_its_declared_entry(self):
        out=self.root/'inline-link-mutation'
        result=compile_handlers(self.clang,out,[s for s in operations() if s.name=='call0'],CONTRACT,self.target,objdump=self.objdump,inline_calls=True)
        obj=ObjectFile((out/'handlers.o').read_bytes())
        f=next(f for f in result['functions'] if f.get('inline_frame'))
        exit=next(e for e in f['exits'] if e['kind']=='native_inline_link')
        address,section=next(value for name,value in obj.symbols.items() if name.startswith(exit['symbol']))
        section=obj.sections[section];offset=section.offset+address-section.address
        self.assertEqual(struct.unpack_from('<I',obj.data,offset)[0],0x94000002)
        struct.pack_into('<I',obj.data,offset,0x94000003)
        path=out/'bad-link.o';path.write_bytes(obj.data)
        with self.assertRaisesRegex(ValueError,'invalid local dispatch branch'):
            audit_object(path,result['functions'],self.objdump)

    def test_inline_stack_switch_cannot_change_its_declared_child_register(self):
        out=self.root/'inline-SP-mutation'
        result=compile_handlers(self.clang,out,[s for s in operations() if s.name=='call0'],CONTRACT,self.target,objdump=self.objdump,inline_calls=True)
        obj=ObjectFile((out/'handlers.o').read_bytes())
        f=next(f for f in result['functions'] if f.get('inline_frame'))
        exit=next(e for e in f['exits'] if e['kind']=='native_frame_inline_allocate')
        address,section=next(value for name,value in obj.symbols.items() if name.startswith(exit['symbol']))
        section=obj.sections[section];offset=section.offset+address-section.address
        word=struct.unpack_from('<I',obj.data,offset)[0]
        self.assertEqual(word,0x9100011f)  # mov sp, x8
        struct.pack_into('<I',obj.data,offset,word+(1<<5))
        path=out/'bad-child.o';path.write_bytes(obj.data)
        with self.assertRaisesRegex(ValueError,'terminal mismatch'):audit_object(path,result['functions'],self.objdump)

    def test_inline_initialization_cannot_store_through_the_saved_parent(self):
        out=self.root/'inline-parent-mutation'
        result=compile_handlers(self.clang,out,[s for s in operations() if s.name=='call0'],CONTRACT,self.target,objdump=self.objdump,inline_calls=True)
        obj=ObjectFile((out/'handlers.o').read_bytes());section=obj.section('__text','.text')
        f=next(f for f in result['functions'] if f.get('inline_frame'))
        prefix='_' if obj.format=='macho' else '';start=obj.symbols[prefix+f['name']][0]
        allocation=next(e for e in f['exits'] if e['kind']=='native_frame_inline_allocate')
        allocated=next(a for name,(a,sec) in obj.symbols.items() if name.startswith(allocation['symbol']))
        end=min([a for name,(a,sec) in obj.symbols.items() if sec==section.name and a>start
                 and name.lstrip('_').startswith(('qjs_asm_handler_','qjs_bc_cached_','qjs_bc_resume_'))]+[section.address+section.size])
        found=False
        for offset in range(section.offset+allocated+4-section.address,section.offset+end-section.address,4):
            word=struct.unpack_from('<I',obj.data,offset)[0]
            if word&0xffc00000==0xf9400000 and ((word>>10)&0xfff)*8==CONTRACT['constants']['JS_ASM_STATE_SF']:
                struct.pack_into('<I',obj.data,offset,word&~(1<<22));found=True;break
        self.assertTrue(found,'expected parent frame link read after the child allocation')
        path=out/'bad-parent-write.o';path.write_bytes(obj.data)
        with self.assertRaisesRegex(ValueError,'store through readonly register snapshot'):
            audit_object(path,result['functions'],self.objdump)

    def test_native_poll_state_base_is_part_of_the_ABI(self):
        out=self.root/'native-poll-base'
        result=compile_handlers(self.clang,out,[s for s in operations() if s.name=='call0'],CONTRACT,self.target,objdump=self.objdump)
        functions=json.loads(json.dumps(result['functions']))
        frame=next(f for f in functions if f.get('native_role')=='frame_poll_result_call')
        frame['native_stack_bytes']=0
        with self.assertRaisesRegex(ValueError,'state base policy'):
            audit_object(out/'handlers.o',functions,self.objdump)

    def test_child_initialization_boundary_must_pass_its_parent(self):
        out=self.root/'native-parent-argument'
        result=compile_handlers(self.clang,out,[s for s in operations() if s.name=='call0'],CONTRACT,self.target,objdump=self.objdump)
        for kind in ('call','ctor'):
            with self.subTest(kind=kind):
                functions=json.loads(json.dumps(result['functions']))
                frame=next(f for f in functions if f.get('native_role')=='frame_enter_'+kind)
                exit=next(e for e in frame['exits'] if e['kind']=='native_frame_allocate')
                exit['instructions'][4]='mov x0, sp'
                with self.assertRaisesRegex(ValueError,'canonical frame boundary'):
                    audit_object(out/'handlers.o',functions,self.objdump)

    def test_cleanup_cannot_acquire_initialization_store_permission(self):
        out=self.root/'native-cleanup-area'
        result=compile_handlers(self.clang,out,[s for s in operations() if s.name=='call0'],CONTRACT,self.target,objdump=self.objdump)
        obj=ObjectFile((out/'handlers.o').read_bytes())
        function=next(f for f in result['functions'] if f.get('native_role')=='root_exit')
        start,section=next(v for n,v in obj.symbols.items() if n.endswith(function['name']))
        section=obj.sections[section];found=False
        for offset in range(section.offset+start-section.address,section.offset+section.size,4):
            word=struct.unpack_from('<I',obj.data,offset)[0]
            if word==0xf9400542:  # ldr x2, [x10, #8]: owned-slot tag in the release loop
                struct.pack_into('<I',obj.data,offset,word&~(1<<22));found=True;break
        self.assertTrue(found,'expected an owned-range tag read in real cleanup code')
        path=out/'bad-cleanup-store.o';path.write_bytes(obj.data)
        with self.assertRaisesRegex(ValueError,'store through readonly register snapshot'):
            audit_object(path,result['functions'],self.objdump)

    def test_reference_continuations_support_real_ELF_instrumentation(self):
        from reference_ir import NAMES
        specs=[s for s in operations() if s.name in NAMES]
        result=compile_handlers(self.clang,self.root/'reference-elf-profile',specs,CONTRACT,'aarch64-unknown-linux-gnu',cached=True,profile_generate=True,objdump=self.objdump)
        self.assertEqual(result['object_audit']['normal_calls'],0)
        self.assertTrue(result['object_audit']['profile_instrumentation'])
        for f in result['functions']:
            if f.get('family')=='reference':
                self.assertFalse(f['output_cached'])
                self.assertEqual(f['consumed_by_bridge'], ['input.1'] if f['phase']=='reference_second' else ['input.0','input.1'] if f['phase']=='reference_commit' else [])

    def test_protocol_boundaries_support_real_ELF_instrumentation(self):
        specs=[s for s in operations() if s.family in ('protocol','local_numeric')]
        result=compile_handlers(self.clang,self.root/'protocol-elf-profile',specs,CONTRACT,'aarch64-unknown-linux-gnu',cached=True,profile_generate=True,objdump=self.objdump)
        self.assertEqual(result['object_audit']['normal_calls'],0)
        self.assertTrue(result['object_audit']['profile_instrumentation'])

    def test_all_frame_handlers_are_audited_with_real_profile_instrumentation(self):
        specs=[s for s in operations() if s.family in ('producer','store')]
        result=compile_handlers(self.clang,self.root/'frames-train',specs,CONTRACT,self.target,cached=True,profile_generate=True,objdump=self.objdump)
        self.assertEqual(result['object_audit']['normal_calls'],0)
        self.assertTrue(result['object_audit']['profile_instrumentation'])

    def test_indexed_handlers_are_audited_in_both_modes_and_object_formats(self):
        specs=[s for s in operations() if s.family=='indexed']
        for target in (self.target,'aarch64-unknown-linux-gnu'):
            for cached in (False,True):
                with self.subTest(target=target,cached=cached):
                    out=self.root/f'indexed-{target}-{cached}'
                    result=compile_handlers(self.clang,out,specs,CONTRACT,target,cached=cached,
                                            profile_generate=True,objdump=self.objdump)
                    self.assertEqual(result['object_audit']['handlers'],len(result['functions']))
                    self.assertEqual(result['object_audit']['normal_calls'],0)
                    self.assertEqual(result['unwind_audit']['root_frame_fdes'],len(result['functions']))

    def test_stack_copy_only_writes_changed_or_appended_cells(self):
        specs=[op for op in operations() if op.name in ('dup','dup1','dup2','dup3')]
        result=compile_handlers(self.clang,self.root/'shuffle-stores',specs,CONTRACT,self.target,objdump=self.objdump)
        expected={'dup':[0,8],'dup1':[-16,-8,0,8],'dup2':[0,8,16,24],'dup3':[0,8,16,24,32,40]}
        for function in result['functions']:
            self.assertEqual(function['vm_writes'],expected[function['opcode']])
            if function['push']-function['pop']==1:
                self.assertTrue(any(e.get('stack_commit') for e in function['exits']))

    def test_original_dup_cell_is_readonly_in_actual_native_code(self):
        spec=next(op for op in operations() if op.name=='dup')
        out=self.root/'dup-readonly'
        result=compile_handlers(self.clang,out,[spec],CONTRACT,self.target,objdump=self.objdump)
        obj=ObjectFile((out/'handlers.o').read_bytes());section=obj.section('__text','.text')
        symbol=('_' if obj.format=='macho' else '')+'qjs_asm_handler_dup'
        offset=section.offset+obj.symbols[symbol][0]-section.address
        struct.pack_into('<I',obj.data,offset,0xa93f06a0) # stp x0,x1,[x21,#-16]
        path=out/'self-write.o';path.write_bytes(obj.data)
        with self.assertRaisesRegex(ValueError,'undeclared VM operand store'):audit_object(path,result['functions'],self.objdump)

    def test_frame_control_is_audited_in_both_formats_with_instrumentation(self):
        specs=[s for s in operations() if s.family in ('checked_producer','checked_store','clear_frame','marker','return','ret')]
        for target in (self.target,'aarch64-unknown-linux-gnu'):
            with self.subTest(target=target):
                result=compile_handlers(self.clang,self.root/('checked-'+target),specs,CONTRACT,target,
                                        cached=True,profile_generate=True,objdump=self.objdump)
                self.assertEqual(result['object_audit']['handlers'],2*len(specs))
                self.assertEqual(result['object_audit']['normal_calls'],0)
                gosub=next(f for f in result['functions'] if f['opcode']=='gosub')
                self.assertEqual((gosub['registry_push'],gosub['transient_push'],gosub['push']),(0,1,1))

    def test_runtime_service_continuations_support_real_ELF_profiles(self):
        specs=[s for s in operations() if s.family in ('runtime','runtime_stack','runtime_guard','suspend','sentinel')]
        result=compile_handlers(self.clang,self.root/'runtime-elf-profile',specs,CONTRACT,'aarch64-unknown-linux-gnu',
                                cached=True,profile_generate=True,objdump=self.objdump)
        self.assertEqual(result['object_audit']['normal_calls'],0)
        self.assertTrue(result['object_audit']['profile_instrumentation'])

    def test_completion_and_call_profiles_preserve_native_ABI(self):
        specs=[s for s in operations() if s.family in ('service_plan','invocation')]
        result=compile_handlers(self.clang,self.root/'completion-call-elf-profile',specs,CONTRACT,'aarch64-unknown-linux-gnu',
                                cached=True,profile_generate=True,objdump=self.objdump)
        self.assertEqual(result['object_audit']['normal_calls'],0)
        self.assertTrue(result['object_audit']['profile_instrumentation'])

    def test_binding_index_read_is_confined_to_the_prior_u16_operand(self):
        specs=[s for s in operations() if s.family=='binding']
        out=self.root/'binding-index-offset'
        result=compile_handlers(self.clang,out,specs,CONTRACT,self.target,objdump=self.objdump)
        obj=ObjectFile((out/'handlers.o').read_bytes());section=obj.section('__text','.text')
        text=subprocess.check_output([self.objdump,'-d','--no-show-raw-insn',str(out/'handlers.o')],text=True)
        addresses=[int(m[1],16) for m in re.finditer(r'^\s*([0-9a-f]+):\s+(.+)$',text,re.M)
                   if re.fullmatch(r'ldurh w\d+, \[x20, #-2\]',normalize(m[2]))]
        self.assertTrue(addresses)
        offset=section.offset+addresses[0]-section.address
        instruction=struct.unpack_from('<I',obj.data,offset)[0]
        struct.pack_into('<I',obj.data,offset,(instruction & ~(0x1ff<<12)) | ((-4 & 0x1ff)<<12))
        mutated=out/'bad-index.o';mutated.write_bytes(obj.data)
        with self.assertRaisesRegex(ValueError,'touches protected register'):
            audit_object(mutated,result['functions'],self.objdump)

    def test_binding_reference_path_pairs_value_before_classification(self):
        specs=[op for op in operations() if op.name in ('get_var','get_var_undef')]
        for cached in (False,True):
            out=self.root/('binding-reference-'+str(cached))
            result=compile_handlers(self.clang,out,specs,CONTRACT,self.target,cached=cached,objdump=self.objdump)
            obj=ObjectFile((out/'handlers.o').read_bytes());prefix='_' if obj.format=='macho' else ''
            text=subprocess.check_output([self.objdump,'-d','--no-show-raw-insn',str(out/'handlers.o')],text=True)
            instructions=[(int(m[1],16),normalize(m[2])) for m in re.finditer(r'^\s*([0-9a-f]+):\s+(.+)$',text,re.M)]
            for f in result['functions']:
                if f['continuation']:continue
                start,section=obj.symbols[prefix+f['name']]
                end=min([a for n,(a,sec) in obj.symbols.items() if sec==section and a>start and n.lstrip('_').startswith(('qjs_asm_handler_','qjs_bc_cached_','qjs_bc_resume_'))]+[obj.sections[section].address+obj.sections[section].size])
                body=[i for pc,i in instructions if start<=pc<end]
                first_branch=next(n for n,i in enumerate(body) if i.startswith(('tbz ','tbnz ','b.')))
                self.assertRegex(body[first_branch],r'^tbn?z x\d+, #63,')
                self.assertTrue(any(re.fullmatch(r'ldp x\d+, x\d+, \[x\d+\]',i) for i in body[:first_branch]))
                self.assertFalse(any(re.match(r'cmp x\d+, #4$',i) for i in body[:first_branch]))

    def test_binding_metadata_and_index_ABI_supports_ELF_profiles(self):
        specs=[s for s in operations() if s.family=='binding']
        result=compile_handlers(self.clang,self.root/'bindings-elf-profile',specs,CONTRACT,'aarch64-unknown-linux-gnu',
                                cached=True,profile_generate=True,objdump=self.objdump)
        self.assertEqual(result['object_audit']['handlers'],20)
        self.assertEqual(result['object_audit']['normal_calls'],0)

    def test_environment_borrows_and_owned_results_support_ELF_profiles(self):
        specs=[s for s in operations() if s.family=='environment']
        result=compile_handlers(self.clang,self.root/'environment-elf-profile',specs,CONTRACT,'aarch64-unknown-linux-gnu',
                                cached=True,profile_generate=True,objdump=self.objdump)
        self.assertEqual(result['object_audit']['handlers'],13)
        self.assertEqual(result['object_audit']['normal_calls'],0)

    def test_composite_operand_PC_increment_is_audited_from_machine_code(self):
        spec=next(s for s in operations() if s.name=='throw_error')
        out=self.root/'composite-mutation'
        result=compile_handlers(self.clang,out,[spec],CONTRACT,self.target,objdump=self.objdump)
        obj=ObjectFile((out/'handlers.o').read_bytes());section=obj.section('__text','.text')
        address=obj.symbols[('_' if obj.format=='macho' else '')+'qjs_asm_handler_throw_error'][0]
        offset=section.offset+address-section.address
        word=struct.unpack_from('<I',obj.data,offset)[0]
        self.assertEqual(word & 0xffe00c00,0xb8400400) # first composite u32 post-index load
        struct.pack_into('<I',obj.data,offset,(word & ~(0x1ff<<12)) | (1<<12))
        path=out/'bad-width.o';path.write_bytes(obj.data)
        with self.assertRaisesRegex(ValueError,'composite operand decoder'):audit_object(path,result['functions'],self.objdump)

    def test_composite_error_decoders_support_ELF_profiles(self):
        specs=[s for s in operations() if s.family=='error']
        result=compile_handlers(self.clang,self.root/'error-elf-profile',specs,CONTRACT,'aarch64-unknown-linux-gnu',
                                cached=True,profile_generate=True,objdump=self.objdump)
        self.assertEqual(result['object_audit']['handlers'],2)
        self.assertEqual(result['object_audit']['normal_calls'],0)

    def test_unsigned_bank_index_decoder_cannot_be_replaced_with_signed(self):
        with self.assertRaisesRegex(CompileError,'decoder differs'):
            compile_handlers(self.clang,self.root/'bad-decoder',[Operation('get_loc8','producer',0,bank='locals',decoder='i8')],CONTRACT,self.target,objdump=self.objdump)

    def test_readonly_frame_bank_store_is_rejected_from_actual_code(self):
        spec=next(s for s in operations() if s.name=='get_loc0')
        out=self.root/'frame-mutation'
        result=compile_handlers(self.clang,out,[spec],CONTRACT,self.target,objdump=self.objdump)
        obj=ObjectFile((out/'handlers.o').read_bytes());section=obj.section('__text','.text')
        name=('_' if obj.format=='macho' else '')+'qjs_asm_handler_get_loc0'
        address=obj.symbols[name][0];struct.pack_into('<I',obj.data,section.offset+address-section.address,0xf9000320)
        mutated=out/'mutated.o';mutated.write_bytes(obj.data)
        with self.assertRaisesRegex(ValueError,'undeclared frame bank'):
            audit_object(mutated,result['functions'],self.objdump)

    def test_registry_mismatch_is_rejected_before_compiling(self):
        with self.assertRaisesRegex(CompileError,'stack effect differs'):
            compile_handlers(self.clang,self.root/'bad',[Operation('add','numeric',1)],CONTRACT,self.target,objdump=self.objdump)


if __name__=='__main__':unittest.main()
