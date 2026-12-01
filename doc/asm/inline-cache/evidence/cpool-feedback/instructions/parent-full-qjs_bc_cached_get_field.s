0000: mov	x4, x0
0004: ldr	w8, [x20], #0x4
0008: ldr	w10, [x20], #0x4
000c: cmn	x1, #0x1
0010: b.ne	0x2780 <_qjs_bc_exit_qjs_bc_cached_get_field_2__236+0x10>
0014: ldr	x9, [x4, #0x18]
0018: ldr	x9, [x9, #0x38]
001c: cbz	x9, 0x2780 <_qjs_bc_exit_qjs_bc_cached_get_field_2__236+0x10>
0020: ldr	x11, [sp, #0x38]
0024: ldr	x11, [x11, #0x60]
0028: cbz	x11, 0x286c <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
002c: ldr	w12, [x11]
0030: cmp	w10, w12
0034: b.hs	0x2780 <_qjs_bc_exit_qjs_bc_cached_get_field_2__236+0x10>
0038: mov	w10, w10
003c: add	x10, x11, x10, lsl #6
0040: mov	x0, x10
0044: ldr	x11, [x0, #0x28]!
0048: cmp	x9, x11
004c: b.ne	0x25a4 <_qjs_bc_cached_get_field+0x6c>
0050: ldrh	w11, [x4, #0x12]
0054: ldr	w12, [x10, #0x3c]
0058: cmp	w12, w11
005c: b.eq	0x2680 <_qjs_bc_exit_qjs_bc_cached_get_field_11__232+0x8>
0060: ldrh	w12, [x10, #0x38]
0064: cmp	w11, w12
0068: b.eq	0x26c4 <_qjs_bc_exit_qjs_bc_cached_get_field_3__233+0x10>
006c: ldrb	w11, [x10, #0x22]
0070: cmp	w11, #0x2
0074: b.ne	0x26d8 <_qjs_bc_exit_qjs_bc_cached_get_field_4__234+0x8>
0078: ldrb	w11, [x10, #0x23]
007c: cmp	x11, #0x2
0080: b.lo	0x286c <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
0084: ldr	x12, [x10, #0x48]
0088: sub	x10, x11, #0x1
008c: add	x0, x12, #0x20
0090: add	x11, x12, #0x34
0094: b	0x25e0 <_qjs_bc_cached_get_field+0xa8>
0098: add	x0, x0, #0x20
009c: add	x11, x11, #0x20
00a0: subs	x10, x10, #0x1
00a4: b.eq	0x286c <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
00a8: ldur	x12, [x11, #-0x14]
00ac: cmp	x9, x12
00b0: b.ne	0x25d0 <_qjs_bc_cached_get_field+0x98>
00b4: ldrh	w12, [x4, #0x12]
00b8: ldr	w13, [x11]
00bc: cmp	w13, w12
00c0: b.eq	0x261c <_qjs_bc_exit_qjs_bc_cached_get_field_13__230+0x8>
00c4: ldurh	w13, [x11, #-0x4]
00c8: cmp	w12, w13
00cc: b.ne	0x25d0 <_qjs_bc_cached_get_field+0x98>
00d0: mov	w1, w8
00d4: mov	x8, #-0x1               ; =-1
00d8: stp	x4, x8, [x21, #-0x10]
00dc: b	0x2614 <_qjs_bc_exit_qjs_bc_cached_get_field_13__230>
00e0: brk	#0x1
00e4: ldr	x8, [x4, #0x20]
00e8: ldur	w9, [x11, #-0x8]
00ec: add	x8, x8, x9, lsl #4
00f0: ldp	x0, x1, [x8]
00f4: tbnz	x1, #0x3f, 0x2654 <_qjs_bc_exit_qjs_bc_cached_get_field_12__231+0x10>
00f8: ldur	w8, [x4, #-0x4]
00fc: sub	w8, w8, #0x1
0100: stur	w8, [x4, #-0x4]
0104: cmp	w8, #0x0
0108: b.le	0x2674 <_qjs_bc_exit_qjs_bc_cached_get_field_12__231+0x30>
010c: ldrb	w9, [x20], #0x1
0110: ldr	x9, [x23, w9, uxtw #3]
0114: br	x9
0118: brk	#0x1
011c: ldur	w8, [x0, #-0x4]
0120: add	w8, w8, #0x1
0124: stur	w8, [x0, #-0x4]
0128: ldur	w8, [x4, #-0x4]
012c: sub	w8, w8, #0x1
0130: stur	w8, [x4, #-0x4]
0134: cmp	w8, #0x0
0138: b.gt	0x2644 <_qjs_bc_exit_qjs_bc_cached_get_field_12__231>
013c: mov	x5, #-0x1               ; =-1
0140: b	0x2678 <_qjs_bc_exit_qjs_bc_cached_get_field_11__232>
0144: brk	#0x1
0148: ldr	x8, [x4, #0x20]
014c: ldr	w9, [x10, #0x34]
0150: add	x8, x8, x9, lsl #4
0154: ldp	x0, x1, [x8]
0158: tbz	x1, #0x3f, 0x26a0 <_qjs_bc_exit_qjs_bc_cached_get_field_11__232+0x28>
015c: ldur	w8, [x0, #-0x4]
0160: add	w8, w8, #0x1
0164: stur	w8, [x0, #-0x4]
0168: ldur	w8, [x4, #-0x4]
016c: sub	w8, w8, #0x1
0170: stur	w8, [x4, #-0x4]
0174: cmp	w8, #0x0
0178: b.le	0x276c <_qjs_bc_exit_qjs_bc_cached_get_field_6__235+0x10>
017c: ldrb	w9, [x20], #0x1
0180: ldr	x9, [x23, w9, uxtw #3]
0184: br	x9
0188: brk	#0x1
018c: mov	w1, w8
0190: mov	x8, #-0x1               ; =-1
0194: stp	x4, x8, [x21, #-0x10]
0198: b	0x26d0 <_qjs_bc_exit_qjs_bc_cached_get_field_4__234>
019c: brk	#0x1
01a0: cmp	w11, #0x3
01a4: b.ne	0x2778 <_qjs_bc_exit_qjs_bc_cached_get_field_2__236+0x8>
01a8: ldr	x11, [x24, #0x5a8]
01ac: cbz	x11, 0x2780 <_qjs_bc_exit_qjs_bc_cached_get_field_2__236+0x10>
01b0: ldrh	w10, [x4, #0x12]
01b4: lsr	x12, x9, #32
01b8: eor	w12, w12, w9
01bc: eor	w12, w12, w10, lsl #5
01c0: eor	w12, w12, w8
01c4: ubfiz	x13, x12, #5, #10
01c8: add	x0, x11, x13
01cc: ldr	x13, [x0]
01d0: cmp	x9, x13
01d4: b.ne	0x27bc <_qjs_bc_exit_qjs_bc_cached_get_field_5__239+0x8>
01d8: ldr	w13, [x0, #0x8]
01dc: cmp	w13, w8
01e0: b.ne	0x27bc <_qjs_bc_exit_qjs_bc_cached_get_field_5__239+0x8>
01e4: ldr	w13, [x0, #0x14]
01e8: cmp	w13, w10
01ec: b.ne	0x2790 <_qjs_bc_exit_qjs_bc_cached_get_field_0__237+0x8>
01f0: ldr	x8, [x4, #0x20]
01f4: ldr	w9, [x0, #0xc]
01f8: add	x8, x8, x9, lsl #4
01fc: ldp	x0, x1, [x8]
0200: tbz	x1, #0x3f, 0x2748 <_qjs_bc_exit_qjs_bc_cached_get_field_4__234+0x78>
0204: ldur	w8, [x0, #-0x4]
0208: add	w8, w8, #0x1
020c: stur	w8, [x0, #-0x4]
0210: ldur	w8, [x4, #-0x4]
0214: sub	w8, w8, #0x1
0218: stur	w8, [x4, #-0x4]
021c: cmp	w8, #0x0
0220: b.le	0x27b0 <_qjs_bc_exit_qjs_bc_cached_get_field_7__238+0x8>
0224: ldrb	w9, [x20], #0x1
0228: ldr	x9, [x23, w9, uxtw #3]
022c: br	x9
0230: brk	#0x1
0234: mov	x5, #-0x1               ; =-1
0238: b	0x2770 <_qjs_bc_exit_qjs_bc_cached_get_field_2__236>
023c: brk	#0x1
0240: cmp	w11, #0x4
0244: b.ne	0x286c <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
0248: mov	w2, w8
024c: mov	x0, x4
0250: b	0x2788 <_qjs_bc_exit_qjs_bc_cached_get_field_0__237>
0254: brk	#0x1
0258: ldrh	w13, [x0, #0x10]
025c: cmp	w10, w13
0260: b.ne	0x27bc <_qjs_bc_exit_qjs_bc_cached_get_field_5__239+0x8>
0264: mov	w1, w8
0268: mov	x8, #-0x1               ; =-1
026c: stp	x4, x8, [x21, #-0x10]
0270: b	0x27a8 <_qjs_bc_exit_qjs_bc_cached_get_field_7__238>
0274: brk	#0x1
0278: mov	x5, #-0x1               ; =-1
027c: b	0x27b4 <_qjs_bc_exit_qjs_bc_cached_get_field_5__239>
0280: brk	#0x1
0284: lsl	w13, w8, #3
0288: eor	w13, w13, w12, lsr #10
028c: eor	w12, w13, w12
0290: ubfiz	w12, w12, #5, #9
0294: add	x11, x11, x12
0298: add	x0, x11, #0x10, lsl #12 ; =0x10000
029c: ldr	x12, [x0]
02a0: cmp	x9, x12
02a4: b.ne	0x286c <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
02a8: add	x9, x11, #0x10, lsl #12 ; =0x10000
02ac: ldr	w9, [x9, #0x8]
02b0: cmp	w9, w8
02b4: b.ne	0x286c <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
02b8: add	x9, x11, #0x10, lsl #12 ; =0x10000
02bc: ldr	w9, [x9, #0x14]
02c0: cmp	w9, w10
02c4: b.ne	0x2848 <_qjs_bc_exit_qjs_bc_cached_get_field_9__240+0x10>
02c8: ldr	x8, [x4, #0x20]
02cc: add	x9, x11, #0x10, lsl #12 ; =0x10000
02d0: ldr	w9, [x9, #0xc]
02d4: add	x8, x8, x9, lsl #4
02d8: ldp	x0, x1, [x8]
02dc: tbz	x1, #0x3f, 0x2824 <_qjs_bc_exit_qjs_bc_cached_get_field_5__239+0x70>
02e0: ldur	w8, [x0, #-0x4]
02e4: add	w8, w8, #0x1
02e8: stur	w8, [x0, #-0x4]
02ec: ldur	w8, [x4, #-0x4]
02f0: sub	w8, w8, #0x1
02f4: stur	w8, [x4, #-0x4]
02f8: cmp	w8, #0x0
02fc: b.le	0x2884 <_qjs_bc_exit_qjs_bc_cached_get_field_1__242+0x8>
0300: ldrb	w9, [x20], #0x1
0304: ldr	x9, [x23, w9, uxtw #3]
0308: br	x9
030c: brk	#0x1
0310: add	x9, x11, #0x10, lsl #12 ; =0x10000
0314: ldrh	w9, [x9, #0x10]
0318: cmp	w10, w9
031c: b.ne	0x286c <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
0320: mov	w1, w8
0324: mov	x8, #-0x1               ; =-1
0328: stp	x4, x8, [x21, #-0x10]
032c: b	0x2864 <_qjs_bc_exit_qjs_bc_cached_get_field_10__241>
0330: brk	#0x1
0334: mov	w1, w8
0338: mov	x8, #-0x1               ; =-1
033c: stp	x4, x8, [x21, #-0x10]
0340: mov	w2, #0x9                ; =9
0344: b	0x287c <_qjs_bc_exit_qjs_bc_cached_get_field_1__242>
0348: brk	#0x1
034c: mov	x5, #-0x1               ; =-1
0350: b	0x2888 <_qjs_bc_exit_qjs_bc_cached_get_field_8__243>
0354: brk	#0x1
