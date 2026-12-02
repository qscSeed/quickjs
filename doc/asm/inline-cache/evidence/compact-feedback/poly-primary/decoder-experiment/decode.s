	.build_version macos, 27, 2
	.section	__TEXT,__text,regular,pure_instructions
	.globl	_old_decoder                    ; -- Begin function old_decoder
	.p2align	2
_old_decoder:                           ; @old_decoder
	.cfi_startproc
; %bb.0:
	; InlineAsm Start
	ldr	w8, [x20], #4
	; InlineAsm End
	mov	w0, w8
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	_range_decoder                  ; -- Begin function range_decoder
	.p2align	2
_range_decoder:                         ; @range_decoder
	.cfi_startproc
; %bb.0:
	; InlineAsm Start
	ldr	w0, [x20], #4
	; InlineAsm End
	ret
	.cfi_endproc
                                        ; -- End function
.subsections_via_symbols
