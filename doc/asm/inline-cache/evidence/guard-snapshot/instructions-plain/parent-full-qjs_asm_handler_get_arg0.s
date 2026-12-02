0000: ldp	x0, x1, [x26]
0004: tbnz	x1, #0x3f, 0x4284 <_qjs_bc_exit_qjs_asm_handler_get_arg0_0__341+0x14>
0008: stp	x0, x1, [x21], #0x10
000c: ldrb	w23, [x20], #0x1
0010: ldr	x9, [x22, w23, uxtw #3]
0014: br	x9
0018: brk	#0x1
001c: ldur	w8, [x0, #-0x4]
0020: add	w8, w8, #0x1
0024: stur	w8, [x0, #-0x4]
0028: stp	x0, x1, [x21], #0x10
002c: ldrb	w23, [x20], #0x1
0030: ldr	x9, [x22, w23, uxtw #3]
0034: br	x9
0038: brk	#0x1
