/* Private property-feedback layout, shared by the runtime and handler compiler.
 * Feedback belongs to bytecode, never to a particular closure or receiver.
 * Executable bytecode carries a compile-time u32 slot index, never live state. */
#ifndef QUICKJS_IC_H
#define QUICKJS_IC_H

#define JS_IC_MAX_POLYMORPHIC 4
#define JS_IC_MEGA_PRIMARY_BITS 10
#define JS_IC_MEGA_SECONDARY_BITS 9
#define JS_IC_MEGA_CLASS_SHIFT 5
#define JS_IC_MEGA_KEY_SHIFT 3

#define JS_IC_INITIAL_SET_BITS 5
#define JS_IC_INITIAL_WAYS 4

typedef struct JSICInitialEntry {
    JSObject *proto; /* weak; forgotten before destruction/address reuse */
    uint64_t identity; /* zero is vacant; a NULL prototype is a valid key */
} JSICInitialEntry;

typedef struct JSICInitialCache {
    JSICInitialEntry entries[1 << JS_IC_INITIAL_SET_BITS][JS_IC_INITIAL_WAYS];
    uint8_t victim[1 << JS_IC_INITIAL_SET_BITS];
} JSICInitialCache;

typedef enum JSICKind {
    JS_IC_NONE,
    JS_IC_LOAD_NAMED,
    JS_IC_LOAD_KEYED,
    JS_IC_STORE_NAMED,
    JS_IC_STORE_KEYED,
} JSICKind;

/* Immutable compiler output: four property-slot kinds, two bits per slot.
 * The count lives in the bytecode header; bytes follow its instruction buffer.
 * No PC directory, atom owner or runtime cache state is serialized here. */
static inline size_t js_ic_metadata_size(uint32_t count)
{
    return count / 4 + (count % 4 != 0);
}

static inline JSICKind js_ic_metadata_kind(const uint8_t *metadata, uint32_t index)
{
    return JS_IC_LOAD_NAMED + ((metadata[index / 4] >> (2 * (index % 4))) & 3);
}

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
    JS_IC_STORE_TRANSITION,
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
    union {
        JSObject *holder; /* weak; guarded by root layout and validity */
        uint64_t transition_id; /* logical layout, never a weak shape pointer */
    };
    uint32_t dependency_count;
    JSICDependency dependencies[];
};

/* shape_id never names two different layouts. Recreated ordinary empty
 * layouts can share an identity only with the same live prototype object.
 * It is not a retained shape pointer.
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

/* Cold, temporary observation; never retained by bytecode or a handler. */
typedef struct JSICStoreObservation {
    JSShape *source;
    JSICValidityCell *validity;
    uint64_t source_id;
    uint32_t pc_offset;
    BOOL keyed;
} JSICStoreObservation;

/* Separate load/store namespaces; bounded shared cache with victim probing.
 * Entries own atoms/cells, never a shape, receiver or property value. */
typedef struct JSICMegamorphicCache {
    JSICHandler primary[2][1 << JS_IC_MEGA_PRIMARY_BITS];
    JSICHandler secondary[2][1 << JS_IC_MEGA_SECONDARY_BITS];
} JSICMegamorphicCache;

typedef struct JSICFeedbackSlot {
    uint8_t kind;
    uint8_t state;
    uint8_t count;
    uint8_t reserved_header[13]; /* keep the primary at its 16-byte boundary */
    JSICHandler monomorphic;
    JSICHandler *polymorphic;
    uint64_t reserved; /* 64-byte stride for direct scaled slot indexing */
} JSICFeedbackSlot;

typedef struct JSFeedbackVector {
    uint32_t slot_count;
    uint32_t bytecode_length;
    size_t allocation_size;
    const uint8_t *bytecode_start; /* borrowed from the owning bytecode */
    JSICFeedbackSlot slots[]; /* direct compile-time slot indices */
} JSFeedbackVector;

#endif
