0000: mov	x4, x0
0004: ldr	w8, [x20], #0x4
0008: ldr	w10, [x20], #0x4
000c: cmn	x1, #0x1
0010: b.ne	0x2738 <_qjs_bc_exit_qjs_bc_cached_get_field_2__236+0x10>
0014: ldr	x9, [x4, #0x18]
0018: ldr	x9, [x9, #0x38]
001c: cbz	x9, 0x2738 <_qjs_bc_exit_qjs_bc_cached_get_field_2__236+0x10>
0020: ldur	x11, [x27, #-0x8]
0024: cbz	x11, 0x27f0 <_qjs_bc_exit_qjs_bc_cached_get_field_10__239+0x8>
0028: ldr	w12, [x11]
002c: cmp	w10, w12
0030: b.hs	0x2738 <_qjs_bc_exit_qjs_bc_cached_get_field_2__236+0x10>
0034: mov	w10, w10
0038: add	x10, x11, x10, lsl #6
003c: mov	x0, x10
0040: ldr	x11, [x0, #0x28]!
0044: cmp	x9, x11
0048: b.ne	0x2588 <_qjs_bc_cached_get_field+0x64>
004c: ldrb	w11, [x10, #0x3a]
0050: cbz	w11, 0x2660 <_qjs_bc_exit_qjs_bc_cached_get_field_11__232+0x8>
0054: ldrh	w11, [x4, #0x12]
0058: ldrh	w12, [x10, #0x38]
005c: cmp	w11, w12
0060: b.eq	0x26a4 <_qjs_bc_exit_qjs_bc_cached_get_field_3__233+0x10>
0064: ldrb	w11, [x10, #0x22]
0068: cmp	w11, #0x2
006c: b.ne	0x26b8 <_qjs_bc_exit_qjs_bc_cached_get_field_4__234+0x8>
0070: ldrb	w11, [x10, #0x23]
0074: cmp	x11, #0x2
0078: b.lo	0x27f0 <_qjs_bc_exit_qjs_bc_cached_get_field_10__239+0x8>
007c: ldr	x12, [x10, #0x48]
0080: sub	x10, x11, #0x1
0084: add	x0, x12, #0x20
0088: add	x11, x12, #0x32
008c: b	0x25c4 <_qjs_bc_cached_get_field+0xa0>
0090: add	x0, x0, #0x20
0094: add	x11, x11, #0x20
0098: subs	x10, x10, #0x1
009c: b.eq	0x27f0 <_qjs_bc_exit_qjs_bc_cached_get_field_10__239+0x8>
00a0: ldur	x12, [x11, #-0x12]
00a4: cmp	x9, x12
00a8: b.ne	0x25b4 <_qjs_bc_cached_get_field+0x90>
00ac: ldrb	w12, [x11]
00b0: cbz	w12, 0x25fc <_qjs_bc_exit_qjs_bc_cached_get_field_13__230+0x8>
00b4: ldrh	w12, [x4, #0x12]
00b8: ldurh	w13, [x11, #-0x2]
00bc: cmp	w12, w13
00c0: b.ne	0x25b4 <_qjs_bc_cached_get_field+0x90>
00c4: mov	w1, w8
00c8: mov	x8, #-0x1               ; =-1
00cc: stp	x4, x8, [x21, #-0x10]
00d0: b	0x25f4 <_qjs_bc_exit_qjs_bc_cached_get_field_13__230>
00d4: brk	#0x1
00d8: ldr	x8, [x4, #0x20]
00dc: ldur	w9, [x11, #-0x6]
00e0: add	x8, x8, x9, lsl #4
00e4: ldp	x0, x1, [x8]
00e8: tbnz	x1, #0x3f, 0x2634 <_qjs_bc_exit_qjs_bc_cached_get_field_12__231+0x10>
00ec: ldur	w8, [x4, #-0x4]
00f0: sub	w8, w8, #0x1
00f4: stur	w8, [x4, #-0x4]
00f8: cmp	w8, #0x0
00fc: b.le	0x2654 <_qjs_bc_exit_qjs_bc_cached_get_field_12__231+0x30>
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
012c: b.gt	0x2624 <_qjs_bc_exit_qjs_bc_cached_get_field_12__231>
0130: mov	x5, #-0x1               ; =-1
0134: b	0x2658 <_qjs_bc_exit_qjs_bc_cached_get_field_11__232>
0138: brk	#0x1
013c: ldr	x8, [x4, #0x20]
0140: ldr	w9, [x10, #0x34]
0144: add	x8, x8, x9, lsl #4
0148: ldp	x0, x1, [x8]
014c: tbz	x1, #0x3f, 0x2680 <_qjs_bc_exit_qjs_bc_cached_get_field_11__232+0x28>
0150: ldur	w8, [x0, #-0x4]
0154: add	w8, w8, #0x1
0158: stur	w8, [x0, #-0x4]
015c: ldur	w8, [x4, #-0x4]
0160: sub	w8, w8, #0x1
0164: stur	w8, [x4, #-0x4]
0168: cmp	w8, #0x0
016c: b.le	0x2724 <_qjs_bc_exit_qjs_bc_cached_get_field_7__235+0x8>
0170: ldrb	w9, [x20], #0x1
0174: ldr	x9, [x23, w9, uxtw #3]
0178: br	x9
017c: brk	#0x1
0180: mov	w1, w8
0184: mov	x8, #-0x1               ; =-1
0188: stp	x4, x8, [x21, #-0x10]
018c: b	0x26b0 <_qjs_bc_exit_qjs_bc_cached_get_field_4__234>
0190: brk	#0x1
0194: cmp	w11, #0x3
0198: b.ne	0x2730 <_qjs_bc_exit_qjs_bc_cached_get_field_2__236+0x8>
019c: ldr	x11, [x24, #0x5a8]
01a0: cbz	x11, 0x2738 <_qjs_bc_exit_qjs_bc_cached_get_field_2__236+0x10>
01a4: ldrh	w10, [x4, #0x12]
01a8: lsr	x12, x9, #32
01ac: eor	w12, w12, w9
01b0: eor	w12, w12, w10, lsl #5
01b4: eor	w12, w12, w8
01b8: ubfiz	x13, x12, #5, #10
01bc: add	x0, x11, x13
01c0: ldr	x13, [x0]
01c4: cmp	x9, x13
01c8: b.ne	0x278c <_qjs_bc_exit_qjs_bc_cached_get_field_6__238+0x10>
01cc: ldr	w13, [x0, #0x8]
01d0: cmp	w13, w8
01d4: b.ne	0x278c <_qjs_bc_exit_qjs_bc_cached_get_field_6__238+0x10>
01d8: ldrb	w13, [x0, #0x12]
01dc: cbz	w13, 0x2748 <_qjs_bc_exit_qjs_bc_cached_get_field_0__237+0x8>
01e0: ldrh	w13, [x0, #0x10]
01e4: cmp	w10, w13
01e8: b.ne	0x278c <_qjs_bc_exit_qjs_bc_cached_get_field_6__238+0x10>
01ec: mov	w1, w8
01f0: mov	x8, #-0x1               ; =-1
01f4: stp	x4, x8, [x21, #-0x10]
01f8: b	0x271c <_qjs_bc_exit_qjs_bc_cached_get_field_7__235>
01fc: brk	#0x1
0200: mov	x5, #-0x1               ; =-1
0204: b	0x2728 <_qjs_bc_exit_qjs_bc_cached_get_field_2__236>
0208: brk	#0x1
020c: cmp	w11, #0x4
0210: b.ne	0x27f0 <_qjs_bc_exit_qjs_bc_cached_get_field_10__239+0x8>
0214: mov	w2, w8
0218: mov	x0, x4
021c: b	0x2740 <_qjs_bc_exit_qjs_bc_cached_get_field_0__237>
0220: brk	#0x1
0224: ldr	x8, [x4, #0x20]
0228: ldr	w9, [x0, #0xc]
022c: add	x8, x8, x9, lsl #4
0230: ldp	x0, x1, [x8]
0234: tbz	x1, #0x3f, 0x2768 <_qjs_bc_exit_qjs_bc_cached_get_field_0__237+0x28>
0238: ldur	w8, [x0, #-0x4]
023c: add	w8, w8, #0x1
0240: stur	w8, [x0, #-0x4]
0244: ldur	w8, [x4, #-0x4]
0248: sub	w8, w8, #0x1
024c: stur	w8, [x4, #-0x4]
0250: cmp	w8, #0x0
0254: b.le	0x2808 <_qjs_bc_exit_qjs_bc_cached_get_field_1__240+0x8>
0258: ldrb	w9, [x20], #0x1
025c: ldr	x9, [x23, w9, uxtw #3]
0260: br	x9
0264: brk	#0x1
0268: lsl	w13, w8, #3
026c: eor	w13, w13, w12, lsr #10
0270: eor	w12, w13, w12
0274: ubfiz	w12, w12, #5, #9
0278: add	x11, x11, x12
027c: add	x0, x11, #0x10, lsl #12 ; =0x10000
0280: ldr	x12, [x0]
0284: cmp	x9, x12
0288: b.ne	0x27f0 <_qjs_bc_exit_qjs_bc_cached_get_field_10__239+0x8>
028c: add	x9, x11, #0x10, lsl #12 ; =0x10000
0290: ldr	w9, [x9, #0x8]
0294: cmp	w9, w8
0298: b.ne	0x27f0 <_qjs_bc_exit_qjs_bc_cached_get_field_10__239+0x8>
029c: add	x9, x11, #0x10, lsl #12 ; =0x10000
02a0: ldrb	w9, [x9, #0x12]
02a4: cbz	w9, 0x2814 <_qjs_bc_exit_qjs_bc_cached_get_field_5__241+0x8>
02a8: add	x9, x11, #0x10, lsl #12 ; =0x10000
02ac: ldrh	w9, [x9, #0x10]
02b0: cmp	w10, w9
02b4: b.ne	0x27f0 <_qjs_bc_exit_qjs_bc_cached_get_field_10__239+0x8>
02b8: mov	w1, w8
02bc: mov	x8, #-0x1               ; =-1
02c0: stp	x4, x8, [x21, #-0x10]
02c4: b	0x27e8 <_qjs_bc_exit_qjs_bc_cached_get_field_10__239>
02c8: brk	#0x1
02cc: mov	w1, w8
02d0: mov	x8, #-0x1               ; =-1
02d4: stp	x4, x8, [x21, #-0x10]
02d8: mov	w2, #0x9                ; =9
02dc: b	0x2800 <_qjs_bc_exit_qjs_bc_cached_get_field_1__240>
02e0: brk	#0x1
02e4: mov	x5, #-0x1               ; =-1
02e8: b	0x280c <_qjs_bc_exit_qjs_bc_cached_get_field_5__241>
02ec: brk	#0x1
02f0: ldr	x8, [x4, #0x20]
02f4: add	x9, x11, #0x10, lsl #12 ; =0x10000
02f8: ldr	w9, [x9, #0xc]
02fc: add	x8, x8, x9, lsl #4
0300: ldp	x0, x1, [x8]
0304: tbz	x1, #0x3f, 0x2838 <_qjs_bc_exit_qjs_bc_cached_get_field_5__241+0x2c>
0308: ldur	w8, [x0, #-0x4]
030c: add	w8, w8, #0x1
0310: stur	w8, [x0, #-0x4]
0314: ldur	w8, [x4, #-0x4]
0318: sub	w8, w8, #0x1
031c: stur	w8, [x4, #-0x4]
0320: cmp	w8, #0x0
0324: b.le	0x285c <_qjs_bc_exit_qjs_bc_cached_get_field_9__242+0x10>
0328: ldrb	w9, [x20], #0x1
032c: ldr	x9, [x23, w9, uxtw #3]
0330: br	x9
0334: brk	#0x1
0338: mov	x5, #-0x1               ; =-1
033c: b	0x2860 <_qjs_bc_exit_qjs_bc_cached_get_field_8__243>
0340: brk	#0x1
