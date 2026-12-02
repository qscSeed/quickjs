0000: ldp	x9, x10, [x21, #-0x10]
0004: ldr	w8, [x20], #0x4
0008: ldr	w11, [x20], #0x4
000c: cmn	x10, #0x1
0010: b.ne	0x1c14 <_qjs_bc_exit_qjs_asm_handler_get_field2_4__158+0x1c>
0014: ldr	x10, [x9, #0x18]
0018: ldr	x10, [x10, #0x38]
001c: cbz	x10, 0x1c14 <_qjs_bc_exit_qjs_asm_handler_get_field2_4__158+0x1c>
0020: ldur	x12, [x27, #-0x8]
0024: cbz	x12, 0x1cc4 <_qjs_bc_exit_qjs_asm_handler_get_field2_7__162+0x8>
0028: ldr	w13, [x12]
002c: cmp	w11, w13
0030: b.hs	0x1c14 <_qjs_bc_exit_qjs_asm_handler_get_field2_4__158+0x1c>
0034: mov	w11, w11
0038: add	x11, x12, x11, lsl #6
003c: mov	x0, x11
0040: ldr	x12, [x0, #0x28]!
0044: cmp	x10, x12
0048: b.ne	0x1a94 <_qjs_asm_handler_get_field2+0x64>
004c: ldrh	w12, [x9, #0x12]
0050: ldr	w2, [x11, #0x3c]
0054: cmp	w2, w12
0058: b.eq	0x1b48 <_qjs_bc_exit_qjs_asm_handler_get_field2_8__155+0x14>
005c: cmp	w12, w2, uxth
0060: b.eq	0x1b7c <_qjs_bc_exit_qjs_asm_handler_get_field2_2__156+0x14>
0064: ldrb	w12, [x11, #0x22]
0068: cmp	w12, #0x2
006c: b.ne	0x1b88 <_qjs_bc_exit_qjs_asm_handler_get_field2_3__157+0x8>
0070: ldrb	w12, [x11, #0x23]
0074: cmp	x12, #0x2
0078: b.lo	0x1cc4 <_qjs_bc_exit_qjs_asm_handler_get_field2_7__162+0x8>
007c: ldr	x13, [x11, #0x48]
0080: sub	x11, x12, #0x1
0084: add	x0, x13, #0x20
0088: add	x12, x13, #0x34
008c: b	0x1ad0 <_qjs_asm_handler_get_field2+0xa0>
0090: add	x0, x0, #0x20
0094: add	x12, x12, #0x20
0098: subs	x11, x11, #0x1
009c: b.eq	0x1cc4 <_qjs_bc_exit_qjs_asm_handler_get_field2_7__162+0x8>
00a0: ldur	x13, [x12, #-0x14]
00a4: cmp	x10, x13
00a8: b.ne	0x1ac0 <_qjs_asm_handler_get_field2+0x90>
00ac: ldrh	w13, [x9, #0x12]
00b0: ldr	w2, [x12]
00b4: cmp	w2, w13
00b8: b.eq	0x1b00 <_qjs_bc_exit_qjs_asm_handler_get_field2_9__153+0x8>
00bc: cmp	w13, w2, uxth
00c0: b.ne	0x1ac0 <_qjs_asm_handler_get_field2+0x90>
00c4: mov	w1, w8
00c8: b	0x1af8 <_qjs_bc_exit_qjs_asm_handler_get_field2_9__153>
00cc: brk	#0x1
00d0: ldr	x8, [x9, #0x20]
00d4: ldur	w9, [x12, #-0x8]
00d8: add	x8, x8, x9, lsl #4
00dc: ldp	x0, x1, [x8]
00e0: tbnz	x1, #0x3f, 0x1b28 <_qjs_bc_exit_qjs_asm_handler_get_field2_8__154+0x14>
00e4: stp	x0, x1, [x21], #0x10
00e8: ldrb	w23, [x20], #0x1
00ec: ldr	x9, [x22, w23, uxtw #3]
00f0: br	x9
00f4: brk	#0x1
00f8: ldur	w8, [x0, #-0x4]
00fc: add	w8, w8, #0x1
0100: stur	w8, [x0, #-0x4]
0104: stp	x0, x1, [x21], #0x10
0108: ldrb	w23, [x20], #0x1
010c: ldr	x9, [x22, w23, uxtw #3]
0110: br	x9
0114: brk	#0x1
0118: ldr	x8, [x9, #0x20]
011c: ldr	w9, [x11, #0x34]
0120: add	x8, x8, x9, lsl #4
0124: ldp	x0, x1, [x8]
0128: tbz	x1, #0x3f, 0x1b68 <_qjs_bc_exit_qjs_asm_handler_get_field2_2__156>
012c: ldur	w8, [x0, #-0x4]
0130: add	w8, w8, #0x1
0134: stur	w8, [x0, #-0x4]
0138: stp	x0, x1, [x21], #0x10
013c: ldrb	w23, [x20], #0x1
0140: ldr	x9, [x22, w23, uxtw #3]
0144: br	x9
0148: brk	#0x1
014c: mov	w1, w8
0150: b	0x1b80 <_qjs_bc_exit_qjs_asm_handler_get_field2_3__157>
0154: brk	#0x1
0158: cmp	w12, #0x3
015c: b.ne	0x1c0c <_qjs_bc_exit_qjs_asm_handler_get_field2_4__158+0x14>
0160: ldr	x12, [x24, #0x5a8]
0164: cbz	x12, 0x1c14 <_qjs_bc_exit_qjs_asm_handler_get_field2_4__158+0x1c>
0168: ldrh	w11, [x9, #0x12]
016c: lsr	x13, x10, #32
0170: eor	w13, w13, w10
0174: eor	w13, w13, w11, lsl #5
0178: eor	w13, w13, w8
017c: ubfiz	x14, x13, #5, #10
0180: add	x0, x12, x14
0184: ldr	x14, [x0]
0188: cmp	x10, x14
018c: b.ne	0x1c34 <_qjs_bc_exit_qjs_asm_handler_get_field2_5__160+0x8>
0190: ldr	w14, [x0, #0x8]
0194: cmp	w14, w8
0198: b.ne	0x1c34 <_qjs_bc_exit_qjs_asm_handler_get_field2_5__160+0x8>
019c: ldr	w2, [x0, #0x14]
01a0: cmp	w2, w11
01a4: b.ne	0x1c20 <_qjs_bc_exit_qjs_asm_handler_get_field2_0__159+0x8>
01a8: ldr	x8, [x9, #0x20]
01ac: ldr	w9, [x0, #0xc]
01b0: add	x8, x8, x9, lsl #4
01b4: ldp	x0, x1, [x8]
01b8: tbz	x1, #0x3f, 0x1bf8 <_qjs_bc_exit_qjs_asm_handler_get_field2_4__158>
01bc: ldur	w8, [x0, #-0x4]
01c0: add	w8, w8, #0x1
01c4: stur	w8, [x0, #-0x4]
01c8: stp	x0, x1, [x21], #0x10
01cc: ldrb	w23, [x20], #0x1
01d0: ldr	x9, [x22, w23, uxtw #3]
01d4: br	x9
01d8: brk	#0x1
01dc: cmp	w12, #0x4
01e0: b.ne	0x1cc4 <_qjs_bc_exit_qjs_asm_handler_get_field2_7__162+0x8>
01e4: mov	w2, w8
01e8: b	0x1c18 <_qjs_bc_exit_qjs_asm_handler_get_field2_0__159>
01ec: brk	#0x1
01f0: cmp	w11, w2, uxth
01f4: b.ne	0x1c34 <_qjs_bc_exit_qjs_asm_handler_get_field2_5__160+0x8>
01f8: mov	w1, w8
01fc: b	0x1c2c <_qjs_bc_exit_qjs_asm_handler_get_field2_5__160>
0200: brk	#0x1
0204: lsl	w14, w8, #3
0208: eor	w14, w14, w13, lsr #10
020c: eor	w13, w14, w13
0210: ubfiz	w13, w13, #5, #9
0214: add	x12, x12, x13
0218: add	x0, x12, #0x10, lsl #12 ; =0x10000
021c: ldr	x13, [x0]
0220: cmp	x10, x13
0224: b.ne	0x1cc4 <_qjs_bc_exit_qjs_asm_handler_get_field2_7__162+0x8>
0228: add	x10, x12, #0x10, lsl #12 ; =0x10000
022c: ldr	w10, [x10, #0x8]
0230: cmp	w10, w8
0234: b.ne	0x1cc4 <_qjs_bc_exit_qjs_asm_handler_get_field2_7__162+0x8>
0238: add	x10, x12, #0x10, lsl #12 ; =0x10000
023c: ldr	w2, [x10, #0x14]
0240: cmp	w2, w11
0244: b.ne	0x1cb0 <_qjs_bc_exit_qjs_asm_handler_get_field2_6__161+0x14>
0248: ldr	x8, [x9, #0x20]
024c: add	x9, x12, #0x10, lsl #12 ; =0x10000
0250: ldr	w9, [x9, #0xc]
0254: add	x8, x8, x9, lsl #4
0258: ldp	x0, x1, [x8]
025c: tbz	x1, #0x3f, 0x1c9c <_qjs_bc_exit_qjs_asm_handler_get_field2_6__161>
0260: ldur	w8, [x0, #-0x4]
0264: add	w8, w8, #0x1
0268: stur	w8, [x0, #-0x4]
026c: stp	x0, x1, [x21], #0x10
0270: ldrb	w23, [x20], #0x1
0274: ldr	x9, [x22, w23, uxtw #3]
0278: br	x9
027c: brk	#0x1
0280: cmp	w11, w2, uxth
0284: b.ne	0x1cc4 <_qjs_bc_exit_qjs_asm_handler_get_field2_7__162+0x8>
0288: mov	w1, w8
028c: b	0x1cbc <_qjs_bc_exit_qjs_asm_handler_get_field2_7__162>
0290: brk	#0x1
0294: mov	w1, w8
0298: mov	w2, #0x9                ; =9
029c: b	0x1ccc <_qjs_bc_exit_qjs_asm_handler_get_field2_1__163>
02a0: brk	#0x1
