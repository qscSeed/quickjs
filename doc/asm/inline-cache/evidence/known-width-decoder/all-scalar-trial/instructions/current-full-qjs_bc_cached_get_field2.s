0000: mov	x8, x1
0004: ldr	w1, [x20], #0x4
0008: ldr	w9, [x20], #0x4
000c: cmn	x8, #0x1
0010: b.ne	0x30a4 <_qjs_bc_exit_qjs_bc_cached_get_field2_4__274+0x1c>
0014: ldr	x10, [x0, #0x18]
0018: ldr	x10, [x10, #0x38]
001c: cbz	x10, 0x30a4 <_qjs_bc_exit_qjs_bc_cached_get_field2_4__274+0x1c>
0020: ldur	x11, [x27, #-0x8]
0024: cbz	x11, 0x3180 <_qjs_bc_exit_qjs_bc_cached_get_field2_7__278+0x8>
0028: ldr	w12, [x11]
002c: cmp	w12, w9
0030: b.ls	0x30a4 <_qjs_bc_exit_qjs_bc_cached_get_field2_4__274+0x1c>
0034: add	x11, x11, x9, lsl #6
0038: mov	x9, x11
003c: ldr	x12, [x9, #0x28]!
0040: cmp	x10, x12
0044: b.ne	0x2ee0 <_qjs_bc_cached_get_field2+0x64>
0048: ldrh	w12, [x0, #0x12]
004c: ldr	w13, [x11, #0x3c]
0050: cmp	w13, w12
0054: b.eq	0x2fb8 <_qjs_bc_exit_qjs_bc_cached_get_field2_8__271+0x14>
0058: ldrh	w13, [x11, #0x38]
005c: cmp	w12, w13
0060: b.eq	0x2ff8 <_qjs_bc_exit_qjs_bc_cached_get_field2_2__272+0x14>
0064: ldrb	w9, [x11, #0x22]
0068: cmp	w9, #0x2
006c: b.ne	0x300c <_qjs_bc_exit_qjs_bc_cached_get_field2_3__273+0x8>
0070: ldrb	w8, [x11, #0x23]
0074: cmp	x8, #0x2
0078: b.lo	0x3180 <_qjs_bc_exit_qjs_bc_cached_get_field2_7__278+0x8>
007c: ldr	x11, [x11, #0x48]
0080: sub	x9, x8, #0x1
0084: add	x8, x11, #0x20
0088: add	x11, x11, #0x34
008c: b	0x2f1c <_qjs_bc_cached_get_field2+0xa0>
0090: add	x8, x8, #0x20
0094: add	x11, x11, #0x20
0098: subs	x9, x9, #0x1
009c: b.eq	0x3180 <_qjs_bc_exit_qjs_bc_cached_get_field2_7__278+0x8>
00a0: ldur	x12, [x11, #-0x14]
00a4: cmp	x10, x12
00a8: b.ne	0x2f0c <_qjs_bc_cached_get_field2+0x90>
00ac: ldrh	w12, [x0, #0x12]
00b0: ldr	w13, [x11]
00b4: cmp	w13, w12
00b8: b.eq	0x2f58 <_qjs_bc_exit_qjs_bc_cached_get_field2_9__269+0x8>
00bc: ldurh	w13, [x11, #-0x4]
00c0: cmp	w12, w13
00c4: b.ne	0x2f0c <_qjs_bc_cached_get_field2+0x90>
00c8: mov	x9, #-0x1               ; =-1
00cc: stp	x0, x9, [x21, #-0x10]
00d0: mov	x0, x8
00d4: b	0x2f50 <_qjs_bc_exit_qjs_bc_cached_get_field2_9__269>
00d8: brk	#0x1
00dc: ldr	x8, [x0, #0x20]
00e0: ldur	w9, [x11, #-0x8]
00e4: add	x9, x8, x9, lsl #4
00e8: ldp	x8, x1, [x9]
00ec: tbnz	x1, #0x3f, 0x2f8c <_qjs_bc_exit_qjs_bc_cached_get_field2_8__270+0x14>
00f0: mov	x9, #-0x1               ; =-1
00f4: stp	x0, x9, [x21, #-0x10]
00f8: mov	x0, x8
00fc: add	x21, x21, #0x10
0100: ldrb	w9, [x20], #0x1
0104: ldr	x9, [x23, w9, uxtw #3]
0108: br	x9
010c: brk	#0x1
0110: ldur	w9, [x8, #-0x4]
0114: add	w9, w9, #0x1
0118: stur	w9, [x8, #-0x4]
011c: mov	x9, #-0x1               ; =-1
0120: stp	x0, x9, [x21, #-0x10]
0124: mov	x0, x8
0128: add	x21, x21, #0x10
012c: ldrb	w9, [x20], #0x1
0130: ldr	x9, [x23, w9, uxtw #3]
0134: br	x9
0138: brk	#0x1
013c: ldr	x8, [x0, #0x20]
0140: ldr	w9, [x11, #0x34]
0144: add	x9, x8, x9, lsl #4
0148: ldp	x8, x1, [x9]
014c: tbz	x1, #0x3f, 0x2fd8 <_qjs_bc_exit_qjs_bc_cached_get_field2_8__271+0x34>
0150: ldur	w9, [x8, #-0x4]
0154: add	w9, w9, #0x1
0158: stur	w9, [x8, #-0x4]
015c: mov	x9, #-0x1               ; =-1
0160: stp	x0, x9, [x21, #-0x10]
0164: mov	x0, x8
0168: add	x21, x21, #0x10
016c: ldrb	w9, [x20], #0x1
0170: ldr	x9, [x23, w9, uxtw #3]
0174: br	x9
0178: brk	#0x1
017c: mov	x8, #-0x1               ; =-1
0180: stp	x0, x8, [x21, #-0x10]
0184: mov	x0, x9
0188: b	0x3004 <_qjs_bc_exit_qjs_bc_cached_get_field2_3__273>
018c: brk	#0x1
0190: cmp	w9, #0x3
0194: b.ne	0x309c <_qjs_bc_exit_qjs_bc_cached_get_field2_4__274+0x14>
0198: ldr	x11, [x24, #0x5a8]
019c: cbz	x11, 0x30a4 <_qjs_bc_exit_qjs_bc_cached_get_field2_4__274+0x1c>
01a0: ldrh	w9, [x0, #0x12]
01a4: lsr	x8, x10, #32
01a8: eor	w12, w10, w1
01ac: eor	w8, w8, w12
01b0: eor	w12, w8, w9, lsl #5
01b4: ubfiz	x8, x12, #5, #10
01b8: add	x8, x11, x8
01bc: ldr	x13, [x8]
01c0: cmp	x10, x13
01c4: b.ne	0x30d4 <_qjs_bc_exit_qjs_bc_cached_get_field2_5__276+0x8>
01c8: ldr	w13, [x8, #0x8]
01cc: cmp	w13, w1
01d0: b.ne	0x30d4 <_qjs_bc_exit_qjs_bc_cached_get_field2_5__276+0x8>
01d4: ldr	w13, [x8, #0x14]
01d8: cmp	w13, w9
01dc: b.ne	0x30b4 <_qjs_bc_exit_qjs_bc_cached_get_field2_0__275+0x8>
01e0: ldr	x9, [x0, #0x20]
01e4: ldr	w8, [x8, #0xc]
01e8: add	x9, x9, x8, lsl #4
01ec: ldp	x8, x1, [x9]
01f0: tbz	x1, #0x3f, 0x307c <_qjs_bc_exit_qjs_bc_cached_get_field2_3__273+0x78>
01f4: ldur	w9, [x8, #-0x4]
01f8: add	w9, w9, #0x1
01fc: stur	w9, [x8, #-0x4]
0200: mov	x9, #-0x1               ; =-1
0204: stp	x0, x9, [x21, #-0x10]
0208: mov	x0, x8
020c: add	x21, x21, #0x10
0210: ldrb	w9, [x20], #0x1
0214: ldr	x9, [x23, w9, uxtw #3]
0218: br	x9
021c: brk	#0x1
0220: cmp	w9, #0x4
0224: b.ne	0x3180 <_qjs_bc_exit_qjs_bc_cached_get_field2_7__278+0x8>
0228: mov	x2, x1
022c: mov	x1, x8
0230: b	0x30ac <_qjs_bc_exit_qjs_bc_cached_get_field2_0__275>
0234: brk	#0x1
0238: ldrh	w13, [x8, #0x10]
023c: cmp	w9, w13
0240: b.ne	0x30d4 <_qjs_bc_exit_qjs_bc_cached_get_field2_5__276+0x8>
0244: mov	x9, #-0x1               ; =-1
0248: stp	x0, x9, [x21, #-0x10]
024c: mov	x0, x8
0250: b	0x30cc <_qjs_bc_exit_qjs_bc_cached_get_field2_5__276>
0254: brk	#0x1
0258: lsl	w8, w1, #3
025c: eor	w8, w8, w12, lsr #10
0260: eor	w8, w8, w12
0264: ubfiz	w8, w8, #5, #9
0268: add	x11, x11, x8
026c: add	x8, x11, #0x10, lsl #12 ; =0x10000
0270: ldr	x12, [x8]
0274: cmp	x10, x12
0278: b.ne	0x3180 <_qjs_bc_exit_qjs_bc_cached_get_field2_7__278+0x8>
027c: add	x10, x11, #0x10, lsl #12 ; =0x10000
0280: ldr	w10, [x10, #0x8]
0284: cmp	w10, w1
0288: b.ne	0x3180 <_qjs_bc_exit_qjs_bc_cached_get_field2_7__278+0x8>
028c: add	x10, x11, #0x10, lsl #12 ; =0x10000
0290: ldr	w10, [x10, #0x14]
0294: cmp	w10, w9
0298: b.ne	0x315c <_qjs_bc_exit_qjs_bc_cached_get_field2_6__277+0x14>
029c: ldr	x8, [x0, #0x20]
02a0: add	x9, x11, #0x10, lsl #12 ; =0x10000
02a4: ldr	w9, [x9, #0xc]
02a8: add	x9, x8, x9, lsl #4
02ac: ldp	x8, x1, [x9]
02b0: tbz	x1, #0x3f, 0x313c <_qjs_bc_exit_qjs_bc_cached_get_field2_5__276+0x70>
02b4: ldur	w9, [x8, #-0x4]
02b8: add	w9, w9, #0x1
02bc: stur	w9, [x8, #-0x4]
02c0: mov	x9, #-0x1               ; =-1
02c4: stp	x0, x9, [x21, #-0x10]
02c8: mov	x0, x8
02cc: add	x21, x21, #0x10
02d0: ldrb	w9, [x20], #0x1
02d4: ldr	x9, [x23, w9, uxtw #3]
02d8: br	x9
02dc: brk	#0x1
02e0: add	x10, x11, #0x10, lsl #12 ; =0x10000
02e4: ldrh	w10, [x10, #0x10]
02e8: cmp	w9, w10
02ec: b.ne	0x3180 <_qjs_bc_exit_qjs_bc_cached_get_field2_7__278+0x8>
02f0: mov	x9, #-0x1               ; =-1
02f4: stp	x0, x9, [x21, #-0x10]
02f8: mov	x0, x8
02fc: b	0x3178 <_qjs_bc_exit_qjs_bc_cached_get_field2_7__278>
0300: brk	#0x1
0304: mov	x8, #-0x1               ; =-1
0308: stp	x0, x8, [x21, #-0x10]
030c: mov	w2, #0x9                ; =9
0310: b	0x318c <_qjs_bc_exit_qjs_bc_cached_get_field2_1__279>
0314: brk	#0x1
