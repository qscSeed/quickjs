0000: mov	x4, x0
0004: ldr	w8, [x20], #0x4
0008: ldr	w10, [x20], #0x4
000c: cmn	x1, #0x1
0010: b.ne	0x2850 <_qjs_bc_exit_qjs_bc_cached_get_field_4__240+0x10>
0014: ldr	x9, [x4, #0x18]
0018: ldr	x9, [x9, #0x38]
001c: cbz	x9, 0x2850 <_qjs_bc_exit_qjs_bc_cached_get_field_4__240+0x10>
0020: ldur	x11, [x27, #-0x8]
0024: cbz	x11, 0x293c <_qjs_bc_exit_qjs_bc_cached_get_field_12__245+0x8>
0028: ldr	w12, [x11]
002c: cmp	w10, w12
0030: b.hs	0x2850 <_qjs_bc_exit_qjs_bc_cached_get_field_4__240+0x10>
0034: mov	w10, w10
0038: add	x10, x11, x10, lsl #5
003c: ldp	x12, x11, [x10, #0x18]
0040: cmp	x9, x12
0044: b.ne	0x25f4 <_qjs_bc_cached_get_field+0x54>
0048: ldrh	w12, [x4, #0x12]
004c: cmp	w11, w12, lsl #1
0050: b.eq	0x2700 <_qjs_bc_exit_qjs_bc_cached_get_field_13__234+0x8>
0054: tbz	w11, #0x0, 0x2624 <_qjs_bc_cached_get_field+0x84>
0058: ldr	x0, [x10, #0x28]
005c: ldr	x11, [x0]
0060: cmp	x9, x11
0064: b.ne	0x2624 <_qjs_bc_cached_get_field+0x84>
0068: ldrh	w11, [x4, #0x12]
006c: ldr	w12, [x0, #0x14]
0070: cmp	w12, w11
0074: b.eq	0x2744 <_qjs_bc_exit_qjs_bc_cached_get_field_3__235+0x10>
0078: ldrh	w12, [x0, #0x10]
007c: cmp	w11, w12
0080: b.eq	0x2788 <_qjs_bc_exit_qjs_bc_cached_get_field_5__236+0x10>
0084: ldrb	w11, [x10, #0x36]
0088: cmp	w11, #0x2
008c: b.ne	0x279c <_qjs_bc_exit_qjs_bc_cached_get_field_6__237+0x8>
0090: ldrb	w11, [x10, #0x37]
0094: cmp	x11, #0x2
0098: b.lo	0x293c <_qjs_bc_exit_qjs_bc_cached_get_field_12__245+0x8>
009c: ldr	x12, [x10, #0x28]
00a0: sub	x10, x11, #0x1
00a4: add	x0, x12, #0x20
00a8: add	x11, x12, #0x34
00ac: b	0x2660 <_qjs_bc_cached_get_field+0xc0>
00b0: add	x0, x0, #0x20
00b4: add	x11, x11, #0x20
00b8: subs	x10, x10, #0x1
00bc: b.eq	0x293c <_qjs_bc_exit_qjs_bc_cached_get_field_12__245+0x8>
00c0: ldur	x12, [x11, #-0x14]
00c4: cmp	x9, x12
00c8: b.ne	0x2650 <_qjs_bc_cached_get_field+0xb0>
00cc: ldrh	w12, [x4, #0x12]
00d0: ldr	w13, [x11]
00d4: cmp	w13, w12
00d8: b.eq	0x269c <_qjs_bc_exit_qjs_bc_cached_get_field_15__232+0x8>
00dc: ldurh	w13, [x11, #-0x4]
00e0: cmp	w12, w13
00e4: b.ne	0x2650 <_qjs_bc_cached_get_field+0xb0>
00e8: mov	w1, w8
00ec: mov	x8, #-0x1               ; =-1
00f0: stp	x4, x8, [x21, #-0x10]
00f4: b	0x2694 <_qjs_bc_exit_qjs_bc_cached_get_field_15__232>
00f8: brk	#0x1
00fc: ldr	x8, [x4, #0x20]
0100: ldur	w9, [x11, #-0x8]
0104: add	x8, x8, x9, lsl #4
0108: ldp	x0, x1, [x8]
010c: tbnz	x1, #0x3f, 0x26d4 <_qjs_bc_exit_qjs_bc_cached_get_field_14__233+0x10>
0110: ldur	w8, [x4, #-0x4]
0114: sub	w8, w8, #0x1
0118: stur	w8, [x4, #-0x4]
011c: cmp	w8, #0x0
0120: b.le	0x26f4 <_qjs_bc_exit_qjs_bc_cached_get_field_14__233+0x30>
0124: ldrb	w9, [x20], #0x1
0128: ldr	x9, [x23, w9, uxtw #3]
012c: br	x9
0130: brk	#0x1
0134: ldur	w8, [x0, #-0x4]
0138: add	w8, w8, #0x1
013c: stur	w8, [x0, #-0x4]
0140: ldur	w8, [x4, #-0x4]
0144: sub	w8, w8, #0x1
0148: stur	w8, [x4, #-0x4]
014c: cmp	w8, #0x0
0150: b.gt	0x26c4 <_qjs_bc_exit_qjs_bc_cached_get_field_14__233>
0154: mov	x5, #-0x1               ; =-1
0158: b	0x26f8 <_qjs_bc_exit_qjs_bc_cached_get_field_13__234>
015c: brk	#0x1
0160: ldr	x8, [x4, #0x20]
0164: lsr	x9, x11, #32
0168: add	x8, x8, x9, lsl #4
016c: ldp	x0, x1, [x8]
0170: tbz	x1, #0x3f, 0x2720 <_qjs_bc_exit_qjs_bc_cached_get_field_13__234+0x28>
0174: ldur	w8, [x0, #-0x4]
0178: add	w8, w8, #0x1
017c: stur	w8, [x0, #-0x4]
0180: ldur	w8, [x4, #-0x4]
0184: sub	w8, w8, #0x1
0188: stur	w8, [x4, #-0x4]
018c: cmp	w8, #0x0
0190: b.le	0x2830 <_qjs_bc_exit_qjs_bc_cached_get_field_8__238+0x10>
0194: ldrb	w9, [x20], #0x1
0198: ldr	x9, [x23, w9, uxtw #3]
019c: br	x9
01a0: brk	#0x1
01a4: ldr	x8, [x4, #0x20]
01a8: ldr	w9, [x0, #0xc]
01ac: add	x8, x8, x9, lsl #4
01b0: ldp	x0, x1, [x8]
01b4: tbz	x1, #0x3f, 0x2764 <_qjs_bc_exit_qjs_bc_cached_get_field_3__235+0x30>
01b8: ldur	w8, [x0, #-0x4]
01bc: add	w8, w8, #0x1
01c0: stur	w8, [x0, #-0x4]
01c4: ldur	w8, [x4, #-0x4]
01c8: sub	w8, w8, #0x1
01cc: stur	w8, [x4, #-0x4]
01d0: cmp	w8, #0x0
01d4: b.le	0x283c <_qjs_bc_exit_qjs_bc_cached_get_field_2__239+0x8>
01d8: ldrb	w9, [x20], #0x1
01dc: ldr	x9, [x23, w9, uxtw #3]
01e0: br	x9
01e4: brk	#0x1
01e8: mov	w1, w8
01ec: mov	x8, #-0x1               ; =-1
01f0: stp	x4, x8, [x21, #-0x10]
01f4: b	0x2794 <_qjs_bc_exit_qjs_bc_cached_get_field_6__237>
01f8: brk	#0x1
01fc: cmp	w11, #0x3
0200: b.ne	0x2848 <_qjs_bc_exit_qjs_bc_cached_get_field_4__240+0x8>
0204: ldr	x11, [x24, #0x5a8]
0208: cbz	x11, 0x2850 <_qjs_bc_exit_qjs_bc_cached_get_field_4__240+0x10>
020c: ldrh	w10, [x4, #0x12]
0210: lsr	x12, x9, #32
0214: eor	w12, w12, w9
0218: eor	w12, w12, w10, lsl #5
021c: eor	w12, w12, w8
0220: ubfiz	x13, x12, #5, #10
0224: add	x0, x11, x13
0228: ldr	x13, [x0]
022c: cmp	x9, x13
0230: b.ne	0x288c <_qjs_bc_exit_qjs_bc_cached_get_field_7__243+0x8>
0234: ldr	w13, [x0, #0x8]
0238: cmp	w13, w8
023c: b.ne	0x288c <_qjs_bc_exit_qjs_bc_cached_get_field_7__243+0x8>
0240: ldr	w13, [x0, #0x14]
0244: cmp	w13, w10
0248: b.ne	0x2860 <_qjs_bc_exit_qjs_bc_cached_get_field_0__241+0x8>
024c: ldr	x8, [x4, #0x20]
0250: ldr	w9, [x0, #0xc]
0254: add	x8, x8, x9, lsl #4
0258: ldp	x0, x1, [x8]
025c: tbz	x1, #0x3f, 0x280c <_qjs_bc_exit_qjs_bc_cached_get_field_6__237+0x78>
0260: ldur	w8, [x0, #-0x4]
0264: add	w8, w8, #0x1
0268: stur	w8, [x0, #-0x4]
026c: ldur	w8, [x4, #-0x4]
0270: sub	w8, w8, #0x1
0274: stur	w8, [x4, #-0x4]
0278: cmp	w8, #0x0
027c: b.le	0x2880 <_qjs_bc_exit_qjs_bc_cached_get_field_9__242+0x8>
0280: ldrb	w9, [x20], #0x1
0284: ldr	x9, [x23, w9, uxtw #3]
0288: br	x9
028c: brk	#0x1
0290: mov	x5, #-0x1               ; =-1
0294: b	0x2834 <_qjs_bc_exit_qjs_bc_cached_get_field_2__239>
0298: brk	#0x1
029c: mov	x5, #-0x1               ; =-1
02a0: b	0x2840 <_qjs_bc_exit_qjs_bc_cached_get_field_4__240>
02a4: brk	#0x1
02a8: cmp	w11, #0x4
02ac: b.ne	0x293c <_qjs_bc_exit_qjs_bc_cached_get_field_12__245+0x8>
02b0: mov	w2, w8
02b4: mov	x0, x4
02b8: b	0x2858 <_qjs_bc_exit_qjs_bc_cached_get_field_0__241>
02bc: brk	#0x1
02c0: ldrh	w13, [x0, #0x10]
02c4: cmp	w10, w13
02c8: b.ne	0x288c <_qjs_bc_exit_qjs_bc_cached_get_field_7__243+0x8>
02cc: mov	w1, w8
02d0: mov	x8, #-0x1               ; =-1
02d4: stp	x4, x8, [x21, #-0x10]
02d8: b	0x2878 <_qjs_bc_exit_qjs_bc_cached_get_field_9__242>
02dc: brk	#0x1
02e0: mov	x5, #-0x1               ; =-1
02e4: b	0x2884 <_qjs_bc_exit_qjs_bc_cached_get_field_7__243>
02e8: brk	#0x1
02ec: lsl	w13, w8, #3
02f0: eor	w13, w13, w12, lsr #10
02f4: eor	w12, w13, w12
02f8: ubfiz	w12, w12, #5, #9
02fc: add	x11, x11, x12
0300: add	x0, x11, #0x10, lsl #12 ; =0x10000
0304: ldr	x12, [x0]
0308: cmp	x9, x12
030c: b.ne	0x293c <_qjs_bc_exit_qjs_bc_cached_get_field_12__245+0x8>
0310: add	x9, x11, #0x10, lsl #12 ; =0x10000
0314: ldr	w9, [x9, #0x8]
0318: cmp	w9, w8
031c: b.ne	0x293c <_qjs_bc_exit_qjs_bc_cached_get_field_12__245+0x8>
0320: add	x9, x11, #0x10, lsl #12 ; =0x10000
0324: ldr	w9, [x9, #0x14]
0328: cmp	w9, w10
032c: b.ne	0x2918 <_qjs_bc_exit_qjs_bc_cached_get_field_11__244+0x10>
0330: ldr	x8, [x4, #0x20]
0334: add	x9, x11, #0x10, lsl #12 ; =0x10000
0338: ldr	w9, [x9, #0xc]
033c: add	x8, x8, x9, lsl #4
0340: ldp	x0, x1, [x8]
0344: tbz	x1, #0x3f, 0x28f4 <_qjs_bc_exit_qjs_bc_cached_get_field_7__243+0x70>
0348: ldur	w8, [x0, #-0x4]
034c: add	w8, w8, #0x1
0350: stur	w8, [x0, #-0x4]
0354: ldur	w8, [x4, #-0x4]
0358: sub	w8, w8, #0x1
035c: stur	w8, [x4, #-0x4]
0360: cmp	w8, #0x0
0364: b.le	0x2954 <_qjs_bc_exit_qjs_bc_cached_get_field_1__246+0x8>
0368: ldrb	w9, [x20], #0x1
036c: ldr	x9, [x23, w9, uxtw #3]
0370: br	x9
0374: brk	#0x1
0378: add	x9, x11, #0x10, lsl #12 ; =0x10000
037c: ldrh	w9, [x9, #0x10]
0380: cmp	w10, w9
0384: b.ne	0x293c <_qjs_bc_exit_qjs_bc_cached_get_field_12__245+0x8>
0388: mov	w1, w8
038c: mov	x8, #-0x1               ; =-1
0390: stp	x4, x8, [x21, #-0x10]
0394: b	0x2934 <_qjs_bc_exit_qjs_bc_cached_get_field_12__245>
0398: brk	#0x1
039c: mov	w1, w8
03a0: mov	x8, #-0x1               ; =-1
03a4: stp	x4, x8, [x21, #-0x10]
03a8: mov	w2, #0x9                ; =9
03ac: b	0x294c <_qjs_bc_exit_qjs_bc_cached_get_field_1__246>
03b0: brk	#0x1
03b4: mov	x5, #-0x1               ; =-1
03b8: b	0x2958 <_qjs_bc_exit_qjs_bc_cached_get_field_10__247>
03bc: brk	#0x1
