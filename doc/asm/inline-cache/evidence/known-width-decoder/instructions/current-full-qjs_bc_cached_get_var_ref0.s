0000: stp	x0, x1, [x21, #-0x10]
0004: ldr	x8, [sp, #0x48]
0008: ldr	x8, [x8]
000c: ldr	x8, [x8, #0x18]
0010: ldp	x0, x1, [x8]
0014: tbnz	x1, #0x3f, 0x6b10 <_qjs_bc_exit_qjs_bc_cached_get_var_ref0_0__568+0x14>
0018: add	x21, x21, #0x10
001c: ldrb	w9, [x20], #0x1
0020: ldr	x9, [x23, w9, uxtw #3]
0024: br	x9
0028: brk	#0x1
002c: ldur	w8, [x0, #-0x4]
0030: add	w8, w8, #0x1
0034: stur	w8, [x0, #-0x4]
0038: add	x21, x21, #0x10
003c: ldrb	w9, [x20], #0x1
0040: ldr	x9, [x23, w9, uxtw #3]
0044: br	x9
0048: brk	#0x1
