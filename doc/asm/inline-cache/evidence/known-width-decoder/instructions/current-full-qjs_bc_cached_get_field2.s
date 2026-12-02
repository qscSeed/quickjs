0000: ldr	w9, [x20], #0x4
0004: ldr	w8, [x20], #0x4
0008: cmn	x1, #0x1
000c: b.ne	0x30dc <_qjs_bc_exit_qjs_bc_cached_get_field2_4__274+0x1c>
0010: ldr	x10, [x0, #0x18]
0014: ldr	x10, [x10, #0x38]
0018: cbz	x10, 0x30dc <_qjs_bc_exit_qjs_bc_cached_get_field2_4__274+0x1c>
001c: ldur	x11, [x27, #-0x8]
0020: cbz	x11, 0x31bc <_qjs_bc_exit_qjs_bc_cached_get_field2_7__278+0x8>
0024: ldr	w12, [x11]
0028: cmp	w12, w8
002c: b.ls	0x30dc <_qjs_bc_exit_qjs_bc_cached_get_field2_4__274+0x1c>
0030: add	x11, x11, x8, lsl #6
0034: mov	x8, x11
0038: ldr	x12, [x8, #0x28]!
003c: cmp	x10, x12
0040: b.ne	0x2f10 <_qjs_bc_cached_get_field2+0x60>
0044: ldrh	w12, [x0, #0x12]
0048: ldr	w13, [x11, #0x3c]
004c: cmp	w13, w12
0050: b.eq	0x2fec <_qjs_bc_exit_qjs_bc_cached_get_field2_8__271+0x14>
0054: ldrh	w13, [x11, #0x38]
0058: cmp	w12, w13
005c: b.eq	0x302c <_qjs_bc_exit_qjs_bc_cached_get_field2_2__272+0x14>
0060: ldrb	w8, [x11, #0x22]
0064: cmp	w8, #0x2
0068: b.ne	0x3044 <_qjs_bc_exit_qjs_bc_cached_get_field2_3__273+0x8>
006c: ldrb	w8, [x11, #0x23]
0070: cmp	x8, #0x2
0074: b.lo	0x31bc <_qjs_bc_exit_qjs_bc_cached_get_field2_7__278+0x8>
0078: ldr	x12, [x11, #0x48]
007c: sub	x11, x8, #0x1
0080: add	x8, x12, #0x20
0084: add	x12, x12, #0x34
0088: b	0x2f4c <_qjs_bc_cached_get_field2+0x9c>
008c: add	x8, x8, #0x20
0090: add	x12, x12, #0x20
0094: subs	x11, x11, #0x1
0098: b.eq	0x31bc <_qjs_bc_exit_qjs_bc_cached_get_field2_7__278+0x8>
009c: ldur	x13, [x12, #-0x14]
00a0: cmp	x10, x13
00a4: b.ne	0x2f3c <_qjs_bc_cached_get_field2+0x8c>
00a8: ldrh	w13, [x0, #0x12]
00ac: ldr	w14, [x12]
00b0: cmp	w14, w13
00b4: b.eq	0x2f8c <_qjs_bc_exit_qjs_bc_cached_get_field2_9__269+0x8>
00b8: ldurh	w14, [x12, #-0x4]
00bc: cmp	w13, w14
00c0: b.ne	0x2f3c <_qjs_bc_cached_get_field2+0x8c>
00c4: mov	w1, w9
00c8: mov	x9, #-0x1               ; =-1
00cc: stp	x0, x9, [x21, #-0x10]
00d0: mov	x0, x8
00d4: b	0x2f84 <_qjs_bc_exit_qjs_bc_cached_get_field2_9__269>
00d8: brk	#0x1
00dc: ldr	x8, [x0, #0x20]
00e0: ldur	w9, [x12, #-0x8]
00e4: add	x9, x8, x9, lsl #4
00e8: ldp	x8, x1, [x9]
00ec: tbnz	x1, #0x3f, 0x2fc0 <_qjs_bc_exit_qjs_bc_cached_get_field2_8__270+0x14>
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
014c: tbz	x1, #0x3f, 0x300c <_qjs_bc_exit_qjs_bc_cached_get_field2_8__271+0x34>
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
017c: mov	w1, w9
0180: mov	x9, #-0x1               ; =-1
0184: stp	x0, x9, [x21, #-0x10]
0188: mov	x0, x8
018c: b	0x303c <_qjs_bc_exit_qjs_bc_cached_get_field2_3__273>
0190: brk	#0x1
0194: cmp	w8, #0x3
0198: b.ne	0x30d4 <_qjs_bc_exit_qjs_bc_cached_get_field2_4__274+0x14>
019c: ldr	x12, [x24, #0x5a8]
01a0: cbz	x12, 0x30dc <_qjs_bc_exit_qjs_bc_cached_get_field2_4__274+0x1c>
01a4: ldrh	w11, [x0, #0x12]
01a8: lsr	x8, x10, #32
01ac: eor	w8, w8, w10
01b0: eor	w8, w8, w11, lsl #5
01b4: eor	w13, w8, w9
01b8: ubfiz	x8, x13, #5, #10
01bc: add	x8, x12, x8
01c0: ldr	x14, [x8]
01c4: cmp	x10, x14
01c8: b.ne	0x310c <_qjs_bc_exit_qjs_bc_cached_get_field2_5__276+0x8>
01cc: ldr	w14, [x8, #0x8]
01d0: cmp	w14, w9
01d4: b.ne	0x310c <_qjs_bc_exit_qjs_bc_cached_get_field2_5__276+0x8>
01d8: ldr	w14, [x8, #0x14]
01dc: cmp	w14, w11
01e0: b.ne	0x30e8 <_qjs_bc_exit_qjs_bc_cached_get_field2_0__275+0x8>
01e4: ldr	x9, [x0, #0x20]
01e8: ldr	w8, [x8, #0xc]
01ec: add	x9, x9, x8, lsl #4
01f0: ldp	x8, x1, [x9]
01f4: tbz	x1, #0x3f, 0x30b4 <_qjs_bc_exit_qjs_bc_cached_get_field2_3__273+0x78>
01f8: ldur	w9, [x8, #-0x4]
01fc: add	w9, w9, #0x1
0200: stur	w9, [x8, #-0x4]
0204: mov	x9, #-0x1               ; =-1
0208: stp	x0, x9, [x21, #-0x10]
020c: mov	x0, x8
0210: add	x21, x21, #0x10
0214: ldrb	w9, [x20], #0x1
0218: ldr	x9, [x23, w9, uxtw #3]
021c: br	x9
0220: brk	#0x1
0224: cmp	w8, #0x4
0228: b.ne	0x31bc <_qjs_bc_exit_qjs_bc_cached_get_field2_7__278+0x8>
022c: mov	w2, w9
0230: b	0x30e0 <_qjs_bc_exit_qjs_bc_cached_get_field2_0__275>
0234: brk	#0x1
0238: ldrh	w14, [x8, #0x10]
023c: cmp	w11, w14
0240: b.ne	0x310c <_qjs_bc_exit_qjs_bc_cached_get_field2_5__276+0x8>
0244: mov	w1, w9
0248: mov	x9, #-0x1               ; =-1
024c: stp	x0, x9, [x21, #-0x10]
0250: mov	x0, x8
0254: b	0x3104 <_qjs_bc_exit_qjs_bc_cached_get_field2_5__276>
0258: brk	#0x1
025c: lsl	w8, w9, #3
0260: eor	w8, w8, w13, lsr #10
0264: eor	w8, w8, w13
0268: ubfiz	w8, w8, #5, #9
026c: add	x12, x12, x8
0270: add	x8, x12, #0x10, lsl #12 ; =0x10000
0274: ldr	x13, [x8]
0278: cmp	x10, x13
027c: b.ne	0x31bc <_qjs_bc_exit_qjs_bc_cached_get_field2_7__278+0x8>
0280: add	x10, x12, #0x10, lsl #12 ; =0x10000
0284: ldr	w10, [x10, #0x8]
0288: cmp	w10, w9
028c: b.ne	0x31bc <_qjs_bc_exit_qjs_bc_cached_get_field2_7__278+0x8>
0290: add	x10, x12, #0x10, lsl #12 ; =0x10000
0294: ldr	w10, [x10, #0x14]
0298: cmp	w10, w11
029c: b.ne	0x3194 <_qjs_bc_exit_qjs_bc_cached_get_field2_6__277+0x14>
02a0: ldr	x8, [x0, #0x20]
02a4: add	x9, x12, #0x10, lsl #12 ; =0x10000
02a8: ldr	w9, [x9, #0xc]
02ac: add	x9, x8, x9, lsl #4
02b0: ldp	x8, x1, [x9]
02b4: tbz	x1, #0x3f, 0x3174 <_qjs_bc_exit_qjs_bc_cached_get_field2_5__276+0x70>
02b8: ldur	w9, [x8, #-0x4]
02bc: add	w9, w9, #0x1
02c0: stur	w9, [x8, #-0x4]
02c4: mov	x9, #-0x1               ; =-1
02c8: stp	x0, x9, [x21, #-0x10]
02cc: mov	x0, x8
02d0: add	x21, x21, #0x10
02d4: ldrb	w9, [x20], #0x1
02d8: ldr	x9, [x23, w9, uxtw #3]
02dc: br	x9
02e0: brk	#0x1
02e4: add	x10, x12, #0x10, lsl #12 ; =0x10000
02e8: ldrh	w10, [x10, #0x10]
02ec: cmp	w11, w10
02f0: b.ne	0x31bc <_qjs_bc_exit_qjs_bc_cached_get_field2_7__278+0x8>
02f4: mov	w1, w9
02f8: mov	x9, #-0x1               ; =-1
02fc: stp	x0, x9, [x21, #-0x10]
0300: mov	x0, x8
0304: b	0x31b4 <_qjs_bc_exit_qjs_bc_cached_get_field2_7__278>
0308: brk	#0x1
030c: mov	w1, w9
0310: mov	x8, #-0x1               ; =-1
0314: stp	x0, x8, [x21, #-0x10]
0318: mov	w2, #0x9                ; =9
031c: b	0x31cc <_qjs_bc_exit_qjs_bc_cached_get_field2_1__279>
0320: brk	#0x1
