"""Mode-independent handler descriptions. LLVM owns value computation only."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Operation:
    name: str
    family: str
    pop: int = 2
    keep: bool = False
    length: bool = False

    @property
    def ownership(self):
        return 'duplicate_result_then_release_receiver' if self.family == 'field' else 'numeric_borrow_replace'


def operations():
    return [Operation(n, 'numeric') for n in ('add', 'sub', 'mul', 'div')] + [
        Operation('get_field', 'field', 1),
        Operation('get_field2', 'field', 1, keep=True),
        Operation('get_length', 'field', 1, length=True)]


def numeric_ir(op, miss):
    n = op.name
    integer = '''
    %tags = or i64 %at, %bt
    %ints = icmp eq i64 %tags, 0
    br i1 %ints, label %integer, label %numeric
integer:
    %ai = trunc i64 %a to i32
    %bi = trunc i64 %b to i32
'''
    if n in ('add', 'sub', 'mul'):
        integer += f'''
    %pair = call {{i32, i1}} @llvm.s{n}.with.overflow.i32(i32 %ai, i32 %bi)
    %iv = extractvalue {{i32, i1}} %pair, 0
    %ov = extractvalue {{i32, i1}} %pair, 1
'''
        if n == 'mul':
            integer += '''
    %zero = icmp eq i32 %iv, 0
    %signs = or i32 %ai, %bi
    %negative = icmp slt i32 %signs, 0
    %nz = and i1 %zero, %negative
    %bad = or i1 %ov, %nz
'''
        else:
            integer += '    %bad = or i1 %ov, false\n'
        integer += '    br i1 %bad, label %numeric, label %int_result\n'
    elif n == 'div':
        # Guard before sdiv/srem: LLVM division by zero/INT_MIN/-1 is poison.
        integer += '''
    %bz = icmp eq i32 %bi, 0
    %amin = icmp eq i32 %ai, -2147483648
    %bm1 = icmp eq i32 %bi, -1
    %overflow = and i1 %amin, %bm1
    %az = icmp eq i32 %ai, 0
    %bn = icmp slt i32 %bi, 0
    %nz = and i1 %az, %bn
    %bad0 = or i1 %bz, %overflow
    %bad = or i1 %bad0, %nz
    br i1 %bad, label %numeric, label %divide
divide:
    %iv = sdiv i32 %ai, %bi
    %rem = srem i32 %ai, %bi
    %exact = icmp eq i32 %rem, 0
    br i1 %exact, label %int_result, label %numeric
'''
    return integer + f'''
int_result:
    %ip = zext i32 %iv to i64
    %ir = insertvalue {{i64, i64}} poison, i64 %ip, 0
    %ir2 = insertvalue {{i64, i64}} %ir, i64 0, 1
    ret {{i64, i64}} %ir2
numeric:
    %aint = icmp eq i64 %at, 0
    %afp = icmp eq i64 %at, 8
    %anum = or i1 %aint, %afp
    %bint = icmp eq i64 %bt, 0
    %bfp = icmp eq i64 %bt, 8
    %bnum = or i1 %bint, %bfp
    %numbers = and i1 %anum, %bnum
    br i1 %numbers, label %fp, label %miss
fp:
    %alow = trunc i64 %a to i32
    %blow = trunc i64 %b to i32
    %adouble = sitofp i32 %alow to double
    %bdouble = sitofp i32 %blow to double
    %abits = bitcast i64 %a to double
    %bbits = bitcast i64 %b to double
    %av = select i1 %aint, double %adouble, double %abits
    %bv = select i1 %bint, double %bdouble, double %bbits
    %fv = f{n} double %av, %bv
    %bits = bitcast double %fv to i64
    %fr = insertvalue {{i64, i64}} poison, i64 %bits, 0
    %fr2 = insertvalue {{i64, i64}} %fr, i64 8, 1
    ret {{i64, i64}} %fr2
miss:
{miss}
'''


def field_ir(op, miss, c, atom_length):
    def load(name, base, offset, ty):
        return f'    %{name}p = getelementptr i8, ptr %{base}, i64 {offset}\n    %{name} = load {ty}, ptr %{name}p, align 1\n'
    # Inputs: receiver payload/tag, atom. All are borrowed. Refcount increment
    # precedes the assembly continuation's possible last receiver release.
    s = f'''
    %isobject = icmp eq i64 %at, {c['JS_ASM_TAG_OBJECT']}
    %receiver = inttoptr i64 %a to ptr
    br i1 %isobject, label %object, label %primitive
object:
    %obj = phi ptr [ %receiver, %entry ], [ %proto, %prototype ]
'''
    s += load('shape', 'obj', c['JS_ASM_OBJECT_SHAPE'], 'ptr')
    s += load('mask', 'shape', c['JS_ASM_SHAPE_HASH_MASK'], 'i32')
    s += f'''
    %atom = trunc i64 %b to i32
    %bucket = and i32 %atom, %mask
    %bucket64 = zext i32 %bucket to i64
    %hashbase = getelementptr i8, ptr %shape, i64 {c['JS_ASM_SHAPE_HASH_TABLE']}
    %hashp = getelementptr i32, ptr %hashbase, i64 %bucket64
    %first = load i32, ptr %hashp, align 4
    %mask64 = zext i32 %mask to i64
    %hashcount = add i64 %mask64, 1
    %props = getelementptr i32, ptr %hashbase, i64 %hashcount
    br label %lookup
lookup:
    %index = phi i32 [ %first, %object ], [ %next, %collision ]
    %empty = icmp eq i32 %index, 0
    br i1 %empty, label %missing, label %candidate
candidate:
    %idx = sub i32 %index, 1
    %idx64 = zext i32 %idx to i64
    %offset = shl i64 %idx64, 3
    %prop = getelementptr i8, ptr %props, i64 %offset
'''
    s += load('key','prop',4,'i32')
    s += '''
    %match = icmp eq i32 %key, %atom
    %flags = load i32, ptr %prop, align 4
    br i1 %match, label %found, label %collision
collision:
    %next = and i32 %flags, 67108863
    br label %lookup
found:
    %special = and i32 %flags, -1073741824
    %ordinary = icmp eq i32 %special, 0
    br i1 %ordinary, label %value, label %miss
value:
'''
    s += load('values', 'obj', c['JS_ASM_OBJECT_PROP'], 'ptr')
    s += '''
    %valueoff = shl i64 %idx64, 4
    %slot = getelementptr i8, ptr %values, i64 %valueoff
    %payload = load i64, ptr %slot, align 8
    %tagptr = getelementptr i8, ptr %slot, i64 8
    %tag = load i64, ptr %tagptr, align 8
    %ref = icmp slt i64 %tag, 0
    br i1 %ref, label %dup, label %result
dup:
    %refobj = inttoptr i64 %payload to ptr
'''
    s += load('count', 'refobj', c['JS_ASM_REFCOUNT'], 'i32')
    s += '''
    %increased = add i32 %count, 1
    store i32 %increased, ptr %countp, align 1
    br label %result
result:
    %r0 = insertvalue {i64, i64} poison, i64 %payload, 0
    %r1 = insertvalue {i64, i64} %r0, i64 %tag, 1
    ret {i64, i64} %r1
missing:
'''
    s += load('flagsbyte', 'obj', c['JS_ASM_OBJECT_FLAGS'], 'i8')
    s += '''
    %exoticbit = and i8 %flagsbyte, 8
    %exotic = icmp ne i8 %exoticbit, 0
    br i1 %exotic, label %miss, label %prototype
prototype:
'''
    s += load('proto', 'shape', c['JS_ASM_SHAPE_PROTO'], 'ptr')
    s += '''
    %end = icmp eq ptr %proto, null
    br i1 %end, label %undefined, label %object
undefined:
    ret {i64, i64} {i64 0, i64 3}
primitive:
'''
    s += f'''
    %string = icmp eq i64 %at, {c['JS_ASM_TAG_STRING']}
    %rope = icmp eq i64 %at, {c['JS_ASM_TAG_STRING_ROPE']}
    %str = or i1 %string, %rope
    %length = icmp eq i64 %b, {atom_length}
    %strlen = and i1 %str, %length
    br i1 %strlen, label %string_length, label %miss
string_length:
    %rawlen = load i32, ptr %receiver, align 4
    %len = and i32 %rawlen, 2147483647
    %len64 = zext i32 %len to i64
    %lr = insertvalue {{i64, i64}} poison, i64 %len64, 0
    %lr2 = insertvalue {{i64, i64}} %lr, i64 0, 1
    ret {{i64, i64}} %lr2
miss:
{miss}
'''
    return s
