0000: mov	x8, x1
0004: mov	x4, x0
0008: ldr	w1, [x20], #0x4
000c: ldr	w10, [x20], #0x4
0010: cmn	x8, #0x1
0014: b.ne	0x2758 <_qjs_bc_exit_qjs_bc_cached_get_field_2__236+0x10>
0018: ldr	x9, [x4, #0x18]
001c: ldr	x9, [x9, #0x38]
0020: cbz	x9, 0x2758 <_qjs_bc_exit_qjs_bc_cached_get_field_2__236+0x10>
0024: ldur	x11, [x27, #-0x8]
0028: cbz	x11, 0x2840 <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
002c: ldr	w12, [x11]
0030: cmp	w12, w10
0034: b.ls	0x2758 <_qjs_bc_exit_qjs_bc_cached_get_field_2__236+0x10>
0038: add	x10, x11, x10, lsl #6
003c: mov	x0, x10
0040: ldr	x11, [x0, #0x28]!
0044: cmp	x9, x11
0048: b.ne	0x2584 <_qjs_bc_cached_get_field+0x68>
004c: ldrh	w11, [x4, #0x12]
0050: ldr	w12, [x10, #0x3c]
0054: cmp	w12, w11
0058: b.eq	0x265c <_qjs_bc_exit_qjs_bc_cached_get_field_11__232+0x8>
005c: ldrh	w12, [x10, #0x38]
0060: cmp	w11, w12
0064: b.eq	0x26a0 <_qjs_bc_exit_qjs_bc_cached_get_field_3__233+0x10>
0068: ldrb	w11, [x10, #0x22]
006c: cmp	w11, #0x2
0070: b.ne	0x26b0 <_qjs_bc_exit_qjs_bc_cached_get_field_4__234+0x8>
0074: ldrb	w8, [x10, #0x23]
0078: cmp	x8, #0x2
007c: b.lo	0x2840 <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
0080: ldr	x10, [x10, #0x48]
0084: sub	x8, x8, #0x1
0088: add	x0, x10, #0x20
008c: add	x10, x10, #0x34
0090: b	0x25c0 <_qjs_bc_cached_get_field+0xa4>
0094: add	x0, x0, #0x20
0098: add	x10, x10, #0x20
009c: subs	x8, x8, #0x1
00a0: b.eq	0x2840 <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
00a4: ldur	x11, [x10, #-0x14]
00a8: cmp	x9, x11
00ac: b.ne	0x25b0 <_qjs_bc_cached_get_field+0x94>
00b0: ldrh	w11, [x4, #0x12]
00b4: ldr	w12, [x10]
00b8: cmp	w12, w11
00bc: b.eq	0x25f8 <_qjs_bc_exit_qjs_bc_cached_get_field_13__230+0x8>
00c0: ldurh	w12, [x10, #-0x4]
00c4: cmp	w11, w12
00c8: b.ne	0x25b0 <_qjs_bc_cached_get_field+0x94>
00cc: mov	x8, #-0x1               ; =-1
00d0: stp	x4, x8, [x21, #-0x10]
00d4: b	0x25f0 <_qjs_bc_exit_qjs_bc_cached_get_field_13__230>
00d8: brk	#0x1
00dc: ldr	x8, [x4, #0x20]
00e0: ldur	w9, [x10, #-0x8]
00e4: add	x8, x8, x9, lsl #4
00e8: ldp	x0, x1, [x8]
00ec: tbnz	x1, #0x3f, 0x2630 <_qjs_bc_exit_qjs_bc_cached_get_field_12__231+0x10>
00f0: ldur	w8, [x4, #-0x4]
00f4: sub	w8, w8, #0x1
00f8: stur	w8, [x4, #-0x4]
00fc: cmp	w8, #0x0
0100: b.le	0x2650 <_qjs_bc_exit_qjs_bc_cached_get_field_12__231+0x30>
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
0130: b.gt	0x2620 <_qjs_bc_exit_qjs_bc_cached_get_field_12__231>
0134: mov	x5, #-0x1               ; =-1
0138: b	0x2654 <_qjs_bc_exit_qjs_bc_cached_get_field_11__232>
013c: brk	#0x1
0140: ldr	x8, [x4, #0x20]
0144: ldr	w9, [x10, #0x34]
0148: add	x8, x8, x9, lsl #4
014c: ldp	x0, x1, [x8]
0150: tbz	x1, #0x3f, 0x267c <_qjs_bc_exit_qjs_bc_cached_get_field_11__232+0x28>
0154: ldur	w8, [x0, #-0x4]
0158: add	w8, w8, #0x1
015c: stur	w8, [x0, #-0x4]
0160: ldur	w8, [x4, #-0x4]
0164: sub	w8, w8, #0x1
0168: stur	w8, [x4, #-0x4]
016c: cmp	w8, #0x0
0170: b.le	0x2744 <_qjs_bc_exit_qjs_bc_cached_get_field_6__235+0x10>
0174: ldrb	w9, [x20], #0x1
0178: ldr	x9, [x23, w9, uxtw #3]
017c: br	x9
0180: brk	#0x1
0184: mov	x8, #-0x1               ; =-1
0188: stp	x4, x8, [x21, #-0x10]
018c: b	0x26a8 <_qjs_bc_exit_qjs_bc_cached_get_field_4__234>
0190: brk	#0x1
0194: cmp	w11, #0x3
0198: b.ne	0x2750 <_qjs_bc_exit_qjs_bc_cached_get_field_2__236+0x8>
019c: ldr	x10, [x24, #0x5a8]
01a0: cbz	x10, 0x2758 <_qjs_bc_exit_qjs_bc_cached_get_field_2__236+0x10>
01a4: ldrh	w8, [x4, #0x12]
01a8: lsr	x11, x9, #32
01ac: eor	w12, w9, w1
01b0: eor	w11, w11, w12
01b4: eor	w11, w11, w8, lsl #5
01b8: ubfiz	x12, x11, #5, #10
01bc: add	x0, x10, x12
01c0: ldr	x12, [x0]
01c4: cmp	x9, x12
01c8: b.ne	0x2794 <_qjs_bc_exit_qjs_bc_cached_get_field_5__239+0x8>
01cc: ldr	w12, [x0, #0x8]
01d0: cmp	w12, w1
01d4: b.ne	0x2794 <_qjs_bc_exit_qjs_bc_cached_get_field_5__239+0x8>
01d8: ldr	w12, [x0, #0x14]
01dc: cmp	w12, w8
01e0: b.ne	0x276c <_qjs_bc_exit_qjs_bc_cached_get_field_0__237+0x8>
01e4: ldr	x8, [x4, #0x20]
01e8: ldr	w9, [x0, #0xc]
01ec: add	x8, x8, x9, lsl #4
01f0: ldp	x0, x1, [x8]
01f4: tbz	x1, #0x3f, 0x2720 <_qjs_bc_exit_qjs_bc_cached_get_field_4__234+0x78>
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
022c: b	0x2748 <_qjs_bc_exit_qjs_bc_cached_get_field_2__236>
0230: brk	#0x1
0234: cmp	w11, #0x4
0238: b.ne	0x2840 <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
023c: mov	x2, x1
0240: mov	x0, x4
0244: mov	x1, x8
0248: b	0x2764 <_qjs_bc_exit_qjs_bc_cached_get_field_0__237>
024c: brk	#0x1
0250: ldrh	w12, [x0, #0x10]
0254: cmp	w8, w12
0258: b.ne	0x2794 <_qjs_bc_exit_qjs_bc_cached_get_field_5__239+0x8>
025c: mov	x8, #-0x1               ; =-1
0260: stp	x4, x8, [x21, #-0x10]
0264: b	0x2780 <_qjs_bc_exit_qjs_bc_cached_get_field_7__238>
0268: brk	#0x1
026c: mov	x5, #-0x1               ; =-1
0270: b	0x278c <_qjs_bc_exit_qjs_bc_cached_get_field_5__239>
0274: brk	#0x1
0278: lsl	w12, w1, #3
027c: eor	w12, w12, w11, lsr #10
0280: eor	w11, w12, w11
0284: ubfiz	w11, w11, #5, #9
0288: add	x10, x10, x11
028c: add	x0, x10, #0x10, lsl #12 ; =0x10000
0290: ldr	x11, [x0]
0294: cmp	x9, x11
0298: b.ne	0x2840 <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
029c: add	x9, x10, #0x10, lsl #12 ; =0x10000
02a0: ldr	w9, [x9, #0x8]
02a4: cmp	w9, w1
02a8: b.ne	0x2840 <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
02ac: add	x9, x10, #0x10, lsl #12 ; =0x10000
02b0: ldr	w9, [x9, #0x14]
02b4: cmp	w9, w8
02b8: b.ne	0x2820 <_qjs_bc_exit_qjs_bc_cached_get_field_9__240+0x10>
02bc: ldr	x8, [x4, #0x20]
02c0: add	x9, x10, #0x10, lsl #12 ; =0x10000
02c4: ldr	w9, [x9, #0xc]
02c8: add	x8, x8, x9, lsl #4
02cc: ldp	x0, x1, [x8]
02d0: tbz	x1, #0x3f, 0x27fc <_qjs_bc_exit_qjs_bc_cached_get_field_5__239+0x70>
02d4: ldur	w8, [x0, #-0x4]
02d8: add	w8, w8, #0x1
02dc: stur	w8, [x0, #-0x4]
02e0: ldur	w8, [x4, #-0x4]
02e4: sub	w8, w8, #0x1
02e8: stur	w8, [x4, #-0x4]
02ec: cmp	w8, #0x0
02f0: b.le	0x2854 <_qjs_bc_exit_qjs_bc_cached_get_field_1__242+0x8>
02f4: ldrb	w9, [x20], #0x1
02f8: ldr	x9, [x23, w9, uxtw #3]
02fc: br	x9
0300: brk	#0x1
0304: add	x9, x10, #0x10, lsl #12 ; =0x10000
0308: ldrh	w9, [x9, #0x10]
030c: cmp	w8, w9
0310: b.ne	0x2840 <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
0314: mov	x8, #-0x1               ; =-1
0318: stp	x4, x8, [x21, #-0x10]
031c: b	0x2838 <_qjs_bc_exit_qjs_bc_cached_get_field_10__241>
0320: brk	#0x1
0324: mov	x8, #-0x1               ; =-1
0328: stp	x4, x8, [x21, #-0x10]
032c: mov	w2, #0x9                ; =9
0330: b	0x284c <_qjs_bc_exit_qjs_bc_cached_get_field_1__242>
0334: brk	#0x1
0338: mov	x5, #-0x1               ; =-1
033c: b	0x2858 <_qjs_bc_exit_qjs_bc_cached_get_field_8__243>
0340: brk	#0x1
