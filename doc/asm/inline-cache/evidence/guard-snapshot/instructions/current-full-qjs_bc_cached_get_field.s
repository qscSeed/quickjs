0000: mov	x4, x0
0004: ldr	w8, [x20], #0x4
0008: ldr	w10, [x20], #0x4
000c: cmn	x1, #0x1
0010: b.ne	0x275c <_qjs_bc_exit_qjs_bc_cached_get_field_2__236+0x10>
0014: ldr	x9, [x4, #0x18]
0018: ldr	x9, [x9, #0x38]
001c: cbz	x9, 0x275c <_qjs_bc_exit_qjs_bc_cached_get_field_2__236+0x10>
0020: ldur	x11, [x27, #-0x8]
0024: cbz	x11, 0x283c <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
0028: ldr	w12, [x11]
002c: cmp	w10, w12
0030: b.hs	0x275c <_qjs_bc_exit_qjs_bc_cached_get_field_2__236+0x10>
0034: mov	w10, w10
0038: add	x10, x11, x10, lsl #6
003c: mov	x0, x10
0040: ldr	x11, [x0, #0x28]!
0044: cmp	x9, x11
0048: b.ne	0x2584 <_qjs_bc_cached_get_field+0x64>
004c: ldrh	w11, [x4, #0x12]
0050: ldr	w2, [x10, #0x3c]
0054: cmp	w2, w11
0058: b.eq	0x265c <_qjs_bc_exit_qjs_bc_cached_get_field_11__232+0x8>
005c: cmp	w11, w2, uxth
0060: b.eq	0x26a0 <_qjs_bc_exit_qjs_bc_cached_get_field_3__233+0x10>
0064: ldrb	w11, [x10, #0x22]
0068: cmp	w11, #0x2
006c: b.ne	0x26b4 <_qjs_bc_exit_qjs_bc_cached_get_field_4__234+0x8>
0070: ldrb	w11, [x10, #0x23]
0074: cmp	x11, #0x2
0078: b.lo	0x283c <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
007c: ldr	x12, [x10, #0x48]
0080: sub	x10, x11, #0x1
0084: add	x0, x12, #0x20
0088: add	x11, x12, #0x34
008c: b	0x25c0 <_qjs_bc_cached_get_field+0xa0>
0090: add	x0, x0, #0x20
0094: add	x11, x11, #0x20
0098: subs	x10, x10, #0x1
009c: b.eq	0x283c <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
00a0: ldur	x12, [x11, #-0x14]
00a4: cmp	x9, x12
00a8: b.ne	0x25b0 <_qjs_bc_cached_get_field+0x90>
00ac: ldrh	w12, [x4, #0x12]
00b0: ldr	w2, [x11]
00b4: cmp	w2, w12
00b8: b.eq	0x25f8 <_qjs_bc_exit_qjs_bc_cached_get_field_13__230+0x8>
00bc: cmp	w12, w2, uxth
00c0: b.ne	0x25b0 <_qjs_bc_cached_get_field+0x90>
00c4: mov	w1, w8
00c8: mov	x8, #-0x1               ; =-1
00cc: stp	x4, x8, [x21, #-0x10]
00d0: b	0x25f0 <_qjs_bc_exit_qjs_bc_cached_get_field_13__230>
00d4: brk	#0x1
00d8: ldr	x8, [x4, #0x20]
00dc: ldur	w9, [x11, #-0x8]
00e0: add	x8, x8, x9, lsl #4
00e4: ldp	x0, x1, [x8]
00e8: tbnz	x1, #0x3f, 0x2630 <_qjs_bc_exit_qjs_bc_cached_get_field_12__231+0x10>
00ec: ldur	w8, [x4, #-0x4]
00f0: sub	w8, w8, #0x1
00f4: stur	w8, [x4, #-0x4]
00f8: cmp	w8, #0x0
00fc: b.le	0x2650 <_qjs_bc_exit_qjs_bc_cached_get_field_12__231+0x30>
0100: ldrb	w9, [x20], #0x1
0104: ldr	x9, [x23, w9, uxtw #3]
0108: br	x9
010c: brk	#0x1
0110: ldur	w8, [x0, #-0x4]
0114: add	w8, w8, #0x1
0118: stur	w8, [x0, #-0x4]
011c: ldur	w8, [x4, #-0x4]
0120: sub	w8, w8, #0x1
0124: stur	w8, [x4, #-0x4]
0128: cmp	w8, #0x0
012c: b.gt	0x2620 <_qjs_bc_exit_qjs_bc_cached_get_field_12__231>
0130: mov	x5, #-0x1               ; =-1
0134: b	0x2654 <_qjs_bc_exit_qjs_bc_cached_get_field_11__232>
0138: brk	#0x1
013c: ldr	x8, [x4, #0x20]
0140: ldr	w9, [x10, #0x34]
0144: add	x8, x8, x9, lsl #4
0148: ldp	x0, x1, [x8]
014c: tbz	x1, #0x3f, 0x267c <_qjs_bc_exit_qjs_bc_cached_get_field_11__232+0x28>
0150: ldur	w8, [x0, #-0x4]
0154: add	w8, w8, #0x1
0158: stur	w8, [x0, #-0x4]
015c: ldur	w8, [x4, #-0x4]
0160: sub	w8, w8, #0x1
0164: stur	w8, [x4, #-0x4]
0168: cmp	w8, #0x0
016c: b.le	0x2748 <_qjs_bc_exit_qjs_bc_cached_get_field_6__235+0x10>
0170: ldrb	w9, [x20], #0x1
0174: ldr	x9, [x23, w9, uxtw #3]
0178: br	x9
017c: brk	#0x1
0180: mov	w1, w8
0184: mov	x8, #-0x1               ; =-1
0188: stp	x4, x8, [x21, #-0x10]
018c: b	0x26ac <_qjs_bc_exit_qjs_bc_cached_get_field_4__234>
0190: brk	#0x1
0194: cmp	w11, #0x3
0198: b.ne	0x2754 <_qjs_bc_exit_qjs_bc_cached_get_field_2__236+0x8>
019c: ldr	x11, [x24, #0x5a8]
01a0: cbz	x11, 0x275c <_qjs_bc_exit_qjs_bc_cached_get_field_2__236+0x10>
01a4: ldrh	w10, [x4, #0x12]
01a8: lsr	x12, x9, #32
01ac: eor	w12, w12, w9
01b0: eor	w12, w12, w10, lsl #5
01b4: eor	w12, w12, w8
01b8: ubfiz	x13, x12, #5, #10
01bc: add	x0, x11, x13
01c0: ldr	x13, [x0]
01c4: cmp	x9, x13
01c8: b.ne	0x2794 <_qjs_bc_exit_qjs_bc_cached_get_field_5__239+0x8>
01cc: ldr	w13, [x0, #0x8]
01d0: cmp	w13, w8
01d4: b.ne	0x2794 <_qjs_bc_exit_qjs_bc_cached_get_field_5__239+0x8>
01d8: ldr	w2, [x0, #0x14]
01dc: cmp	w2, w10
01e0: b.ne	0x276c <_qjs_bc_exit_qjs_bc_cached_get_field_0__237+0x8>
01e4: ldr	x8, [x4, #0x20]
01e8: ldr	w9, [x0, #0xc]
01ec: add	x8, x8, x9, lsl #4
01f0: ldp	x0, x1, [x8]
01f4: tbz	x1, #0x3f, 0x2724 <_qjs_bc_exit_qjs_bc_cached_get_field_4__234+0x78>
01f8: ldur	w8, [x0, #-0x4]
01fc: add	w8, w8, #0x1
0200: stur	w8, [x0, #-0x4]
0204: ldur	w8, [x4, #-0x4]
0208: sub	w8, w8, #0x1
020c: stur	w8, [x4, #-0x4]
0210: cmp	w8, #0x0
0214: b.le	0x2788 <_qjs_bc_exit_qjs_bc_cached_get_field_7__238+0x8>
0218: ldrb	w9, [x20], #0x1
021c: ldr	x9, [x23, w9, uxtw #3]
0220: br	x9
0224: brk	#0x1
0228: mov	x5, #-0x1               ; =-1
022c: b	0x274c <_qjs_bc_exit_qjs_bc_cached_get_field_2__236>
0230: brk	#0x1
0234: cmp	w11, #0x4
0238: b.ne	0x283c <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
023c: mov	w2, w8
0240: mov	x0, x4
0244: b	0x2764 <_qjs_bc_exit_qjs_bc_cached_get_field_0__237>
0248: brk	#0x1
024c: cmp	w10, w2, uxth
0250: b.ne	0x2794 <_qjs_bc_exit_qjs_bc_cached_get_field_5__239+0x8>
0254: mov	w1, w8
0258: mov	x8, #-0x1               ; =-1
025c: stp	x4, x8, [x21, #-0x10]
0260: b	0x2780 <_qjs_bc_exit_qjs_bc_cached_get_field_7__238>
0264: brk	#0x1
0268: mov	x5, #-0x1               ; =-1
026c: b	0x278c <_qjs_bc_exit_qjs_bc_cached_get_field_5__239>
0270: brk	#0x1
0274: lsl	w13, w8, #3
0278: eor	w13, w13, w12, lsr #10
027c: eor	w12, w13, w12
0280: ubfiz	w12, w12, #5, #9
0284: add	x11, x11, x12
0288: add	x0, x11, #0x10, lsl #12 ; =0x10000
028c: ldr	x12, [x0]
0290: cmp	x9, x12
0294: b.ne	0x283c <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
0298: add	x9, x11, #0x10, lsl #12 ; =0x10000
029c: ldr	w9, [x9, #0x8]
02a0: cmp	w9, w8
02a4: b.ne	0x283c <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
02a8: add	x9, x11, #0x10, lsl #12 ; =0x10000
02ac: ldr	w2, [x9, #0x14]
02b0: cmp	w2, w10
02b4: b.ne	0x2820 <_qjs_bc_exit_qjs_bc_cached_get_field_9__240+0x10>
02b8: ldr	x8, [x4, #0x20]
02bc: add	x9, x11, #0x10, lsl #12 ; =0x10000
02c0: ldr	w9, [x9, #0xc]
02c4: add	x8, x8, x9, lsl #4
02c8: ldp	x0, x1, [x8]
02cc: tbz	x1, #0x3f, 0x27fc <_qjs_bc_exit_qjs_bc_cached_get_field_5__239+0x70>
02d0: ldur	w8, [x0, #-0x4]
02d4: add	w8, w8, #0x1
02d8: stur	w8, [x0, #-0x4]
02dc: ldur	w8, [x4, #-0x4]
02e0: sub	w8, w8, #0x1
02e4: stur	w8, [x4, #-0x4]
02e8: cmp	w8, #0x0
02ec: b.le	0x2854 <_qjs_bc_exit_qjs_bc_cached_get_field_1__242+0x8>
02f0: ldrb	w9, [x20], #0x1
02f4: ldr	x9, [x23, w9, uxtw #3]
02f8: br	x9
02fc: brk	#0x1
0300: cmp	w10, w2, uxth
0304: b.ne	0x283c <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
0308: mov	w1, w8
030c: mov	x8, #-0x1               ; =-1
0310: stp	x4, x8, [x21, #-0x10]
0314: b	0x2834 <_qjs_bc_exit_qjs_bc_cached_get_field_10__241>
0318: brk	#0x1
031c: mov	w1, w8
0320: mov	x8, #-0x1               ; =-1
0324: stp	x4, x8, [x21, #-0x10]
0328: mov	w2, #0x9                ; =9
032c: b	0x284c <_qjs_bc_exit_qjs_bc_cached_get_field_1__242>
0330: brk	#0x1
0334: mov	x5, #-0x1               ; =-1
0338: b	0x2858 <_qjs_bc_exit_qjs_bc_cached_get_field_8__243>
033c: brk	#0x1
