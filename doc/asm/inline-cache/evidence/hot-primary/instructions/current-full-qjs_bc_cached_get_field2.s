0000: ldr	w9, [x20], #0x4
0004: ldr	w8, [x20], #0x4
0008: cmn	x1, #0x1
000c: b.ne	0x3290 <_qjs_bc_exit_qjs_bc_cached_get_field2_5__280+0x1c>
0010: ldr	x10, [x0, #0x18]
0014: ldr	x10, [x10, #0x38]
0018: cbz	x10, 0x3290 <_qjs_bc_exit_qjs_bc_cached_get_field2_5__280+0x1c>
001c: ldur	x11, [x27, #-0x8]
0020: cbz	x11, 0x3370 <_qjs_bc_exit_qjs_bc_cached_get_field2_8__284+0x8>
0024: ldr	w12, [x11]
0028: cmp	w8, w12
002c: b.hs	0x3290 <_qjs_bc_exit_qjs_bc_cached_get_field2_5__280+0x1c>
0030: add	x12, x11, w8, uxtw #4
0034: ldr	x13, [x12, #0x20]
0038: cmp	x10, x13
003c: b.ne	0x304c <_qjs_bc_cached_get_field2+0x50>
0040: ldr	x12, [x12, #0x28]
0044: ldrh	w13, [x0, #0x12]
0048: cmp	w12, w13
004c: b.eq	0x3160 <_qjs_bc_exit_qjs_bc_cached_get_field2_9__276+0x14>
0050: mov	w8, w8
0054: ldr	x11, [x11, #0x18]
0058: add	x11, x11, x8, lsl #6
005c: mov	x8, x11
0060: ldr	x12, [x8, #0x10]!
0064: cmp	x10, x12
0068: b.ne	0x3084 <_qjs_bc_cached_get_field2+0x88>
006c: ldrh	w12, [x0, #0x12]
0070: ldr	w13, [x11, #0x24]
0074: cmp	w13, w12
0078: b.eq	0x31a0 <_qjs_bc_exit_qjs_bc_cached_get_field2_2__277+0x14>
007c: ldrh	w13, [x11, #0x20]
0080: cmp	w12, w13
0084: b.eq	0x31e0 <_qjs_bc_exit_qjs_bc_cached_get_field2_3__278+0x14>
0088: ldrb	w8, [x11, #0xa]
008c: cmp	w8, #0x2
0090: b.ne	0x31f8 <_qjs_bc_exit_qjs_bc_cached_get_field2_4__279+0x8>
0094: ldrb	w8, [x11, #0xb]
0098: cmp	x8, #0x2
009c: b.lo	0x3370 <_qjs_bc_exit_qjs_bc_cached_get_field2_8__284+0x8>
00a0: ldr	x12, [x11, #0x30]
00a4: sub	x11, x8, #0x1
00a8: add	x8, x12, #0x20
00ac: add	x12, x12, #0x34
00b0: b	0x30c0 <_qjs_bc_cached_get_field2+0xc4>
00b4: add	x8, x8, #0x20
00b8: add	x12, x12, #0x20
00bc: subs	x11, x11, #0x1
00c0: b.eq	0x3370 <_qjs_bc_exit_qjs_bc_cached_get_field2_8__284+0x8>
00c4: ldur	x13, [x12, #-0x14]
00c8: cmp	x10, x13
00cc: b.ne	0x30b0 <_qjs_bc_cached_get_field2+0xb4>
00d0: ldrh	w13, [x0, #0x12]
00d4: ldr	w14, [x12]
00d8: cmp	w14, w13
00dc: b.eq	0x3100 <_qjs_bc_exit_qjs_bc_cached_get_field2_10__274+0x8>
00e0: ldurh	w14, [x12, #-0x4]
00e4: cmp	w13, w14
00e8: b.ne	0x30b0 <_qjs_bc_cached_get_field2+0xb4>
00ec: mov	w1, w9
00f0: mov	x9, #-0x1               ; =-1
00f4: stp	x0, x9, [x21, #-0x10]
00f8: mov	x0, x8
00fc: b	0x30f8 <_qjs_bc_exit_qjs_bc_cached_get_field2_10__274>
0100: brk	#0x1
0104: ldr	x8, [x0, #0x20]
0108: ldur	w9, [x12, #-0x8]
010c: add	x9, x8, x9, lsl #4
0110: ldp	x8, x1, [x9]
0114: tbnz	x1, #0x3f, 0x3134 <_qjs_bc_exit_qjs_bc_cached_get_field2_9__275+0x14>
0118: mov	x9, #-0x1               ; =-1
011c: stp	x0, x9, [x21, #-0x10]
0120: mov	x0, x8
0124: add	x21, x21, #0x10
0128: ldrb	w9, [x20], #0x1
012c: ldr	x9, [x23, w9, uxtw #3]
0130: br	x9
0134: brk	#0x1
0138: ldur	w9, [x8, #-0x4]
013c: add	w9, w9, #0x1
0140: stur	w9, [x8, #-0x4]
0144: mov	x9, #-0x1               ; =-1
0148: stp	x0, x9, [x21, #-0x10]
014c: mov	x0, x8
0150: add	x21, x21, #0x10
0154: ldrb	w9, [x20], #0x1
0158: ldr	x9, [x23, w9, uxtw #3]
015c: br	x9
0160: brk	#0x1
0164: ldr	x8, [x0, #0x20]
0168: lsr	x9, x12, #32
016c: add	x9, x8, x9, lsl #4
0170: ldp	x8, x1, [x9]
0174: tbz	x1, #0x3f, 0x3180 <_qjs_bc_exit_qjs_bc_cached_get_field2_9__276+0x34>
0178: ldur	w9, [x8, #-0x4]
017c: add	w9, w9, #0x1
0180: stur	w9, [x8, #-0x4]
0184: mov	x9, #-0x1               ; =-1
0188: stp	x0, x9, [x21, #-0x10]
018c: mov	x0, x8
0190: add	x21, x21, #0x10
0194: ldrb	w9, [x20], #0x1
0198: ldr	x9, [x23, w9, uxtw #3]
019c: br	x9
01a0: brk	#0x1
01a4: ldr	x8, [x0, #0x20]
01a8: ldr	w9, [x11, #0x1c]
01ac: add	x9, x8, x9, lsl #4
01b0: ldp	x8, x1, [x9]
01b4: tbz	x1, #0x3f, 0x31c0 <_qjs_bc_exit_qjs_bc_cached_get_field2_2__277+0x34>
01b8: ldur	w9, [x8, #-0x4]
01bc: add	w9, w9, #0x1
01c0: stur	w9, [x8, #-0x4]
01c4: mov	x9, #-0x1               ; =-1
01c8: stp	x0, x9, [x21, #-0x10]
01cc: mov	x0, x8
01d0: add	x21, x21, #0x10
01d4: ldrb	w9, [x20], #0x1
01d8: ldr	x9, [x23, w9, uxtw #3]
01dc: br	x9
01e0: brk	#0x1
01e4: mov	w1, w9
01e8: mov	x9, #-0x1               ; =-1
01ec: stp	x0, x9, [x21, #-0x10]
01f0: mov	x0, x8
01f4: b	0x31f0 <_qjs_bc_exit_qjs_bc_cached_get_field2_4__279>
01f8: brk	#0x1
01fc: cmp	w8, #0x3
0200: b.ne	0x3288 <_qjs_bc_exit_qjs_bc_cached_get_field2_5__280+0x14>
0204: ldr	x12, [x24, #0x5a8]
0208: cbz	x12, 0x3290 <_qjs_bc_exit_qjs_bc_cached_get_field2_5__280+0x1c>
020c: ldrh	w11, [x0, #0x12]
0210: lsr	x8, x10, #32
0214: eor	w8, w8, w10
0218: eor	w8, w8, w11, lsl #5
021c: eor	w13, w8, w9
0220: ubfiz	x8, x13, #5, #10
0224: add	x8, x12, x8
0228: ldr	x14, [x8]
022c: cmp	x10, x14
0230: b.ne	0x32c0 <_qjs_bc_exit_qjs_bc_cached_get_field2_6__282+0x8>
0234: ldr	w14, [x8, #0x8]
0238: cmp	w14, w9
023c: b.ne	0x32c0 <_qjs_bc_exit_qjs_bc_cached_get_field2_6__282+0x8>
0240: ldr	w14, [x8, #0x14]
0244: cmp	w14, w11
0248: b.ne	0x329c <_qjs_bc_exit_qjs_bc_cached_get_field2_0__281+0x8>
024c: ldr	x9, [x0, #0x20]
0250: ldr	w8, [x8, #0xc]
0254: add	x9, x9, x8, lsl #4
0258: ldp	x8, x1, [x9]
025c: tbz	x1, #0x3f, 0x3268 <_qjs_bc_exit_qjs_bc_cached_get_field2_4__279+0x78>
0260: ldur	w9, [x8, #-0x4]
0264: add	w9, w9, #0x1
0268: stur	w9, [x8, #-0x4]
026c: mov	x9, #-0x1               ; =-1
0270: stp	x0, x9, [x21, #-0x10]
0274: mov	x0, x8
0278: add	x21, x21, #0x10
027c: ldrb	w9, [x20], #0x1
0280: ldr	x9, [x23, w9, uxtw #3]
0284: br	x9
0288: brk	#0x1
028c: cmp	w8, #0x4
0290: b.ne	0x3370 <_qjs_bc_exit_qjs_bc_cached_get_field2_8__284+0x8>
0294: mov	w2, w9
0298: b	0x3294 <_qjs_bc_exit_qjs_bc_cached_get_field2_0__281>
029c: brk	#0x1
02a0: ldrh	w14, [x8, #0x10]
02a4: cmp	w11, w14
02a8: b.ne	0x32c0 <_qjs_bc_exit_qjs_bc_cached_get_field2_6__282+0x8>
02ac: mov	w1, w9
02b0: mov	x9, #-0x1               ; =-1
02b4: stp	x0, x9, [x21, #-0x10]
02b8: mov	x0, x8
02bc: b	0x32b8 <_qjs_bc_exit_qjs_bc_cached_get_field2_6__282>
02c0: brk	#0x1
02c4: lsl	w8, w9, #3
02c8: eor	w8, w8, w13, lsr #10
02cc: eor	w8, w8, w13
02d0: ubfiz	w8, w8, #5, #9
02d4: add	x12, x12, x8
02d8: add	x8, x12, #0x10, lsl #12 ; =0x10000
02dc: ldr	x13, [x8]
02e0: cmp	x10, x13
02e4: b.ne	0x3370 <_qjs_bc_exit_qjs_bc_cached_get_field2_8__284+0x8>
02e8: add	x10, x12, #0x10, lsl #12 ; =0x10000
02ec: ldr	w10, [x10, #0x8]
02f0: cmp	w10, w9
02f4: b.ne	0x3370 <_qjs_bc_exit_qjs_bc_cached_get_field2_8__284+0x8>
02f8: add	x10, x12, #0x10, lsl #12 ; =0x10000
02fc: ldr	w10, [x10, #0x14]
0300: cmp	w10, w11
0304: b.ne	0x3348 <_qjs_bc_exit_qjs_bc_cached_get_field2_7__283+0x14>
0308: ldr	x8, [x0, #0x20]
030c: add	x9, x12, #0x10, lsl #12 ; =0x10000
0310: ldr	w9, [x9, #0xc]
0314: add	x9, x8, x9, lsl #4
0318: ldp	x8, x1, [x9]
031c: tbz	x1, #0x3f, 0x3328 <_qjs_bc_exit_qjs_bc_cached_get_field2_6__282+0x70>
0320: ldur	w9, [x8, #-0x4]
0324: add	w9, w9, #0x1
0328: stur	w9, [x8, #-0x4]
032c: mov	x9, #-0x1               ; =-1
0330: stp	x0, x9, [x21, #-0x10]
0334: mov	x0, x8
0338: add	x21, x21, #0x10
033c: ldrb	w9, [x20], #0x1
0340: ldr	x9, [x23, w9, uxtw #3]
0344: br	x9
0348: brk	#0x1
034c: add	x10, x12, #0x10, lsl #12 ; =0x10000
0350: ldrh	w10, [x10, #0x10]
0354: cmp	w11, w10
0358: b.ne	0x3370 <_qjs_bc_exit_qjs_bc_cached_get_field2_8__284+0x8>
035c: mov	w1, w9
0360: mov	x9, #-0x1               ; =-1
0364: stp	x0, x9, [x21, #-0x10]
0368: mov	x0, x8
036c: b	0x3368 <_qjs_bc_exit_qjs_bc_cached_get_field2_8__284>
0370: brk	#0x1
0374: mov	w1, w9
0378: mov	x8, #-0x1               ; =-1
037c: stp	x0, x8, [x21, #-0x10]
0380: mov	w2, #0x9                ; =9
0384: b	0x3380 <_qjs_bc_exit_qjs_bc_cached_get_field2_1__285>
0388: brk	#0x1
