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
    return [Operation(n, 'numeric') for n in ('add', 'sub', 'mul', 'div', 'mod', 'pow',
        'and', 'or', 'xor', 'shl', 'sar', 'shr', 'lt', 'lte', 'gt', 'gte',
        'eq', 'neq', 'strict_eq', 'strict_neq')] + [
        Operation(n, 'numeric', 1) for n in ('neg', 'not', 'inc', 'dec', 'plus')] + [
        Operation('get_field', 'field', 1),
        Operation('get_field2', 'field', 1, keep=True),
        Operation('get_length', 'field', 1, length=True)]


def numeric_ir(op, miss):
    n = op.name
    if op.pop == 1:
        return unary_ir(op, miss)
    if n in ('mod','pow','and','or','xor','shl','sar','shr'):
        return integer_ir(op, miss)
    comparisons = {'lt':('slt','olt'), 'lte':('sle','ole'), 'gt':('sgt','ogt'),
                   'gte':('sge','oge'), 'eq':('eq','oeq'), 'neq':('ne','une'),
                   'strict_eq':('eq','oeq'), 'strict_neq':('ne','une')}
    integer = '''
    %tags = or i64 %at, %bt
    %ints = icmp eq i64 %tags, 0
    br i1 %ints, label %integer, label %numeric
integer:
    %ai = READ_LOWER_INT
    %bi = READ_TOP_INT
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
    elif n in comparisons:
        integer += f'''
    %cmp = icmp {comparisons[n][0]} i32 %ai, %bi
    %iv = zext i1 %cmp to i32
    br label %int_result
'''
    fp_compute = f'    %fv = f{n} double %av, %bv\n    %bits = bitcast double %fv to i64'
    if n in comparisons:
        fp_compute = f'    %fcmp = fcmp {comparisons[n][1]} double %av, %bv\n    %bits = zext i1 %fcmp to i64'
    return integer + f'''
int_result:
    %ip = zext i32 %iv to i64
    %ir = insertvalue {{i64, i64}} poison, i64 %ip, 0
    %ir2 = insertvalue {{i64, i64}} %ir, i64 {"JS_ASM_TAG_BOOL" if n in comparisons else "JS_ASM_TAG_INT"}, 1
    ret {{i64, i64}} %ir2
numeric:
    %aint = icmp eq i64 %at, JS_ASM_TAG_INT
    br i1 %aint, label %a_integer, label %a_check_float, !prof !1
a_integer:
    %alow = READ_LOWER_INT
    %adouble = sitofp i32 %alow to double
    br label %second
a_check_float:
    %afp = icmp eq i64 %at, JS_ASM_TAG_FLOAT64
    br i1 %afp, label %a_float, label %miss, !prof !0
a_float:
    %abits = READ_LOWER_FLOAT
    br label %second
second:
    %av = phi double [ %adouble, %a_integer ], [ %abits, %a_float ]
    %bint = icmp eq i64 %bt, JS_ASM_TAG_INT
    br i1 %bint, label %b_integer, label %b_check_float, !prof !1
b_integer:
    %blow = READ_TOP_INT
    %bdouble = sitofp i32 %blow to double
    br label %compute
b_check_float:
    %bfp = icmp eq i64 %bt, JS_ASM_TAG_FLOAT64
    br i1 %bfp, label %b_float, label %miss, !prof !0
b_float:
    %bbits = READ_TOP_FLOAT
    br label %compute
compute:
    %bv = phi double [ %bdouble, %b_integer ], [ %bbits, %b_float ]
{fp_compute}
    %fr = insertvalue {{i64, i64}} poison, i64 %bits, 0
    %fr2 = insertvalue {{i64, i64}} %fr, i64 {"JS_ASM_TAG_BOOL" if n in comparisons else "JS_ASM_TAG_FLOAT64"}, 1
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
    %offset = mul i64 %idx64, {c['JS_ASM_SHAPE_PROP_SIZE']}
    %prop = getelementptr i8, ptr %props, i64 %offset
'''
    s += load('key','prop',c['JS_ASM_SHAPE_PROP_ATOM'],'i32')
    s += '''
    %match = icmp eq i32 %key, %atom
    %flags = load i32, ptr %prop, align 4
    br i1 %match, label %found, label %collision
collision:
    %next = and i32 %flags, JS_ASM_SHAPE_PROP_NEXT_MASK
    br label %lookup
found:
    %special = and i32 %flags, JS_ASM_SHAPE_PROP_SPECIAL_MASK
    %ordinary = icmp eq i32 %special, 0
    br i1 %ordinary, label %value, label %miss
value:
'''
    s += load('values', 'obj', c['JS_ASM_OBJECT_PROP'], 'ptr')
    s += '''
    %valueoff = mul i64 %idx64, JS_ASM_VALUE_SIZE
    %slot = getelementptr i8, ptr %values, i64 %valueoff
    %payload = load i64, ptr %slot, align 8
    %tagptr = getelementptr i8, ptr %slot, i64 JS_ASM_VALUE_TAG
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
    %exoticbit = and i8 %flagsbyte, JS_ASM_OBJECT_EXOTIC
    %exotic = icmp ne i8 %exoticbit, 0
    br i1 %exotic, label %miss, label %prototype
prototype:
'''
    s += load('proto', 'shape', c['JS_ASM_SHAPE_PROTO'], 'ptr')
    s += '''
    %end = icmp eq ptr %proto, null
    br i1 %end, label %undefined, label %object
undefined:
    ret {i64, i64} {i64 0, i64 JS_ASM_TAG_UNDEFINED}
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
    %lr2 = insertvalue {{i64, i64}} %lr, i64 JS_ASM_TAG_INT, 1
    ret {{i64, i64}} %lr2
miss:
{miss}
'''
    return s


def integer_ir(op, miss):
    n = op.name
    body = '''
    %tags = or i64 %at, %bt
    %ints = icmp eq i64 %tags, 0
    br i1 %ints, label %integer, label %miss
integer:
    %ai = READ_LOWER_INT
    %bi = READ_TOP_INT
'''
    if n in ('and','or','xor'):
        body += f'    %iv = {n} i32 %ai, %bi\n'
    elif n in ('shl','sar','shr'):
        body += '    %shift = and i32 %bi, 31\n'
        instruction = dict(shl='shl', sar='ashr', shr='lshr')[n]
        body += f'    %iv = {instruction} i32 %ai, %shift\n'
        if n == 'shr':
            body += '''
    %big = icmp slt i32 %iv, 0
    br i1 %big, label %float_result, label %int_result
float_result:
    %fp = uitofp i32 %iv to double
    %bits = bitcast double %fp to i64
    %f0 = insertvalue {i64, i64} poison, i64 %bits, 0
    %f1 = insertvalue {i64, i64} %f0, i64 JS_ASM_TAG_FLOAT64, 1
    ret {i64, i64} %f1
int_result:
'''
    elif n == 'mod':
        body += '''
    %apos = icmp sge i32 %ai, 0
    %bpos = icmp sgt i32 %bi, 0
    %safe = and i1 %apos, %bpos
    br i1 %safe, label %remainder, label %miss
remainder:
    %iv = srem i32 %ai, %bi
'''
    elif n == 'pow':
        body += '''
    %zero = icmp eq i32 %bi, 0
    br i1 %zero, label %power, label %miss
power:
    %iv = add i32 0, 1
'''
    return body + f'''
    %bits64 = zext i32 %iv to i64
    %r0 = insertvalue {{i64, i64}} poison, i64 %bits64, 0
    %r1 = insertvalue {{i64, i64}} %r0, i64 JS_ASM_TAG_INT, 1
    ret {{i64, i64}} %r1
miss:
{miss}
'''


def unary_ir(op, miss):
    n = op.name
    if n == 'neg':
        return f'''
    %fp = icmp eq i64 %bt, JS_ASM_TAG_FLOAT64
    br i1 %fp, label %float_input, label %small
small:
    %simple = icmp ule i64 %bt, JS_ASM_TAG_NULL
    br i1 %simple, label %integer, label %miss
integer:
    %i = READ_TOP_INT
    %zero = icmp eq i32 %i, 0
    %min = icmp eq i32 %i, -2147483648
    %special = or i1 %zero, %min
    br i1 %special, label %float_integer, label %integer_result
integer_result:
    %neg = sub i32 0, %i
    %bits = zext i32 %neg to i64
    %r0 = insertvalue {{i64, i64}} poison, i64 %bits, 0
    %r1 = insertvalue {{i64, i64}} %r0, i64 JS_ASM_TAG_INT, 1
    ret {{i64, i64}} %r1
float_integer:
    %converted = sitofp i32 %i to double
    br label %float_result
float_input:
    %input = READ_TOP_FLOAT
    br label %float_result
float_result:
    %number = phi double [ %converted, %float_integer ], [ %input, %float_input ]
    %negative = fneg double %number
    %fbits = bitcast double %negative to i64
    %f0 = insertvalue {{i64, i64}} poison, i64 %fbits, 0
    %f1 = insertvalue {{i64, i64}} %f0, i64 JS_ASM_TAG_FLOAT64, 1
    ret {{i64, i64}} %f1
miss:
{miss}
'''
    if n == 'plus':
        return f'''
    %fp = icmp eq i64 %bt, JS_ASM_TAG_FLOAT64
    %small = icmp ule i64 %bt, JS_ASM_TAG_NULL
    %simple = or i1 %fp, %small
    br i1 %simple, label %result, label %miss
result:
    %tag = select i1 %fp, i64 JS_ASM_TAG_FLOAT64, i64 JS_ASM_TAG_INT
    %r0 = insertvalue {{i64, i64}} poison, i64 %b, 0
    %r1 = insertvalue {{i64, i64}} %r0, i64 %tag, 1
    ret {{i64, i64}} %r1
miss:
{miss}
'''
    body = '''
    %int = icmp eq i64 %bt, JS_ASM_TAG_INT
    br i1 %int, label %integer, label %miss
integer:
    %i = READ_TOP_INT
'''
    if n == 'not':
        body += '    %iv = xor i32 %i, -1\n'
    else:
        intrinsic = 'add' if n == 'inc' else 'sub'
        body += f'''
    %pair = call {{i32, i1}} @llvm.s{intrinsic}.with.overflow.i32(i32 %i, i32 1)
    %iv = extractvalue {{i32, i1}} %pair, 0
    %ov = extractvalue {{i32, i1}} %pair, 1
    br i1 %ov, label %miss, label %result
result:
'''
    return body + f'''
    %bits = zext i32 %iv to i64
    %r0 = insertvalue {{i64, i64}} poison, i64 %bits, 0
    %r1 = insertvalue {{i64, i64}} %r0, i64 JS_ASM_TAG_INT, 1
    ret {{i64, i64}} %r1
miss:
{miss}
'''
