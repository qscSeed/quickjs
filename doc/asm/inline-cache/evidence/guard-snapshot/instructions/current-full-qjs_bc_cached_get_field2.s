0000: ldr	w9, [x20], #0x4
0004: ldr	w8, [x20], #0x4
0008: cmn	x1, #0x1
000c: b.ne	0x30a8 <_qjs_bc_exit_qjs_bc_cached_get_field2_4__274+0x1c>
0010: ldr	x10, [x0, #0x18]
0014: ldr	x10, [x10, #0x38]
0018: cbz	x10, 0x30a8 <_qjs_bc_exit_qjs_bc_cached_get_field2_4__274+0x1c>
001c: ldur	x11, [x27, #-0x8]
0020: cbz	x11, 0x317c <_qjs_bc_exit_qjs_bc_cached_get_field2_7__278+0x8>
0024: ldr	w12, [x11]
0028: cmp	w8, w12
002c: b.hs	0x30a8 <_qjs_bc_exit_qjs_bc_cached_get_field2_4__274+0x1c>
0030: mov	w8, w8
0034: add	x11, x11, x8, lsl #6
0038: mov	x8, x11
003c: ldr	x12, [x8, #0x28]!
0040: cmp	x10, x12
0044: b.ne	0x2ee0 <_qjs_bc_cached_get_field2+0x60>
0048: ldrh	w12, [x0, #0x12]
004c: ldr	w2, [x11, #0x3c]
0050: cmp	w2, w12
0054: b.eq	0x2fb8 <_qjs_bc_exit_qjs_bc_cached_get_field2_8__271+0x14>
0058: cmp	w12, w2, uxth
005c: b.eq	0x2ff8 <_qjs_bc_exit_qjs_bc_cached_get_field2_2__272+0x14>
0060: ldrb	w8, [x11, #0x22]
0064: cmp	w8, #0x2
0068: b.ne	0x3010 <_qjs_bc_exit_qjs_bc_cached_get_field2_3__273+0x8>
006c: ldrb	w8, [x11, #0x23]
0070: cmp	x8, #0x2
0074: b.lo	0x317c <_qjs_bc_exit_qjs_bc_cached_get_field2_7__278+0x8>
0078: ldr	x12, [x11, #0x48]
007c: sub	x11, x8, #0x1
0080: add	x8, x12, #0x20
0084: add	x12, x12, #0x34
0088: b	0x2f1c <_qjs_bc_cached_get_field2+0x9c>
008c: add	x8, x8, #0x20
0090: add	x12, x12, #0x20
0094: subs	x11, x11, #0x1
0098: b.eq	0x317c <_qjs_bc_exit_qjs_bc_cached_get_field2_7__278+0x8>
009c: ldur	x13, [x12, #-0x14]
00a0: cmp	x10, x13
00a4: b.ne	0x2f0c <_qjs_bc_cached_get_field2+0x8c>
00a8: ldrh	w13, [x0, #0x12]
00ac: ldr	w2, [x12]
00b0: cmp	w2, w13
00b4: b.eq	0x2f58 <_qjs_bc_exit_qjs_bc_cached_get_field2_9__269+0x8>
00b8: cmp	w13, w2, uxth
00bc: b.ne	0x2f0c <_qjs_bc_cached_get_field2+0x8c>
00c0: mov	w1, w9
00c4: mov	x9, #-0x1               ; =-1
00c8: stp	x0, x9, [x21, #-0x10]
00cc: mov	x0, x8
00d0: b	0x2f50 <_qjs_bc_exit_qjs_bc_cached_get_field2_9__269>
00d4: brk	#0x1
00d8: ldr	x8, [x0, #0x20]
00dc: ldur	w9, [x12, #-0x8]
00e0: add	x9, x8, x9, lsl #4
00e4: ldp	x8, x1, [x9]
00e8: tbnz	x1, #0x3f, 0x2f8c <_qjs_bc_exit_qjs_bc_cached_get_field2_8__270+0x14>
00ec: mov	x9, #-0x1               ; =-1
00f0: stp	x0, x9, [x21, #-0x10]
00f4: mov	x0, x8
00f8: add	x21, x21, #0x10
00fc: ldrb	w9, [x20], #0x1
0100: ldr	x9, [x23, w9, uxtw #3]
0104: br	x9
0108: brk	#0x1
010c: ldur	w9, [x8, #-0x4]
0110: add	w9, w9, #0x1
0114: stur	w9, [x8, #-0x4]
0118: mov	x9, #-0x1               ; =-1
011c: stp	x0, x9, [x21, #-0x10]
0120: mov	x0, x8
0124: add	x21, x21, #0x10
0128: ldrb	w9, [x20], #0x1
012c: ldr	x9, [x23, w9, uxtw #3]
0130: br	x9
0134: brk	#0x1
0138: ldr	x8, [x0, #0x20]
013c: ldr	w9, [x11, #0x34]
0140: add	x9, x8, x9, lsl #4
0144: ldp	x8, x1, [x9]
0148: tbz	x1, #0x3f, 0x2fd8 <_qjs_bc_exit_qjs_bc_cached_get_field2_8__271+0x34>
014c: ldur	w9, [x8, #-0x4]
0150: add	w9, w9, #0x1
0154: stur	w9, [x8, #-0x4]
0158: mov	x9, #-0x1               ; =-1
015c: stp	x0, x9, [x21, #-0x10]
0160: mov	x0, x8
0164: add	x21, x21, #0x10
0168: ldrb	w9, [x20], #0x1
016c: ldr	x9, [x23, w9, uxtw #3]
0170: br	x9
0174: brk	#0x1
0178: mov	w1, w9
017c: mov	x9, #-0x1               ; =-1
0180: stp	x0, x9, [x21, #-0x10]
0184: mov	x0, x8
0188: b	0x3008 <_qjs_bc_exit_qjs_bc_cached_get_field2_3__273>
018c: brk	#0x1
0190: cmp	w8, #0x3
0194: b.ne	0x30a0 <_qjs_bc_exit_qjs_bc_cached_get_field2_4__274+0x14>
0198: ldr	x12, [x24, #0x5a8]
019c: cbz	x12, 0x30a8 <_qjs_bc_exit_qjs_bc_cached_get_field2_4__274+0x1c>
01a0: ldrh	w11, [x0, #0x12]
01a4: lsr	x8, x10, #32
01a8: eor	w8, w8, w10
01ac: eor	w8, w8, w11, lsl #5
01b0: eor	w13, w8, w9
01b4: ubfiz	x8, x13, #5, #10
01b8: add	x8, x12, x8
01bc: ldr	x14, [x8]
01c0: cmp	x10, x14
01c4: b.ne	0x30d4 <_qjs_bc_exit_qjs_bc_cached_get_field2_5__276+0x8>
01c8: ldr	w14, [x8, #0x8]
01cc: cmp	w14, w9
01d0: b.ne	0x30d4 <_qjs_bc_exit_qjs_bc_cached_get_field2_5__276+0x8>
01d4: ldr	w2, [x8, #0x14]
01d8: cmp	w2, w11
01dc: b.ne	0x30b4 <_qjs_bc_exit_qjs_bc_cached_get_field2_0__275+0x8>
01e0: ldr	x9, [x0, #0x20]
01e4: ldr	w8, [x8, #0xc]
01e8: add	x9, x9, x8, lsl #4
01ec: ldp	x8, x1, [x9]
01f0: tbz	x1, #0x3f, 0x3080 <_qjs_bc_exit_qjs_bc_cached_get_field2_3__273+0x78>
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
0220: cmp	w8, #0x4
0224: b.ne	0x317c <_qjs_bc_exit_qjs_bc_cached_get_field2_7__278+0x8>
0228: mov	w2, w9
022c: b	0x30ac <_qjs_bc_exit_qjs_bc_cached_get_field2_0__275>
0230: brk	#0x1
0234: cmp	w11, w2, uxth
0238: b.ne	0x30d4 <_qjs_bc_exit_qjs_bc_cached_get_field2_5__276+0x8>
023c: mov	w1, w9
0240: mov	x9, #-0x1               ; =-1
0244: stp	x0, x9, [x21, #-0x10]
0248: mov	x0, x8
024c: b	0x30cc <_qjs_bc_exit_qjs_bc_cached_get_field2_5__276>
0250: brk	#0x1
0254: lsl	w8, w9, #3
0258: eor	w8, w8, w13, lsr #10
025c: eor	w8, w8, w13
0260: ubfiz	w8, w8, #5, #9
0264: add	x12, x12, x8
0268: add	x8, x12, #0x10, lsl #12 ; =0x10000
026c: ldr	x13, [x8]
0270: cmp	x10, x13
0274: b.ne	0x317c <_qjs_bc_exit_qjs_bc_cached_get_field2_7__278+0x8>
0278: add	x10, x12, #0x10, lsl #12 ; =0x10000
027c: ldr	w10, [x10, #0x8]
0280: cmp	w10, w9
0284: b.ne	0x317c <_qjs_bc_exit_qjs_bc_cached_get_field2_7__278+0x8>
0288: add	x10, x12, #0x10, lsl #12 ; =0x10000
028c: ldr	w2, [x10, #0x14]
0290: cmp	w2, w11
0294: b.ne	0x315c <_qjs_bc_exit_qjs_bc_cached_get_field2_6__277+0x14>
0298: ldr	x8, [x0, #0x20]
029c: add	x9, x12, #0x10, lsl #12 ; =0x10000
02a0: ldr	w9, [x9, #0xc]
02a4: add	x9, x8, x9, lsl #4
02a8: ldp	x8, x1, [x9]
02ac: tbz	x1, #0x3f, 0x313c <_qjs_bc_exit_qjs_bc_cached_get_field2_5__276+0x70>
02b0: ldur	w9, [x8, #-0x4]
02b4: add	w9, w9, #0x1
02b8: stur	w9, [x8, #-0x4]
02bc: mov	x9, #-0x1               ; =-1
02c0: stp	x0, x9, [x21, #-0x10]
02c4: mov	x0, x8
02c8: add	x21, x21, #0x10
02cc: ldrb	w9, [x20], #0x1
02d0: ldr	x9, [x23, w9, uxtw #3]
02d4: br	x9
02d8: brk	#0x1
02dc: cmp	w11, w2, uxth
02e0: b.ne	0x317c <_qjs_bc_exit_qjs_bc_cached_get_field2_7__278+0x8>
02e4: mov	w1, w9
02e8: mov	x9, #-0x1               ; =-1
02ec: stp	x0, x9, [x21, #-0x10]
02f0: mov	x0, x8
02f4: b	0x3174 <_qjs_bc_exit_qjs_bc_cached_get_field2_7__278>
02f8: brk	#0x1
02fc: mov	w1, w9
0300: mov	x8, #-0x1               ; =-1
0304: stp	x0, x8, [x21, #-0x10]
0308: mov	w2, #0x9                ; =9
030c: b	0x318c <_qjs_bc_exit_qjs_bc_cached_get_field2_1__279>
0310: brk	#0x1
