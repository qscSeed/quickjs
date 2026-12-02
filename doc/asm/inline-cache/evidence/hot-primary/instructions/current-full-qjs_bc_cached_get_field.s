0000: mov	x4, x0
0004: ldr	w8, [x20], #0x4
0008: ldr	w10, [x20], #0x4
000c: cmn	x1, #0x1
0010: b.ne	0x2860 <_qjs_bc_exit_qjs_bc_cached_get_field_4__240+0x10>
0014: ldr	x9, [x4, #0x18]
0018: ldr	x9, [x9, #0x38]
001c: cbz	x9, 0x2860 <_qjs_bc_exit_qjs_bc_cached_get_field_4__240+0x10>
0020: ldur	x11, [x27, #-0x8]
0024: cbz	x11, 0x294c <_qjs_bc_exit_qjs_bc_cached_get_field_12__245+0x8>
0028: ldr	w12, [x11]
002c: cmp	w10, w12
0030: b.hs	0x2860 <_qjs_bc_exit_qjs_bc_cached_get_field_4__240+0x10>
0034: add	x12, x11, w10, uxtw #4
0038: ldr	x13, [x12, #0x20]
003c: cmp	x9, x13
0040: b.ne	0x25fc <_qjs_bc_cached_get_field+0x54>
0044: ldr	x12, [x12, #0x28]
0048: ldrh	w13, [x4, #0x12]
004c: cmp	w12, w13
0050: b.eq	0x2710 <_qjs_bc_exit_qjs_bc_cached_get_field_13__234+0x8>
0054: mov	w10, w10
0058: ldr	x11, [x11, #0x18]
005c: add	x10, x11, x10, lsl #6
0060: mov	x0, x10
0064: ldr	x11, [x0, #0x10]!
0068: cmp	x9, x11
006c: b.ne	0x2634 <_qjs_bc_cached_get_field+0x8c>
0070: ldrh	w11, [x4, #0x12]
0074: ldr	w12, [x10, #0x24]
0078: cmp	w12, w11
007c: b.eq	0x2754 <_qjs_bc_exit_qjs_bc_cached_get_field_3__235+0x10>
0080: ldrh	w12, [x10, #0x20]
0084: cmp	w11, w12
0088: b.eq	0x2798 <_qjs_bc_exit_qjs_bc_cached_get_field_5__236+0x10>
008c: ldrb	w11, [x10, #0xa]
0090: cmp	w11, #0x2
0094: b.ne	0x27ac <_qjs_bc_exit_qjs_bc_cached_get_field_6__237+0x8>
0098: ldrb	w11, [x10, #0xb]
009c: cmp	x11, #0x2
00a0: b.lo	0x294c <_qjs_bc_exit_qjs_bc_cached_get_field_12__245+0x8>
00a4: ldr	x12, [x10, #0x30]
00a8: sub	x10, x11, #0x1
00ac: add	x0, x12, #0x20
00b0: add	x11, x12, #0x34
00b4: b	0x2670 <_qjs_bc_cached_get_field+0xc8>
00b8: add	x0, x0, #0x20
00bc: add	x11, x11, #0x20
00c0: subs	x10, x10, #0x1
00c4: b.eq	0x294c <_qjs_bc_exit_qjs_bc_cached_get_field_12__245+0x8>
00c8: ldur	x12, [x11, #-0x14]
00cc: cmp	x9, x12
00d0: b.ne	0x2660 <_qjs_bc_cached_get_field+0xb8>
00d4: ldrh	w12, [x4, #0x12]
00d8: ldr	w13, [x11]
00dc: cmp	w13, w12
00e0: b.eq	0x26ac <_qjs_bc_exit_qjs_bc_cached_get_field_15__232+0x8>
00e4: ldurh	w13, [x11, #-0x4]
00e8: cmp	w12, w13
00ec: b.ne	0x2660 <_qjs_bc_cached_get_field+0xb8>
00f0: mov	w1, w8
00f4: mov	x8, #-0x1               ; =-1
00f8: stp	x4, x8, [x21, #-0x10]
00fc: b	0x26a4 <_qjs_bc_exit_qjs_bc_cached_get_field_15__232>
0100: brk	#0x1
0104: ldr	x8, [x4, #0x20]
0108: ldur	w9, [x11, #-0x8]
010c: add	x8, x8, x9, lsl #4
0110: ldp	x0, x1, [x8]
0114: tbnz	x1, #0x3f, 0x26e4 <_qjs_bc_exit_qjs_bc_cached_get_field_14__233+0x10>
0118: ldur	w8, [x4, #-0x4]
011c: sub	w8, w8, #0x1
0120: stur	w8, [x4, #-0x4]
0124: cmp	w8, #0x0
0128: b.le	0x2704 <_qjs_bc_exit_qjs_bc_cached_get_field_14__233+0x30>
012c: ldrb	w9, [x20], #0x1
0130: ldr	x9, [x23, w9, uxtw #3]
0134: br	x9
0138: brk	#0x1
013c: ldur	w8, [x0, #-0x4]
0140: add	w8, w8, #0x1
0144: stur	w8, [x0, #-0x4]
0148: ldur	w8, [x4, #-0x4]
014c: sub	w8, w8, #0x1
0150: stur	w8, [x4, #-0x4]
0154: cmp	w8, #0x0
0158: b.gt	0x26d4 <_qjs_bc_exit_qjs_bc_cached_get_field_14__233>
015c: mov	x5, #-0x1               ; =-1
0160: b	0x2708 <_qjs_bc_exit_qjs_bc_cached_get_field_13__234>
0164: brk	#0x1
0168: ldr	x8, [x4, #0x20]
016c: lsr	x9, x12, #32
0170: add	x8, x8, x9, lsl #4
0174: ldp	x0, x1, [x8]
0178: tbz	x1, #0x3f, 0x2730 <_qjs_bc_exit_qjs_bc_cached_get_field_13__234+0x28>
017c: ldur	w8, [x0, #-0x4]
0180: add	w8, w8, #0x1
0184: stur	w8, [x0, #-0x4]
0188: ldur	w8, [x4, #-0x4]
018c: sub	w8, w8, #0x1
0190: stur	w8, [x4, #-0x4]
0194: cmp	w8, #0x0
0198: b.le	0x2840 <_qjs_bc_exit_qjs_bc_cached_get_field_8__238+0x10>
019c: ldrb	w9, [x20], #0x1
01a0: ldr	x9, [x23, w9, uxtw #3]
01a4: br	x9
01a8: brk	#0x1
01ac: ldr	x8, [x4, #0x20]
01b0: ldr	w9, [x10, #0x1c]
01b4: add	x8, x8, x9, lsl #4
01b8: ldp	x0, x1, [x8]
01bc: tbz	x1, #0x3f, 0x2774 <_qjs_bc_exit_qjs_bc_cached_get_field_3__235+0x30>
01c0: ldur	w8, [x0, #-0x4]
01c4: add	w8, w8, #0x1
01c8: stur	w8, [x0, #-0x4]
01cc: ldur	w8, [x4, #-0x4]
01d0: sub	w8, w8, #0x1
01d4: stur	w8, [x4, #-0x4]
01d8: cmp	w8, #0x0
01dc: b.le	0x284c <_qjs_bc_exit_qjs_bc_cached_get_field_2__239+0x8>
01e0: ldrb	w9, [x20], #0x1
01e4: ldr	x9, [x23, w9, uxtw #3]
01e8: br	x9
01ec: brk	#0x1
01f0: mov	w1, w8
01f4: mov	x8, #-0x1               ; =-1
01f8: stp	x4, x8, [x21, #-0x10]
01fc: b	0x27a4 <_qjs_bc_exit_qjs_bc_cached_get_field_6__237>
0200: brk	#0x1
0204: cmp	w11, #0x3
0208: b.ne	0x2858 <_qjs_bc_exit_qjs_bc_cached_get_field_4__240+0x8>
020c: ldr	x11, [x24, #0x5a8]
0210: cbz	x11, 0x2860 <_qjs_bc_exit_qjs_bc_cached_get_field_4__240+0x10>
0214: ldrh	w10, [x4, #0x12]
0218: lsr	x12, x9, #32
021c: eor	w12, w12, w9
0220: eor	w12, w12, w10, lsl #5
0224: eor	w12, w12, w8
0228: ubfiz	x13, x12, #5, #10
022c: add	x0, x11, x13
0230: ldr	x13, [x0]
0234: cmp	x9, x13
0238: b.ne	0x289c <_qjs_bc_exit_qjs_bc_cached_get_field_7__243+0x8>
023c: ldr	w13, [x0, #0x8]
0240: cmp	w13, w8
0244: b.ne	0x289c <_qjs_bc_exit_qjs_bc_cached_get_field_7__243+0x8>
0248: ldr	w13, [x0, #0x14]
024c: cmp	w13, w10
0250: b.ne	0x2870 <_qjs_bc_exit_qjs_bc_cached_get_field_0__241+0x8>
0254: ldr	x8, [x4, #0x20]
0258: ldr	w9, [x0, #0xc]
025c: add	x8, x8, x9, lsl #4
0260: ldp	x0, x1, [x8]
0264: tbz	x1, #0x3f, 0x281c <_qjs_bc_exit_qjs_bc_cached_get_field_6__237+0x78>
0268: ldur	w8, [x0, #-0x4]
026c: add	w8, w8, #0x1
0270: stur	w8, [x0, #-0x4]
0274: ldur	w8, [x4, #-0x4]
0278: sub	w8, w8, #0x1
027c: stur	w8, [x4, #-0x4]
0280: cmp	w8, #0x0
0284: b.le	0x2890 <_qjs_bc_exit_qjs_bc_cached_get_field_9__242+0x8>
0288: ldrb	w9, [x20], #0x1
028c: ldr	x9, [x23, w9, uxtw #3]
0290: br	x9
0294: brk	#0x1
0298: mov	x5, #-0x1               ; =-1
029c: b	0x2844 <_qjs_bc_exit_qjs_bc_cached_get_field_2__239>
02a0: brk	#0x1
02a4: mov	x5, #-0x1               ; =-1
02a8: b	0x2850 <_qjs_bc_exit_qjs_bc_cached_get_field_4__240>
02ac: brk	#0x1
02b0: cmp	w11, #0x4
02b4: b.ne	0x294c <_qjs_bc_exit_qjs_bc_cached_get_field_12__245+0x8>
02b8: mov	w2, w8
02bc: mov	x0, x4
02c0: b	0x2868 <_qjs_bc_exit_qjs_bc_cached_get_field_0__241>
02c4: brk	#0x1
02c8: ldrh	w13, [x0, #0x10]
02cc: cmp	w10, w13
02d0: b.ne	0x289c <_qjs_bc_exit_qjs_bc_cached_get_field_7__243+0x8>
02d4: mov	w1, w8
02d8: mov	x8, #-0x1               ; =-1
02dc: stp	x4, x8, [x21, #-0x10]
02e0: b	0x2888 <_qjs_bc_exit_qjs_bc_cached_get_field_9__242>
02e4: brk	#0x1
02e8: mov	x5, #-0x1               ; =-1
02ec: b	0x2894 <_qjs_bc_exit_qjs_bc_cached_get_field_7__243>
02f0: brk	#0x1
02f4: lsl	w13, w8, #3
02f8: eor	w13, w13, w12, lsr #10
02fc: eor	w12, w13, w12
0300: ubfiz	w12, w12, #5, #9
0304: add	x11, x11, x12
0308: add	x0, x11, #0x10, lsl #12 ; =0x10000
030c: ldr	x12, [x0]
0310: cmp	x9, x12
0314: b.ne	0x294c <_qjs_bc_exit_qjs_bc_cached_get_field_12__245+0x8>
0318: add	x9, x11, #0x10, lsl #12 ; =0x10000
031c: ldr	w9, [x9, #0x8]
0320: cmp	w9, w8
0324: b.ne	0x294c <_qjs_bc_exit_qjs_bc_cached_get_field_12__245+0x8>
0328: add	x9, x11, #0x10, lsl #12 ; =0x10000
032c: ldr	w9, [x9, #0x14]
0330: cmp	w9, w10
0334: b.ne	0x2928 <_qjs_bc_exit_qjs_bc_cached_get_field_11__244+0x10>
0338: ldr	x8, [x4, #0x20]
033c: add	x9, x11, #0x10, lsl #12 ; =0x10000
0340: ldr	w9, [x9, #0xc]
0344: add	x8, x8, x9, lsl #4
0348: ldp	x0, x1, [x8]
034c: tbz	x1, #0x3f, 0x2904 <_qjs_bc_exit_qjs_bc_cached_get_field_7__243+0x70>
0350: ldur	w8, [x0, #-0x4]
0354: add	w8, w8, #0x1
0358: stur	w8, [x0, #-0x4]
035c: ldur	w8, [x4, #-0x4]
0360: sub	w8, w8, #0x1
0364: stur	w8, [x4, #-0x4]
0368: cmp	w8, #0x0
036c: b.le	0x2964 <_qjs_bc_exit_qjs_bc_cached_get_field_1__246+0x8>
0370: ldrb	w9, [x20], #0x1
0374: ldr	x9, [x23, w9, uxtw #3]
0378: br	x9
037c: brk	#0x1
0380: add	x9, x11, #0x10, lsl #12 ; =0x10000
0384: ldrh	w9, [x9, #0x10]
0388: cmp	w10, w9
038c: b.ne	0x294c <_qjs_bc_exit_qjs_bc_cached_get_field_12__245+0x8>
0390: mov	w1, w8
0394: mov	x8, #-0x1               ; =-1
0398: stp	x4, x8, [x21, #-0x10]
039c: b	0x2944 <_qjs_bc_exit_qjs_bc_cached_get_field_12__245>
03a0: brk	#0x1
03a4: mov	w1, w8
03a8: mov	x8, #-0x1               ; =-1
03ac: stp	x4, x8, [x21, #-0x10]
03b0: mov	w2, #0x9                ; =9
03b4: b	0x295c <_qjs_bc_exit_qjs_bc_cached_get_field_1__246>
03b8: brk	#0x1
03bc: mov	x5, #-0x1               ; =-1
03c0: b	0x2968 <_qjs_bc_exit_qjs_bc_cached_get_field_10__247>
03c4: brk	#0x1
