	.build_version macos, 27, 2	sdk_version 27, 2
	.section	__TEXT,__text,regular,pure_instructions
	.globl	_pressure                       ; -- Begin function pressure
	.p2align	2
_pressure:                              ; @pressure
	.cfi_startproc
; %bb.0:
	sub	sp, sp, #192
	str	x27, [sp, #96]                  ; 8-byte Folded Spill
	stp	x26, x25, [sp, #112]            ; 16-byte Folded Spill
	stp	x24, x23, [sp, #128]            ; 16-byte Folded Spill
	stp	x22, x21, [sp, #144]            ; 16-byte Folded Spill
	stp	x20, x19, [sp, #160]            ; 16-byte Folded Spill
	stp	x29, x30, [sp, #176]            ; 16-byte Folded Spill
	add	x29, sp, #176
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
	ldr	w20, [x0]
	ldr	w21, [x0, #4]
	ldr	w22, [x0, #8]
	ldr	w23, [x0, #12]
	ldr	w24, [x0, #16]
	ldr	w25, [x0, #20]
	ldr	w26, [x0, #24]
	ldr	w27, [x0, #28]
	ldr	w9, [x0, #32]
	ldr	w8, [x0, #36]
	stp	w8, w9, [x29, #-72]             ; 8-byte Folded Spill
	ldr	w8, [x0, #40]
	stur	w8, [x29, #-84]                 ; 4-byte Folded Spill
	ldr	w9, [x0, #44]
	ldr	w8, [x0, #48]
	stp	w8, w9, [sp, #84]               ; 8-byte Folded Spill
	ldr	w9, [x0, #52]
	ldr	w8, [x0, #56]
	stp	w8, w9, [sp, #76]               ; 8-byte Folded Spill
	ldr	w9, [x0, #60]
	ldr	w8, [x0, #64]
	stp	w8, w9, [sp, #68]               ; 8-byte Folded Spill
	ldr	w9, [x0, #68]
	ldr	w8, [x0, #72]
	stp	w8, w9, [sp, #60]               ; 8-byte Folded Spill
	ldr	w9, [x0, #76]
	ldr	w8, [x0, #80]
	stp	w8, w9, [sp, #52]               ; 8-byte Folded Spill
	ldr	w9, [x0, #84]
	ldr	w8, [x0, #88]
	stp	w8, w9, [sp, #44]               ; 8-byte Folded Spill
	ldr	w9, [x0, #92]
	ldr	w8, [x0, #96]
	stp	w8, w9, [sp, #36]               ; 8-byte Folded Spill
	ldr	w9, [x0, #100]
	ldr	w8, [x0, #104]
	stp	w8, w9, [sp, #28]               ; 8-byte Folded Spill
	ldr	w9, [x0, #108]
	ldr	w8, [x0, #112]
	stp	w8, w9, [sp, #20]               ; 8-byte Folded Spill
	ldr	w9, [x0, #116]
	ldr	w8, [x0, #120]
	stp	w8, w9, [sp, #12]               ; 8-byte Folded Spill
	ldr	w8, [x0, #124]
	str	w8, [sp, #8]                    ; 4-byte Folded Spill
	bl	_boundary
	str	w20, [x19]
	str	w21, [x19, #4]
	str	w22, [x19, #8]
	str	w23, [x19, #12]
	str	w24, [x19, #16]
	str	w25, [x19, #20]
	str	w26, [x19, #24]
	str	w27, [x19, #28]
	ldp	w8, w9, [x29, #-72]             ; 8-byte Folded Reload
	str	w9, [x19, #32]
	str	w8, [x19, #36]
	ldur	w8, [x29, #-84]                 ; 4-byte Folded Reload
	str	w8, [x19, #40]
	ldp	w8, w9, [sp, #84]               ; 8-byte Folded Reload
	str	w9, [x19, #44]
	str	w8, [x19, #48]
	ldp	w8, w9, [sp, #76]               ; 8-byte Folded Reload
	str	w9, [x19, #52]
	str	w8, [x19, #56]
	ldp	w8, w9, [sp, #68]               ; 8-byte Folded Reload
	str	w9, [x19, #60]
	str	w8, [x19, #64]
	ldp	w8, w9, [sp, #60]               ; 8-byte Folded Reload
	str	w9, [x19, #68]
	str	w8, [x19, #72]
	ldp	w8, w9, [sp, #52]               ; 8-byte Folded Reload
	str	w9, [x19, #76]
	str	w8, [x19, #80]
	ldp	w8, w9, [sp, #44]               ; 8-byte Folded Reload
	str	w9, [x19, #84]
	str	w8, [x19, #88]
	ldp	w8, w9, [sp, #36]               ; 8-byte Folded Reload
	str	w9, [x19, #92]
	str	w8, [x19, #96]
	ldp	w8, w9, [sp, #28]               ; 8-byte Folded Reload
	str	w9, [x19, #100]
	str	w8, [x19, #104]
	ldp	w8, w9, [sp, #20]               ; 8-byte Folded Reload
	str	w9, [x19, #108]
	str	w8, [x19, #112]
	ldp	w8, w9, [sp, #12]               ; 8-byte Folded Reload
	str	w9, [x19, #116]
	str	w8, [x19, #120]
	ldr	w8, [sp, #8]                    ; 4-byte Folded Reload
	str	w8, [x19, #124]
	ldp	x29, x30, [sp, #176]            ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #160]            ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #144]            ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #128]            ; 16-byte Folded Reload
	ldp	x26, x25, [sp, #112]            ; 16-byte Folded Reload
	ldr	x27, [sp, #96]                  ; 8-byte Folded Reload
	add	sp, sp, #192
	ret
	.cfi_endproc
                                        ; -- End function
.subsections_via_symbols
