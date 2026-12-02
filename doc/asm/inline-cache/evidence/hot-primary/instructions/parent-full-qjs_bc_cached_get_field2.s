0000: ldr	w9, [x20], #0x4
0004: ldr	w8, [x20], #0x4
0008: cmn	x1, #0x1
000c: b.ne	0x30ec <_qjs_bc_exit_qjs_bc_cached_get_field2_4__274+0x1c>
0010: ldr	x10, [x0, #0x18]
0014: ldr	x10, [x10, #0x38]
0018: cbz	x10, 0x30ec <_qjs_bc_exit_qjs_bc_cached_get_field2_4__274+0x1c>
001c: ldur	x11, [x27, #-0x8]
0020: cbz	x11, 0x31cc <_qjs_bc_exit_qjs_bc_cached_get_field2_7__278+0x8>
0024: ldr	w12, [x11]
0028: cmp	w8, w12
002c: b.hs	0x30ec <_qjs_bc_exit_qjs_bc_cached_get_field2_4__274+0x1c>
0030: mov	w8, w8
0034: add	x11, x11, x8, lsl #6
0038: mov	x8, x11
003c: ldr	x12, [x8, #0x28]!
0040: cmp	x10, x12
0044: b.ne	0x2f20 <_qjs_bc_cached_get_field2+0x64>
0048: ldrh	w12, [x0, #0x12]
004c: ldr	w13, [x11, #0x3c]
0050: cmp	w13, w12
0054: b.eq	0x2ffc <_qjs_bc_exit_qjs_bc_cached_get_field2_8__271+0x14>
0058: ldrh	w13, [x11, #0x38]
005c: cmp	w12, w13
0060: b.eq	0x303c <_qjs_bc_exit_qjs_bc_cached_get_field2_2__272+0x14>
0064: ldrb	w8, [x11, #0x22]
0068: cmp	w8, #0x2
006c: b.ne	0x3054 <_qjs_bc_exit_qjs_bc_cached_get_field2_3__273+0x8>
0070: ldrb	w8, [x11, #0x23]
0074: cmp	x8, #0x2
0078: b.lo	0x31cc <_qjs_bc_exit_qjs_bc_cached_get_field2_7__278+0x8>
007c: ldr	x12, [x11, #0x48]
0080: sub	x11, x8, #0x1
0084: add	x8, x12, #0x20
0088: add	x12, x12, #0x34
008c: b	0x2f5c <_qjs_bc_cached_get_field2+0xa0>
0090: add	x8, x8, #0x20
0094: add	x12, x12, #0x20
0098: subs	x11, x11, #0x1
009c: b.eq	0x31cc <_qjs_bc_exit_qjs_bc_cached_get_field2_7__278+0x8>
00a0: ldur	x13, [x12, #-0x14]
00a4: cmp	x10, x13
00a8: b.ne	0x2f4c <_qjs_bc_cached_get_field2+0x90>
00ac: ldrh	w13, [x0, #0x12]
00b0: ldr	w14, [x12]
00b4: cmp	w14, w13
00b8: b.eq	0x2f9c <_qjs_bc_exit_qjs_bc_cached_get_field2_9__269+0x8>
00bc: ldurh	w14, [x12, #-0x4]
00c0: cmp	w13, w14
00c4: b.ne	0x2f4c <_qjs_bc_cached_get_field2+0x90>
00c8: mov	w1, w9
00cc: mov	x9, #-0x1               ; =-1
00d0: stp	x0, x9, [x21, #-0x10]
00d4: mov	x0, x8
00d8: b	0x2f94 <_qjs_bc_exit_qjs_bc_cached_get_field2_9__269>
00dc: brk	#0x1
00e0: ldr	x8, [x0, #0x20]
00e4: ldur	w9, [x12, #-0x8]
00e8: add	x9, x8, x9, lsl #4
00ec: ldp	x8, x1, [x9]
00f0: tbnz	x1, #0x3f, 0x2fd0 <_qjs_bc_exit_qjs_bc_cached_get_field2_8__270+0x14>
00f4: mov	x9, #-0x1               ; =-1
00f8: stp	x0, x9, [x21, #-0x10]
00fc: mov	x0, x8
0100: add	x21, x21, #0x10
0104: ldrb	w9, [x20], #0x1
0108: ldr	x9, [x23, w9, uxtw #3]
010c: br	x9
0110: brk	#0x1
0114: ldur	w9, [x8, #-0x4]
0118: add	w9, w9, #0x1
011c: stur	w9, [x8, #-0x4]
0120: mov	x9, #-0x1               ; =-1
0124: stp	x0, x9, [x21, #-0x10]
0128: mov	x0, x8
012c: add	x21, x21, #0x10
0130: ldrb	w9, [x20], #0x1
0134: ldr	x9, [x23, w9, uxtw #3]
0138: br	x9
013c: brk	#0x1
0140: ldr	x8, [x0, #0x20]
0144: ldr	w9, [x11, #0x34]
0148: add	x9, x8, x9, lsl #4
014c: ldp	x8, x1, [x9]
0150: tbz	x1, #0x3f, 0x301c <_qjs_bc_exit_qjs_bc_cached_get_field2_8__271+0x34>
0154: ldur	w9, [x8, #-0x4]
0158: add	w9, w9, #0x1
015c: stur	w9, [x8, #-0x4]
0160: mov	x9, #-0x1               ; =-1
0164: stp	x0, x9, [x21, #-0x10]
0168: mov	x0, x8
016c: add	x21, x21, #0x10
0170: ldrb	w9, [x20], #0x1
0174: ldr	x9, [x23, w9, uxtw #3]
0178: br	x9
017c: brk	#0x1
0180: mov	w1, w9
0184: mov	x9, #-0x1               ; =-1
0188: stp	x0, x9, [x21, #-0x10]
018c: mov	x0, x8
0190: b	0x304c <_qjs_bc_exit_qjs_bc_cached_get_field2_3__273>
0194: brk	#0x1
0198: cmp	w8, #0x3
019c: b.ne	0x30e4 <_qjs_bc_exit_qjs_bc_cached_get_field2_4__274+0x14>
01a0: ldr	x12, [x24, #0x5a8]
01a4: cbz	x12, 0x30ec <_qjs_bc_exit_qjs_bc_cached_get_field2_4__274+0x1c>
01a8: ldrh	w11, [x0, #0x12]
01ac: lsr	x8, x10, #32
01b0: eor	w8, w8, w10
01b4: eor	w8, w8, w11, lsl #5
01b8: eor	w13, w8, w9
01bc: ubfiz	x8, x13, #5, #10
01c0: add	x8, x12, x8
01c4: ldr	x14, [x8]
01c8: cmp	x10, x14
01cc: b.ne	0x311c <_qjs_bc_exit_qjs_bc_cached_get_field2_5__276+0x8>
01d0: ldr	w14, [x8, #0x8]
01d4: cmp	w14, w9
01d8: b.ne	0x311c <_qjs_bc_exit_qjs_bc_cached_get_field2_5__276+0x8>
01dc: ldr	w14, [x8, #0x14]
01e0: cmp	w14, w11
01e4: b.ne	0x30f8 <_qjs_bc_exit_qjs_bc_cached_get_field2_0__275+0x8>
01e8: ldr	x9, [x0, #0x20]
01ec: ldr	w8, [x8, #0xc]
01f0: add	x9, x9, x8, lsl #4
01f4: ldp	x8, x1, [x9]
01f8: tbz	x1, #0x3f, 0x30c4 <_qjs_bc_exit_qjs_bc_cached_get_field2_3__273+0x78>
01fc: ldur	w9, [x8, #-0x4]
0200: add	w9, w9, #0x1
0204: stur	w9, [x8, #-0x4]
0208: mov	x9, #-0x1               ; =-1
020c: stp	x0, x9, [x21, #-0x10]
0210: mov	x0, x8
0214: add	x21, x21, #0x10
0218: ldrb	w9, [x20], #0x1
021c: ldr	x9, [x23, w9, uxtw #3]
0220: br	x9
0224: brk	#0x1
0228: cmp	w8, #0x4
022c: b.ne	0x31cc <_qjs_bc_exit_qjs_bc_cached_get_field2_7__278+0x8>
0230: mov	w2, w9
0234: b	0x30f0 <_qjs_bc_exit_qjs_bc_cached_get_field2_0__275>
0238: brk	#0x1
023c: ldrh	w14, [x8, #0x10]
0240: cmp	w11, w14
0244: b.ne	0x311c <_qjs_bc_exit_qjs_bc_cached_get_field2_5__276+0x8>
0248: mov	w1, w9
024c: mov	x9, #-0x1               ; =-1
0250: stp	x0, x9, [x21, #-0x10]
0254: mov	x0, x8
0258: b	0x3114 <_qjs_bc_exit_qjs_bc_cached_get_field2_5__276>
025c: brk	#0x1
0260: lsl	w8, w9, #3
0264: eor	w8, w8, w13, lsr #10
0268: eor	w8, w8, w13
026c: ubfiz	w8, w8, #5, #9
0270: add	x12, x12, x8
0274: add	x8, x12, #0x10, lsl #12 ; =0x10000
0278: ldr	x13, [x8]
027c: cmp	x10, x13
0280: b.ne	0x31cc <_qjs_bc_exit_qjs_bc_cached_get_field2_7__278+0x8>
0284: add	x10, x12, #0x10, lsl #12 ; =0x10000
0288: ldr	w10, [x10, #0x8]
028c: cmp	w10, w9
0290: b.ne	0x31cc <_qjs_bc_exit_qjs_bc_cached_get_field2_7__278+0x8>
0294: add	x10, x12, #0x10, lsl #12 ; =0x10000
0298: ldr	w10, [x10, #0x14]
029c: cmp	w10, w11
02a0: b.ne	0x31a4 <_qjs_bc_exit_qjs_bc_cached_get_field2_6__277+0x14>
02a4: ldr	x8, [x0, #0x20]
02a8: add	x9, x12, #0x10, lsl #12 ; =0x10000
02ac: ldr	w9, [x9, #0xc]
02b0: add	x9, x8, x9, lsl #4
02b4: ldp	x8, x1, [x9]
02b8: tbz	x1, #0x3f, 0x3184 <_qjs_bc_exit_qjs_bc_cached_get_field2_5__276+0x70>
02bc: ldur	w9, [x8, #-0x4]
02c0: add	w9, w9, #0x1
02c4: stur	w9, [x8, #-0x4]
02c8: mov	x9, #-0x1               ; =-1
02cc: stp	x0, x9, [x21, #-0x10]
02d0: mov	x0, x8
02d4: add	x21, x21, #0x10
02d8: ldrb	w9, [x20], #0x1
02dc: ldr	x9, [x23, w9, uxtw #3]
02e0: br	x9
02e4: brk	#0x1
02e8: add	x10, x12, #0x10, lsl #12 ; =0x10000
02ec: ldrh	w10, [x10, #0x10]
02f0: cmp	w11, w10
02f4: b.ne	0x31cc <_qjs_bc_exit_qjs_bc_cached_get_field2_7__278+0x8>
02f8: mov	w1, w9
02fc: mov	x9, #-0x1               ; =-1
0300: stp	x0, x9, [x21, #-0x10]
0304: mov	x0, x8
0308: b	0x31c4 <_qjs_bc_exit_qjs_bc_cached_get_field2_7__278>
030c: brk	#0x1
0310: mov	w1, w9
0314: mov	x8, #-0x1               ; =-1
0318: stp	x0, x8, [x21, #-0x10]
031c: mov	w2, #0x9                ; =9
0320: b	0x31dc <_qjs_bc_exit_qjs_bc_cached_get_field2_1__279>
0324: brk	#0x1
