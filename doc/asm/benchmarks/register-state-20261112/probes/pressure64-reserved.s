	.build_version macos, 27, 2	sdk_version 27, 2
	.section	__TEXT,__text,regular,pure_instructions
	.globl	_pressure                       ; -- Begin function pressure
	.p2align	2
_pressure:                              ; @pressure
	.cfi_startproc
; %bb.0:
	sub	sp, sp, #288
	str	x27, [sp, #192]                 ; 8-byte Folded Spill
	stp	x26, x25, [sp, #208]            ; 16-byte Folded Spill
	stp	x24, x23, [sp, #224]            ; 16-byte Folded Spill
	stp	x22, x21, [sp, #240]            ; 16-byte Folded Spill
	stp	x20, x19, [sp, #256]            ; 16-byte Folded Spill
	stp	x29, x30, [sp, #272]            ; 16-byte Folded Spill
	add	x29, sp, #272
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	.cfi_offset w19, -24
	.cfi_offset w20, -32
	.cfi_offset w21, -40
	.cfi_offset w22, -48
	.cfi_offset w23, -56
	.cfi_offset w24, -64
	.cfi_offset w25, -72
	.cfi_offset w26, -80
	.cfi_offset w27, -96
	mov	x19, x0
	ldr	x20, [x0]
	ldr	x21, [x0, #8]
	ldr	x22, [x0, #16]
	ldr	x23, [x0, #24]
	ldr	x24, [x0, #32]
	ldr	x25, [x0, #40]
	ldr	x26, [x0, #48]
	ldr	x27, [x0, #56]
	ldr	x8, [x0, #64]
	stur	x8, [x29, #-72]                 ; 8-byte Folded Spill
	ldr	x9, [x0, #72]
	ldr	x8, [x0, #80]
	stp	x8, x9, [x29, #-104]            ; 16-byte Folded Spill
	ldr	x9, [x0, #88]
	ldr	x8, [x0, #96]
	stp	x8, x9, [x29, #-120]            ; 16-byte Folded Spill
	ldr	x8, [x0, #104]
	stur	x8, [x29, #-128]                ; 8-byte Folded Spill
	ldr	x9, [x0, #112]
	ldr	x8, [x0, #120]
	stp	x8, x9, [sp, #128]              ; 16-byte Folded Spill
	ldr	x9, [x0, #128]
	ldr	x8, [x0, #136]
	stp	x8, x9, [sp, #112]              ; 16-byte Folded Spill
	ldr	x9, [x0, #144]
	ldr	x8, [x0, #152]
	stp	x8, x9, [sp, #96]               ; 16-byte Folded Spill
	ldr	x9, [x0, #160]
	ldr	x8, [x0, #168]
	stp	x8, x9, [sp, #80]               ; 16-byte Folded Spill
	ldr	x9, [x0, #176]
	ldr	x8, [x0, #184]
	stp	x8, x9, [sp, #64]               ; 16-byte Folded Spill
	ldr	x9, [x0, #192]
	ldr	x8, [x0, #200]
	stp	x8, x9, [sp, #48]               ; 16-byte Folded Spill
	ldr	x9, [x0, #208]
	ldr	x8, [x0, #216]
	stp	x8, x9, [sp, #32]               ; 16-byte Folded Spill
	ldr	x9, [x0, #224]
	ldr	x8, [x0, #232]
	stp	x8, x9, [sp, #16]               ; 16-byte Folded Spill
	ldr	x9, [x0, #240]
	ldr	x8, [x0, #248]
	stp	x8, x9, [sp]                    ; 16-byte Folded Spill
	bl	_boundary
	str	x20, [x19]
	str	x21, [x19, #8]
	str	x22, [x19, #16]
	str	x23, [x19, #24]
	str	x24, [x19, #32]
	str	x25, [x19, #40]
	str	x26, [x19, #48]
	str	x27, [x19, #56]
	ldur	x8, [x29, #-72]                 ; 8-byte Folded Reload
	str	x8, [x19, #64]
	ldp	x8, x9, [x29, #-104]            ; 16-byte Folded Reload
	str	x9, [x19, #72]
	str	x8, [x19, #80]
	ldp	x8, x9, [x29, #-120]            ; 16-byte Folded Reload
	str	x9, [x19, #88]
	str	x8, [x19, #96]
	ldur	x8, [x29, #-128]                ; 8-byte Folded Reload
	str	x8, [x19, #104]
	ldp	x8, x9, [sp, #128]              ; 16-byte Folded Reload
	str	x9, [x19, #112]
	str	x8, [x19, #120]
	ldp	x8, x9, [sp, #112]              ; 16-byte Folded Reload
	str	x9, [x19, #128]
	str	x8, [x19, #136]
	ldp	x8, x9, [sp, #96]               ; 16-byte Folded Reload
	str	x9, [x19, #144]
	str	x8, [x19, #152]
	ldp	x8, x9, [sp, #80]               ; 16-byte Folded Reload
	str	x9, [x19, #160]
	str	x8, [x19, #168]
	ldp	x8, x9, [sp, #64]               ; 16-byte Folded Reload
	str	x9, [x19, #176]
	str	x8, [x19, #184]
	ldp	x8, x9, [sp, #48]               ; 16-byte Folded Reload
	str	x9, [x19, #192]
	str	x8, [x19, #200]
	ldp	x8, x9, [sp, #32]               ; 16-byte Folded Reload
	str	x9, [x19, #208]
	str	x8, [x19, #216]
	ldp	x8, x9, [sp, #16]               ; 16-byte Folded Reload
	str	x9, [x19, #224]
	str	x8, [x19, #232]
	ldp	x8, x9, [sp]                    ; 16-byte Folded Reload
	str	x9, [x19, #240]
	str	x8, [x19, #248]
	ldp	x29, x30, [sp, #272]            ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #256]            ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #240]            ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #224]            ; 16-byte Folded Reload
	ldp	x26, x25, [sp, #208]            ; 16-byte Folded Reload
	ldr	x27, [sp, #192]                 ; 8-byte Folded Reload
	add	sp, sp, #288
	ret
	.cfi_endproc
                                        ; -- End function
.subsections_via_symbols
