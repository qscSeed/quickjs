0000: ldr	x8, [sp, #0x38]
0004: ldrh	w8, [x8, #0x40]
0008: cbnz	w8, 0x15ec8 <_qjs_bc_exit_qjs_bc_resume_native_frame_return_start_0__2442>
000c: add	x8, sp, #0x110
0010: mov	x9, x21
0014: b	0x15e48 <_qjs_bc_resume_native_frame_return_start+0x1c>
0018: add	x8, x8, #0x10
001c: cmp	x8, x9
0020: b.hs	0x15e7c <_qjs_bc_exit_qjs_bc_resume_native_frame_return_start_2__2440+0x8>
0024: ldr	x2, [x8, #0x8]
0028: tbz	x2, #0x3f, 0x15e44 <_qjs_bc_resume_native_frame_return_start+0x18>
002c: ldr	x1, [x8]
0030: ldur	w10, [x1, #-0x4]
0034: subs	w10, w10, #0x1
0038: stur	w10, [x1, #-0x4]
003c: b.gt	0x15e44 <_qjs_bc_resume_native_frame_return_start+0x18>
0040: add	x8, x8, #0x10
0044: str	x8, [sp, #0x90]
0048: b	0x15e74 <_qjs_bc_exit_qjs_bc_resume_native_frame_return_start_2__2440>
004c: brk	#0x1
0050: ldr	x8, [sp, #0xb0]
0054: mov	x9, x24
0058: str	x8, [x9, #0x4f0]
005c: ldr	x9, [sp, #0x88]
0060: ldp	x0, x1, [sp, #0x18]
0064: ldr	x2, [sp, #0x30]
0068: ldp	x4, x5, [x8, #0x18]
006c: ldp	x6, x7, [x9]
0070: ldp	x3, x8, [sp, #0xf8]
0074: ldr	x9, [sp, #0x108]
0078: mov	x28, x2
007c: mov	x27, x3
0080: mov	x26, x4
0084: mov	x25, x5
0088: mov	x20, x6
008c: mov	x21, x7
0090: mov	sp, x8
0094: ret	x9
0098: brk	#0x1
009c: b	0x15ec8 <_qjs_bc_exit_qjs_bc_resume_native_frame_return_start_0__2442>
00a0: brk	#0x1
