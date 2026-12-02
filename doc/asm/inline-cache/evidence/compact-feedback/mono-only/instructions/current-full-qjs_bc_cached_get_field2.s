0000: ldr	w9, [x20], #0x4
0004: ldr	w8, [x20], #0x4
0008: cmn	x1, #0x1
000c: b.ne	0x3280 <_qjs_bc_exit_qjs_bc_cached_get_field2_5__280+0x1c>
0010: ldr	x10, [x0, #0x18]
0014: ldr	x10, [x10, #0x38]
0018: cbz	x10, 0x3280 <_qjs_bc_exit_qjs_bc_cached_get_field2_5__280+0x1c>
001c: ldur	x11, [x27, #-0x8]
0020: cbz	x11, 0x3360 <_qjs_bc_exit_qjs_bc_cached_get_field2_8__284+0x8>
0024: ldr	w12, [x11]
0028: cmp	w8, w12
002c: b.hs	0x3280 <_qjs_bc_exit_qjs_bc_cached_get_field2_5__280+0x1c>
0030: mov	w8, w8
0034: add	x12, x11, x8, lsl #5
0038: ldp	x8, x11, [x12, #0x18]
003c: cmp	x10, x8
0040: b.ne	0x3040 <_qjs_bc_cached_get_field2+0x50>
0044: ldrh	w8, [x0, #0x12]
0048: cmp	w11, w8, lsl #1
004c: b.eq	0x3150 <_qjs_bc_exit_qjs_bc_cached_get_field2_9__276+0x14>
0050: tbz	w11, #0x0, 0x3070 <_qjs_bc_cached_get_field2+0x80>
0054: and	x8, x11, #0xfffffffffffffffe
0058: ldr	x13, [x8]
005c: cmp	x10, x13
0060: b.ne	0x3070 <_qjs_bc_cached_get_field2+0x80>
0064: ldrh	w13, [x0, #0x12]
0068: ldr	w14, [x8, #0x14]
006c: cmp	w14, w13
0070: b.eq	0x3190 <_qjs_bc_exit_qjs_bc_cached_get_field2_2__277+0x14>
0074: ldrh	w14, [x8, #0x10]
0078: cmp	w13, w14
007c: b.eq	0x31d0 <_qjs_bc_exit_qjs_bc_cached_get_field2_3__278+0x14>
0080: ldrb	w8, [x12, #0x32]
0084: cmp	w8, #0x2
0088: b.ne	0x31e8 <_qjs_bc_exit_qjs_bc_cached_get_field2_4__279+0x8>
008c: tbz	w11, #0x0, 0x3360 <_qjs_bc_exit_qjs_bc_cached_get_field2_8__284+0x8>
0090: ldrb	w8, [x12, #0x33]
0094: cmp	x8, #0x2
0098: b.lo	0x3360 <_qjs_bc_exit_qjs_bc_cached_get_field2_8__284+0x8>
009c: and	x12, x11, #0xfffffffffffffffe
00a0: sub	x11, x8, #0x1
00a4: add	x8, x12, #0x20
00a8: add	x12, x12, #0x34
00ac: b	0x30b0 <_qjs_bc_cached_get_field2+0xc0>
00b0: add	x8, x8, #0x20
00b4: add	x12, x12, #0x20
00b8: subs	x11, x11, #0x1
00bc: b.eq	0x3360 <_qjs_bc_exit_qjs_bc_cached_get_field2_8__284+0x8>
00c0: ldur	x13, [x12, #-0x14]
00c4: cmp	x10, x13
00c8: b.ne	0x30a0 <_qjs_bc_cached_get_field2+0xb0>
00cc: ldrh	w13, [x0, #0x12]
00d0: ldr	w14, [x12]
00d4: cmp	w14, w13
00d8: b.eq	0x30f0 <_qjs_bc_exit_qjs_bc_cached_get_field2_10__274+0x8>
00dc: ldurh	w14, [x12, #-0x4]
00e0: cmp	w13, w14
00e4: b.ne	0x30a0 <_qjs_bc_cached_get_field2+0xb0>
00e8: mov	w1, w9
00ec: mov	x9, #-0x1               ; =-1
00f0: stp	x0, x9, [x21, #-0x10]
00f4: mov	x0, x8
00f8: b	0x30e8 <_qjs_bc_exit_qjs_bc_cached_get_field2_10__274>
00fc: brk	#0x1
0100: ldr	x8, [x0, #0x20]
0104: ldur	w9, [x12, #-0x8]
0108: add	x9, x8, x9, lsl #4
010c: ldp	x8, x1, [x9]
0110: tbnz	x1, #0x3f, 0x3124 <_qjs_bc_exit_qjs_bc_cached_get_field2_9__275+0x14>
0114: mov	x9, #-0x1               ; =-1
0118: stp	x0, x9, [x21, #-0x10]
011c: mov	x0, x8
0120: add	x21, x21, #0x10
0124: ldrb	w9, [x20], #0x1
0128: ldr	x9, [x23, w9, uxtw #3]
012c: br	x9
0130: brk	#0x1
0134: ldur	w9, [x8, #-0x4]
0138: add	w9, w9, #0x1
013c: stur	w9, [x8, #-0x4]
0140: mov	x9, #-0x1               ; =-1
0144: stp	x0, x9, [x21, #-0x10]
0148: mov	x0, x8
014c: add	x21, x21, #0x10
0150: ldrb	w9, [x20], #0x1
0154: ldr	x9, [x23, w9, uxtw #3]
0158: br	x9
015c: brk	#0x1
0160: ldr	x8, [x0, #0x20]
0164: lsr	x9, x11, #32
0168: add	x9, x8, x9, lsl #4
016c: ldp	x8, x1, [x9]
0170: tbz	x1, #0x3f, 0x3170 <_qjs_bc_exit_qjs_bc_cached_get_field2_9__276+0x34>
0174: ldur	w9, [x8, #-0x4]
0178: add	w9, w9, #0x1
017c: stur	w9, [x8, #-0x4]
0180: mov	x9, #-0x1               ; =-1
0184: stp	x0, x9, [x21, #-0x10]
0188: mov	x0, x8
018c: add	x21, x21, #0x10
0190: ldrb	w9, [x20], #0x1
0194: ldr	x9, [x23, w9, uxtw #3]
0198: br	x9
019c: brk	#0x1
01a0: ldr	x9, [x0, #0x20]
01a4: ldr	w8, [x8, #0xc]
01a8: add	x9, x9, x8, lsl #4
01ac: ldp	x8, x1, [x9]
01b0: tbz	x1, #0x3f, 0x31b0 <_qjs_bc_exit_qjs_bc_cached_get_field2_2__277+0x34>
01b4: ldur	w9, [x8, #-0x4]
01b8: add	w9, w9, #0x1
01bc: stur	w9, [x8, #-0x4]
01c0: mov	x9, #-0x1               ; =-1
01c4: stp	x0, x9, [x21, #-0x10]
01c8: mov	x0, x8
01cc: add	x21, x21, #0x10
01d0: ldrb	w9, [x20], #0x1
01d4: ldr	x9, [x23, w9, uxtw #3]
01d8: br	x9
01dc: brk	#0x1
01e0: mov	w1, w9
01e4: mov	x9, #-0x1               ; =-1
01e8: stp	x0, x9, [x21, #-0x10]
01ec: mov	x0, x8
01f0: b	0x31e0 <_qjs_bc_exit_qjs_bc_cached_get_field2_4__279>
01f4: brk	#0x1
01f8: cmp	w8, #0x3
01fc: b.ne	0x3278 <_qjs_bc_exit_qjs_bc_cached_get_field2_5__280+0x14>
0200: ldr	x12, [x24, #0x5a8]
0204: cbz	x12, 0x3280 <_qjs_bc_exit_qjs_bc_cached_get_field2_5__280+0x1c>
0208: ldrh	w11, [x0, #0x12]
020c: lsr	x8, x10, #32
0210: eor	w8, w8, w10
0214: eor	w8, w8, w11, lsl #5
0218: eor	w13, w8, w9
021c: ubfiz	x8, x13, #5, #10
0220: add	x8, x12, x8
0224: ldr	x14, [x8]
0228: cmp	x10, x14
022c: b.ne	0x32b0 <_qjs_bc_exit_qjs_bc_cached_get_field2_6__282+0x8>
0230: ldr	w14, [x8, #0x8]
0234: cmp	w14, w9
0238: b.ne	0x32b0 <_qjs_bc_exit_qjs_bc_cached_get_field2_6__282+0x8>
023c: ldr	w14, [x8, #0x14]
0240: cmp	w14, w11
0244: b.ne	0x328c <_qjs_bc_exit_qjs_bc_cached_get_field2_0__281+0x8>
0248: ldr	x9, [x0, #0x20]
024c: ldr	w8, [x8, #0xc]
0250: add	x9, x9, x8, lsl #4
0254: ldp	x8, x1, [x9]
0258: tbz	x1, #0x3f, 0x3258 <_qjs_bc_exit_qjs_bc_cached_get_field2_4__279+0x78>
025c: ldur	w9, [x8, #-0x4]
0260: add	w9, w9, #0x1
0264: stur	w9, [x8, #-0x4]
0268: mov	x9, #-0x1               ; =-1
026c: stp	x0, x9, [x21, #-0x10]
0270: mov	x0, x8
0274: add	x21, x21, #0x10
0278: ldrb	w9, [x20], #0x1
027c: ldr	x9, [x23, w9, uxtw #3]
0280: br	x9
0284: brk	#0x1
0288: cmp	w8, #0x4
028c: b.ne	0x3360 <_qjs_bc_exit_qjs_bc_cached_get_field2_8__284+0x8>
0290: mov	w2, w9
0294: b	0x3284 <_qjs_bc_exit_qjs_bc_cached_get_field2_0__281>
0298: brk	#0x1
029c: ldrh	w14, [x8, #0x10]
02a0: cmp	w11, w14
02a4: b.ne	0x32b0 <_qjs_bc_exit_qjs_bc_cached_get_field2_6__282+0x8>
02a8: mov	w1, w9
02ac: mov	x9, #-0x1               ; =-1
02b0: stp	x0, x9, [x21, #-0x10]
02b4: mov	x0, x8
02b8: b	0x32a8 <_qjs_bc_exit_qjs_bc_cached_get_field2_6__282>
02bc: brk	#0x1
02c0: lsl	w8, w9, #3
02c4: eor	w8, w8, w13, lsr #10
02c8: eor	w8, w8, w13
02cc: ubfiz	w8, w8, #5, #9
02d0: add	x12, x12, x8
02d4: add	x8, x12, #0x10, lsl #12 ; =0x10000
02d8: ldr	x13, [x8]
02dc: cmp	x10, x13
02e0: b.ne	0x3360 <_qjs_bc_exit_qjs_bc_cached_get_field2_8__284+0x8>
02e4: add	x10, x12, #0x10, lsl #12 ; =0x10000
02e8: ldr	w10, [x10, #0x8]
02ec: cmp	w10, w9
02f0: b.ne	0x3360 <_qjs_bc_exit_qjs_bc_cached_get_field2_8__284+0x8>
02f4: add	x10, x12, #0x10, lsl #12 ; =0x10000
02f8: ldr	w10, [x10, #0x14]
02fc: cmp	w10, w11
0300: b.ne	0x3338 <_qjs_bc_exit_qjs_bc_cached_get_field2_7__283+0x14>
0304: ldr	x8, [x0, #0x20]
0308: add	x9, x12, #0x10, lsl #12 ; =0x10000
030c: ldr	w9, [x9, #0xc]
0310: add	x9, x8, x9, lsl #4
0314: ldp	x8, x1, [x9]
0318: tbz	x1, #0x3f, 0x3318 <_qjs_bc_exit_qjs_bc_cached_get_field2_6__282+0x70>
031c: ldur	w9, [x8, #-0x4]
0320: add	w9, w9, #0x1
0324: stur	w9, [x8, #-0x4]
0328: mov	x9, #-0x1               ; =-1
032c: stp	x0, x9, [x21, #-0x10]
0330: mov	x0, x8
0334: add	x21, x21, #0x10
0338: ldrb	w9, [x20], #0x1
033c: ldr	x9, [x23, w9, uxtw #3]
0340: br	x9
0344: brk	#0x1
0348: add	x10, x12, #0x10, lsl #12 ; =0x10000
034c: ldrh	w10, [x10, #0x10]
0350: cmp	w11, w10
0354: b.ne	0x3360 <_qjs_bc_exit_qjs_bc_cached_get_field2_8__284+0x8>
0358: mov	w1, w9
035c: mov	x9, #-0x1               ; =-1
0360: stp	x0, x9, [x21, #-0x10]
0364: mov	x0, x8
0368: b	0x3358 <_qjs_bc_exit_qjs_bc_cached_get_field2_8__284>
036c: brk	#0x1
0370: mov	w1, w9
0374: mov	x8, #-0x1               ; =-1
0378: stp	x0, x8, [x21, #-0x10]
037c: mov	w2, #0x9                ; =9
0380: b	0x3370 <_qjs_bc_exit_qjs_bc_cached_get_field2_1__285>
0384: brk	#0x1
