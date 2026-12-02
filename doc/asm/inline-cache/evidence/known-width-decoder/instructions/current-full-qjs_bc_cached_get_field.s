0000: mov	x4, x0
0004: ldr	w8, [x20], #0x4
0008: ldr	w10, [x20], #0x4
000c: cmn	x1, #0x1
0010: b.ne	0x2770 <_qjs_bc_exit_qjs_bc_cached_get_field_2__236+0x10>
0014: ldr	x9, [x4, #0x18]
0018: ldr	x9, [x9, #0x38]
001c: cbz	x9, 0x2770 <_qjs_bc_exit_qjs_bc_cached_get_field_2__236+0x10>
0020: ldur	x11, [x27, #-0x8]
0024: cbz	x11, 0x285c <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
0028: ldr	w12, [x11]
002c: cmp	w12, w10
0030: b.ls	0x2770 <_qjs_bc_exit_qjs_bc_cached_get_field_2__236+0x10>
0034: add	x10, x11, x10, lsl #6
0038: mov	x0, x10
003c: ldr	x11, [x0, #0x28]!
0040: cmp	x9, x11
0044: b.ne	0x2594 <_qjs_bc_cached_get_field+0x64>
0048: ldrh	w11, [x4, #0x12]
004c: ldr	w12, [x10, #0x3c]
0050: cmp	w12, w11
0054: b.eq	0x2670 <_qjs_bc_exit_qjs_bc_cached_get_field_11__232+0x8>
0058: ldrh	w12, [x10, #0x38]
005c: cmp	w11, w12
0060: b.eq	0x26b4 <_qjs_bc_exit_qjs_bc_cached_get_field_3__233+0x10>
0064: ldrb	w11, [x10, #0x22]
0068: cmp	w11, #0x2
006c: b.ne	0x26c8 <_qjs_bc_exit_qjs_bc_cached_get_field_4__234+0x8>
0070: ldrb	w11, [x10, #0x23]
0074: cmp	x11, #0x2
0078: b.lo	0x285c <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
007c: ldr	x12, [x10, #0x48]
0080: sub	x10, x11, #0x1
0084: add	x0, x12, #0x20
0088: add	x11, x12, #0x34
008c: b	0x25d0 <_qjs_bc_cached_get_field+0xa0>
0090: add	x0, x0, #0x20
0094: add	x11, x11, #0x20
0098: subs	x10, x10, #0x1
009c: b.eq	0x285c <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
00a0: ldur	x12, [x11, #-0x14]
00a4: cmp	x9, x12
00a8: b.ne	0x25c0 <_qjs_bc_cached_get_field+0x90>
00ac: ldrh	w12, [x4, #0x12]
00b0: ldr	w13, [x11]
00b4: cmp	w13, w12
00b8: b.eq	0x260c <_qjs_bc_exit_qjs_bc_cached_get_field_13__230+0x8>
00bc: ldurh	w13, [x11, #-0x4]
00c0: cmp	w12, w13
00c4: b.ne	0x25c0 <_qjs_bc_cached_get_field+0x90>
00c8: mov	w1, w8
00cc: mov	x8, #-0x1               ; =-1
00d0: stp	x4, x8, [x21, #-0x10]
00d4: b	0x2604 <_qjs_bc_exit_qjs_bc_cached_get_field_13__230>
00d8: brk	#0x1
00dc: ldr	x8, [x4, #0x20]
00e0: ldur	w9, [x11, #-0x8]
00e4: add	x8, x8, x9, lsl #4
00e8: ldp	x0, x1, [x8]
00ec: tbnz	x1, #0x3f, 0x2644 <_qjs_bc_exit_qjs_bc_cached_get_field_12__231+0x10>
00f0: ldur	w8, [x4, #-0x4]
00f4: sub	w8, w8, #0x1
00f8: stur	w8, [x4, #-0x4]
00fc: cmp	w8, #0x0
0100: b.le	0x2664 <_qjs_bc_exit_qjs_bc_cached_get_field_12__231+0x30>
0104: ldrb	w9, [x20], #0x1
0108: ldr	x9, [x23, w9, uxtw #3]
010c: br	x9
0110: brk	#0x1
0114: ldur	w8, [x0, #-0x4]
0118: add	w8, w8, #0x1
011c: stur	w8, [x0, #-0x4]
0120: ldur	w8, [x4, #-0x4]
0124: sub	w8, w8, #0x1
0128: stur	w8, [x4, #-0x4]
012c: cmp	w8, #0x0
0130: b.gt	0x2634 <_qjs_bc_exit_qjs_bc_cached_get_field_12__231>
0134: mov	x5, #-0x1               ; =-1
0138: b	0x2668 <_qjs_bc_exit_qjs_bc_cached_get_field_11__232>
013c: brk	#0x1
0140: ldr	x8, [x4, #0x20]
0144: ldr	w9, [x10, #0x34]
0148: add	x8, x8, x9, lsl #4
014c: ldp	x0, x1, [x8]
0150: tbz	x1, #0x3f, 0x2690 <_qjs_bc_exit_qjs_bc_cached_get_field_11__232+0x28>
0154: ldur	w8, [x0, #-0x4]
0158: add	w8, w8, #0x1
015c: stur	w8, [x0, #-0x4]
0160: ldur	w8, [x4, #-0x4]
0164: sub	w8, w8, #0x1
0168: stur	w8, [x4, #-0x4]
016c: cmp	w8, #0x0
0170: b.le	0x275c <_qjs_bc_exit_qjs_bc_cached_get_field_6__235+0x10>
0174: ldrb	w9, [x20], #0x1
0178: ldr	x9, [x23, w9, uxtw #3]
017c: br	x9
0180: brk	#0x1
0184: mov	w1, w8
0188: mov	x8, #-0x1               ; =-1
018c: stp	x4, x8, [x21, #-0x10]
0190: b	0x26c0 <_qjs_bc_exit_qjs_bc_cached_get_field_4__234>
0194: brk	#0x1
0198: cmp	w11, #0x3
019c: b.ne	0x2768 <_qjs_bc_exit_qjs_bc_cached_get_field_2__236+0x8>
01a0: ldr	x11, [x24, #0x5a8]
01a4: cbz	x11, 0x2770 <_qjs_bc_exit_qjs_bc_cached_get_field_2__236+0x10>
01a8: ldrh	w10, [x4, #0x12]
01ac: lsr	x12, x9, #32
01b0: eor	w12, w12, w9
01b4: eor	w12, w12, w10, lsl #5
01b8: eor	w12, w12, w8
01bc: ubfiz	x13, x12, #5, #10
01c0: add	x0, x11, x13
01c4: ldr	x13, [x0]
01c8: cmp	x9, x13
01cc: b.ne	0x27ac <_qjs_bc_exit_qjs_bc_cached_get_field_5__239+0x8>
01d0: ldr	w13, [x0, #0x8]
01d4: cmp	w13, w8
01d8: b.ne	0x27ac <_qjs_bc_exit_qjs_bc_cached_get_field_5__239+0x8>
01dc: ldr	w13, [x0, #0x14]
01e0: cmp	w13, w10
01e4: b.ne	0x2780 <_qjs_bc_exit_qjs_bc_cached_get_field_0__237+0x8>
01e8: ldr	x8, [x4, #0x20]
01ec: ldr	w9, [x0, #0xc]
01f0: add	x8, x8, x9, lsl #4
01f4: ldp	x0, x1, [x8]
01f8: tbz	x1, #0x3f, 0x2738 <_qjs_bc_exit_qjs_bc_cached_get_field_4__234+0x78>
01fc: ldur	w8, [x0, #-0x4]
0200: add	w8, w8, #0x1
0204: stur	w8, [x0, #-0x4]
0208: ldur	w8, [x4, #-0x4]
020c: sub	w8, w8, #0x1
0210: stur	w8, [x4, #-0x4]
0214: cmp	w8, #0x0
0218: b.le	0x27a0 <_qjs_bc_exit_qjs_bc_cached_get_field_7__238+0x8>
021c: ldrb	w9, [x20], #0x1
0220: ldr	x9, [x23, w9, uxtw #3]
0224: br	x9
0228: brk	#0x1
022c: mov	x5, #-0x1               ; =-1
0230: b	0x2760 <_qjs_bc_exit_qjs_bc_cached_get_field_2__236>
0234: brk	#0x1
0238: cmp	w11, #0x4
023c: b.ne	0x285c <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
0240: mov	w2, w8
0244: mov	x0, x4
0248: b	0x2778 <_qjs_bc_exit_qjs_bc_cached_get_field_0__237>
024c: brk	#0x1
0250: ldrh	w13, [x0, #0x10]
0254: cmp	w10, w13
0258: b.ne	0x27ac <_qjs_bc_exit_qjs_bc_cached_get_field_5__239+0x8>
025c: mov	w1, w8
0260: mov	x8, #-0x1               ; =-1
0264: stp	x4, x8, [x21, #-0x10]
0268: b	0x2798 <_qjs_bc_exit_qjs_bc_cached_get_field_7__238>
026c: brk	#0x1
0270: mov	x5, #-0x1               ; =-1
0274: b	0x27a4 <_qjs_bc_exit_qjs_bc_cached_get_field_5__239>
0278: brk	#0x1
027c: lsl	w13, w8, #3
0280: eor	w13, w13, w12, lsr #10
0284: eor	w12, w13, w12
0288: ubfiz	w12, w12, #5, #9
028c: add	x11, x11, x12
0290: add	x0, x11, #0x10, lsl #12 ; =0x10000
0294: ldr	x12, [x0]
0298: cmp	x9, x12
029c: b.ne	0x285c <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
02a0: add	x9, x11, #0x10, lsl #12 ; =0x10000
02a4: ldr	w9, [x9, #0x8]
02a8: cmp	w9, w8
02ac: b.ne	0x285c <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
02b0: add	x9, x11, #0x10, lsl #12 ; =0x10000
02b4: ldr	w9, [x9, #0x14]
02b8: cmp	w9, w10
02bc: b.ne	0x2838 <_qjs_bc_exit_qjs_bc_cached_get_field_9__240+0x10>
02c0: ldr	x8, [x4, #0x20]
02c4: add	x9, x11, #0x10, lsl #12 ; =0x10000
02c8: ldr	w9, [x9, #0xc]
02cc: add	x8, x8, x9, lsl #4
02d0: ldp	x0, x1, [x8]
02d4: tbz	x1, #0x3f, 0x2814 <_qjs_bc_exit_qjs_bc_cached_get_field_5__239+0x70>
02d8: ldur	w8, [x0, #-0x4]
02dc: add	w8, w8, #0x1
02e0: stur	w8, [x0, #-0x4]
02e4: ldur	w8, [x4, #-0x4]
02e8: sub	w8, w8, #0x1
02ec: stur	w8, [x4, #-0x4]
02f0: cmp	w8, #0x0
02f4: b.le	0x2874 <_qjs_bc_exit_qjs_bc_cached_get_field_1__242+0x8>
02f8: ldrb	w9, [x20], #0x1
02fc: ldr	x9, [x23, w9, uxtw #3]
0300: br	x9
0304: brk	#0x1
0308: add	x9, x11, #0x10, lsl #12 ; =0x10000
030c: ldrh	w9, [x9, #0x10]
0310: cmp	w10, w9
0314: b.ne	0x285c <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
0318: mov	w1, w8
031c: mov	x8, #-0x1               ; =-1
0320: stp	x4, x8, [x21, #-0x10]
0324: b	0x2854 <_qjs_bc_exit_qjs_bc_cached_get_field_10__241>
0328: brk	#0x1
032c: mov	w1, w8
0330: mov	x8, #-0x1               ; =-1
0334: stp	x4, x8, [x21, #-0x10]
0338: mov	w2, #0x9                ; =9
033c: b	0x286c <_qjs_bc_exit_qjs_bc_cached_get_field_1__242>
0340: brk	#0x1
0344: mov	x5, #-0x1               ; =-1
0348: b	0x2878 <_qjs_bc_exit_qjs_bc_cached_get_field_8__243>
034c: brk	#0x1
