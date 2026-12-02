0000: ldr	w9, [x20], #0x4
0004: ldr	w8, [x20], #0x4
0008: cmn	x1, #0x1
000c: b.ne	0x3270 <_qjs_bc_exit_qjs_bc_cached_get_field2_5__280+0x1c>
0010: ldr	x10, [x0, #0x18]
0014: ldr	x10, [x10, #0x38]
0018: cbz	x10, 0x3270 <_qjs_bc_exit_qjs_bc_cached_get_field2_5__280+0x1c>
001c: ldur	x11, [x27, #-0x8]
0020: cbz	x11, 0x3350 <_qjs_bc_exit_qjs_bc_cached_get_field2_8__284+0x8>
0024: ldr	w12, [x11]
0028: cmp	w8, w12
002c: b.hs	0x3270 <_qjs_bc_exit_qjs_bc_cached_get_field2_5__280+0x1c>
0030: mov	w8, w8
0034: add	x11, x11, x8, lsl #5
0038: ldp	x12, x8, [x11, #0x18]
003c: cmp	x10, x12
0040: b.ne	0x3034 <_qjs_bc_cached_get_field2+0x50>
0044: ldrh	w12, [x0, #0x12]
0048: cmp	w8, w12, lsl #1
004c: b.eq	0x3140 <_qjs_bc_exit_qjs_bc_cached_get_field2_9__276+0x14>
0050: tbz	w8, #0x0, 0x3064 <_qjs_bc_cached_get_field2+0x80>
0054: ldr	x8, [x11, #0x28]
0058: ldr	x12, [x8]
005c: cmp	x10, x12
0060: b.ne	0x3064 <_qjs_bc_cached_get_field2+0x80>
0064: ldrh	w12, [x0, #0x12]
0068: ldr	w13, [x8, #0x14]
006c: cmp	w13, w12
0070: b.eq	0x3180 <_qjs_bc_exit_qjs_bc_cached_get_field2_2__277+0x14>
0074: ldrh	w13, [x8, #0x10]
0078: cmp	w12, w13
007c: b.eq	0x31c0 <_qjs_bc_exit_qjs_bc_cached_get_field2_3__278+0x14>
0080: ldrb	w8, [x11, #0x36]
0084: cmp	w8, #0x2
0088: b.ne	0x31d8 <_qjs_bc_exit_qjs_bc_cached_get_field2_4__279+0x8>
008c: ldrb	w8, [x11, #0x37]
0090: cmp	x8, #0x2
0094: b.lo	0x3350 <_qjs_bc_exit_qjs_bc_cached_get_field2_8__284+0x8>
0098: ldr	x12, [x11, #0x28]
009c: sub	x11, x8, #0x1
00a0: add	x8, x12, #0x20
00a4: add	x12, x12, #0x34
00a8: b	0x30a0 <_qjs_bc_cached_get_field2+0xbc>
00ac: add	x8, x8, #0x20
00b0: add	x12, x12, #0x20
00b4: subs	x11, x11, #0x1
00b8: b.eq	0x3350 <_qjs_bc_exit_qjs_bc_cached_get_field2_8__284+0x8>
00bc: ldur	x13, [x12, #-0x14]
00c0: cmp	x10, x13
00c4: b.ne	0x3090 <_qjs_bc_cached_get_field2+0xac>
00c8: ldrh	w13, [x0, #0x12]
00cc: ldr	w14, [x12]
00d0: cmp	w14, w13
00d4: b.eq	0x30e0 <_qjs_bc_exit_qjs_bc_cached_get_field2_10__274+0x8>
00d8: ldurh	w14, [x12, #-0x4]
00dc: cmp	w13, w14
00e0: b.ne	0x3090 <_qjs_bc_cached_get_field2+0xac>
00e4: mov	w1, w9
00e8: mov	x9, #-0x1               ; =-1
00ec: stp	x0, x9, [x21, #-0x10]
00f0: mov	x0, x8
00f4: b	0x30d8 <_qjs_bc_exit_qjs_bc_cached_get_field2_10__274>
00f8: brk	#0x1
00fc: ldr	x8, [x0, #0x20]
0100: ldur	w9, [x12, #-0x8]
0104: add	x9, x8, x9, lsl #4
0108: ldp	x8, x1, [x9]
010c: tbnz	x1, #0x3f, 0x3114 <_qjs_bc_exit_qjs_bc_cached_get_field2_9__275+0x14>
0110: mov	x9, #-0x1               ; =-1
0114: stp	x0, x9, [x21, #-0x10]
0118: mov	x0, x8
011c: add	x21, x21, #0x10
0120: ldrb	w9, [x20], #0x1
0124: ldr	x9, [x23, w9, uxtw #3]
0128: br	x9
012c: brk	#0x1
0130: ldur	w9, [x8, #-0x4]
0134: add	w9, w9, #0x1
0138: stur	w9, [x8, #-0x4]
013c: mov	x9, #-0x1               ; =-1
0140: stp	x0, x9, [x21, #-0x10]
0144: mov	x0, x8
0148: add	x21, x21, #0x10
014c: ldrb	w9, [x20], #0x1
0150: ldr	x9, [x23, w9, uxtw #3]
0154: br	x9
0158: brk	#0x1
015c: ldr	x9, [x0, #0x20]
0160: lsr	x8, x8, #32
0164: add	x9, x9, x8, lsl #4
0168: ldp	x8, x1, [x9]
016c: tbz	x1, #0x3f, 0x3160 <_qjs_bc_exit_qjs_bc_cached_get_field2_9__276+0x34>
0170: ldur	w9, [x8, #-0x4]
0174: add	w9, w9, #0x1
0178: stur	w9, [x8, #-0x4]
017c: mov	x9, #-0x1               ; =-1
0180: stp	x0, x9, [x21, #-0x10]
0184: mov	x0, x8
0188: add	x21, x21, #0x10
018c: ldrb	w9, [x20], #0x1
0190: ldr	x9, [x23, w9, uxtw #3]
0194: br	x9
0198: brk	#0x1
019c: ldr	x9, [x0, #0x20]
01a0: ldr	w8, [x8, #0xc]
01a4: add	x9, x9, x8, lsl #4
01a8: ldp	x8, x1, [x9]
01ac: tbz	x1, #0x3f, 0x31a0 <_qjs_bc_exit_qjs_bc_cached_get_field2_2__277+0x34>
01b0: ldur	w9, [x8, #-0x4]
01b4: add	w9, w9, #0x1
01b8: stur	w9, [x8, #-0x4]
01bc: mov	x9, #-0x1               ; =-1
01c0: stp	x0, x9, [x21, #-0x10]
01c4: mov	x0, x8
01c8: add	x21, x21, #0x10
01cc: ldrb	w9, [x20], #0x1
01d0: ldr	x9, [x23, w9, uxtw #3]
01d4: br	x9
01d8: brk	#0x1
01dc: mov	w1, w9
01e0: mov	x9, #-0x1               ; =-1
01e4: stp	x0, x9, [x21, #-0x10]
01e8: mov	x0, x8
01ec: b	0x31d0 <_qjs_bc_exit_qjs_bc_cached_get_field2_4__279>
01f0: brk	#0x1
01f4: cmp	w8, #0x3
01f8: b.ne	0x3268 <_qjs_bc_exit_qjs_bc_cached_get_field2_5__280+0x14>
01fc: ldr	x12, [x24, #0x5a8]
0200: cbz	x12, 0x3270 <_qjs_bc_exit_qjs_bc_cached_get_field2_5__280+0x1c>
0204: ldrh	w11, [x0, #0x12]
0208: lsr	x8, x10, #32
020c: eor	w8, w8, w10
0210: eor	w8, w8, w11, lsl #5
0214: eor	w13, w8, w9
0218: ubfiz	x8, x13, #5, #10
021c: add	x8, x12, x8
0220: ldr	x14, [x8]
0224: cmp	x10, x14
0228: b.ne	0x32a0 <_qjs_bc_exit_qjs_bc_cached_get_field2_6__282+0x8>
022c: ldr	w14, [x8, #0x8]
0230: cmp	w14, w9
0234: b.ne	0x32a0 <_qjs_bc_exit_qjs_bc_cached_get_field2_6__282+0x8>
0238: ldr	w14, [x8, #0x14]
023c: cmp	w14, w11
0240: b.ne	0x327c <_qjs_bc_exit_qjs_bc_cached_get_field2_0__281+0x8>
0244: ldr	x9, [x0, #0x20]
0248: ldr	w8, [x8, #0xc]
024c: add	x9, x9, x8, lsl #4
0250: ldp	x8, x1, [x9]
0254: tbz	x1, #0x3f, 0x3248 <_qjs_bc_exit_qjs_bc_cached_get_field2_4__279+0x78>
0258: ldur	w9, [x8, #-0x4]
025c: add	w9, w9, #0x1
0260: stur	w9, [x8, #-0x4]
0264: mov	x9, #-0x1               ; =-1
0268: stp	x0, x9, [x21, #-0x10]
026c: mov	x0, x8
0270: add	x21, x21, #0x10
0274: ldrb	w9, [x20], #0x1
0278: ldr	x9, [x23, w9, uxtw #3]
027c: br	x9
0280: brk	#0x1
0284: cmp	w8, #0x4
0288: b.ne	0x3350 <_qjs_bc_exit_qjs_bc_cached_get_field2_8__284+0x8>
028c: mov	w2, w9
0290: b	0x3274 <_qjs_bc_exit_qjs_bc_cached_get_field2_0__281>
0294: brk	#0x1
0298: ldrh	w14, [x8, #0x10]
029c: cmp	w11, w14
02a0: b.ne	0x32a0 <_qjs_bc_exit_qjs_bc_cached_get_field2_6__282+0x8>
02a4: mov	w1, w9
02a8: mov	x9, #-0x1               ; =-1
02ac: stp	x0, x9, [x21, #-0x10]
02b0: mov	x0, x8
02b4: b	0x3298 <_qjs_bc_exit_qjs_bc_cached_get_field2_6__282>
02b8: brk	#0x1
02bc: lsl	w8, w9, #3
02c0: eor	w8, w8, w13, lsr #10
02c4: eor	w8, w8, w13
02c8: ubfiz	w8, w8, #5, #9
02cc: add	x12, x12, x8
02d0: add	x8, x12, #0x10, lsl #12 ; =0x10000
02d4: ldr	x13, [x8]
02d8: cmp	x10, x13
02dc: b.ne	0x3350 <_qjs_bc_exit_qjs_bc_cached_get_field2_8__284+0x8>
02e0: add	x10, x12, #0x10, lsl #12 ; =0x10000
02e4: ldr	w10, [x10, #0x8]
02e8: cmp	w10, w9
02ec: b.ne	0x3350 <_qjs_bc_exit_qjs_bc_cached_get_field2_8__284+0x8>
02f0: add	x10, x12, #0x10, lsl #12 ; =0x10000
02f4: ldr	w10, [x10, #0x14]
02f8: cmp	w10, w11
02fc: b.ne	0x3328 <_qjs_bc_exit_qjs_bc_cached_get_field2_7__283+0x14>
0300: ldr	x8, [x0, #0x20]
0304: add	x9, x12, #0x10, lsl #12 ; =0x10000
0308: ldr	w9, [x9, #0xc]
030c: add	x9, x8, x9, lsl #4
0310: ldp	x8, x1, [x9]
0314: tbz	x1, #0x3f, 0x3308 <_qjs_bc_exit_qjs_bc_cached_get_field2_6__282+0x70>
0318: ldur	w9, [x8, #-0x4]
031c: add	w9, w9, #0x1
0320: stur	w9, [x8, #-0x4]
0324: mov	x9, #-0x1               ; =-1
0328: stp	x0, x9, [x21, #-0x10]
032c: mov	x0, x8
0330: add	x21, x21, #0x10
0334: ldrb	w9, [x20], #0x1
0338: ldr	x9, [x23, w9, uxtw #3]
033c: br	x9
0340: brk	#0x1
0344: add	x10, x12, #0x10, lsl #12 ; =0x10000
0348: ldrh	w10, [x10, #0x10]
034c: cmp	w11, w10
0350: b.ne	0x3350 <_qjs_bc_exit_qjs_bc_cached_get_field2_8__284+0x8>
0354: mov	w1, w9
0358: mov	x9, #-0x1               ; =-1
035c: stp	x0, x9, [x21, #-0x10]
0360: mov	x0, x8
0364: b	0x3348 <_qjs_bc_exit_qjs_bc_cached_get_field2_8__284>
0368: brk	#0x1
036c: mov	w1, w9
0370: mov	x8, #-0x1               ; =-1
0374: stp	x0, x8, [x21, #-0x10]
0378: mov	w2, #0x9                ; =9
037c: b	0x3360 <_qjs_bc_exit_qjs_bc_cached_get_field2_1__285>
0380: brk	#0x1
