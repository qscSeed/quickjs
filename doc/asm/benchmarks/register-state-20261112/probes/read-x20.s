	.build_version macos, 27, 2
	.section	__TEXT,__text,regular,pure_instructions
	.globl	_probe                          ; -- Begin function probe
	.p2align	2
_probe:                                 ; @probe
; %bb.0:
	ldr	x0, [x20, #72]
	ret
                                        ; -- End function
.subsections_via_symbols
