/* Private property-feedback layout, shared by the runtime and handler compiler.
 * Feedback belongs to bytecode, never to a particular closure or receiver.
 * Executable bytecode and its serialized representation remain unchanged. */
#ifndef QUICKJS_IC_H
#define QUICKJS_IC_H

#define JS_IC_MAX_POLYMORPHIC 4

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
} JSICHandlerKind;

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
} JSICHandler;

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
    JSICFeedbackSlot slots[]; /* sorted by bytecode PC */
} JSFeedbackVector;

#endif
