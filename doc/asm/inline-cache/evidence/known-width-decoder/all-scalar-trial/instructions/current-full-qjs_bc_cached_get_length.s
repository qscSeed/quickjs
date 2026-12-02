0000: mov	x5, x1
0004: mov	x4, x0
0008: ldr	w9, [x20], #0x4
000c: cmn	x1, #0x1
0010: b.ne	0x3a00 <_qjs_bc_exit_qjs_bc_cached_get_length_11__314+0x8>
0014: ldr	x8, [x4, #0x18]
0018: ldr	x8, [x8, #0x38]
001c: cbz	x8, 0x3b48 <_qjs_bc_exit_qjs_bc_cached_get_length_2__320+0x10>
0020: ldur	x10, [x27, #-0x8]
0024: cbz	x10, 0x3c28 <_qjs_bc_exit_qjs_bc_cached_get_length_10__325+0x8>
0028: ldr	w11, [x10]
002c: cmp	w11, w9
0030: b.ls	0x3b48 <_qjs_bc_exit_qjs_bc_cached_get_length_2__320+0x10>
0034: add	x9, x10, x9, lsl #6
0038: mov	x0, x9
003c: ldr	x10, [x0, #0x28]!
0040: cmp	x8, x10
0044: b.ne	0x3924 <_qjs_bc_cached_get_length+0x64>
0048: ldrh	w10, [x4, #0x12]
004c: ldr	w11, [x9, #0x3c]
0050: cmp	w11, w10
0054: b.eq	0x3a38 <_qjs_bc_exit_qjs_bc_cached_get_length_15__315+0x10>
0058: ldrh	w11, [x9, #0x38]
005c: cmp	w10, w11
0060: b.eq	0x3a7c <_qjs_bc_exit_qjs_bc_cached_get_length_3__316+0x10>
0064: ldrb	w10, [x9, #0x22]
0068: cmp	w10, #0x2
006c: b.ne	0x3a90 <_qjs_bc_exit_qjs_bc_cached_get_length_4__317+0x8>
0070: ldrb	w10, [x9, #0x23]
0074: cmp	x10, #0x2
0078: b.lo	0x3c28 <_qjs_bc_exit_qjs_bc_cached_get_length_10__325+0x8>
007c: ldr	x11, [x9, #0x48]
0080: sub	x9, x10, #0x1
0084: add	x0, x11, #0x20
0088: add	x10, x11, #0x34
008c: b	0x3960 <_qjs_bc_cached_get_length+0xa0>
0090: add	x0, x0, #0x20
0094: add	x10, x10, #0x20
0098: subs	x9, x9, #0x1
009c: b.eq	0x3c28 <_qjs_bc_exit_qjs_bc_cached_get_length_10__325+0x8>
00a0: ldur	x11, [x10, #-0x14]
00a4: cmp	x8, x11
00a8: b.ne	0x3950 <_qjs_bc_cached_get_length+0x90>
00ac: ldrh	w11, [x4, #0x12]
00b0: ldr	w12, [x10]
00b4: cmp	w12, w11
00b8: b.eq	0x399c <_qjs_bc_exit_qjs_bc_cached_get_length_13__312+0x8>
00bc: ldurh	w12, [x10, #-0x4]
00c0: cmp	w11, w12
00c4: b.ne	0x3950 <_qjs_bc_cached_get_length+0x90>
00c8: mov	x8, #-0x1               ; =-1
00cc: stp	x4, x8, [x21, #-0x10]
00d0: mov	w1, #0x32               ; =50
00d4: b	0x3994 <_qjs_bc_exit_qjs_bc_cached_get_length_13__312>
00d8: brk	#0x1
00dc: ldr	x8, [x4, #0x20]
00e0: ldur	w9, [x10, #-0x8]
00e4: add	x8, x8, x9, lsl #4
00e8: ldp	x0, x1, [x8]
00ec: tbnz	x1, #0x3f, 0x39d4 <_qjs_bc_exit_qjs_bc_cached_get_length_12__313+0x10>
00f0: ldur	w8, [x4, #-0x4]
00f4: sub	w8, w8, #0x1
00f8: stur	w8, [x4, #-0x4]
00fc: cmp	w8, #0x0
0100: b.le	0x39f4 <_qjs_bc_exit_qjs_bc_cached_get_length_12__313+0x30>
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
0130: b.gt	0x39c4 <_qjs_bc_exit_qjs_bc_cached_get_length_12__313>
0134: mov	x5, #-0x1               ; =-1
0138: b	0x39f8 <_qjs_bc_exit_qjs_bc_cached_get_length_11__314>
013c: brk	#0x1
0140: add	x8, x5, #0x7
0144: cmp	x8, #0x2
0148: b.hs	0x3b48 <_qjs_bc_exit_qjs_bc_cached_get_length_2__320+0x10>
014c: ldp	w9, w8, [x4, #-0x4]
0150: sub	w9, w9, #0x1
0154: stur	w9, [x4, #-0x4]
0158: and	x0, x8, #0x7fffffff
015c: cmp	w9, #0x0
0160: b.le	0x3b28 <_qjs_bc_exit_qjs_bc_cached_get_length_6__318+0x10>
0164: mov	x1, #0x0                ; =0
0168: ldrb	w9, [x20], #0x1
016c: ldr	x9, [x23, w9, uxtw #3]
0170: br	x9
0174: brk	#0x1
0178: ldr	x8, [x4, #0x20]
017c: ldr	w9, [x9, #0x34]
0180: add	x8, x8, x9, lsl #4
0184: ldp	x0, x1, [x8]
0188: tbz	x1, #0x3f, 0x3a58 <_qjs_bc_exit_qjs_bc_cached_get_length_15__315+0x30>
018c: ldur	w8, [x0, #-0x4]
0190: add	w8, w8, #0x1
0194: stur	w8, [x0, #-0x4]
0198: ldur	w8, [x4, #-0x4]
019c: sub	w8, w8, #0x1
01a0: stur	w8, [x4, #-0x4]
01a4: cmp	w8, #0x0
01a8: b.le	0x3b34 <_qjs_bc_exit_qjs_bc_cached_get_length_14__319+0x8>
01ac: ldrb	w9, [x20], #0x1
01b0: ldr	x9, [x23, w9, uxtw #3]
01b4: br	x9
01b8: brk	#0x1
01bc: mov	x8, #-0x1               ; =-1
01c0: stp	x4, x8, [x21, #-0x10]
01c4: mov	w1, #0x32               ; =50
01c8: b	0x3a88 <_qjs_bc_exit_qjs_bc_cached_get_length_4__317>
01cc: brk	#0x1
01d0: cmp	w10, #0x3
01d4: b.ne	0x3b40 <_qjs_bc_exit_qjs_bc_cached_get_length_2__320+0x8>
01d8: ldr	x10, [x24, #0x5a8]
01dc: cbz	x10, 0x3b48 <_qjs_bc_exit_qjs_bc_cached_get_length_2__320+0x10>
01e0: ldrh	w9, [x4, #0x12]
01e4: lsr	x11, x8, #32
01e8: eor	w11, w11, w8
01ec: eor	w11, w11, w9, lsl #5
01f0: mov	w12, #0x32              ; =50
01f4: eor	w12, w11, w12
01f8: ubfiz	x13, x12, #5, #10
01fc: add	x0, x10, x13
0200: ldr	x13, [x0]
0204: cmp	x8, x13
0208: b.ne	0x3b88 <_qjs_bc_exit_qjs_bc_cached_get_length_5__323+0x8>
020c: ldr	w13, [x0, #0x8]
0210: cmp	w13, #0x32
0214: b.ne	0x3b88 <_qjs_bc_exit_qjs_bc_cached_get_length_5__323+0x8>
0218: ldr	w13, [x0, #0x14]
021c: cmp	w13, w9
0220: b.ne	0x3b5c <_qjs_bc_exit_qjs_bc_cached_get_length_0__321+0x8>
0224: ldr	x8, [x4, #0x20]
0228: ldr	w9, [x0, #0xc]
022c: add	x8, x8, x9, lsl #4
0230: ldp	x0, x1, [x8]
0234: tbz	x1, #0x3f, 0x3b04 <_qjs_bc_exit_qjs_bc_cached_get_length_4__317+0x7c>
0238: ldur	w8, [x0, #-0x4]
023c: add	w8, w8, #0x1
0240: stur	w8, [x0, #-0x4]
0244: ldur	w8, [x4, #-0x4]
0248: sub	w8, w8, #0x1
024c: stur	w8, [x4, #-0x4]
0250: cmp	w8, #0x0
0254: b.le	0x3b7c <_qjs_bc_exit_qjs_bc_cached_get_length_7__322+0x8>
0258: ldrb	w9, [x20], #0x1
025c: ldr	x9, [x23, w9, uxtw #3]
0260: br	x9
0264: brk	#0x1
0268: mov	x1, #0x0                ; =0
026c: b	0x3b2c <_qjs_bc_exit_qjs_bc_cached_get_length_14__319>
0270: brk	#0x1
0274: mov	x5, #-0x1               ; =-1
0278: b	0x3b38 <_qjs_bc_exit_qjs_bc_cached_get_length_2__320>
027c: brk	#0x1
0280: cmp	w10, #0x4
0284: b.ne	0x3c28 <_qjs_bc_exit_qjs_bc_cached_get_length_10__325+0x8>
0288: mov	w2, #0x32               ; =50
028c: mov	x0, x4
0290: mov	x1, x5
0294: b	0x3b54 <_qjs_bc_exit_qjs_bc_cached_get_length_0__321>
0298: brk	#0x1
029c: ldrh	w13, [x0, #0x10]
02a0: cmp	w9, w13
02a4: b.ne	0x3b88 <_qjs_bc_exit_qjs_bc_cached_get_length_5__323+0x8>
02a8: mov	x8, #-0x1               ; =-1
02ac: stp	x4, x8, [x21, #-0x10]
02b0: mov	w1, #0x32               ; =50
02b4: b	0x3b74 <_qjs_bc_exit_qjs_bc_cached_get_length_7__322>
02b8: brk	#0x1
02bc: mov	x5, #-0x1               ; =-1
02c0: b	0x3b80 <_qjs_bc_exit_qjs_bc_cached_get_length_5__323>
02c4: brk	#0x1
02c8: eor	w11, w12, w11, lsr #10
02cc: ubfiz	w11, w11, #5, #9
02d0: mov	w12, #0x3200            ; =12800
02d4: movk	w12, #0x1, lsl #16
02d8: eor	x11, x11, x12
02dc: add	x0, x10, x11
02e0: ldr	x10, [x0]
02e4: cmp	x8, x10
02e8: b.ne	0x3c28 <_qjs_bc_exit_qjs_bc_cached_get_length_10__325+0x8>
02ec: ldr	w8, [x0, #0x8]
02f0: cmp	w8, #0x32
02f4: b.ne	0x3c28 <_qjs_bc_exit_qjs_bc_cached_get_length_10__325+0x8>
02f8: ldr	w8, [x0, #0x14]
02fc: cmp	w8, w9
0300: b.ne	0x3c08 <_qjs_bc_exit_qjs_bc_cached_get_length_9__324+0x10>
0304: ldr	x8, [x4, #0x20]
0308: ldr	w9, [x0, #0xc]
030c: add	x8, x8, x9, lsl #4
0310: ldp	x0, x1, [x8]
0314: tbz	x1, #0x3f, 0x3be4 <_qjs_bc_exit_qjs_bc_cached_get_length_5__323+0x64>
0318: ldur	w8, [x0, #-0x4]
031c: add	w8, w8, #0x1
0320: stur	w8, [x0, #-0x4]
0324: ldur	w8, [x4, #-0x4]
0328: sub	w8, w8, #0x1
032c: stur	w8, [x4, #-0x4]
0330: cmp	w8, #0x0
0334: b.le	0x3c40 <_qjs_bc_exit_qjs_bc_cached_get_length_1__326+0x8>
0338: ldrb	w9, [x20], #0x1
033c: ldr	x9, [x23, w9, uxtw #3]
0340: br	x9
0344: brk	#0x1
0348: ldrh	w8, [x0, #0x10]
034c: cmp	w9, w8
0350: b.ne	0x3c28 <_qjs_bc_exit_qjs_bc_cached_get_length_10__325+0x8>
0354: mov	x8, #-0x1               ; =-1
0358: stp	x4, x8, [x21, #-0x10]
035c: mov	w1, #0x32               ; =50
0360: b	0x3c20 <_qjs_bc_exit_qjs_bc_cached_get_length_10__325>
0364: brk	#0x1
0368: mov	x8, #-0x1               ; =-1
036c: stp	x4, x8, [x21, #-0x10]
0370: mov	w1, #0x32               ; =50
0374: mov	w2, #0x5                ; =5
0378: b	0x3c38 <_qjs_bc_exit_qjs_bc_cached_get_length_1__326>
037c: brk	#0x1
0380: mov	x5, #-0x1               ; =-1
0384: b	0x3c44 <_qjs_bc_exit_qjs_bc_cached_get_length_8__327>
0388: brk	#0x1
