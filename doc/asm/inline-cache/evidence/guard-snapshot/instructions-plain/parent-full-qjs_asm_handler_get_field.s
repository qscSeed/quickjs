0000: ldp	x4, x9, [x21, #-0x10]
0004: ldr	w8, [x20], #0x4
0008: ldr	w10, [x20], #0x4
000c: cmn	x9, #0x1
0010: b.ne	0x1760 <_qjs_bc_exit_qjs_asm_handler_get_field_2__137+0x10>
0014: ldr	x9, [x4, #0x18]
0018: ldr	x9, [x9, #0x38]
001c: cbz	x9, 0x1760 <_qjs_bc_exit_qjs_asm_handler_get_field_2__137+0x10>
0020: ldur	x11, [x27, #-0x8]
0024: cbz	x11, 0x183c <_qjs_bc_exit_qjs_asm_handler_get_field_10__142+0x8>
0028: ldr	w12, [x11]
002c: cmp	w10, w12
0030: b.hs	0x1760 <_qjs_bc_exit_qjs_asm_handler_get_field_2__137+0x10>
0034: mov	w10, w10
0038: add	x10, x11, x10, lsl #6
003c: mov	x0, x10
0040: ldr	x11, [x0, #0x28]!
0044: cmp	x9, x11
0048: b.ne	0x1588 <_qjs_asm_handler_get_field+0x68>
004c: ldrh	w11, [x4, #0x12]
0050: ldr	w12, [x10, #0x3c]
0054: cmp	w12, w11
0058: b.eq	0x1660 <_qjs_bc_exit_qjs_asm_handler_get_field_11__133+0x8>
005c: ldrh	w12, [x10, #0x38]
0060: cmp	w11, w12
0064: b.eq	0x16a8 <_qjs_bc_exit_qjs_asm_handler_get_field_3__134+0x10>
0068: ldrb	w11, [x10, #0x22]
006c: cmp	w11, #0x2
0070: b.ne	0x16b4 <_qjs_bc_exit_qjs_asm_handler_get_field_4__135+0x8>
0074: ldrb	w11, [x10, #0x23]
0078: cmp	x11, #0x2
007c: b.lo	0x183c <_qjs_bc_exit_qjs_asm_handler_get_field_10__142+0x8>
0080: ldr	x12, [x10, #0x48]
0084: sub	x10, x11, #0x1
0088: add	x0, x12, #0x20
008c: add	x11, x12, #0x34
0090: b	0x15c4 <_qjs_asm_handler_get_field+0xa4>
0094: add	x0, x0, #0x20
0098: add	x11, x11, #0x20
009c: subs	x10, x10, #0x1
00a0: b.eq	0x183c <_qjs_bc_exit_qjs_asm_handler_get_field_10__142+0x8>
00a4: ldur	x12, [x11, #-0x14]
00a8: cmp	x9, x12
00ac: b.ne	0x15b4 <_qjs_asm_handler_get_field+0x94>
00b0: ldrh	w12, [x4, #0x12]
00b4: ldr	w13, [x11]
00b8: cmp	w13, w12
00bc: b.eq	0x15f8 <_qjs_bc_exit_qjs_asm_handler_get_field_13__131+0x8>
00c0: ldurh	w13, [x11, #-0x4]
00c4: cmp	w12, w13
00c8: b.ne	0x15b4 <_qjs_asm_handler_get_field+0x94>
00cc: mov	w1, w8
00d0: b	0x15f0 <_qjs_bc_exit_qjs_asm_handler_get_field_13__131>
00d4: brk	#0x1
00d8: ldr	x8, [x4, #0x20]
00dc: ldur	w9, [x11, #-0x8]
00e0: add	x8, x8, x9, lsl #4
00e4: ldp	x0, x1, [x8]
00e8: tbnz	x1, #0x3f, 0x1634 <_qjs_bc_exit_qjs_asm_handler_get_field_12__132+0x10>
00ec: ldur	w8, [x4, #-0x4]
00f0: sub	w8, w8, #0x1
00f4: stur	w8, [x4, #-0x4]
00f8: cmp	w8, #0x0
00fc: b.le	0x1654 <_qjs_bc_exit_qjs_asm_handler_get_field_12__132+0x30>
0100: stp	x0, x1, [x21, #-0x10]
0104: ldrb	w23, [x20], #0x1
0108: ldr	x9, [x22, w23, uxtw #3]
010c: br	x9
0110: brk	#0x1
0114: ldur	w8, [x0, #-0x4]
0118: add	w8, w8, #0x1
011c: stur	w8, [x0, #-0x4]
0120: ldur	w8, [x4, #-0x4]
0124: sub	w8, w8, #0x1
0128: stur	w8, [x4, #-0x4]
012c: cmp	w8, #0x0
0130: b.gt	0x1620 <_qjs_bc_exit_qjs_asm_handler_get_field_13__131+0x30>
0134: mov	x5, #-0x1               ; =-1
0138: b	0x1658 <_qjs_bc_exit_qjs_asm_handler_get_field_11__133>
013c: brk	#0x1
0140: ldr	x8, [x4, #0x20]
0144: ldr	w9, [x10, #0x34]
0148: add	x8, x8, x9, lsl #4
014c: ldp	x0, x1, [x8]
0150: tbz	x1, #0x3f, 0x1680 <_qjs_bc_exit_qjs_asm_handler_get_field_11__133+0x28>
0154: ldur	w8, [x0, #-0x4]
0158: add	w8, w8, #0x1
015c: stur	w8, [x0, #-0x4]
0160: ldur	w8, [x4, #-0x4]
0164: sub	w8, w8, #0x1
0168: stur	w8, [x4, #-0x4]
016c: cmp	w8, #0x0
0170: b.le	0x174c <_qjs_bc_exit_qjs_asm_handler_get_field_6__136+0x10>
0174: stp	x0, x1, [x21, #-0x10]
0178: ldrb	w23, [x20], #0x1
017c: ldr	x9, [x22, w23, uxtw #3]
0180: br	x9
0184: brk	#0x1
0188: mov	w1, w8
018c: b	0x16ac <_qjs_bc_exit_qjs_asm_handler_get_field_4__135>
0190: brk	#0x1
0194: cmp	w11, #0x3
0198: b.ne	0x1758 <_qjs_bc_exit_qjs_asm_handler_get_field_2__137+0x8>
019c: ldr	x11, [x24, #0x5a8]
01a0: cbz	x11, 0x1760 <_qjs_bc_exit_qjs_asm_handler_get_field_2__137+0x10>
01a4: ldrh	w10, [x4, #0x12]
01a8: lsr	x12, x9, #32
01ac: eor	w12, w12, w9
01b0: eor	w12, w12, w10, lsl #5
01b4: eor	w12, w12, w8
01b8: ubfiz	x13, x12, #5, #10
01bc: add	x0, x11, x13
01c0: ldr	x13, [x0]
01c4: cmp	x9, x13
01c8: b.ne	0x1790 <_qjs_bc_exit_qjs_asm_handler_get_field_5__140+0x8>
01cc: ldr	w13, [x0, #0x8]
01d0: cmp	w13, w8
01d4: b.ne	0x1790 <_qjs_bc_exit_qjs_asm_handler_get_field_5__140+0x8>
01d8: ldr	w13, [x0, #0x14]
01dc: cmp	w13, w10
01e0: b.ne	0x176c <_qjs_bc_exit_qjs_asm_handler_get_field_0__138+0x8>
01e4: ldr	x8, [x4, #0x20]
01e8: ldr	w9, [x0, #0xc]
01ec: add	x8, x8, x9, lsl #4
01f0: ldp	x0, x1, [x8]
01f4: tbz	x1, #0x3f, 0x1724 <_qjs_bc_exit_qjs_asm_handler_get_field_4__135+0x78>
01f8: ldur	w8, [x0, #-0x4]
01fc: add	w8, w8, #0x1
0200: stur	w8, [x0, #-0x4]
0204: ldur	w8, [x4, #-0x4]
0208: sub	w8, w8, #0x1
020c: stur	w8, [x4, #-0x4]
0210: cmp	w8, #0x0
0214: b.le	0x1784 <_qjs_bc_exit_qjs_asm_handler_get_field_7__139+0x8>
0218: stp	x0, x1, [x21, #-0x10]
021c: ldrb	w23, [x20], #0x1
0220: ldr	x9, [x22, w23, uxtw #3]
0224: br	x9
0228: brk	#0x1
022c: mov	x5, #-0x1               ; =-1
0230: b	0x1750 <_qjs_bc_exit_qjs_asm_handler_get_field_2__137>
0234: brk	#0x1
0238: cmp	w11, #0x4
023c: b.ne	0x183c <_qjs_bc_exit_qjs_asm_handler_get_field_10__142+0x8>
0240: mov	w2, w8
0244: b	0x1764 <_qjs_bc_exit_qjs_asm_handler_get_field_0__138>
0248: brk	#0x1
024c: ldrh	w13, [x0, #0x10]
0250: cmp	w10, w13
0254: b.ne	0x1790 <_qjs_bc_exit_qjs_asm_handler_get_field_5__140+0x8>
0258: mov	w1, w8
025c: b	0x177c <_qjs_bc_exit_qjs_asm_handler_get_field_7__139>
0260: brk	#0x1
0264: mov	x5, #-0x1               ; =-1
0268: b	0x1788 <_qjs_bc_exit_qjs_asm_handler_get_field_5__140>
026c: brk	#0x1
0270: lsl	w13, w8, #3
0274: eor	w13, w13, w12, lsr #10
0278: eor	w12, w13, w12
027c: ubfiz	w12, w12, #5, #9
0280: add	x11, x11, x12
0284: add	x0, x11, #0x10, lsl #12 ; =0x10000
0288: ldr	x12, [x0]
028c: cmp	x9, x12
0290: b.ne	0x183c <_qjs_bc_exit_qjs_asm_handler_get_field_10__142+0x8>
0294: add	x9, x11, #0x10, lsl #12 ; =0x10000
0298: ldr	w9, [x9, #0x8]
029c: cmp	w9, w8
02a0: b.ne	0x183c <_qjs_bc_exit_qjs_asm_handler_get_field_10__142+0x8>
02a4: add	x9, x11, #0x10, lsl #12 ; =0x10000
02a8: ldr	w9, [x9, #0x14]
02ac: cmp	w9, w10
02b0: b.ne	0x1820 <_qjs_bc_exit_qjs_asm_handler_get_field_9__141+0x10>
02b4: ldr	x8, [x4, #0x20]
02b8: add	x9, x11, #0x10, lsl #12 ; =0x10000
02bc: ldr	w9, [x9, #0xc]
02c0: add	x8, x8, x9, lsl #4
02c4: ldp	x0, x1, [x8]
02c8: tbz	x1, #0x3f, 0x17f8 <_qjs_bc_exit_qjs_asm_handler_get_field_5__140+0x70>
02cc: ldur	w8, [x0, #-0x4]
02d0: add	w8, w8, #0x1
02d4: stur	w8, [x0, #-0x4]
02d8: ldur	w8, [x4, #-0x4]
02dc: sub	w8, w8, #0x1
02e0: stur	w8, [x4, #-0x4]
02e4: cmp	w8, #0x0
02e8: b.le	0x184c <_qjs_bc_exit_qjs_asm_handler_get_field_1__143+0x8>
02ec: stp	x0, x1, [x21, #-0x10]
02f0: ldrb	w23, [x20], #0x1
02f4: ldr	x9, [x22, w23, uxtw #3]
02f8: br	x9
02fc: brk	#0x1
0300: add	x9, x11, #0x10, lsl #12 ; =0x10000
0304: ldrh	w9, [x9, #0x10]
0308: cmp	w10, w9
030c: b.ne	0x183c <_qjs_bc_exit_qjs_asm_handler_get_field_10__142+0x8>
0310: mov	w1, w8
0314: b	0x1834 <_qjs_bc_exit_qjs_asm_handler_get_field_10__142>
0318: brk	#0x1
031c: mov	w1, w8
0320: mov	w2, #0x9                ; =9
0324: b	0x1844 <_qjs_bc_exit_qjs_asm_handler_get_field_1__143>
0328: brk	#0x1
032c: mov	x5, #-0x1               ; =-1
0330: b	0x1850 <_qjs_bc_exit_qjs_asm_handler_get_field_8__144>
0334: brk	#0x1
