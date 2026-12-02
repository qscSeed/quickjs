0000: ldp	x9, x10, [x21, #-0x10]
0004: ldr	w8, [x20], #0x4
0008: ldr	w11, [x20], #0x4
000c: cmn	x10, #0x1
0010: b.ne	0x1c30 <_qjs_bc_exit_qjs_asm_handler_get_field2_4__158+0x1c>
0014: ldr	x10, [x9, #0x18]
0018: ldr	x10, [x10, #0x38]
001c: cbz	x10, 0x1c30 <_qjs_bc_exit_qjs_asm_handler_get_field2_4__158+0x1c>
0020: ldur	x12, [x27, #-0x8]
0024: cbz	x12, 0x1cec <_qjs_bc_exit_qjs_asm_handler_get_field2_7__162+0x8>
0028: ldr	w13, [x12]
002c: cmp	w11, w13
0030: b.hs	0x1c30 <_qjs_bc_exit_qjs_asm_handler_get_field2_4__158+0x1c>
0034: mov	w11, w11
0038: add	x11, x12, x11, lsl #6
003c: mov	x0, x11
0040: ldr	x12, [x0, #0x28]!
0044: cmp	x10, x12
0048: b.ne	0x1aac <_qjs_asm_handler_get_field2+0x68>
004c: ldrh	w12, [x9, #0x12]
0050: ldr	w13, [x11, #0x3c]
0054: cmp	w13, w12
0058: b.eq	0x1b64 <_qjs_bc_exit_qjs_asm_handler_get_field2_8__155+0x14>
005c: ldrh	w13, [x11, #0x38]
0060: cmp	w12, w13
0064: b.eq	0x1b98 <_qjs_bc_exit_qjs_asm_handler_get_field2_2__156+0x14>
0068: ldrb	w12, [x11, #0x22]
006c: cmp	w12, #0x2
0070: b.ne	0x1ba4 <_qjs_bc_exit_qjs_asm_handler_get_field2_3__157+0x8>
0074: ldrb	w12, [x11, #0x23]
0078: cmp	x12, #0x2
007c: b.lo	0x1cec <_qjs_bc_exit_qjs_asm_handler_get_field2_7__162+0x8>
0080: ldr	x13, [x11, #0x48]
0084: sub	x11, x12, #0x1
0088: add	x0, x13, #0x20
008c: add	x12, x13, #0x34
0090: b	0x1ae8 <_qjs_asm_handler_get_field2+0xa4>
0094: add	x0, x0, #0x20
0098: add	x12, x12, #0x20
009c: subs	x11, x11, #0x1
00a0: b.eq	0x1cec <_qjs_bc_exit_qjs_asm_handler_get_field2_7__162+0x8>
00a4: ldur	x13, [x12, #-0x14]
00a8: cmp	x10, x13
00ac: b.ne	0x1ad8 <_qjs_asm_handler_get_field2+0x94>
00b0: ldrh	w13, [x9, #0x12]
00b4: ldr	w14, [x12]
00b8: cmp	w14, w13
00bc: b.eq	0x1b1c <_qjs_bc_exit_qjs_asm_handler_get_field2_9__153+0x8>
00c0: ldurh	w14, [x12, #-0x4]
00c4: cmp	w13, w14
00c8: b.ne	0x1ad8 <_qjs_asm_handler_get_field2+0x94>
00cc: mov	w1, w8
00d0: b	0x1b14 <_qjs_bc_exit_qjs_asm_handler_get_field2_9__153>
00d4: brk	#0x1
00d8: ldr	x8, [x9, #0x20]
00dc: ldur	w9, [x12, #-0x8]
00e0: add	x8, x8, x9, lsl #4
00e4: ldp	x0, x1, [x8]
00e8: tbnz	x1, #0x3f, 0x1b44 <_qjs_bc_exit_qjs_asm_handler_get_field2_8__154+0x14>
00ec: stp	x0, x1, [x21], #0x10
00f0: ldrb	w23, [x20], #0x1
00f4: ldr	x9, [x22, w23, uxtw #3]
00f8: br	x9
00fc: brk	#0x1
0100: ldur	w8, [x0, #-0x4]
0104: add	w8, w8, #0x1
0108: stur	w8, [x0, #-0x4]
010c: stp	x0, x1, [x21], #0x10
0110: ldrb	w23, [x20], #0x1
0114: ldr	x9, [x22, w23, uxtw #3]
0118: br	x9
011c: brk	#0x1
0120: ldr	x8, [x9, #0x20]
0124: ldr	w9, [x11, #0x34]
0128: add	x8, x8, x9, lsl #4
012c: ldp	x0, x1, [x8]
0130: tbz	x1, #0x3f, 0x1b84 <_qjs_bc_exit_qjs_asm_handler_get_field2_2__156>
0134: ldur	w8, [x0, #-0x4]
0138: add	w8, w8, #0x1
013c: stur	w8, [x0, #-0x4]
0140: stp	x0, x1, [x21], #0x10
0144: ldrb	w23, [x20], #0x1
0148: ldr	x9, [x22, w23, uxtw #3]
014c: br	x9
0150: brk	#0x1
0154: mov	w1, w8
0158: b	0x1b9c <_qjs_bc_exit_qjs_asm_handler_get_field2_3__157>
015c: brk	#0x1
0160: cmp	w12, #0x3
0164: b.ne	0x1c28 <_qjs_bc_exit_qjs_asm_handler_get_field2_4__158+0x14>
0168: ldr	x12, [x24, #0x5a8]
016c: cbz	x12, 0x1c30 <_qjs_bc_exit_qjs_asm_handler_get_field2_4__158+0x1c>
0170: ldrh	w11, [x9, #0x12]
0174: lsr	x13, x10, #32
0178: eor	w13, w13, w10
017c: eor	w13, w13, w11, lsl #5
0180: eor	w13, w13, w8
0184: ubfiz	x14, x13, #5, #10
0188: add	x0, x12, x14
018c: ldr	x14, [x0]
0190: cmp	x10, x14
0194: b.ne	0x1c54 <_qjs_bc_exit_qjs_asm_handler_get_field2_5__160+0x8>
0198: ldr	w14, [x0, #0x8]
019c: cmp	w14, w8
01a0: b.ne	0x1c54 <_qjs_bc_exit_qjs_asm_handler_get_field2_5__160+0x8>
01a4: ldr	w14, [x0, #0x14]
01a8: cmp	w14, w11
01ac: b.ne	0x1c3c <_qjs_bc_exit_qjs_asm_handler_get_field2_0__159+0x8>
01b0: ldr	x8, [x9, #0x20]
01b4: ldr	w9, [x0, #0xc]
01b8: add	x8, x8, x9, lsl #4
01bc: ldp	x0, x1, [x8]
01c0: tbz	x1, #0x3f, 0x1c14 <_qjs_bc_exit_qjs_asm_handler_get_field2_4__158>
01c4: ldur	w8, [x0, #-0x4]
01c8: add	w8, w8, #0x1
01cc: stur	w8, [x0, #-0x4]
01d0: stp	x0, x1, [x21], #0x10
01d4: ldrb	w23, [x20], #0x1
01d8: ldr	x9, [x22, w23, uxtw #3]
01dc: br	x9
01e0: brk	#0x1
01e4: cmp	w12, #0x4
01e8: b.ne	0x1cec <_qjs_bc_exit_qjs_asm_handler_get_field2_7__162+0x8>
01ec: mov	w2, w8
01f0: b	0x1c34 <_qjs_bc_exit_qjs_asm_handler_get_field2_0__159>
01f4: brk	#0x1
01f8: ldrh	w14, [x0, #0x10]
01fc: cmp	w11, w14
0200: b.ne	0x1c54 <_qjs_bc_exit_qjs_asm_handler_get_field2_5__160+0x8>
0204: mov	w1, w8
0208: b	0x1c4c <_qjs_bc_exit_qjs_asm_handler_get_field2_5__160>
020c: brk	#0x1
0210: lsl	w14, w8, #3
0214: eor	w14, w14, w13, lsr #10
0218: eor	w13, w14, w13
021c: ubfiz	w13, w13, #5, #9
0220: add	x12, x12, x13
0224: add	x0, x12, #0x10, lsl #12 ; =0x10000
0228: ldr	x13, [x0]
022c: cmp	x10, x13
0230: b.ne	0x1cec <_qjs_bc_exit_qjs_asm_handler_get_field2_7__162+0x8>
0234: add	x10, x12, #0x10, lsl #12 ; =0x10000
0238: ldr	w10, [x10, #0x8]
023c: cmp	w10, w8
0240: b.ne	0x1cec <_qjs_bc_exit_qjs_asm_handler_get_field2_7__162+0x8>
0244: add	x10, x12, #0x10, lsl #12 ; =0x10000
0248: ldr	w10, [x10, #0x14]
024c: cmp	w10, w11
0250: b.ne	0x1cd0 <_qjs_bc_exit_qjs_asm_handler_get_field2_6__161+0x14>
0254: ldr	x8, [x9, #0x20]
0258: add	x9, x12, #0x10, lsl #12 ; =0x10000
025c: ldr	w9, [x9, #0xc]
0260: add	x8, x8, x9, lsl #4
0264: ldp	x0, x1, [x8]
0268: tbz	x1, #0x3f, 0x1cbc <_qjs_bc_exit_qjs_asm_handler_get_field2_6__161>
026c: ldur	w8, [x0, #-0x4]
0270: add	w8, w8, #0x1
0274: stur	w8, [x0, #-0x4]
0278: stp	x0, x1, [x21], #0x10
027c: ldrb	w23, [x20], #0x1
0280: ldr	x9, [x22, w23, uxtw #3]
0284: br	x9
0288: brk	#0x1
028c: add	x9, x12, #0x10, lsl #12 ; =0x10000
0290: ldrh	w9, [x9, #0x10]
0294: cmp	w11, w9
0298: b.ne	0x1cec <_qjs_bc_exit_qjs_asm_handler_get_field2_7__162+0x8>
029c: mov	w1, w8
02a0: b	0x1ce4 <_qjs_bc_exit_qjs_asm_handler_get_field2_7__162>
02a4: brk	#0x1
02a8: mov	w1, w8
02ac: mov	w2, #0x9                ; =9
02b0: b	0x1cf4 <_qjs_bc_exit_qjs_asm_handler_get_field2_1__163>
02b4: brk	#0x1
