"""Accessor reads after the shared shape lookup has selected a descriptor."""
from ir import I8, I16, I32, I64, OBJECT, c


def typed_array_length(g, C, receiver, slot, miss):
    """Prove the actual accessor is the intrinsic before reading the view.

    The preceding lookup covers own shadowing and every prototype edge. No
    cached shape/prototype assumptions survive a call into JavaScript.
    """
    g.guard(g.tag_in(receiver, {-1}), miss)
    obj = g.pointer(receiver, OBJECT)
    cls = g.load_field('object.class', obj)
    g.guard(g.binary('and',
                    g.compare('uge', cls, c(C['JS_ASM_CLASS_UINT8C_ARRAY'], I16)),
                    g.compare('ule', cls, c(C['JS_ASM_CLASS_FLOAT64_ARRAY'], I16))), miss)
    getter = g.load(g.address(slot, c(0), kind=OBJECT), OBJECT)
    g.guard(g.compare('ne', getter, c(0, OBJECT)), miss)
    g.guard(g.compare('eq', g.load_field('object.class', getter),
                      c(C['JS_ASM_CLASS_C_FUNCTION'], I16)), miss)
    g.guard(g.compare('eq', g.load_field('cfunc.prototype', getter),
                      c(C['JS_ASM_CFUNC_GETTER'], I8)), miss)
    code = g.load_field('cfunc.code', getter)
    g.guard(g.compare('eq', code, g.emit('typed_array_length_code', I64)), miss)
    # This is exactly the intrinsic's count, including zeroed detached and
    # out-of-bounds resizable views. No allocation, callback or owner is made.
    g.finish(g.load_field('array.count', obj))
