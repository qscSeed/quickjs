/* AArch64 ELF/Mach-O threaded QuickJS interpreter. MIT license.
 * Each normal opcode owns its fetch/BR site. The C opcode switch is absent
 * from this backend; C calls are fixed semantic runtime operations only.
 */
#include "quickjs-asm.h"
#if !defined(__aarch64__) || defined(__AARCH64EB__) || defined(_WIN32)
#error This backend supports little-endian AArch64 ELF or Mach-O only
#endif
/* Object-format differences; all C calls use named, non-variadic helpers. */
#ifdef __APPLE__
#define C_SYMBOL_(name) _ ## name
#define C_SYMBOL(name) C_SYMBOL_(name)
.macro CALL_C target
    bl _\target
.endm
.macro HIDDEN target
    .private_extern _\target
.endm
#else
#define C_SYMBOL(name) name
.macro CALL_C target
    bl \target
.endm
.macro HIDDEN target
    .hidden \target
.endm
#endif
#define SHORT_OPCODES 1
#if defined(CONFIG_ASM_TOS_CACHE) && !defined(CONFIG_ASM_TRACE)
#define JS_ASM_TOS_CACHE 1
#endif
.set opcode_number, 0
/* Mach-O ARM64 treats semicolons as comments, not statement separators. */
.macro ENUM_OPCODE name
    .equ OP_\name, opcode_number
    .set opcode_number, opcode_number + 1
.endm
#define DEF(id, size, pop, push, f) ENUM_OPCODE id
#define def(id, size, pop, push, f)
#include "quickjs-opcode.h"
.set atom_number, 1
.macro ENUM_ATOM name
    .equ JS_ATOM_\name, atom_number
    .set atom_number, atom_number + 1
.endm
#define DEF(name, str) ENUM_ATOM name
#include "quickjs-atom.h"
#undef DEF
#define ASM_NATIVE(id, handler) .set handler_ ## id, L ## handler;
#include "quickjs-asm-dispatch.h"
#undef ASM_NATIVE

/* Keep the indirect branch replicated at each handler's own normal tail. */
.macro NEXT
#ifdef JS_ASM_TOS_CACHE
    ldrb w9, [JS_ASM_REG_PC], #1
    ldr x9, [JS_ASM_REG_DISPATCH, w9, uxtw #3]
    br x9
#else
    ldrb w23, [JS_ASM_REG_PC], #1
#ifdef CONFIG_ASM_TRACE
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov w0, w23
    CALL_C js_asm_trace_hit
#endif
    ldr x9, [JS_ASM_REG_DISPATCH, w23, uxtw #3]
    br x9
#endif
.endm

/* One owned top value lives in x0/x1. SP still counts its slot. No C call
 * may occur until the cache is materialized. Unsupported consumers do that
 * through Lcache_flush before entering their ordinary handler. */
.macro NEXT_CACHED
    ldrb w9, [JS_ASM_REG_PC], #1
    ldr x9, [JS_ASM_REG_CACHE_DISPATCH, w9, uxtw #3]
    br x9
.endm
.macro PUSH_VALUE
#ifdef JS_ASM_TOS_CACHE
    add JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT_CACHED
#else
    stp x0, x1, [JS_ASM_REG_SP], #16
    NEXT
#endif
.endm
.macro POLL_NEXT
    ldr w9, [JS_ASM_REG_CONTEXT, #JS_ASM_CTX_INTERRUPT]
    subs w9, w9, #1
    str w9, [JS_ASM_REG_CONTEXT, #JS_ASM_CTX_INTERRUPT]
    b.gt Lpoll_done\@
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_poll
    ldr JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_SP]
    cbnz w0, Laction
Lpoll_done\@:
    NEXT
.endm

/* Owned value x1/x2. Only actual destruction crosses the C ABI. On that
 * cold path all caller-saved registers may be clobbered, as with the old
 * free helper. Optional x10/x11 preservation supports ranges and live boolean results. */
.macro RELEASE_VALUE keep_range=0
    tbz x2, #63, Lrelease_done\@
    ldur w9, [x1, #-4]
    subs w9, w9, #1
    stur w9, [x1, #-4]
    b.gt Lrelease_done\@
    .if \keep_range
    stp x10, x11, [sp, #-16]!
    .endif
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_destroy_value
    .if \keep_range
    ldp x10, x11, [sp], #16
    .endif
Lrelease_done\@:
.endm

/* Explicit owned range x1/count=w2, in original left-to-right order. */
.macro RELEASE_RANGE
    mov x10, x1
    mov w11, w2
Lrelease_range\@:
    cbz w11, Lrelease_range_done\@
    ldp x1, x2, [x10], #16
    RELEASE_VALUE 1
    sub w11, w11, #1
    b Lrelease_range\@
Lrelease_range_done\@:
.endm

/* w1 = closure index (or macro constant), x10 = address of the current value (attached or closed). */
.macro LOAD_VAR_REF_SLOT index=-1
    ldr x9, [JS_ASM_REG_STATE, #JS_ASM_STATE_VAR_REFS]
    .if \index < 0
    ldr x9, [x9, w1, uxtw #3]
    .else
    ldr x9, [x9, #(\index * 8)]
    .endif
    ldr x10, [x9, #JS_ASM_VAR_REF_PVALUE]
.endm

.text
.p2align 4
.global C_SYMBOL(js_asm_run)
HIDDEN js_asm_run
HIDDEN js_asm_poll
HIDDEN js_asm_bad_ret
HIDDEN js_asm_raise_exception
HIDDEN js_asm_destroy_value
#ifndef __APPLE__
.type js_asm_run, %function
#endif
C_SYMBOL(js_asm_run):
    .cfi_startproc
    stp x29, x30, [sp, #-JS_ASM_ROOT_FRAME_SIZE]!
    .cfi_def_cfa_offset JS_ASM_ROOT_FRAME_SIZE
    .cfi_offset 29, (JS_ASM_ROOT_SAVE_X29 - JS_ASM_ROOT_FRAME_SIZE)
    .cfi_offset 30, (JS_ASM_ROOT_SAVE_X30 - JS_ASM_ROOT_FRAME_SIZE)
    stp JS_ASM_REG_STATE, JS_ASM_REG_PC, [sp, #JS_ASM_ROOT_SAVE_X19]
    stp JS_ASM_REG_SP, JS_ASM_REG_DISPATCH, [sp, #JS_ASM_ROOT_SAVE_X21]
    stp JS_ASM_REG_CACHE_DISPATCH, JS_ASM_REG_RUNTIME, [sp, #JS_ASM_ROOT_SAVE_X23]
    stp JS_ASM_REG_LOCALS, JS_ASM_REG_ARGS, [sp, #JS_ASM_ROOT_SAVE_X25]
    stp JS_ASM_REG_CONSTANTS, JS_ASM_REG_CONTEXT, [sp, #JS_ASM_ROOT_SAVE_X27]
    .cfi_offset 19, (JS_ASM_ROOT_SAVE_X19 - JS_ASM_ROOT_FRAME_SIZE)
    .cfi_offset 20, (JS_ASM_ROOT_SAVE_X20 - JS_ASM_ROOT_FRAME_SIZE)
    .cfi_offset 21, (JS_ASM_ROOT_SAVE_X21 - JS_ASM_ROOT_FRAME_SIZE)
    .cfi_offset 22, (JS_ASM_ROOT_SAVE_X22 - JS_ASM_ROOT_FRAME_SIZE)
    .cfi_offset 23, (JS_ASM_ROOT_SAVE_X23 - JS_ASM_ROOT_FRAME_SIZE)
    .cfi_offset 24, (JS_ASM_ROOT_SAVE_X24 - JS_ASM_ROOT_FRAME_SIZE)
    .cfi_offset 25, (JS_ASM_ROOT_SAVE_X25 - JS_ASM_ROOT_FRAME_SIZE)
    .cfi_offset 26, (JS_ASM_ROOT_SAVE_X26 - JS_ASM_ROOT_FRAME_SIZE)
    .cfi_offset 27, (JS_ASM_ROOT_SAVE_X27 - JS_ASM_ROOT_FRAME_SIZE)
    .cfi_offset 28, (JS_ASM_ROOT_SAVE_X28 - JS_ASM_ROOT_FRAME_SIZE)
    mov x29, sp
    .cfi_def_cfa x29, JS_ASM_ROOT_FRAME_SIZE
    mov JS_ASM_REG_STATE, x0
    ldp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    ldr x10, [JS_ASM_REG_STATE, #JS_ASM_STATE_B]
#ifdef JS_ASM_TOS_CACHE
    // Pair realm/pool reads so the invariant runtime needs no extra code slot.
    ldp JS_ASM_REG_CONTEXT, JS_ASM_REG_CONSTANTS, [x10, #JS_ASM_B_REALM]
    ldr JS_ASM_REG_RUNTIME, [JS_ASM_REG_CONTEXT, #JS_ASM_CTX_RT]
#ifdef __APPLE__
    adrp JS_ASM_REG_CACHE_DISPATCH, Lcache_table@PAGE
    add JS_ASM_REG_CACHE_DISPATCH, JS_ASM_REG_CACHE_DISPATCH, Lcache_table@PAGEOFF
#else
    adrp JS_ASM_REG_CACHE_DISPATCH, Lcache_table
    add JS_ASM_REG_CACHE_DISPATCH, JS_ASM_REG_CACHE_DISPATCH, :lo12:Lcache_table
#endif
    ldr x10, [JS_ASM_REG_STATE, #JS_ASM_STATE_SF]
    ldp JS_ASM_REG_ARGS, JS_ASM_REG_LOCALS, [x10, #24]
    nop // preserve the preceding cache ABI's following handler addresses
#else
    ldr JS_ASM_REG_CONTEXT, [x10, #JS_ASM_B_REALM]
    ldr JS_ASM_REG_RUNTIME, [JS_ASM_REG_CONTEXT, #JS_ASM_CTX_RT]
    ldr x10, [JS_ASM_REG_STATE, #JS_ASM_STATE_SF]
    ldp JS_ASM_REG_ARGS, JS_ASM_REG_LOCALS, [x10, #24]
    ldr x10, [JS_ASM_REG_STATE, #JS_ASM_STATE_B]
    ldr JS_ASM_REG_CONSTANTS, [x10, #JS_ASM_B_CPOOL]
#endif
#ifdef __APPLE__
    adrp JS_ASM_REG_DISPATCH, Ltable@PAGE
    add JS_ASM_REG_DISPATCH, JS_ASM_REG_DISPATCH, Ltable@PAGEOFF
#else
    adrp JS_ASM_REG_DISPATCH, Ltable
    add JS_ASM_REG_DISPATCH, JS_ASM_REG_DISPATCH, :lo12:Ltable
#endif
    mov w0, w1
    cbnz w0, Laction
    NEXT

/* Error/suspension continuations are cold shared paths, not normal dispatch. */
Lexception:
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_raise_exception
    ldr JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_SP]
Laction:
    cmp w0, #JS_ASM_REBASE
    b.eq Lrebase
    ldr x9, [JS_ASM_REG_STATE, #JS_ASM_CURSOR_DELTA]
    add JS_ASM_REG_PC, JS_ASM_REG_PC, x9
    b Lexit
Lrebase:
    ldr x9, [JS_ASM_REG_STATE, #JS_ASM_JUMP_OFFSET]
    ldr x12, [JS_ASM_REG_STATE, #JS_ASM_STATE_B]
    ldr x12, [x12, #JS_ASM_B_CODE]
    add JS_ASM_REG_PC, x12, x9
    NEXT
Lbad_ret:
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_bad_ret
    ldr JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_SP]
    b Laction

#include "quickjs-asm-generated.S.inc"
#include "quickjs-asm-calls.S.inc"
#include "quickjs-asm-base.S.inc"
#include "quickjs-asm-values.S.inc"
#include "quickjs-asm-arithmetic.S.inc"
#include "quickjs-asm-properties.S.inc"
#include "quickjs-asm-bindings.S.inc"
#include "quickjs-asm-iterators.S.inc"
#include "quickjs-asm-control.S.inc"
#ifdef JS_ASM_TOS_CACHE
#include "quickjs-asm-tos.S.inc"
#endif

/* The constructor entry shares the frame algorithm but has no per-call mode
 * branch on the ordinary JS hot path. Keep its body after normal handlers. */
Ljs_constructor_enter:
    mov x0, x30
    mov x7, x16
    b C_SYMBOL(qjs_bc_resume_native_frame_enter_ctor)

Lexit:
    ldr x9, [JS_ASM_REG_STATE, #JS_ASM_PARENT]
    cbnz x9, Ljs_call_return
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    ldp JS_ASM_REG_STATE, JS_ASM_REG_PC, [sp, #JS_ASM_ROOT_SAVE_X19]
    ldp JS_ASM_REG_SP, JS_ASM_REG_DISPATCH, [sp, #JS_ASM_ROOT_SAVE_X21]
    ldp JS_ASM_REG_CACHE_DISPATCH, JS_ASM_REG_RUNTIME, [sp, #JS_ASM_ROOT_SAVE_X23]
    ldp JS_ASM_REG_LOCALS, JS_ASM_REG_ARGS, [sp, #JS_ASM_ROOT_SAVE_X25]
    ldp JS_ASM_REG_CONSTANTS, JS_ASM_REG_CONTEXT, [sp, #JS_ASM_ROOT_SAVE_X27]
    ldp x29, x30, [sp], #JS_ASM_ROOT_FRAME_SIZE
    .cfi_def_cfa sp, 0
    ret
    .cfi_def_cfa x29, JS_ASM_ROOT_FRAME_SIZE
#include "quickjs-asm-cache-extra.S.inc"
    .cfi_endproc
#ifndef __APPLE__
.size js_asm_run, .-js_asm_run
#endif

/* Stable, non-function symbols allow BOLT/source-layout correlation. */
.macro PUBLIC_HANDLER name, target
.ifndef HC_GENERATED_\name
#ifdef __APPLE__
    .global _qjs_asm_handler_\name
    .private_extern _qjs_asm_handler_\name
    .alt_entry _qjs_asm_handler_\name
    .set _qjs_asm_handler_\name, \target
#else
    .global qjs_asm_handler_\name
    .hidden qjs_asm_handler_\name
    .set qjs_asm_handler_\name, \target
#endif
.endif
.endm
#define ASM_NATIVE(id, handler) PUBLIC_HANDLER id, L ## handler
#include "quickjs-asm-dispatch.h"
#undef ASM_NATIVE

/* Absolute handler pointers: same three-instruction dispatch as the C VM.
 * The loader relocates the table before making it read-only. */
#ifdef __APPLE__
.section __DATA_CONST,__const
#else
.section .data.rel.ro,"aw",%progbits
#endif
.p2align 3
Ltable:
#define DEF(id, size, pop, push, f) .quad handler_ ## id;
#define def(id, size, pop, push, f)
#include "quickjs-opcode.h"
.rept 256 - opcode_number
    .quad Lcontrol_invalid
.endr
#ifdef JS_ASM_TOS_CACHE
.p2align 3
Lcache_table:
/* Emit the full table through an assembler macro so overrides can select
 * cache-aware consumers while every other opcode has a native flush path. */
#define DEF(id, size, pop, push, f) CACHE_TABLE_ENTRY id
#define def(id, size, pop, push, f)
#include "quickjs-opcode.h"
.rept 256 - opcode_number
    .quad Lcache_flush
.endr
#endif
#ifndef __APPLE__
.section .note.GNU-stack,"",%progbits
#endif
