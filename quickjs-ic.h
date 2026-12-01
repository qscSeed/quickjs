/* Private property-feedback layout, shared by the runtime and handler compiler.
 * Feedback belongs to bytecode, never to a particular closure or receiver.
 * Executable bytecode and its serialized representation remain unchanged. */
#ifndef QUICKJS_IC_H
#define QUICKJS_IC_H

#define JS_IC_MAX_POLYMORPHIC 4
#define JS_IC_MEGA_PRIMARY_BITS 10
#define JS_IC_MEGA_SECONDARY_BITS 9
#define JS_IC_MEGA_CLASS_SHIFT 5
#define JS_IC_MEGA_KEY_SHIFT 3

typedef enum JSICKind {
    JS_IC_NONE,
    JS_IC_LOAD_NAMED,
    JS_IC_LOAD_KEYED,
    JS_IC_STORE_NAMED,
    JS_IC_STORE_KEYED,
} JSICKind;

typedef enum JSICState {
    JS_IC_UNINITIALIZED,
    JS_IC_MONOMORPHIC,
    JS_IC_POLYMORPHIC,
    JS_IC_MEGAMORPHIC,
    JS_IC_GENERIC,
} JSICState;

typedef enum JSICHandlerKind {
    JS_IC_LOAD_FIELD,
    JS_IC_STORE_FIELD,
    JS_IC_FALLBACK,
    JS_IC_LOAD_PROTO_FIELD,
    JS_IC_LOAD_GETTER,
    JS_IC_LOAD_MISSING,
    JS_IC_TYPED_ARRAY_LENGTH,
} JSICHandlerKind;

typedef struct JSICValidityCell JSICValidityCell;
typedef struct JSICDependency {
    JSShape *shape; /* weak; cleared before the shape can be freed */
    JSICValidityCell *cell;
    struct JSICDependency *next;
    struct JSICDependency **previous;
} JSICDependency;

struct JSICValidityCell {
    uint32_t ref_count;
    uint32_t valid;
    JSObject *holder; /* weak; use only after root-layout and validity guards */
    uint32_t dependency_count;
    JSICDependency dependencies[];
};

/* shape_id is a non-reused layout identity, not a retained shape pointer.
 * Handler publication must first establish this identity and its guards.
 * Keys are retained atoms; property values and receivers are never cached. */
typedef struct JSICHandler {
    uint64_t shape_id;
    JSAtom key;
    uint32_t property_index;
    uint16_t class_id;
    uint8_t kind;
    uint8_t flags;
    uint32_t fast_guard; /* class_id | kind << 16; canonicalized on publish */
    JSICValidityCell *validity;
} JSICHandler;

/* Separate load/store namespaces; bounded shared cache with victim probing.
 * Entries own atoms/cells, never a shape, receiver or property value. */
typedef struct JSICMegamorphicCache {
    JSICHandler primary[2][1 << JS_IC_MEGA_PRIMARY_BITS];
    JSICHandler secondary[2][1 << JS_IC_MEGA_SECONDARY_BITS];
} JSICMegamorphicCache;

typedef struct JSICFeedbackSlot {
    uint32_t pc_offset;
    JSAtom atom; /* borrowed from the bytecode; null at a keyed access */
    uint8_t opcode;
    uint8_t kind;
    uint8_t state;
    uint8_t count;
    JSICHandler monomorphic;
    JSICHandler *polymorphic;
} JSICFeedbackSlot;

typedef struct JSFeedbackVector {
    uint32_t slot_count;
    size_t allocation_size;
    const uint8_t *bytecode_start; /* borrowed from the owning bytecode */
    uint32_t *pc_map; /* end-PC -> byte offset of slot, zero for non-sites */
    uintptr_t pc_bias; /* unsigned pc_map address minus bytecode_start * 4 */
    JSICFeedbackSlot slots[]; /* sorted by bytecode PC */
} JSFeedbackVector;

#endif
