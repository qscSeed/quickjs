/* Private layouts used by native fast paths; checked in the C bridge. */
#ifndef QUICKJS_ASM_LAYOUT_H
#define QUICKJS_ASM_LAYOUT_H
#define JS_ASM_OBJECT_FLAGS          16
#define JS_ASM_OBJECT_HTMLDDA        17
#define JS_ASM_OBJECT_CLASS          18
#define JS_ASM_OBJECT_SHAPE          24
#define JS_ASM_OBJECT_PROP           32
#define JS_ASM_ARRAY_CAPACITY        40
#define JS_ASM_ARRAY_VALUES          48
#define JS_ASM_ARRAY_COUNT           56
#define JS_ASM_CLASS_ARRAY            2
#define JS_ASM_SHAPE_HASH_MASK       24
#define JS_ASM_SHAPE_PROTO           48
#define JS_ASM_SHAPE_SIZE            56
#define JS_ASM_SHAPE_HASH_TABLE      56
#define JS_ASM_PROP_TMASK            48
#define JS_ASM_PROP_WRITE_MASK       58
#define JS_ASM_PROP_WRITABLE          2
#define JS_ASM_STATE_VAR_REFS        72
#define JS_ASM_VAR_REF_PVALUE        24
#define JS_ASM_STATE_B               56
#define JS_ASM_STATE_SF              64
#define JS_ASM_STATE_STACK_BUF       128
#define JS_ASM_B_MODE                16
#define JS_ASM_B_FLAGS               17
#define JS_ASM_B_CODE                24
#define JS_ASM_B_CODE_LEN            32
#define JS_ASM_B_ARG_COUNT           56
#define JS_ASM_B_VAR_COUNT           58
#define JS_ASM_B_STACK_SIZE          62
#define JS_ASM_B_REF_COUNT           64
#define JS_ASM_B_REALM               72
#define JS_ASM_B_CPOOL               80
#define JS_ASM_OBJECT_B              40
#define JS_ASM_OBJECT_VAR_REFS       48
#define JS_ASM_CLASS_BYTECODE        13
#define JS_ASM_RT_STACK_LIMIT      1232
#define JS_ASM_RT_CURRENT_FRAME    1264
#define JS_ASM_CTX_RT                16
#define JS_ASM_CTX_INTERRUPT        552
/* Native child allocation: state + scratch[176], sf[80], metadata[16]. */
#define JS_ASM_CHILD_HEADER          272
#define JS_ASM_CHILD_SF              176
#define JS_ASM_CHILD_SAVED_SP        256
#define JS_ASM_CHILD_CONTINUE        264
#endif
