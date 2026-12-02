0000: ldp	x4, x9, [x21, #-0x10]
0004: ldr	w8, [x20], #0x4
0008: ldr	w10, [x20], #0x4
000c: cmn	x9, #0x1
0010: b.ne	0x1758 <_qjs_bc_exit_qjs_asm_handler_get_field_2__137+0x10>
0014: ldr	x9, [x4, #0x18]
0018: ldr	x9, [x9, #0x38]
001c: cbz	x9, 0x1758 <_qjs_bc_exit_qjs_asm_handler_get_field_2__137+0x10>
0020: ldur	x11, [x27, #-0x8]
0024: cbz	x11, 0x1828 <_qjs_bc_exit_qjs_asm_handler_get_field_10__142+0x8>
0028: ldr	w12, [x11]
002c: cmp	w10, w12
0030: b.hs	0x1758 <_qjs_bc_exit_qjs_asm_handler_get_field_2__137+0x10>
0034: mov	w10, w10
0038: add	x10, x11, x10, lsl #6
003c: mov	x0, x10
0040: ldr	x11, [x0, #0x28]!
0044: cmp	x9, x11
0048: b.ne	0x1584 <_qjs_asm_handler_get_field+0x64>
004c: ldrh	w11, [x4, #0x12]
0050: ldr	w2, [x10, #0x3c]
0054: cmp	w2, w11
0058: b.eq	0x1658 <_qjs_bc_exit_qjs_asm_handler_get_field_11__133+0x8>
005c: cmp	w11, w2, uxth
0060: b.eq	0x16a0 <_qjs_bc_exit_qjs_asm_handler_get_field_3__134+0x10>
0064: ldrb	w11, [x10, #0x22]
0068: cmp	w11, #0x2
006c: b.ne	0x16ac <_qjs_bc_exit_qjs_asm_handler_get_field_4__135+0x8>
0070: ldrb	w11, [x10, #0x23]
0074: cmp	x11, #0x2
0078: b.lo	0x1828 <_qjs_bc_exit_qjs_asm_handler_get_field_10__142+0x8>
007c: ldr	x12, [x10, #0x48]
0080: sub	x10, x11, #0x1
0084: add	x0, x12, #0x20
0088: add	x11, x12, #0x34
008c: b	0x15c0 <_qjs_asm_handler_get_field+0xa0>
0090: add	x0, x0, #0x20
0094: add	x11, x11, #0x20
0098: subs	x10, x10, #0x1
009c: b.eq	0x1828 <_qjs_bc_exit_qjs_asm_handler_get_field_10__142+0x8>
00a0: ldur	x12, [x11, #-0x14]
00a4: cmp	x9, x12
00a8: b.ne	0x15b0 <_qjs_asm_handler_get_field+0x90>
00ac: ldrh	w12, [x4, #0x12]
00b0: ldr	w2, [x11]
00b4: cmp	w2, w12
00b8: b.eq	0x15f0 <_qjs_bc_exit_qjs_asm_handler_get_field_13__131+0x8>
00bc: cmp	w12, w2, uxth
00c0: b.ne	0x15b0 <_qjs_asm_handler_get_field+0x90>
00c4: mov	w1, w8
00c8: b	0x15e8 <_qjs_bc_exit_qjs_asm_handler_get_field_13__131>
00cc: brk	#0x1
00d0: ldr	x8, [x4, #0x20]
00d4: ldur	w9, [x11, #-0x8]
00d8: add	x8, x8, x9, lsl #4
00dc: ldp	x0, x1, [x8]
00e0: tbnz	x1, #0x3f, 0x162c <_qjs_bc_exit_qjs_asm_handler_get_field_12__132+0x10>
00e4: ldur	w8, [x4, #-0x4]
00e8: sub	w8, w8, #0x1
00ec: stur	w8, [x4, #-0x4]
00f0: cmp	w8, #0x0
00f4: b.le	0x164c <_qjs_bc_exit_qjs_asm_handler_get_field_12__132+0x30>
00f8: stp	x0, x1, [x21, #-0x10]
00fc: ldrb	w23, [x20], #0x1
0100: ldr	x9, [x22, w23, uxtw #3]
0104: br	x9
0108: brk	#0x1
010c: ldur	w8, [x0, #-0x4]
0110: add	w8, w8, #0x1
0114: stur	w8, [x0, #-0x4]
0118: ldur	w8, [x4, #-0x4]
011c: sub	w8, w8, #0x1
0120: stur	w8, [x4, #-0x4]
0124: cmp	w8, #0x0
0128: b.gt	0x1618 <_qjs_bc_exit_qjs_asm_handler_get_field_13__131+0x30>
012c: mov	x5, #-0x1               ; =-1
0130: b	0x1650 <_qjs_bc_exit_qjs_asm_handler_get_field_11__133>
0134: brk	#0x1
0138: ldr	x8, [x4, #0x20]
013c: ldr	w9, [x10, #0x34]
0140: add	x8, x8, x9, lsl #4
0144: ldp	x0, x1, [x8]
0148: tbz	x1, #0x3f, 0x1678 <_qjs_bc_exit_qjs_asm_handler_get_field_11__133+0x28>
014c: ldur	w8, [x0, #-0x4]
0150: add	w8, w8, #0x1
0154: stur	w8, [x0, #-0x4]
0158: ldur	w8, [x4, #-0x4]
015c: sub	w8, w8, #0x1
0160: stur	w8, [x4, #-0x4]
0164: cmp	w8, #0x0
0168: b.le	0x1744 <_qjs_bc_exit_qjs_asm_handler_get_field_6__136+0x10>
016c: stp	x0, x1, [x21, #-0x10]
0170: ldrb	w23, [x20], #0x1
0174: ldr	x9, [x22, w23, uxtw #3]
0178: br	x9
017c: brk	#0x1
0180: mov	w1, w8
0184: b	0x16a4 <_qjs_bc_exit_qjs_asm_handler_get_field_4__135>
0188: brk	#0x1
018c: cmp	w11, #0x3
0190: b.ne	0x1750 <_qjs_bc_exit_qjs_asm_handler_get_field_2__137+0x8>
0194: ldr	x11, [x24, #0x5a8]
0198: cbz	x11, 0x1758 <_qjs_bc_exit_qjs_asm_handler_get_field_2__137+0x10>
019c: ldrh	w10, [x4, #0x12]
01a0: lsr	x12, x9, #32
01a4: eor	w12, w12, w9
01a8: eor	w12, w12, w10, lsl #5
01ac: eor	w12, w12, w8
01b0: ubfiz	x13, x12, #5, #10
01b4: add	x0, x11, x13
01b8: ldr	x13, [x0]
01bc: cmp	x9, x13
01c0: b.ne	0x1784 <_qjs_bc_exit_qjs_asm_handler_get_field_5__140+0x8>
01c4: ldr	w13, [x0, #0x8]
01c8: cmp	w13, w8
01cc: b.ne	0x1784 <_qjs_bc_exit_qjs_asm_handler_get_field_5__140+0x8>
01d0: ldr	w2, [x0, #0x14]
01d4: cmp	w2, w10
01d8: b.ne	0x1764 <_qjs_bc_exit_qjs_asm_handler_get_field_0__138+0x8>
01dc: ldr	x8, [x4, #0x20]
01e0: ldr	w9, [x0, #0xc]
01e4: add	x8, x8, x9, lsl #4
01e8: ldp	x0, x1, [x8]
01ec: tbz	x1, #0x3f, 0x171c <_qjs_bc_exit_qjs_asm_handler_get_field_4__135+0x78>
01f0: ldur	w8, [x0, #-0x4]
01f4: add	w8, w8, #0x1
01f8: stur	w8, [x0, #-0x4]
01fc: ldur	w8, [x4, #-0x4]
0200: sub	w8, w8, #0x1
0204: stur	w8, [x4, #-0x4]
0208: cmp	w8, #0x0
020c: b.le	0x1778 <_qjs_bc_exit_qjs_asm_handler_get_field_7__139+0x8>
0210: stp	x0, x1, [x21, #-0x10]
0214: ldrb	w23, [x20], #0x1
0218: ldr	x9, [x22, w23, uxtw #3]
021c: br	x9
0220: brk	#0x1
0224: mov	x5, #-0x1               ; =-1
0228: b	0x1748 <_qjs_bc_exit_qjs_asm_handler_get_field_2__137>
022c: brk	#0x1
0230: cmp	w11, #0x4
0234: b.ne	0x1828 <_qjs_bc_exit_qjs_asm_handler_get_field_10__142+0x8>
0238: mov	w2, w8
023c: b	0x175c <_qjs_bc_exit_qjs_asm_handler_get_field_0__138>
0240: brk	#0x1
0244: cmp	w10, w2, uxth
0248: b.ne	0x1784 <_qjs_bc_exit_qjs_asm_handler_get_field_5__140+0x8>
024c: mov	w1, w8
0250: b	0x1770 <_qjs_bc_exit_qjs_asm_handler_get_field_7__139>
0254: brk	#0x1
0258: mov	x5, #-0x1               ; =-1
025c: b	0x177c <_qjs_bc_exit_qjs_asm_handler_get_field_5__140>
0260: brk	#0x1
0264: lsl	w13, w8, #3
0268: eor	w13, w13, w12, lsr #10
026c: eor	w12, w13, w12
0270: ubfiz	w12, w12, #5, #9
0274: add	x11, x11, x12
0278: add	x0, x11, #0x10, lsl #12 ; =0x10000
027c: ldr	x12, [x0]
0280: cmp	x9, x12
0284: b.ne	0x1828 <_qjs_bc_exit_qjs_asm_handler_get_field_10__142+0x8>
0288: add	x9, x11, #0x10, lsl #12 ; =0x10000
028c: ldr	w9, [x9, #0x8]
0290: cmp	w9, w8
0294: b.ne	0x1828 <_qjs_bc_exit_qjs_asm_handler_get_field_10__142+0x8>
0298: add	x9, x11, #0x10, lsl #12 ; =0x10000
029c: ldr	w2, [x9, #0x14]
02a0: cmp	w2, w10
02a4: b.ne	0x1814 <_qjs_bc_exit_qjs_asm_handler_get_field_9__141+0x10>
02a8: ldr	x8, [x4, #0x20]
02ac: add	x9, x11, #0x10, lsl #12 ; =0x10000
02b0: ldr	w9, [x9, #0xc]
02b4: add	x8, x8, x9, lsl #4
02b8: ldp	x0, x1, [x8]
02bc: tbz	x1, #0x3f, 0x17ec <_qjs_bc_exit_qjs_asm_handler_get_field_5__140+0x70>
02c0: ldur	w8, [x0, #-0x4]
02c4: add	w8, w8, #0x1
02c8: stur	w8, [x0, #-0x4]
02cc: ldur	w8, [x4, #-0x4]
02d0: sub	w8, w8, #0x1
02d4: stur	w8, [x4, #-0x4]
02d8: cmp	w8, #0x0
02dc: b.le	0x1838 <_qjs_bc_exit_qjs_asm_handler_get_field_1__143+0x8>
02e0: stp	x0, x1, [x21, #-0x10]
02e4: ldrb	w23, [x20], #0x1
02e8: ldr	x9, [x22, w23, uxtw #3]
02ec: br	x9
02f0: brk	#0x1
02f4: cmp	w10, w2, uxth
02f8: b.ne	0x1828 <_qjs_bc_exit_qjs_asm_handler_get_field_10__142+0x8>
02fc: mov	w1, w8
0300: b	0x1820 <_qjs_bc_exit_qjs_asm_handler_get_field_10__142>
0304: brk	#0x1
0308: mov	w1, w8
030c: mov	w2, #0x9                ; =9
0310: b	0x1830 <_qjs_bc_exit_qjs_asm_handler_get_field_1__143>
0314: brk	#0x1
0318: mov	x5, #-0x1               ; =-1
031c: b	0x183c <_qjs_bc_exit_qjs_asm_handler_get_field_8__144>
0320: brk	#0x1
