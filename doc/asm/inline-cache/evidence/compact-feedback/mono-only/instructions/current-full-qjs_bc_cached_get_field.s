0000: mov	x4, x0
0004: ldr	w8, [x20], #0x4
0008: ldr	w10, [x20], #0x4
000c: cmn	x1, #0x1
0010: b.ne	0x2858 <_qjs_bc_exit_qjs_bc_cached_get_field_4__240+0x10>
0014: ldr	x9, [x4, #0x18]
0018: ldr	x9, [x9, #0x38]
001c: cbz	x9, 0x2858 <_qjs_bc_exit_qjs_bc_cached_get_field_4__240+0x10>
0020: ldur	x11, [x27, #-0x8]
0024: cbz	x11, 0x2944 <_qjs_bc_exit_qjs_bc_cached_get_field_12__245+0x8>
0028: ldr	w12, [x11]
002c: cmp	w10, w12
0030: b.hs	0x2858 <_qjs_bc_exit_qjs_bc_cached_get_field_4__240+0x10>
0034: mov	w10, w10
0038: add	x11, x11, x10, lsl #5
003c: ldp	x12, x10, [x11, #0x18]
0040: cmp	x9, x12
0044: b.ne	0x25f8 <_qjs_bc_cached_get_field+0x54>
0048: ldrh	w12, [x4, #0x12]
004c: cmp	w10, w12, lsl #1
0050: b.eq	0x2708 <_qjs_bc_exit_qjs_bc_cached_get_field_13__234+0x8>
0054: tbz	w10, #0x0, 0x2628 <_qjs_bc_cached_get_field+0x84>
0058: and	x0, x10, #0xfffffffffffffffe
005c: ldr	x12, [x0]
0060: cmp	x9, x12
0064: b.ne	0x2628 <_qjs_bc_cached_get_field+0x84>
0068: ldrh	w12, [x4, #0x12]
006c: ldr	w13, [x0, #0x14]
0070: cmp	w13, w12
0074: b.eq	0x274c <_qjs_bc_exit_qjs_bc_cached_get_field_3__235+0x10>
0078: ldrh	w13, [x0, #0x10]
007c: cmp	w12, w13
0080: b.eq	0x2790 <_qjs_bc_exit_qjs_bc_cached_get_field_5__236+0x10>
0084: ldrb	w12, [x11, #0x32]
0088: cmp	w12, #0x2
008c: b.ne	0x27a4 <_qjs_bc_exit_qjs_bc_cached_get_field_6__237+0x8>
0090: tbz	w10, #0x0, 0x2944 <_qjs_bc_exit_qjs_bc_cached_get_field_12__245+0x8>
0094: ldrb	w11, [x11, #0x33]
0098: cmp	x11, #0x2
009c: b.lo	0x2944 <_qjs_bc_exit_qjs_bc_cached_get_field_12__245+0x8>
00a0: and	x12, x10, #0xfffffffffffffffe
00a4: sub	x10, x11, #0x1
00a8: add	x0, x12, #0x20
00ac: add	x11, x12, #0x34
00b0: b	0x2668 <_qjs_bc_cached_get_field+0xc4>
00b4: add	x0, x0, #0x20
00b8: add	x11, x11, #0x20
00bc: subs	x10, x10, #0x1
00c0: b.eq	0x2944 <_qjs_bc_exit_qjs_bc_cached_get_field_12__245+0x8>
00c4: ldur	x12, [x11, #-0x14]
00c8: cmp	x9, x12
00cc: b.ne	0x2658 <_qjs_bc_cached_get_field+0xb4>
00d0: ldrh	w12, [x4, #0x12]
00d4: ldr	w13, [x11]
00d8: cmp	w13, w12
00dc: b.eq	0x26a4 <_qjs_bc_exit_qjs_bc_cached_get_field_15__232+0x8>
00e0: ldurh	w13, [x11, #-0x4]
00e4: cmp	w12, w13
00e8: b.ne	0x2658 <_qjs_bc_cached_get_field+0xb4>
00ec: mov	w1, w8
00f0: mov	x8, #-0x1               ; =-1
00f4: stp	x4, x8, [x21, #-0x10]
00f8: b	0x269c <_qjs_bc_exit_qjs_bc_cached_get_field_15__232>
00fc: brk	#0x1
0100: ldr	x8, [x4, #0x20]
0104: ldur	w9, [x11, #-0x8]
0108: add	x8, x8, x9, lsl #4
010c: ldp	x0, x1, [x8]
0110: tbnz	x1, #0x3f, 0x26dc <_qjs_bc_exit_qjs_bc_cached_get_field_14__233+0x10>
0114: ldur	w8, [x4, #-0x4]
0118: sub	w8, w8, #0x1
011c: stur	w8, [x4, #-0x4]
0120: cmp	w8, #0x0
0124: b.le	0x26fc <_qjs_bc_exit_qjs_bc_cached_get_field_14__233+0x30>
0128: ldrb	w9, [x20], #0x1
012c: ldr	x9, [x23, w9, uxtw #3]
0130: br	x9
0134: brk	#0x1
0138: ldur	w8, [x0, #-0x4]
013c: add	w8, w8, #0x1
0140: stur	w8, [x0, #-0x4]
0144: ldur	w8, [x4, #-0x4]
0148: sub	w8, w8, #0x1
014c: stur	w8, [x4, #-0x4]
0150: cmp	w8, #0x0
0154: b.gt	0x26cc <_qjs_bc_exit_qjs_bc_cached_get_field_14__233>
0158: mov	x5, #-0x1               ; =-1
015c: b	0x2700 <_qjs_bc_exit_qjs_bc_cached_get_field_13__234>
0160: brk	#0x1
0164: ldr	x8, [x4, #0x20]
0168: lsr	x9, x10, #32
016c: add	x8, x8, x9, lsl #4
0170: ldp	x0, x1, [x8]
0174: tbz	x1, #0x3f, 0x2728 <_qjs_bc_exit_qjs_bc_cached_get_field_13__234+0x28>
0178: ldur	w8, [x0, #-0x4]
017c: add	w8, w8, #0x1
0180: stur	w8, [x0, #-0x4]
0184: ldur	w8, [x4, #-0x4]
0188: sub	w8, w8, #0x1
018c: stur	w8, [x4, #-0x4]
0190: cmp	w8, #0x0
0194: b.le	0x2838 <_qjs_bc_exit_qjs_bc_cached_get_field_8__238+0x10>
0198: ldrb	w9, [x20], #0x1
019c: ldr	x9, [x23, w9, uxtw #3]
01a0: br	x9
01a4: brk	#0x1
01a8: ldr	x8, [x4, #0x20]
01ac: ldr	w9, [x0, #0xc]
01b0: add	x8, x8, x9, lsl #4
01b4: ldp	x0, x1, [x8]
01b8: tbz	x1, #0x3f, 0x276c <_qjs_bc_exit_qjs_bc_cached_get_field_3__235+0x30>
01bc: ldur	w8, [x0, #-0x4]
01c0: add	w8, w8, #0x1
01c4: stur	w8, [x0, #-0x4]
01c8: ldur	w8, [x4, #-0x4]
01cc: sub	w8, w8, #0x1
01d0: stur	w8, [x4, #-0x4]
01d4: cmp	w8, #0x0
01d8: b.le	0x2844 <_qjs_bc_exit_qjs_bc_cached_get_field_2__239+0x8>
01dc: ldrb	w9, [x20], #0x1
01e0: ldr	x9, [x23, w9, uxtw #3]
01e4: br	x9
01e8: brk	#0x1
01ec: mov	w1, w8
01f0: mov	x8, #-0x1               ; =-1
01f4: stp	x4, x8, [x21, #-0x10]
01f8: b	0x279c <_qjs_bc_exit_qjs_bc_cached_get_field_6__237>
01fc: brk	#0x1
0200: cmp	w12, #0x3
0204: b.ne	0x2850 <_qjs_bc_exit_qjs_bc_cached_get_field_4__240+0x8>
0208: ldr	x11, [x24, #0x5a8]
020c: cbz	x11, 0x2858 <_qjs_bc_exit_qjs_bc_cached_get_field_4__240+0x10>
0210: ldrh	w10, [x4, #0x12]
0214: lsr	x12, x9, #32
0218: eor	w12, w12, w9
021c: eor	w12, w12, w10, lsl #5
0220: eor	w12, w12, w8
0224: ubfiz	x13, x12, #5, #10
0228: add	x0, x11, x13
022c: ldr	x13, [x0]
0230: cmp	x9, x13
0234: b.ne	0x2894 <_qjs_bc_exit_qjs_bc_cached_get_field_7__243+0x8>
0238: ldr	w13, [x0, #0x8]
023c: cmp	w13, w8
0240: b.ne	0x2894 <_qjs_bc_exit_qjs_bc_cached_get_field_7__243+0x8>
0244: ldr	w13, [x0, #0x14]
0248: cmp	w13, w10
024c: b.ne	0x2868 <_qjs_bc_exit_qjs_bc_cached_get_field_0__241+0x8>
0250: ldr	x8, [x4, #0x20]
0254: ldr	w9, [x0, #0xc]
0258: add	x8, x8, x9, lsl #4
025c: ldp	x0, x1, [x8]
0260: tbz	x1, #0x3f, 0x2814 <_qjs_bc_exit_qjs_bc_cached_get_field_6__237+0x78>
0264: ldur	w8, [x0, #-0x4]
0268: add	w8, w8, #0x1
026c: stur	w8, [x0, #-0x4]
0270: ldur	w8, [x4, #-0x4]
0274: sub	w8, w8, #0x1
0278: stur	w8, [x4, #-0x4]
027c: cmp	w8, #0x0
0280: b.le	0x2888 <_qjs_bc_exit_qjs_bc_cached_get_field_9__242+0x8>
0284: ldrb	w9, [x20], #0x1
0288: ldr	x9, [x23, w9, uxtw #3]
028c: br	x9
0290: brk	#0x1
0294: mov	x5, #-0x1               ; =-1
0298: b	0x283c <_qjs_bc_exit_qjs_bc_cached_get_field_2__239>
029c: brk	#0x1
02a0: mov	x5, #-0x1               ; =-1
02a4: b	0x2848 <_qjs_bc_exit_qjs_bc_cached_get_field_4__240>
02a8: brk	#0x1
02ac: cmp	w12, #0x4
02b0: b.ne	0x2944 <_qjs_bc_exit_qjs_bc_cached_get_field_12__245+0x8>
02b4: mov	w2, w8
02b8: mov	x0, x4
02bc: b	0x2860 <_qjs_bc_exit_qjs_bc_cached_get_field_0__241>
02c0: brk	#0x1
02c4: ldrh	w13, [x0, #0x10]
02c8: cmp	w10, w13
02cc: b.ne	0x2894 <_qjs_bc_exit_qjs_bc_cached_get_field_7__243+0x8>
02d0: mov	w1, w8
02d4: mov	x8, #-0x1               ; =-1
02d8: stp	x4, x8, [x21, #-0x10]
02dc: b	0x2880 <_qjs_bc_exit_qjs_bc_cached_get_field_9__242>
02e0: brk	#0x1
02e4: mov	x5, #-0x1               ; =-1
02e8: b	0x288c <_qjs_bc_exit_qjs_bc_cached_get_field_7__243>
02ec: brk	#0x1
02f0: lsl	w13, w8, #3
02f4: eor	w13, w13, w12, lsr #10
02f8: eor	w12, w13, w12
02fc: ubfiz	w12, w12, #5, #9
0300: add	x11, x11, x12
0304: add	x0, x11, #0x10, lsl #12 ; =0x10000
0308: ldr	x12, [x0]
030c: cmp	x9, x12
0310: b.ne	0x2944 <_qjs_bc_exit_qjs_bc_cached_get_field_12__245+0x8>
0314: add	x9, x11, #0x10, lsl #12 ; =0x10000
0318: ldr	w9, [x9, #0x8]
031c: cmp	w9, w8
0320: b.ne	0x2944 <_qjs_bc_exit_qjs_bc_cached_get_field_12__245+0x8>
0324: add	x9, x11, #0x10, lsl #12 ; =0x10000
0328: ldr	w9, [x9, #0x14]
032c: cmp	w9, w10
0330: b.ne	0x2920 <_qjs_bc_exit_qjs_bc_cached_get_field_11__244+0x10>
0334: ldr	x8, [x4, #0x20]
0338: add	x9, x11, #0x10, lsl #12 ; =0x10000
033c: ldr	w9, [x9, #0xc]
0340: add	x8, x8, x9, lsl #4
0344: ldp	x0, x1, [x8]
0348: tbz	x1, #0x3f, 0x28fc <_qjs_bc_exit_qjs_bc_cached_get_field_7__243+0x70>
034c: ldur	w8, [x0, #-0x4]
0350: add	w8, w8, #0x1
0354: stur	w8, [x0, #-0x4]
0358: ldur	w8, [x4, #-0x4]
035c: sub	w8, w8, #0x1
0360: stur	w8, [x4, #-0x4]
0364: cmp	w8, #0x0
0368: b.le	0x295c <_qjs_bc_exit_qjs_bc_cached_get_field_1__246+0x8>
036c: ldrb	w9, [x20], #0x1
0370: ldr	x9, [x23, w9, uxtw #3]
0374: br	x9
0378: brk	#0x1
037c: add	x9, x11, #0x10, lsl #12 ; =0x10000
0380: ldrh	w9, [x9, #0x10]
0384: cmp	w10, w9
0388: b.ne	0x2944 <_qjs_bc_exit_qjs_bc_cached_get_field_12__245+0x8>
038c: mov	w1, w8
0390: mov	x8, #-0x1               ; =-1
0394: stp	x4, x8, [x21, #-0x10]
0398: b	0x293c <_qjs_bc_exit_qjs_bc_cached_get_field_12__245>
039c: brk	#0x1
03a0: mov	w1, w8
03a4: mov	x8, #-0x1               ; =-1
03a8: stp	x4, x8, [x21, #-0x10]
03ac: mov	w2, #0x9                ; =9
03b0: b	0x2954 <_qjs_bc_exit_qjs_bc_cached_get_field_1__246>
03b4: brk	#0x1
03b8: mov	x5, #-0x1               ; =-1
03bc: b	0x2960 <_qjs_bc_exit_qjs_bc_cached_get_field_10__247>
03c0: brk	#0x1
