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
#define JS_ASM_STATE_VAR_REFS       136
#define JS_ASM_VAR_REF_PVALUE        24
#endif
