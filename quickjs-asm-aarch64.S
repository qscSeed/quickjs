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
    sub sp, sp, #JS_ASM_ENTRY_FRAME_SIZE
    .cfi_def_cfa_offset JS_ASM_ENTRY_FRAME_SIZE
    stp x29, x30, [sp, #(JS_ASM_ENTRY_SAVE_BASE + JS_ASM_ROOT_SAVE_X29)]
    .cfi_offset 29, (JS_ASM_ROOT_SAVE_X29 - JS_ASM_ROOT_FRAME_SIZE)
    .cfi_offset 30, (JS_ASM_ROOT_SAVE_X30 - JS_ASM_ROOT_FRAME_SIZE)
    stp x19, x20, [sp, #(JS_ASM_ENTRY_SAVE_BASE + JS_ASM_ROOT_SAVE_X19)]
    stp JS_ASM_REG_SP, JS_ASM_REG_DISPATCH, [sp, #(JS_ASM_ENTRY_SAVE_BASE + JS_ASM_ROOT_SAVE_X21)]
    stp x23, x24, [sp, #(JS_ASM_ENTRY_SAVE_BASE + JS_ASM_ROOT_SAVE_X23)]
    stp JS_ASM_REG_LOCALS, JS_ASM_REG_ARGS, [sp, #(JS_ASM_ENTRY_SAVE_BASE + JS_ASM_ROOT_SAVE_X25)]
    stp x27, x28, [sp, #(JS_ASM_ENTRY_SAVE_BASE + JS_ASM_ROOT_SAVE_X27)]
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
    add x29, sp, #JS_ASM_ENTRY_SAVE_BASE
    .cfi_def_cfa x29, JS_ASM_ROOT_FRAME_SIZE
    // The C record is a transfer buffer; the VM owns the live root state.
    str x0, [sp, #JS_ASM_ENTRY_TRANSFER]
    .set Lentry_copy_offset, 0
    .rept JS_ASM_ENTRY_STATE_SIZE / 16
        ldp x4, x5, [x0, #Lentry_copy_offset]
        stp x4, x5, [sp, #Lentry_copy_offset]
        .set Lentry_copy_offset, Lentry_copy_offset + 16
    .endr
    .if JS_ASM_ENTRY_STATE_SIZE % 16 == 8
        ldr x4, [x0, #(JS_ASM_ENTRY_STATE_SIZE - 8)]
        str x4, [sp, #(JS_ASM_ENTRY_STATE_SIZE - 8)]
    .endif
    mov x0, sp
    // The root prologue preserves the C ABI. Field loading and control are IR.
    b C_SYMBOL(qjs_bc_resume_native_root_init)
Lnative_root_tables:
#ifdef JS_ASM_TOS_CACHE
#ifdef __APPLE__
    adrp JS_ASM_REG_CACHE_DISPATCH, Lcache_table@PAGE
    add JS_ASM_REG_CACHE_DISPATCH, JS_ASM_REG_CACHE_DISPATCH, Lcache_table@PAGEOFF
#else
    adrp JS_ASM_REG_CACHE_DISPATCH, Lcache_table
    add JS_ASM_REG_CACHE_DISPATCH, JS_ASM_REG_CACHE_DISPATCH, :lo12:Lcache_table
#endif
#endif
#ifdef __APPLE__
    adrp JS_ASM_REG_DISPATCH, Ltable@PAGE
    add JS_ASM_REG_DISPATCH, JS_ASM_REG_DISPATCH, Ltable@PAGEOFF
#else
    adrp JS_ASM_REG_DISPATCH, Ltable
    add JS_ASM_REG_DISPATCH, JS_ASM_REG_DISPATCH, :lo12:Ltable
#endif
    b C_SYMBOL(qjs_bc_resume_native_root_action)

/* Error/suspension continuations are cold shared paths, not normal dispatch. */
Lexception:
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_raise_exception
    ldr JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_SP]
Laction:
    b C_SYMBOL(qjs_bc_resume_native_root_action)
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
    b C_SYMBOL(qjs_bc_resume_native_root_exit)
Lnative_root_epilogue:
    // Return the root snapshot without changing the action in x0.
    ldr x1, [sp, #JS_ASM_ENTRY_TRANSFER]
    .set Lentry_copy_offset, 0
    .rept JS_ASM_ENTRY_STATE_SIZE / 16
        ldp x4, x5, [sp, #Lentry_copy_offset]
        stp x4, x5, [x1, #Lentry_copy_offset]
        .set Lentry_copy_offset, Lentry_copy_offset + 16
    .endr
    .if JS_ASM_ENTRY_STATE_SIZE % 16 == 8
        ldr x4, [sp, #(JS_ASM_ENTRY_STATE_SIZE - 8)]
        str x4, [x1, #(JS_ASM_ENTRY_STATE_SIZE - 8)]
    .endif
    ldp x19, x20, [sp, #(JS_ASM_ENTRY_SAVE_BASE + JS_ASM_ROOT_SAVE_X19)]
    ldp JS_ASM_REG_SP, JS_ASM_REG_DISPATCH, [sp, #(JS_ASM_ENTRY_SAVE_BASE + JS_ASM_ROOT_SAVE_X21)]
    ldp x23, x24, [sp, #(JS_ASM_ENTRY_SAVE_BASE + JS_ASM_ROOT_SAVE_X23)]
    ldp JS_ASM_REG_LOCALS, JS_ASM_REG_ARGS, [sp, #(JS_ASM_ENTRY_SAVE_BASE + JS_ASM_ROOT_SAVE_X25)]
    ldp x27, x28, [sp, #(JS_ASM_ENTRY_SAVE_BASE + JS_ASM_ROOT_SAVE_X27)]
    .cfi_def_cfa sp, JS_ASM_ENTRY_FRAME_SIZE
    ldp x29, x30, [sp, #(JS_ASM_ENTRY_SAVE_BASE + JS_ASM_ROOT_SAVE_X29)]
    add sp, sp, #JS_ASM_ENTRY_FRAME_SIZE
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
