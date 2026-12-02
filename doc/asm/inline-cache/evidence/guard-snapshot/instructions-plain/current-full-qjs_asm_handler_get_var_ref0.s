0000: ldr	x8, [sp, #0x48]
0004: ldr	x8, [x8]
0008: ldr	x8, [x8, #0x18]
000c: ldp	x0, x1, [x8]
0010: tbnz	x1, #0x3f, 0x4388 <_qjs_bc_exit_qjs_asm_handler_get_var_ref0_0__351+0x14>
0014: stp	x0, x1, [x21], #0x10
0018: ldrb	w23, [x20], #0x1
001c: ldr	x9, [x22, w23, uxtw #3]
0020: br	x9
0024: brk	#0x1
0028: ldur	w8, [x0, #-0x4]
002c: add	w8, w8, #0x1
0030: stur	w8, [x0, #-0x4]
0034: stp	x0, x1, [x21], #0x10
0038: ldrb	w23, [x20], #0x1
003c: ldr	x9, [x22, w23, uxtw #3]
0040: br	x9
0044: brk	#0x1
