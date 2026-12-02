"""Typed handler IR and verifier, independent of LLVM and physical registers.

Values have generated SSA identities. Authors use blocks, typed operations and
VM operands; ownership and tag refinements are checked on every CFG edge.
"""
from dataclasses import dataclass, field
from enum import Enum
import inspect
from pathlib import Path


class CompileError(ValueError):
    pass


class InputEffect(Enum):
    DISCARD_NUMBER = 'discard_proven_number'
    RELEASE = 'release_owned_value'
    KEEP = 'preserve_stack_owner'
    TRANSFER = 'move_owner_to_frame'
    SERVICE = 'existing_semantic_service_stack_protocol'


class Type(Enum):
    BOOL = 'i1'
    U8 = 'i8'
    U16 = 'i16'
    I32 = 'i32'
    I64 = 'i64'
    F32 = 'float'
    F64 = 'double'


@dataclass(frozen=True)
class Pointer:
    kind: str

    @property
    def value(self):
        return 'ptr'


@dataclass(frozen=True)
class TupleType:
    fields: tuple

    @property
    def value(self):
        return '{' + ', '.join(t.value for t in self.fields) + '}'


I1, I8, I16, I32, I64, F32, F64 = tuple(Type)
OBJECT = Pointer('object')
SHAPE = Pointer('shape')
PROPERTY = Pointer('shape_property')
SLOT = Pointer('value')
BYTES = Pointer('bytes')
HEAP = Pointer('heap')
BYTECODE = Pointer('bytecode')
FEEDBACK = Pointer('feedback')
FEEDBACK_SLOT = Pointer('feedback_slot')
IC_HANDLER = Pointer('ic_handler')
IC_CELL = Pointer('ic_validity')
MEGA_CACHE = Pointer('ic_megacache')


@dataclass(frozen=True)
class Value:
    type: object
    id: int = -1
    literal: object = None
    scope: object = None

    @property
    def constant(self):
        return self.id < 0


@dataclass(frozen=True)
class Operand:
    slot: int  # zero is the top value; the physical storage is a lowering choice

    @property
    def owner(self):
        return f'input.{self.slot}'


FRAME_BANKS=frozenset(['locals','args','constants','var_refs'])
DECODERS={'u8':(I32,1),'u16':(I32,2),'i8':(I32,1),'i16':(I32,2),'i32':(I32,4),'u32':(I32,4)}
DECODER_COMPONENTS={'atom_u8':('u32','u8'),'atom_u16':('u32','u16'),
                    'atom_label_u8':('u32','i32','u8'),'npop_u16':('u16','u16')}
DECODERS.update({kind:(TupleType(tuple(DECODERS[part][0] for part in parts)),sum(DECODERS[part][1] for part in parts)) for kind,parts in DECODER_COMPONENTS.items()})


@dataclass(frozen=True)
class FrameRoot:
    bank: str

    @property
    def owner(self):return 'frame.'+self.bank


@dataclass(frozen=True)
class JSValue:
    payload: Value
    tag: Value
    ownership: str
    token: str = ''
    dependencies: frozenset = frozenset()


@dataclass
class Instruction:
    op: str
    result: Value
    args: tuple = ()
    attrs: dict = field(default_factory=dict)
    source: tuple = ()


@dataclass
class Terminator:
    op: str
    args: tuple = ()
    attrs: dict = field(default_factory=dict)
    source: tuple = ()


@dataclass(eq=False)
class Block:
    id: int
    name: str
    instructions: list = field(default_factory=list)
    terminator: Terminator | None = None

    def __hash__(self):
        return self.id


@dataclass
class Program:
    spec: object
    blocks: list
    inputs: tuple
    fields: dict
    borrow_roots: frozenset = frozenset()
    entry_abi: str = 'stack'
    release_stage: int = 0
    phase: str = ''

    @property
    def consumed_slots(self):
        if self.spec.family=='reference':
            from reference_ir import release_order
            return frozenset({0,1}-set(release_order(self.phase)))
        if self.spec.family=='binding' and self.phase=='set':return frozenset([0])
        if self.spec.family!='service_plan' or self.entry_abi in ('stack','keyed','transition') or self.phase=='atom':return frozenset()
        from service_plans import PLANS
        plan=PLANS[self.spec.name]
        return frozenset(plan.consumed+plan.release[:self.release_stage])

    @property
    def entry(self):
        return self.blocks[0]


@dataclass(frozen=True)
class Field:
    base: Pointer
    type: object
    offset: str | int


FIELDS = {
    'object.shape': Field(OBJECT, SHAPE, 'JS_ASM_OBJECT_SHAPE'),
    'object.values': Field(OBJECT, SLOT, 'JS_ASM_OBJECT_PROP'),
    'object.flags': Field(OBJECT, I8, 'JS_ASM_OBJECT_FLAGS'),
    'object.class': Field(OBJECT, I16, 'JS_ASM_OBJECT_CLASS'),
    'cfunc.code': Field(OBJECT, I64, 'JS_ASM_CFUNC_FUNCTION'),
    'cfunc.prototype': Field(OBJECT, I8, 'JS_ASM_CFUNC_CPROTO'),
    'object.htmldda': Field(OBJECT, I8, 'JS_ASM_OBJECT_HTMLDDA'),
    'array.count': Field(OBJECT, I32, 'JS_ASM_ARRAY_COUNT'),
    'array.capacity': Field(OBJECT, I32, 'JS_ASM_ARRAY_CAPACITY'),
    'array.values': Field(OBJECT, SLOT, 'JS_ASM_ARRAY_VALUES'),
    'array.data': Field(OBJECT, BYTES, 'JS_ASM_ARRAY_VALUES'),
    'shape.mask': Field(SHAPE, I32, 'JS_ASM_SHAPE_HASH_MASK'),
    'shape.prototype': Field(SHAPE, OBJECT, 'JS_ASM_SHAPE_PROTO'),
    'shape.identity': Field(SHAPE, I64, 'JS_ASM_SHAPE_ID'),
    'feedback.code': Field(FEEDBACK, BYTES, 'JS_ASM_FEEDBACK_CODE'),
    'feedback.count': Field(FEEDBACK, I32, 'JS_ASM_FEEDBACK_COUNT'),
    'ic.state': Field(FEEDBACK_SLOT, I8, 'JS_ASM_IC_STATE'),
    'ic.count': Field(FEEDBACK_SLOT, I8, 'JS_ASM_IC_COUNT'),
    'ic.polymorphic': Field(FEEDBACK_SLOT, IC_HANDLER, 'JS_ASM_IC_POLY'),
    'handler.key': Field(IC_HANDLER, I32, 'JS_ASM_IC_KEY'),
    'handler.shape': Field(IC_HANDLER, I64, 'JS_ASM_IC_SHAPE'),
    'handler.class': Field(IC_HANDLER, I16, 'JS_ASM_IC_CLASS'),
    'handler.validity': Field(IC_HANDLER, IC_CELL, 'JS_ASM_IC_VALIDITY'),
    'cell.valid': Field(IC_CELL, I32, 'JS_ASM_IC_CELL_VALID'),
    'handler.kind': Field(IC_HANDLER, I8, 'JS_ASM_IC_KIND'),
    'handler.guard': Field(IC_HANDLER, I32, 'JS_ASM_IC_GUARD'),
    'property.atom': Field(PROPERTY, I32, 'JS_ASM_SHAPE_PROP_ATOM'),
    'property.flags': Field(PROPERTY, I32, 0),
    'string.length': Field(BYTES, I32, 0),
    'bytecode.code': Field(BYTECODE, BYTES, 'JS_ASM_B_CODE'),
    'bytecode.length': Field(BYTECODE, I32, 'JS_ASM_B_CODE_LEN'),
}

STATE_FIELDS={'bytecode':(BYTECODE,'JS_ASM_STATE_B'),'argv':(SLOT,'JS_ASM_ARGV')}
STATE_SLOTS={'this':'JS_ASM_THIS_OBJECT','new_target':'JS_ASM_NEW_TARGET'}
STATE_SCALARS={'argc':(I32,'JS_ASM_ARGC'),'new_target_tag':(I64,('JS_ASM_NEW_TARGET','JS_ASM_VALUE_TAG'))}


def c(value, type=I64):
    return Value(type, literal=value)


def source():
    # Record the authoring location, not the builder's implementation lines.
    frame = inspect.currentframe().f_back
    while frame and Path(frame.f_code.co_filename).name == 'ir.py':
        frame = frame.f_back
    return (frame.f_code.co_filename, frame.f_lineno) if frame else ('', 0)


class Builder:
    def __init__(self, spec, fields=None,entry_abi='stack'):
        self.spec = spec
        self.entry_abi=entry_abi
        self.fields = fields or FIELDS
        self.blocks = []
        self.serial = 0
        self.scope = object()
        self.borrow_roots = set()
        self.inputs = tuple(Operand(i) for i in range(spec.pop))
        self.current = self.block('entry')

    def block(self, name):
        b = Block(len(self.blocks), name)
        self.blocks.append(b)
        return b

    def at(self, block):
        self.current = block
        return self

    def emit(self, op, type, *args, **attrs):
        if self.current.terminator is not None:
            raise CompileError(f'{self.spec.name}/{self.current.name}: instruction after terminator')
        value = Value(type, self.serial, scope=self.scope)
        self.serial += 1
        self.current.instructions.append(Instruction(op, value, args, attrs, source()))
        return value

    def end(self, op, *args, **attrs):
        if self.current.terminator:
            raise CompileError(f'{self.spec.name}/{self.current.name}: duplicate terminator')
        self.current.terminator = Terminator(op, args, attrs, source())

    def jump(self, target):
        self.end('jump', target)

    def branch(self, condition, yes, no, likely=None):
        self.end('branch', condition, yes, no, likely=likely)

    def guard(self, condition, failure, likely=True):
        success = self.block('guard_ok')
        self.branch(condition, success, failure, likely)
        self.at(success)

    def merge(self, type, incoming):
        # Block arguments are represented as checked phi nodes only in the IR
        # layer. Neither author code nor lowering invents SSA variable names.
        return self.emit('phi', type, **{'incoming': list(incoming)})

    def add_incoming(self, value, incoming, predecessor):
        instruction = next(i for b in self.blocks for i in b.instructions if i.result == value)
        if instruction.op != 'phi':
            raise CompileError('loop input must be a merge value')
        instruction.attrs['incoming'].append((incoming, predecessor))

    def read(self, operand, kind):
        types = {'tag': I64, 'bits': I64, 'int': I32, 'small_int': I32, 'float': F64}
        return self.emit('operand', types[kind], operand, kind=kind)

    def tag_in(self, operand, tags):
        return self.emit('tag_in', I1, operand, tags=frozenset(tags))

    def binary(self, op, a, b):
        return self.emit(op, a.type, a, b)

    def compare(self, predicate, a, b):
        return self.emit('compare', I1, a, b, predicate=predicate)

    def cast(self, op, value, type):
        return self.emit(op, type, value)

    def choose(self, condition, yes, no):
        return self.emit('select', yes.type, condition, yes, no)

    def checked(self, op, a, b):
        pair = self.emit('checked', TupleType((I32, I1)), a, b, instruction=op)
        return self.emit('extract', I32, pair, index=0), self.emit('extract', I1, pair, index=1)

    def pointer(self, operand, kind):
        return self.emit('operand_pointer', kind, operand)

    def load_field(self, field, base):
        return self.emit('field', self.fields[field].type, base, field=field)

    def address(self, base, index, scale=1, offset=0, kind=BYTES):
        return self.emit('address', kind, base, index, scale=scale, offset=offset)

    def load(self, pointer, type):
        return self.emit('load', type, pointer)

    def load_value(self, pointer, anchor):
        payload = self.emit('load_payload', I64, pointer)
        tag = self.emit('load_tag', I64, pointer)
        return JSValue(payload, tag, 'borrowed', dependencies=frozenset([anchor.owner]))

    def decode(self, kind):
        return self.emit('decode',DECODERS[kind][0],kind=kind)

    def frame_slot(self, bank, index):
        self.borrow_roots.add(FrameRoot(bank).owner)
        return self.emit('frame_slot',SLOT,index,bank=bank)

    def realm_string_prototype(self):
        # The executing bytecode owns its realm throughout this no-C region.
        self.borrow_roots.add(FrameRoot('realm').owner)
        return self.emit('realm_string_prototype',SLOT)

    def operand_value(self, operand):
        return JSValue(self.read(operand,'bits'),self.read(operand,'tag'),
                       'borrowed',dependencies=frozenset([operand.owner]))

    def move_operand(self, operand):
        value=self.operand_value(operand)
        return JSValue(value.payload,value.tag,'input',operand.owner,value.dependencies)

    def write_frame(self, pointer, value):
        # Atomic commit effect: install the new owned value, then release the
        # old slot owner. Destruction is a declared cold boundary.
        self.end('write_frame',pointer,value)

    def retain(self, value):
        # A retain is a semantic operation, not an unchecked IR store. Lowering
        # handles the immediate/refcounted split without changing this CFG.
        token = self.emit('retain', I1, value)
        return JSValue(value.payload, value.tag, 'owned', f'temp.{token.id}', value.dependencies)

    def immediate(self, payload, tag):
        if payload.type == I32:
            payload = c(payload.literal & 0xffffffff, I64) if payload.constant else self.cast('zext', payload, I64)
        return JSValue(payload, tag if isinstance(tag, Value) else c(tag), 'immediate')

    def finish(self, result):
        self.end('finish', result)

    def slow(self):
        self.end('slow')

    def build(self):
        result = Program(self.spec, self.blocks, self.inputs, self.fields, frozenset(self.borrow_roots),self.entry_abi,getattr(self,'release_stage',0),getattr(self,'phase',''))
        verify(result)
        return result


# All valid tags in the supported 16-byte QuickJS layout. Unexpected/untrusted
# bytecode is outside this interpreter's contract, as in the original backend.
TAGS = frozenset([-9, -8, -7, -6, -3, -2, -1, *range(9)])
NUMERIC = frozenset([0, 8])
SMALL_INT = frozenset([0, 1, 2])
INTEGER_BINARY = frozenset(['add','sub','mul','and','or','xor','shl','ashr','lshr','sdiv','srem'])
FLOAT_BINARY = frozenset(['fadd','fsub','fmul','fdiv'])


def successors(block):
    t = block.terminator
    return t.args if t and t.op == 'jump' else t.args[1:] if t and t.op == 'branch' else ()


def value_uses(item):
    for arg in item.args:
        if isinstance(arg, Value):
            yield arg
        elif isinstance(arg, JSValue):
            yield arg.payload
            yield arg.tag


def verify(program):
    """Verify types/SSA first, then tag refinements and linear ownership."""
    if getattr(program,'dialect',None)=='protocol':return program.verify()
    name = program.spec.name
    complex_abi=(program.entry_abi=='truthy_complex' and program.spec.family in ('flow','logical') and program.spec.service=='truthy')
    service_abi=False
    if program.spec.family in ('runtime','runtime_stack','service_plan') and program.spec.service:
        from runtime_ir import SERVICES
        service_abi=program.entry_abi=='service_'+SERVICES[program.spec.service].result
    binding_abi=False
    if program.spec.family=='binding' and program.phase:
        from bindings_ir import phases
        expected='binding_value' if program.phase=='get' else 'binding_info' if program.phase=='info' else 'binding_int'
        binding_abi=program.phase in phases(program.spec) and program.entry_abi==expected
    environment_abi=False
    if program.spec.family=='environment' and program.phase:
        from environment_ir import PHASES,abi
        environment_abi=program.phase in PHASES[program.spec.name] and program.entry_abi==abi(program.phase)
    atom_abi=False
    if program.spec.family=='service_plan' and program.phase in ('atom','property'):
        from service_plans import PLANS
        plan=PLANS[program.spec.name]
        atom_abi=plan.atom_slot is not None and program.entry_abi==('atom_result' if program.phase=='atom' else 'atom_property_'+plan.result)
    from keyed_ir import valid as keyed_valid
    keyed_abi=keyed_valid(program)
    from transition_ir import valid as transition_valid
    transition_abi=transition_valid(program)
    from field_backend import valid as field_valid
    field_abi=field_valid(program)
    from native_ir import valid as native_valid
    native_abi=native_valid(program)
    if program.spec.family=='native' and not native_abi:raise CompileError(f'{name}: undeclared native continuation ABI')
    from reference_ir import valid as reference_valid
    reference_abi=reference_valid(program)
    if program.spec.family=='reference' and not reference_abi:raise CompileError(f'{name}: undeclared comparison continuation ABI')
    from captured_branch import valid as fusion_valid
    fusion_abi=fusion_valid(program)
    if program.spec.family=='fusion' and not fusion_abi:raise CompileError(f'{name}: undeclared fusion ABI')
    if not transition_abi and not keyed_abi and not field_abi and not fusion_abi and not native_abi and not reference_abi and not service_abi and not complex_abi and not binding_abi and not environment_abi and not atom_abi and (program.entry_abi not in ('stack','int_result') or program.entry_abi=='int_result' and
        (program.spec.service not in ('truthy','typeof_object') or program.spec.family not in ('flow','logical','predicate'))):
        raise CompileError(f'{name}: undeclared runtime result ABI')
    def fail(block, message):
        location=block.instructions[0].source if block.instructions else block.terminator.source if block.terminator else ()
        prefix=f'{location[0]}:{location[1]}: ' if location else ''
        raise CompileError(f'{prefix}{name}/{block.name}: {message}')
    if len(program.spec.input_effects)!=len(program.inputs):
        raise CompileError(f'{name}: input effects do not match operand count')
    blocks = set(program.blocks)
    if len({b.id for b in blocks}) != len(program.blocks):
        raise CompileError(f'{name}: duplicate block identity')
    predecessors = {b: set() for b in blocks}
    for b in program.blocks:
        if not b.terminator:
            fail(b, 'unterminated block')
        for target in successors(b):
            if target not in blocks:
                fail(b, 'branch to foreign block')
            predecessors[target].add(b)
    reachable, queue = set(), [program.entry]
    while queue:
        b = queue.pop()
        if b not in reachable:
            reachable.add(b)
            queue.extend(successors(b))
    if reachable != blocks:
        fail(next(iter(blocks-reachable)), 'unreachable block')
    dom = {b: ({b} if b == program.entry else set(blocks)) for b in blocks}
    changed = True
    while changed:
        changed = False
        for b in program.blocks[1:]:
            new = {b} | set.intersection(*(dom[p] for p in predecessors[b]))
            if new != dom[b]:
                dom[b] = new
                changed = True
    roots=frozenset(FrameRoot(i.attrs['bank']).owner for b in program.blocks for i in b.instructions if i.op=='frame_slot')
    if any(i.op=='binding_slot' for b in program.blocks for i in b.instructions):roots |= frozenset([FrameRoot('var_refs').owner])
    allowed_roots={FrameRoot(bank).owner for bank in FRAME_BANKS}
    if any(i.op in ('runtime_megacache','key_lookup','key_compare') for b in program.blocks for i in b.instructions):
        roots |= frozenset([FrameRoot('ic_runtime').owner]);allowed_roots.add(FrameRoot('ic_runtime').owner)
    if any(i.op=='frame_feedback' for b in program.blocks for i in b.instructions):
        roots |= frozenset([FrameRoot('feedback').owner]);allowed_roots.add(FrameRoot('feedback').owner)
    if any(i.op=='realm_string_prototype' for b in program.blocks for i in b.instructions):
        roots |= frozenset([FrameRoot('realm').owner]);allowed_roots.add(FrameRoot('realm').owner)
    if program.spec.family=='invocation':
        roots |= frozenset([FrameRoot('invocation').owner])
        allowed_roots.add(FrameRoot('invocation').owner)
    if program.spec.family=='service_plan' and program.spec.name=='copy_data_properties' and program.entry_abi=='stack':
        roots |= frozenset([FrameRoot('operand_selection').owner]);allowed_roots.add(FrameRoot('operand_selection').owner)
    if program.spec.family=='environment':
        from environment_ir import BORROWS
        env_roots=frozenset(FrameRoot('state.'+i.attrs['field']).owner for b in program.blocks for i in b.instructions if i.op=='state_slot')
        if program.phase in BORROWS:env_roots |= frozenset([FrameRoot(BORROWS[program.phase]).owner])
        roots |= env_roots;allowed_roots.update(env_roots)
    if program.borrow_roots!=roots or not roots <= allowed_roots:
        fail(program.entry,'invalid frame borrow roots')
    decoders=[i for b in program.blocks for i in b.instructions if i.op in ('decode','atom','branch_offset','label_position')]
    from operations import has_feedback
    ordinary_bytes=program.spec.pc_advance-(4 if has_feedback(program.spec.name) and program.spec.family!='native' else 0)
    if len(decoders)!=int((ordinary_bytes>0 or program.spec.family=='field') and not service_abi and not binding_abi and not environment_abi and not atom_abi and not field_abi and not fusion_abi and not keyed_abi and not transition_abi):
        fail(program.entry,'bytecode operand must be decoded exactly once')
    feedback_decoders=[(b,i) for b in program.blocks for i in b.instructions if i.op=='feedback_index']
    if len(feedback_decoders)!=int(has_feedback(program.spec.name) and program.entry_abi=='stack'):
        fail(program.entry,'feedback operand must be decoded exactly once')
    if feedback_decoders and feedback_decoders[0][0] is not program.entry:
        fail(program.entry,'feedback operand must be decoded before any semantic branch')
    definitions = {}
    for b in program.blocks:
        for pos,i in enumerate(b.instructions):
            if i.result.id in definitions:
                fail(b, 'duplicate SSA value')
            definitions[i.result.id] = (b, pos, i)
    def use(b, pos, v):
        if v.constant:
            if isinstance(v.type, Type) and v.type not in (F32,F64):
                width = int(v.type.value[1:])
                if not isinstance(v.literal, (int,bool)) or not -(1 << (width-1)) <= v.literal < 1 << width:
                    fail(b, f'invalid {v.type.value} constant {v.literal}')
            if isinstance(v.type, Pointer) and v.literal != 0:
                fail(b, 'only null pointer constants are supported')
            return
        if v.id not in definitions or definitions[v.id][2].result != v:
            fail(b, 'unknown or mistyped SSA value')
        db,dp,_ = definitions[v.id]
        if db not in dom[b] or db == b and dp >= pos:
            fail(b, f'value {v.id} does not dominate its use')
    for b in program.blocks:
        nonphi = False
        for pos,i in enumerate(b.instructions):
            if i.op == 'phi':
                if nonphi:
                    fail(b,'merge values must precede other instructions')
                incoming = i.attrs['incoming']
                if len(incoming) != len(predecessors[b]) or {p for _,p in incoming} != predecessors[b]:
                    fail(b,'merge predecessors do not match CFG')
                for v,p in incoming:
                    if v.type != i.result.type:
                        fail(b,'merge type mismatch')
                    use(p,len(p.instructions)+1,v)
            else:
                nonphi = True
                for v in value_uses(i):
                    use(b,pos,v)
            check_types(program,b,i,fail,definitions,dom)
        for v in value_uses(b.terminator):
            use(b,len(b.instructions)+1,v)
        t=b.terminator
        if t.op == 'branch' and t.args[0].type != I1:
            fail(b,'branch condition must be boolean')
        if t.op not in ('branch','jump','finish','slow','write_frame','stack_commit','flow','return','push_jump','return_to_pc','service','runtime_finish','runtime_stack_finish','raise','guard_pass','suspend','complete_service','invoke','truthy_continue','binding_call','binding_set_finish','binding_raise','guard_noop','throw_value','identity','skip_service','environment_call','environment_finish','environment_raise','error_service','plan_error','atom_convert','atom_property','atom_free','atom_raise','atom_guard_error','atom_alternate','heap_complete','typed_complete','field_accessor','field_extended','ic_miss','ic_special','keyed_start','keyed_result','keyed_route','keyed_candidates','keyed_compared','keyed_fail','keyed_heap_complete','store_transition','transition_raise','transition_decline','fusion_branch','fusion_miss','local_number_store','local_coerce','reference_finish','reference_service','native_service','native_jump','native_dispatch','native_raise','native_raise_sp','native_property_commit','native_ic_fallback','native_ic_miss','native_getter_invoke','native_call_done','native_ctor_enter','native_frame_return','native_frame_slow','native_frame_poll','native_frame_poll_abort','native_frame_poll_resume','native_frame_overflow','native_frame_allocate','native_inline_slow','native_builtin_fallback','native_builtin_result','native_builtin_push_grow','native_frame_commit','native_root_commit','native_root_rebase','native_root_adjust_exit','native_root_epilogue','native_action_sp','native_flow_commit','native_flow_poll'):
            fail(b,'unknown terminator')
        if t.op in ('keyed_start','keyed_result','keyed_route','keyed_candidates','keyed_compared','keyed_fail'):
            from keyed_ir import verify_terminal
            verify_terminal(program,b,t,fail)
        if t.op=='ic_special':
            from feedback_ir import verify_special
            verify_special(program,b,t,fail,definitions)
        if t.op=='field_accessor':
            from field_getters import verify_terminal
            verify_terminal(program,b,t,fail)
        if t.op in ('field_extended','ic_miss'):
            from field_backend import verify_terminal
            verify_terminal(program,b,t,fail,definitions)
        if t.op in ('fusion_branch','fusion_miss'):
            from captured_branch import verify_terminal
            verify_terminal(program,b,t,fail,definitions,dom)
        if t.op.startswith('native_'):
            from native_ir import verify_terminal
            verify_terminal(program,b,t,fail)
        if t.op in ('reference_finish','reference_service'):
            from reference_ir import verify_terminal
            verify_terminal(program,b,t,fail)
        if t.op in ('local_number_store','local_coerce'):
            from local_numeric import verify_terminal
            verify_terminal(program,b,t,fail,definitions,dom)
        if t.op in ('store_transition','transition_raise','transition_decline'):
            from transition_ir import verify_terminal
            verify_terminal(program,b,t,fail,definitions)
        if t.op=='keyed_heap_complete':
            if program.spec.name!='put_array_el' or program.spec.family!='service_plan' or len(t.args)!=1 or not isinstance(t.args[0],JSValue):fail(b,'undeclared keyed replaced-owner completion')
        if t.op=='heap_complete':
            if program.spec.name not in ('put_field','put_array_el') or program.spec.family!='service_plan' or len(t.args)!=1 or not isinstance(t.args[0],JSValue):fail(b,'undeclared replaced-owner completion')
        if t.op=='typed_complete':
            from typed_store import verify_terminal
            verify_terminal(program,b,t,fail,definitions,dom)
        if t.op in ('atom_convert','atom_property','atom_free','atom_raise','atom_guard_error','atom_alternate'):
            from atom_ir import verify_terminal
            verify_terminal(program,b,t,fail)
        if t.op=='error_service':
            from error_ir import verify_terminal
            verify_terminal(program,b,t,fail)
        if t.op in ('environment_call','environment_finish','environment_raise'):
            from environment_ir import verify_terminal
            verify_terminal(program,b,t,fail)
        if t.op=='guard_noop' and (t.args or program.spec.family!='constructor_guard' or program.spec.pop or program.spec.push):
            fail(b,'no-op guard exit differs from its opcode contract')
        if t.op=='throw_value' and (program.spec.family!='throw' or len(t.args)!=1 or not isinstance(t.args[0],JSValue)):
            fail(b,'throw requires its original owned operand')
        if t.op in ('binding_call','binding_set_finish','binding_raise'):
            from bindings_ir import verify_terminal
            verify_terminal(program,b,t,fail)
        if t.op=='truthy_continue' and (t.args or program.entry_abi!='stack' or program.spec.family not in ('flow','logical') or program.spec.service!='truthy' or program.spec.pop!=1):
            fail(b,'complex truthiness requires its declared owner-preserving continuation')
        if t.op=='invoke':
            from invocation import verify_terminal
            verify_terminal(program,b,t,fail)
        if t.op in ('service','runtime_finish','runtime_stack_finish','raise','guard_pass','suspend','complete_service','identity','skip_service','plan_error'):
            from runtime_ir import verify_terminal
            verify_terminal(program,b,t,fail)
        if t.op=='flow' and (program.spec.family!='flow' or len(t.args)!=1 or t.args[0].type!=I64):
            fail(b,'control flow requires a declared relative i64 displacement')
        if t.op=='return' and (program.spec.family!='return' or len(t.args)!=1 or not isinstance(t.args[0],JSValue)):
            fail(b,'frame return requires its declared owned JSValue')
        if t.op=='push_jump' and (program.spec.family!='marker' or program.spec.name!='gosub' or len(t.args)!=2 or not isinstance(t.args[0],JSValue) or t.args[1].type!=I64):
            fail(b,'subroutine entry requires a return marker and code position')
        if t.op=='return_to_pc' and (program.spec.family!='ret' or len(t.args)!=1 or t.args[0].type!=I64):
            fail(b,'subroutine return requires a checked code position')
        if t.op in ('return','push_jump') and (t.args[0].payload.type!=I64 or t.args[0].tag.type!=I64):
            fail(b,'frame/code marker values require two i64 lanes')
        if t.op=='slow' and t.args and (program.spec.family not in ('checked_producer','checked_store') or len(t.args)!=1 or t.args[0].type!=I32):
            fail(b,'error service arguments differ from its declared decoder ABI')
        if t.op=='stack_commit':
            mapping=program.spec.stack_map
            if program.spec.family!='shuffle' or len(t.args)!=program.spec.push or len(mapping)!=len(t.args):
                fail(b,'stack transformation differs from operation descriptor')
            if any(not isinstance(v,JSValue) or v.payload.type!=I64 or v.tag.type!=I64 for v in t.args):
                fail(b,'stack transformation requires JSValues')
            if any(not isinstance(slot,int) or not 0<=slot<program.spec.pop for slot in mapping):
                fail(b,'stack transformation reads outside its input window')
        if t.op=='write_frame':
            if len(t.args)!=2 or t.args[0].type!=SLOT or not isinstance(t.args[1],JSValue):
                fail(b,'frame write requires a slot and owned JSValue')
            if program.spec.family not in ('store','checked_store','clear_frame','binding') or program.spec.bank=='constants' or program.spec.pop!=(0 if program.spec.family=='clear_frame' else 1):
                fail(b,'frame write is not permitted by the operation descriptor')
            pointer=t.args[0]
            if pointer.constant or definitions[pointer.id][2].op not in ('frame_slot','binding_slot'):
                fail(b,'frame destination must be a declared frame slot')
            if t.args[1].payload.type!=I64 or t.args[1].tag.type!=I64:
                fail(b,'frame value must contain two i64 values')
        if t.op=='slow' and program.spec.family in ('producer','store','clear_frame','marker','return','shuffle'):
            fail(b,'frame operations have no implicit slow service')
        if t.op=='slow' and program.spec.family in ('flow','logical','predicate') and not program.spec.service:
            fail(b,'operation has no declared runtime service')
        if t.op == 'finish':
            result=t.args[0]
            if isinstance(result, JSValue):
                if result.payload.type != I64 or result.tag.type != I64:
                    fail(b,'JSValue must contain two i64 values')
            elif not isinstance(result, Value) or result.type not in (I1,I32,F64):
                fail(b,'unsupported result type')
    verify_effects(program, definitions, fail)


def check_types(program,b,i,fail,definitions,dom):
    args, t = i.args, i.result.type
    if i.op=='field' and i.attrs.get('field')=='cell.valid':
        from transition_ir import verify_cell_load
        verify_cell_load(program,b,i,fail,definitions)
    if i.op=='array_property_slot':
        from own_property import verify
        verify(program,b,i,fail,definitions);return
    if i.op in ('transition_result','transition_slot','transition_atom'):
        from transition_ir import verify_instruction
        verify_instruction(program,b,i,fail,definitions);return
    if i.op in ('key_hash','key_lookup','key_compare','normalized_atom','lookup_hash','lookup_candidate'):
        from keyed_ir import verify_instruction
        verify_instruction(program,b,i,fail);return
    if i.op in ('frame_feedback','feedback_index','feedback_snapshot','runtime_megacache','ic_property_slot'):
        from feedback_ir import verify_instruction
        verify_instruction(program,b,i,fail,definitions,dom)
        return
    if i.op in ('operand', 'tag_in', 'operand_pointer'):
        if len(args)!=1 or args[0] not in program.inputs:
            fail(b,'invalid operand slot')
        if i.op=='operand':
            types={'tag':I64,'bits':I64,'int':I32,'small_int':I32,'float':F64}
            if i.attrs.get('kind') not in types or t!=types[i.attrs['kind']]:
                fail(b,'operand read type mismatch')
        elif i.op=='tag_in':
            if t!=I1 or not i.attrs.get('tags',set()) <= TAGS:
                fail(b,'invalid tag test')
        elif not isinstance(t,Pointer):
            fail(b,'operand pointer must have a pointer type')
        return
    if i.op in ('fusion_pc','fusion_peek'):
        from captured_branch import verify_instruction
        verify_instruction(program,b,i,fail,definitions,dom)
        return
    if i.op in ('heap_replace','array_length_store','array_count_store'):
        from heap_ir import verify_instruction
        verify_instruction(program,b,i,fail,definitions,dom)
        return
    if i.op=='typed_store':
        from typed_store import verify_instruction
        verify_instruction(program,b,i,fail,definitions,dom)
        return
    if i.op in ('atom_result','atom_nonzero','atom_aux'):
        from atom_ir import verify_instruction
        verify_instruction(program,b,i,fail)
        return
    if i.op=='state_slot':
        if program.spec.family!='environment' or i.args or i.result.type!=SLOT or i.attrs.get('field') not in STATE_SLOTS:fail(b,'undeclared read-only VM state value')
        return
    if i.op=='environment_pointer':
        from environment_ir import verify_instruction
        verify_instruction(program,b,i,fail)
        return
    if i.op in ('binding_index','binding_slot','binding_flags'):
        from bindings_ir import verify_instruction
        verify_instruction(program,b,i,fail)
        return
    if i.op in ('call_argv','call_is_bytecode','call_class','call_entry'):
        from invocation import verify_instruction
        verify_instruction(program,b,i,fail)
        return
    if i.op.startswith('native_'):
        from native_ir import verify_instruction
        verify_instruction(program,b,i,fail,definitions,dom)
        return
    if i.op=='reference_result':
        from reference_ir import verify_instruction
        verify_instruction(program,b,i,fail)
        return
    if i.op=='runtime_result':
        if args or program.entry_abi not in ('int_result','service_bool','service_stack','service_status','service_void','binding_int','environment_int','atom_property_bool','atom_property_status') or t!=I32:
            fail(b,'runtime integer result requires its declared continuation ABI')
        return
    if i.op=='typed_array_length_code':
        if args or t!=I64 or program.spec.family!='field' or not program.spec.length:
            fail(b,'intrinsic accessor identity requires a length handler')
        return
    if i.op=='field_atom':
        from field_backend import valid
        if not valid(program) or args or t!=I32:fail(b,'field atom requires its declared extended continuation')
        return
    if i.op in ('runtime_lane','runtime_ok','vm_top','current_opcode','state_scalar'):
        from runtime_ir import verify_instruction
        verify_instruction(program,b,i,fail)
        return
    if i.op=='state_field':
        if args or i.attrs.get('field') not in STATE_FIELDS or t!=STATE_FIELDS[i.attrs['field']][0]:
            fail(b,'invalid typed VM-state field')
        return
    if i.op=='label_position':
        if args or program.spec.family!='marker' or program.spec.decoder!='i32' or t!=TupleType((I32,I64)):
            fail(b,'label decoder requires an offset and its committed PC snapshot')
        return
    if i.op=='named_atom':
        if args or t!=I32 or i.attrs.get('name') not in ('function','undefined','number','boolean','object','bigint','symbol','string','unknown'):
            fail(b,'invalid builtin atom')
        return
    if i.op=='branch_offset':
        if args or program.spec.family!='flow' or i.attrs.get('kind') not in ('i8','i16','i32') or i.attrs.get('kind')!=program.spec.decoder or t!=I64:
            fail(b,'relative branch decoder differs from operation descriptor')
        return
    if i.op=='decode':
        if args or i.attrs.get('kind') not in DECODERS or i.attrs['kind']!=program.spec.decoder or t!=DECODERS[i.attrs['kind']][0]:
            fail(b,'bytecode decoder/type differs from operation descriptor')
        return
    if i.op=='frame_slot':
        if len(args)!=1 or args[0].type!=I64 or t!=SLOT or i.attrs.get('bank') not in FRAME_BANKS or i.attrs['bank']!=program.spec.bank:
            fail(b,'invalid frame slot bank/index type')
        if args[0].constant and not 0<=args[0].literal<=65535:
            fail(b,'frame slot index out of range')
        return
    if i.op=='realm_string_prototype':
        if args or t!=SLOT or program.spec.family!='field' or program.spec.name not in ('get_field','get_field2'):
            fail(b,'realm prototype read requires a named field handler')
        return
    if i.op == 'atom':
        if program.spec.family != 'field' or t != I32:
            fail(b,'atom input is only valid for a field handler')
        return
    if i.op == 'phi':
        return
    if i.op in INTEGER_BINARY | FLOAT_BINARY:
        if len(args)!=2 or args[0].type != args[1].type or t!=args[0].type:
            fail(b,'binary operation type mismatch')
        if i.op in FLOAT_BINARY and t!=F64 or i.op in INTEGER_BINARY and t not in (I1,I8,I16,I32,I64):
            fail(b,'invalid arithmetic type')
    elif i.op == 'compare':
        if t!=I1 or args[0].type != args[1].type:
            fail(b,'comparison type mismatch')
        pred=i.attrs['predicate']
        valid={'oeq','one','une','olt','ole','ogt','oge'} if args[0].type==F64 else {'eq','ne','slt','sle','sgt','sge','ult','ule','ugt','uge'}
        if pred not in valid:
            fail(b,'invalid comparison predicate')
    elif i.op == 'select':
        if args[0].type!=I1 or args[1].type!=args[2].type or t!=args[1].type:
            fail(b,'select type mismatch')
    elif i.op == 'checked':
        if len(args)!=2 or any(a.type!=I32 for a in args) or t!=TupleType((I32,I1)) or i.attrs['instruction'] not in ('add','sub','mul'):
            fail(b,'checked arithmetic requires two i32 values')
    elif i.op == 'extract':
        if not isinstance(args[0].type,TupleType) or not 0<=i.attrs['index']<len(args[0].type.fields) or t!=args[0].type.fields[i.attrs['index']]:
            fail(b,'invalid tuple extraction')
    elif i.op in ('zext','sext','trunc'):
        if args[0].type not in (I1,I8,I16,I32,I64) or t not in (I1,I8,I16,I32,I64):
            fail(b,'integer conversion requires integer types')
        src,dst=int(args[0].type.value[1:]),int(t.value[1:])
        if i.op=='trunc' and dst>=src or i.op!='trunc' and dst<=src:
            fail(b,'invalid integer conversion width')
    elif i.op in ('sitofp','uitofp'):
        if args[0].type not in (I32,I64) or t!=F64:
            fail(b,'invalid floating conversion')
    elif i.op=='fpext':
        if args[0].type!=F32 or t!=F64:
            fail(b,'floating extension requires float to double')
    elif i.op=='fptrunc':
        if args[0].type!=F64 or t!=F32:
            fail(b,'floating truncation requires double to float')
    elif i.op in ('fsqrt','fptosi_sat'):
        if len(args)!=1 or args[0].type!=F64 or t!=(F64 if i.op=='fsqrt' else I32):
            fail(b,'invalid floating-point intrinsic type')
    elif i.op=='bitcast':
        if (args[0].type,t) not in ((F64,I64),(I64,F64)):
            fail(b,'value bitcast requires double bits to i64, or i64 bits to double')
    elif i.op=='fneg':
        if args[0].type!=F64 or t!=F64:
            fail(b,'fneg requires double')
    elif i.op=='inttoptr':
        if args[0].type!=I64 or not isinstance(t,Pointer):
            fail(b,'invalid pointer conversion')
    elif i.op=='ptrtoint':
        if not isinstance(args[0].type,Pointer) or t!=I64:
            fail(b,'pointer offset calculation requires an i64 address')
    elif i.op=='field':
        if args[0].type != program.fields[i.attrs['field']].base or t!=program.fields[i.attrs['field']].type:
            fail(b,'layout field base/type mismatch')
    elif i.op=='address':
        if not isinstance(args[0].type,Pointer) or args[1].type!=I64 or not isinstance(t,Pointer):
            fail(b,'address requires a pointer and i64 index')
    elif i.op in ('load','load_payload','load_tag'):
        if i.op in ('load_payload','load_tag'):
            from own_property import verify_load
            verify_load(program,b,args[0],fail,definitions)
        if not isinstance(args[0].type,Pointer) or i.op in ('load_payload','load_tag') and args[0].type!=SLOT:
            fail(b,'invalid load pointer')
    elif i.op=='retain':
        if t!=I1 or not isinstance(args[0],JSValue) or args[0].payload.type!=I64 or args[0].tag.type!=I64 or args[0].ownership not in ('borrowed','owned'):
            fail(b,'retain requires a borrowed or owned JSValue')
    else:
        fail(b,f'unsupported operation {i.op}')


def verify_effects(program, definitions, fail):
    """Finite dataflow: path-sensitive tag proofs and exact live-owner sets.

    Runtime bridges are explicit terminal boundaries. Their C bodies are trusted
    contracts and still require runtime tests; this is not a proof of C code.
    """
    def refinement(v,truth):
        if v.constant:
            return {}
        i=definitions[v.id][2]
        if i.op=='atom_nonzero':return {len(program.inputs):frozenset([1 if truth else 0])}
        if i.op=='runtime_ok':return {len(program.inputs):TAGS-{6} if truth else frozenset([6])}
        if i.op=='tag_in':
            return {i.args[0].slot: i.attrs['tags'] if truth else TAGS-i.attrs['tags']}
        if i.op=='and' and truth or i.op=='or' and not truth:
            result={}
            for arg in i.args:
                for slot,tags in refinement(arg,truth).items():
                    result[slot]=result.get(slot,TAGS)&tags
            return result
        return {}
    def const_tags(v,seen=frozenset()):
        if v.constant:
            return {v.literal}
        if v.id in seen:return set(TAGS)
        i=definitions[v.id][2]
        if i.op=='select':
            return const_tags(i.args[1],seen|{v.id}) | const_tags(i.args[2],seen|{v.id})
        if i.op=='phi':
            return set().union(*(const_tags(value,seen|{v.id}) for value,_ in i.attrs['incoming']))
        return set(TAGS)
    replacements={'heap.'+str(i.result.id):i for b in program.blocks for i in b.instructions if i.op=='heap_replace'}
    retained={f'temp.{i.result.id}':i.args[0] for b in program.blocks for i in b.instructions if i.op=='retain'}
    def check_owner(b,js):
        if js.ownership not in ('borrowed','owned','immediate','input','runtime','replaced'):
            fail(b,'unknown ownership kind')
        if js.ownership=='replaced':
            origin=replacements.get(js.token)
            if not origin or js.dependencies:fail(b,'replaced heap owner requires its original replacement effect')
            for lane,value in enumerate((js.payload,js.tag)):
                use=definitions.get(value.id)
                if value.constant or not use or use[2].op!='extract' or use[2].args!=(origin.result,) or use[2].attrs.get('index')!=lane:fail(b,'replaced owner lanes do not match their heap slot snapshot')
        if js.ownership=='runtime':
            if program.entry_abi not in ('service_value','binding_value','environment_value','atom_property_value') or js.token!='service.result' or js.dependencies:
                fail(b,'runtime owner requires its value-result entry ABI')
            for lane,value in enumerate((js.payload,js.tag)):
                if value.constant or value.id not in definitions or definitions[value.id][2].op!='runtime_lane' or definitions[value.id][2].attrs.get('lane')!=lane:
                    fail(b,'runtime owner lanes must originate at the C result boundary')
        if js.ownership=='input':
            for value,kind in [(js.payload,'bits'),(js.tag,'tag')]:
                if value.constant or value.id not in definitions:
                    fail(b,'input owner must match an operand read')
                origin=definitions[value.id][2]
                if origin.op!='operand' or origin.attrs['kind']!=kind or origin.args[0].owner!=js.token:
                    fail(b,'input owner must match an operand read')
            if js.dependencies!=frozenset([js.token]):
                fail(b,'invalid input owner dependency')
        if js.ownership=='owned':
            origin=retained.get(js.token)
            if origin is None or (js.payload,js.tag,js.dependencies)!=(origin.payload,origin.tag,origin.dependencies):
                fail(b,'owned result does not match a retain token')
    inputs=frozenset(x.owner for x in program.inputs if x.slot not in program.consumed_slots)
    runtime=program.entry_abi in ('service_value','binding_value','environment_value','atom_property_value')
    initial=inputs | (frozenset(['service.result']) if runtime else frozenset())
    resource=program.entry_abi=='atom_result' or program.entry_abi.startswith('atom_property_')
    if resource:initial |= frozenset(['resource.atom'])
    initial_facts=tuple(TAGS for _ in range(len(program.inputs)+int(runtime)))
    if program.entry_abi=='atom_result':initial_facts += (frozenset([0,1]),)
    states={program.entry: (initial_facts,initial)}
    queue=[program.entry]
    while queue:
        b=queue.pop(0)
        facts, owners=states[b]
        live=set(owners)
        for i in b.instructions:
            if i.op in ('tag_in','operand_pointer','key_hash','key_lookup','key_compare') and i.args[0].owner not in live:
                fail(b,'read after ownership transfer')
            if i.op=='operand':
                operand=i.args[0]
                if operand.owner not in live:
                    fail(b,'read after ownership transfer')
                kind=i.attrs['kind']
                required={'int':{0},'small_int':SMALL_INT,'float':{8}}.get(kind)
                if required is not None and not facts[operand.slot] <= required:
                    fail(b,f'{kind} operand read lacks a tag guard')
            if i.op=='operand_pointer':
                required = {-1} if i.result.type == OBJECT else {-7,-6} if i.result.type == BYTES else set()
                if not required or not facts[i.args[0].slot] <= required:
                    fail(b,'pointer operand lacks an object/string tag guard')
            if i.op in ('heap_replace','typed_store'):
                pointer,value,receiver=i.args[:3]
                check_owner(b,value)
                if value.token not in live or receiver.owner not in live or facts[receiver.slot]!={-1}:fail(b,'heap replacement requires its live input and object receiver')
                if i.op=='typed_store' and not facts[0] <= ({0,8} if i.attrs['kind'].startswith('FLOAT') else {0}):fail(b,'typed store may only consume a proven primitive number')
                live.remove(value.token)
                from service_plans import PLANS
                for slot in PLANS[program.spec.name].consumed:
                    if slot==0 or i.op=='heap_replace' and i.attrs.get('keyed'):continue
                    if facts[slot]!={0} or program.inputs[slot].owner not in live:fail(b,'array store may only discard a proven integer key')
                    live.remove(program.inputs[slot].owner)
                if i.op=='heap_replace':live.add('heap.'+str(i.result.id))
            if i.op=='retain':
                js=i.args[0]
                check_owner(b,js)
                if not js.dependencies <= live | program.borrow_roots or js.ownership=='owned' and js.token not in live:
                    fail(b,'retain of a dead/escaped borrow')
                token=f'temp.{i.result.id}'
                if token in live:
                    fail(b,'ownership accumulates around loop')
                live.add(token)
        t=b.terminator
        if t.op=='field_accessor':
            if live!=set(inputs):fail(b,'accessor entry must preserve the descriptor roots')
            live.clear()
        if t.op in ('field_extended','ic_miss','ic_special','store_transition','transition_raise','transition_decline'):
            if live!=set(inputs):fail(b,'extended continuation must preserve its receiver')
            live.clear()
        if t.op in ('fusion_branch','fusion_miss'):
            if live!=set(inputs) or t.op=='fusion_branch' and facts[0]!={0}:fail(b,'fusion must preserve its entry owners or consume a proven integer')
            live.clear()
        if t.op in ('reference_finish','reference_service'):
            from reference_ir import verify_owners
            verify_owners(program,b,t,live,inputs,fail)
        if t.op in ('keyed_start','keyed_route','keyed_candidates','keyed_compared','keyed_fail'):
            if live!=set(inputs):fail(b,'keyed entry must preserve its original owners')
            live.clear()
        if t.op=='keyed_result':
            value=t.args[0];check_owner(b,value)
            if value.ownership!='owned' or live!=set(inputs)|{value.token}:
                fail(b,'keyed completion must preserve its retained result, key and receiver')
            live.clear()
        if t.op=='keyed_heap_complete':
            value=t.args[0];check_owner(b,value)
            effect=replacements.get(value.token)
            if (program.spec.name!='put_array_el' or not effect or not effect.attrs.get('keyed') or
                live!=(set(inputs)-{'input.0'})|{value.token}):
                fail(b,'keyed store completion must preserve its replaced owner, key and receiver')
            live.clear()
        if t.op=='heap_complete':
            check_owner(b,t.args[0])
            from service_plans import PLANS
            consumed={program.inputs[slot].owner for slot in PLANS[program.spec.name].consumed}
            if t.args[0].ownership!='replaced' or live!=(set(inputs)-consumed)|{t.args[0].token}:fail(b,'heap completion must release its replaced owner and preserve exactly the receiver')
            live.clear()
        if t.op=='typed_complete':
            if live!={program.inputs[2].owner}:fail(b,'typed completion must preserve exactly its receiver')
            live.clear()
        if t.op in ('atom_convert','atom_property','atom_free','atom_raise','atom_guard_error','atom_alternate'):
            from atom_ir import verify_owners
            verify_owners(program,b,t,live,inputs,facts,check_owner,fail)
        if t.op=='error_service':
            if live:fail(b,'exception-kind dispatch leaks an owner')
        if t.op in ('environment_call','environment_finish','environment_raise'):
            from environment_ir import verify_owners
            verify_owners(program,b,t,live,inputs,facts,check_owner,fail)
        if t.op=='guard_noop':
            if live:fail(b,'guard exit leaked an owner')
        if t.op=='throw_value':
            check_owner(b,t.args[0])
            if t.args[0].ownership!='input' or t.args[0].token!='input.0' or live!=set(inputs):fail(b,'throw must transfer exactly its original exception owner')
            live.clear()
        if t.op in ('binding_call','binding_set_finish','binding_raise'):
            expected=set(inputs)
            if program.entry_abi=='binding_value':
                if t.op!='binding_raise' or facts[-1]!={6}:fail(b,'binding exception requires an exception result')
                expected.add('service.result')
            if live!=expected:fail(b,'binding boundary loses or leaks a live owner')
            if t.op=='binding_call' and t.attrs['role']=='set':
                check_owner(b,t.args[1])
                if t.args[1].token not in live:fail(b,'global setter lost its input owner')
            live.clear()
        if t.op=='truthy_continue':
            if t.args or program.entry_abi!='stack' or program.spec.family not in ('flow','logical') or program.spec.service!='truthy' or program.spec.pop!=1:
                fail(b,'complex truthiness requires its declared owner-preserving continuation')
            if live!=set(inputs):fail(b,'complex truthiness must preserve its original owner')
            live.clear()
        if t.op in ('local_number_store','local_coerce'):
            if live!=set(inputs):fail(b,'local arithmetic must preserve original owners until its boundary')
            if t.op=='local_number_store' and any(not facts[v.slot]<={0,8} for v in program.inputs):fail(b,'numeric local update could discard a reference')
            live.clear()
        if t.op=='invoke':
            if live!=set(inputs):fail(b,'invocation must preserve its rooted operand owners')
            live.clear()
        if t.op in ('service','runtime_finish','runtime_stack_finish','raise','guard_pass','suspend','complete_service','identity','skip_service','plan_error'):
            from runtime_ir import verify_owners
            verify_owners(program,b,t,live,inputs,facts,check_owner,fail)
        if t.op=='return':
            value=t.args[0];check_owner(b,value)
            if program.spec.pop:
                if value.ownership!='input' or value.token not in live or value.dependencies!=inputs:
                    fail(b,'frame return must transfer its original result owner')
            elif value.ownership!='immediate' or not value.tag.constant or value.tag.literal!=3:
                fail(b,'empty frame return must produce undefined')
            if live!=set(inputs):fail(b,'frame return leaks an owned temporary')
            live.clear()
        if t.op=='return_to_pc':
            if facts[0]!={0} or live!=set(inputs):fail(b,'subroutine return lacks an integer marker guard')
            live.clear()
        if t.op=='flow':
            if any(e!=InputEffect.RELEASE for e in program.spec.input_effects) or live!=set(inputs):
                fail(b,'branch must consume exactly its original condition owner')
            live.clear()
        if t.op=='stack_commit':
            seen=set()
            for slot,value in zip(program.spec.stack_map,t.args):
                check_owner(b,value)
                expected=program.inputs[slot].owner
                if value.dependencies!=frozenset([expected]):
                    fail(b,'stack output does not match its declared input owner')
                if slot in seen:
                    if value.ownership!='owned' or value.token not in live:
                        fail(b,'duplicate stack output must own a distinct retained copy')
                elif value.ownership!='input' or value.token!=expected:
                    fail(b,'first stack output must transfer its input owner')
                if value.token not in live:fail(b,'stack owner was already transferred')
                live.remove(value.token)
                seen.add(slot)
            remaining={v.owner for v,e in zip(program.inputs,program.spec.input_effects) if e==InputEffect.RELEASE}
            if live!=remaining:fail(b,'stack transformation leaks or loses an owner')
            live.clear()
        if t.op=='write_frame':
            value=t.args[1]
            check_owner(b,value)
            clear=program.spec.family=='clear_frame'
            required='owned' if program.spec.keep else 'input'
            if clear:
                if value.ownership!='immediate' or not value.tag.constant or value.tag.literal!=4 or not value.payload.constant or value.payload.literal!=0 or live:
                    fail(b,'frame clear must install an uninitialized immediate')
            elif value.ownership!=required or value.token not in live:
                fail(b,'frame write requires a retained copy or transferred input owner')
            if value.dependencies!=inputs or not value.dependencies <= live:
                fail(b,'frame write must use its declared live input')
            if program.spec.keep and program.spec.input_effects!=(InputEffect.KEEP,):
                fail(b,'copied frame write must preserve the stack input')
            if not clear and not program.spec.keep and program.spec.input_effects!=(InputEffect.TRANSFER,):
                fail(b,'moved frame write must transfer its stack input')
            if not clear:live.remove(value.token)
            live-=inputs
            if live:fail(b,'owned temporary escapes the frame commit')
        if t.op in ('finish','push_jump'):
            result=t.args[0]
            for operand,effect in zip(program.inputs,program.spec.input_effects):
                if effect==InputEffect.DISCARD_NUMBER and not facts[operand.slot] <= SMALL_INT | {8}:
                    fail(b,'numeric replacement could discard a reference')
            if isinstance(result,JSValue):
                check_owner(b,result)
                if not result.dependencies <= live | program.borrow_roots:
                    fail(b,'result borrow is no longer alive')
                if result.ownership=='input':
                    fail(b,'input ownership may only transfer through a frame write')
                if result.ownership=='borrowed':
                    fail(b,'borrowed result must be retained before commit')
                if result.ownership in ('owned','runtime'):
                    if result.token not in live:
                        fail(b,'result was already transferred')
                    if result.ownership=='runtime' and 6 in facts[-1]:fail(b,'runtime result must be checked before commit')
                    live.remove(result.token)
                elif not const_tags(result.tag) <= ({0,1,2,3,7,8,5} if program.spec.family=='marker' else {0,1,2,3,4,7,8} if program.spec.family=='sentinel' else {0,1,2,3,7,8}):
                    fail(b,'immediate result may contain an owned reference')
            # Commit releases/retains the input owners according to the opcode's
            # stack effect. Only newly allocated temporaries may be transferred.
            live -= inputs
            if live:
                fail(b,'owned temporary escapes without transfer/release')
        elif t.op=='slow' and live!=set(inputs):
            fail(b,'slow path must preserve exactly the original operand owners')
        if t.op=='slow' and getattr(program.spec,'service',None)=='typeof_object' and not facts[0]<={-1}:
            fail(b,'object-classification service requires an object tag guard')
        for target in successors(b):
            nextfacts=list(facts)
            if t.op=='branch':
                for slot,tags in refinement(t.args[0],target==t.args[1]).items():
                    nextfacts[slot] &= tags
            candidate=(tuple(nextfacts),frozenset(live))
            if target in states:
                oldfacts,oldlive=states[target]
                if candidate[1]!=oldlive:
                    fail(target,'ownership differs across control-flow merge')
                candidate=(tuple(x|y for x,y in zip(candidate[0],oldfacts)),oldlive)
                if candidate==states[target]:
                    continue
            states[target]=candidate
            queue.append(target)
