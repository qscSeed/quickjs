0000: mov	x4, x0
0004: ldr	w8, [x20], #0x4
0008: ldr	w10, [x20], #0x4
000c: cmn	x1, #0x1
0010: b.ne	0x2778 <_qjs_bc_exit_qjs_bc_cached_get_field_2__236+0x10>
0014: ldr	x9, [x4, #0x18]
0018: ldr	x9, [x9, #0x38]
001c: cbz	x9, 0x2778 <_qjs_bc_exit_qjs_bc_cached_get_field_2__236+0x10>
0020: ldur	x11, [x27, #-0x8]
0024: cbz	x11, 0x2864 <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
0028: ldr	w12, [x11]
002c: cmp	w10, w12
0030: b.hs	0x2778 <_qjs_bc_exit_qjs_bc_cached_get_field_2__236+0x10>
0034: mov	w10, w10
0038: add	x10, x11, x10, lsl #6
003c: mov	x0, x10
0040: ldr	x11, [x0, #0x28]!
0044: cmp	x9, x11
0048: b.ne	0x259c <_qjs_bc_cached_get_field+0x68>
004c: ldrh	w11, [x4, #0x12]
0050: ldr	w12, [x10, #0x3c]
0054: cmp	w12, w11
0058: b.eq	0x2678 <_qjs_bc_exit_qjs_bc_cached_get_field_11__232+0x8>
005c: ldrh	w12, [x10, #0x38]
0060: cmp	w11, w12
0064: b.eq	0x26bc <_qjs_bc_exit_qjs_bc_cached_get_field_3__233+0x10>
0068: ldrb	w11, [x10, #0x22]
006c: cmp	w11, #0x2
0070: b.ne	0x26d0 <_qjs_bc_exit_qjs_bc_cached_get_field_4__234+0x8>
0074: ldrb	w11, [x10, #0x23]
0078: cmp	x11, #0x2
007c: b.lo	0x2864 <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
0080: ldr	x12, [x10, #0x48]
0084: sub	x10, x11, #0x1
0088: add	x0, x12, #0x20
008c: add	x11, x12, #0x34
0090: b	0x25d8 <_qjs_bc_cached_get_field+0xa4>
0094: add	x0, x0, #0x20
0098: add	x11, x11, #0x20
009c: subs	x10, x10, #0x1
00a0: b.eq	0x2864 <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
00a4: ldur	x12, [x11, #-0x14]
00a8: cmp	x9, x12
00ac: b.ne	0x25c8 <_qjs_bc_cached_get_field+0x94>
00b0: ldrh	w12, [x4, #0x12]
00b4: ldr	w13, [x11]
00b8: cmp	w13, w12
00bc: b.eq	0x2614 <_qjs_bc_exit_qjs_bc_cached_get_field_13__230+0x8>
00c0: ldurh	w13, [x11, #-0x4]
00c4: cmp	w12, w13
00c8: b.ne	0x25c8 <_qjs_bc_cached_get_field+0x94>
00cc: mov	w1, w8
00d0: mov	x8, #-0x1               ; =-1
00d4: stp	x4, x8, [x21, #-0x10]
00d8: b	0x260c <_qjs_bc_exit_qjs_bc_cached_get_field_13__230>
00dc: brk	#0x1
00e0: ldr	x8, [x4, #0x20]
00e4: ldur	w9, [x11, #-0x8]
00e8: add	x8, x8, x9, lsl #4
00ec: ldp	x0, x1, [x8]
00f0: tbnz	x1, #0x3f, 0x264c <_qjs_bc_exit_qjs_bc_cached_get_field_12__231+0x10>
00f4: ldur	w8, [x4, #-0x4]
00f8: sub	w8, w8, #0x1
00fc: stur	w8, [x4, #-0x4]
0100: cmp	w8, #0x0
0104: b.le	0x266c <_qjs_bc_exit_qjs_bc_cached_get_field_12__231+0x30>
0108: ldrb	w9, [x20], #0x1
010c: ldr	x9, [x23, w9, uxtw #3]
0110: br	x9
0114: brk	#0x1
0118: ldur	w8, [x0, #-0x4]
011c: add	w8, w8, #0x1
0120: stur	w8, [x0, #-0x4]
0124: ldur	w8, [x4, #-0x4]
0128: sub	w8, w8, #0x1
012c: stur	w8, [x4, #-0x4]
0130: cmp	w8, #0x0
0134: b.gt	0x263c <_qjs_bc_exit_qjs_bc_cached_get_field_12__231>
0138: mov	x5, #-0x1               ; =-1
013c: b	0x2670 <_qjs_bc_exit_qjs_bc_cached_get_field_11__232>
0140: brk	#0x1
0144: ldr	x8, [x4, #0x20]
0148: ldr	w9, [x10, #0x34]
014c: add	x8, x8, x9, lsl #4
0150: ldp	x0, x1, [x8]
0154: tbz	x1, #0x3f, 0x2698 <_qjs_bc_exit_qjs_bc_cached_get_field_11__232+0x28>
0158: ldur	w8, [x0, #-0x4]
015c: add	w8, w8, #0x1
0160: stur	w8, [x0, #-0x4]
0164: ldur	w8, [x4, #-0x4]
0168: sub	w8, w8, #0x1
016c: stur	w8, [x4, #-0x4]
0170: cmp	w8, #0x0
0174: b.le	0x2764 <_qjs_bc_exit_qjs_bc_cached_get_field_6__235+0x10>
0178: ldrb	w9, [x20], #0x1
017c: ldr	x9, [x23, w9, uxtw #3]
0180: br	x9
0184: brk	#0x1
0188: mov	w1, w8
018c: mov	x8, #-0x1               ; =-1
0190: stp	x4, x8, [x21, #-0x10]
0194: b	0x26c8 <_qjs_bc_exit_qjs_bc_cached_get_field_4__234>
0198: brk	#0x1
019c: cmp	w11, #0x3
01a0: b.ne	0x2770 <_qjs_bc_exit_qjs_bc_cached_get_field_2__236+0x8>
01a4: ldr	x11, [x24, #0x5a8]
01a8: cbz	x11, 0x2778 <_qjs_bc_exit_qjs_bc_cached_get_field_2__236+0x10>
01ac: ldrh	w10, [x4, #0x12]
01b0: lsr	x12, x9, #32
01b4: eor	w12, w12, w9
01b8: eor	w12, w12, w10, lsl #5
01bc: eor	w12, w12, w8
01c0: ubfiz	x13, x12, #5, #10
01c4: add	x0, x11, x13
01c8: ldr	x13, [x0]
01cc: cmp	x9, x13
01d0: b.ne	0x27b4 <_qjs_bc_exit_qjs_bc_cached_get_field_5__239+0x8>
01d4: ldr	w13, [x0, #0x8]
01d8: cmp	w13, w8
01dc: b.ne	0x27b4 <_qjs_bc_exit_qjs_bc_cached_get_field_5__239+0x8>
01e0: ldr	w13, [x0, #0x14]
01e4: cmp	w13, w10
01e8: b.ne	0x2788 <_qjs_bc_exit_qjs_bc_cached_get_field_0__237+0x8>
01ec: ldr	x8, [x4, #0x20]
01f0: ldr	w9, [x0, #0xc]
01f4: add	x8, x8, x9, lsl #4
01f8: ldp	x0, x1, [x8]
01fc: tbz	x1, #0x3f, 0x2740 <_qjs_bc_exit_qjs_bc_cached_get_field_4__234+0x78>
0200: ldur	w8, [x0, #-0x4]
0204: add	w8, w8, #0x1
0208: stur	w8, [x0, #-0x4]
020c: ldur	w8, [x4, #-0x4]
0210: sub	w8, w8, #0x1
0214: stur	w8, [x4, #-0x4]
0218: cmp	w8, #0x0
021c: b.le	0x27a8 <_qjs_bc_exit_qjs_bc_cached_get_field_7__238+0x8>
0220: ldrb	w9, [x20], #0x1
0224: ldr	x9, [x23, w9, uxtw #3]
0228: br	x9
022c: brk	#0x1
0230: mov	x5, #-0x1               ; =-1
0234: b	0x2768 <_qjs_bc_exit_qjs_bc_cached_get_field_2__236>
0238: brk	#0x1
023c: cmp	w11, #0x4
0240: b.ne	0x2864 <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
0244: mov	w2, w8
0248: mov	x0, x4
024c: b	0x2780 <_qjs_bc_exit_qjs_bc_cached_get_field_0__237>
0250: brk	#0x1
0254: ldrh	w13, [x0, #0x10]
0258: cmp	w10, w13
025c: b.ne	0x27b4 <_qjs_bc_exit_qjs_bc_cached_get_field_5__239+0x8>
0260: mov	w1, w8
0264: mov	x8, #-0x1               ; =-1
0268: stp	x4, x8, [x21, #-0x10]
026c: b	0x27a0 <_qjs_bc_exit_qjs_bc_cached_get_field_7__238>
0270: brk	#0x1
0274: mov	x5, #-0x1               ; =-1
0278: b	0x27ac <_qjs_bc_exit_qjs_bc_cached_get_field_5__239>
027c: brk	#0x1
0280: lsl	w13, w8, #3
0284: eor	w13, w13, w12, lsr #10
0288: eor	w12, w13, w12
028c: ubfiz	w12, w12, #5, #9
0290: add	x11, x11, x12
0294: add	x0, x11, #0x10, lsl #12 ; =0x10000
0298: ldr	x12, [x0]
029c: cmp	x9, x12
02a0: b.ne	0x2864 <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
02a4: add	x9, x11, #0x10, lsl #12 ; =0x10000
02a8: ldr	w9, [x9, #0x8]
02ac: cmp	w9, w8
02b0: b.ne	0x2864 <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
02b4: add	x9, x11, #0x10, lsl #12 ; =0x10000
02b8: ldr	w9, [x9, #0x14]
02bc: cmp	w9, w10
02c0: b.ne	0x2840 <_qjs_bc_exit_qjs_bc_cached_get_field_9__240+0x10>
02c4: ldr	x8, [x4, #0x20]
02c8: add	x9, x11, #0x10, lsl #12 ; =0x10000
02cc: ldr	w9, [x9, #0xc]
02d0: add	x8, x8, x9, lsl #4
02d4: ldp	x0, x1, [x8]
02d8: tbz	x1, #0x3f, 0x281c <_qjs_bc_exit_qjs_bc_cached_get_field_5__239+0x70>
02dc: ldur	w8, [x0, #-0x4]
02e0: add	w8, w8, #0x1
02e4: stur	w8, [x0, #-0x4]
02e8: ldur	w8, [x4, #-0x4]
02ec: sub	w8, w8, #0x1
02f0: stur	w8, [x4, #-0x4]
02f4: cmp	w8, #0x0
02f8: b.le	0x287c <_qjs_bc_exit_qjs_bc_cached_get_field_1__242+0x8>
02fc: ldrb	w9, [x20], #0x1
0300: ldr	x9, [x23, w9, uxtw #3]
0304: br	x9
0308: brk	#0x1
030c: add	x9, x11, #0x10, lsl #12 ; =0x10000
0310: ldrh	w9, [x9, #0x10]
0314: cmp	w10, w9
0318: b.ne	0x2864 <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
031c: mov	w1, w8
0320: mov	x8, #-0x1               ; =-1
0324: stp	x4, x8, [x21, #-0x10]
0328: b	0x285c <_qjs_bc_exit_qjs_bc_cached_get_field_10__241>
032c: brk	#0x1
0330: mov	w1, w8
0334: mov	x8, #-0x1               ; =-1
0338: stp	x4, x8, [x21, #-0x10]
033c: mov	w2, #0x9                ; =9
0340: b	0x2874 <_qjs_bc_exit_qjs_bc_cached_get_field_1__242>
0344: brk	#0x1
0348: mov	x5, #-0x1               ; =-1
034c: b	0x2880 <_qjs_bc_exit_qjs_bc_cached_get_field_8__243>
0350: brk	#0x1
