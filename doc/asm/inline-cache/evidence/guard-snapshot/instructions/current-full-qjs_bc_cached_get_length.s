0000: mov	x5, x1
0004: mov	x4, x0
0008: ldr	w9, [x20], #0x4
000c: cmn	x1, #0x1
0010: b.ne	0x39f0 <_qjs_bc_exit_qjs_bc_cached_get_length_11__314+0x8>
0014: ldr	x8, [x4, #0x18]
0018: ldr	x8, [x8, #0x38]
001c: cbz	x8, 0x3b38 <_qjs_bc_exit_qjs_bc_cached_get_length_2__320+0x10>
0020: ldur	x10, [x27, #-0x8]
0024: cbz	x10, 0x3c10 <_qjs_bc_exit_qjs_bc_cached_get_length_10__325+0x8>
0028: ldr	w11, [x10]
002c: cmp	w9, w11
0030: b.hs	0x3b38 <_qjs_bc_exit_qjs_bc_cached_get_length_2__320+0x10>
0034: mov	w9, w9
0038: add	x9, x10, x9, lsl #6
003c: mov	x0, x9
0040: ldr	x10, [x0, #0x28]!
0044: cmp	x8, x10
0048: b.ne	0x3918 <_qjs_bc_cached_get_length+0x64>
004c: ldrh	w10, [x4, #0x12]
0050: ldr	w2, [x9, #0x3c]
0054: cmp	w2, w10
0058: b.eq	0x3a28 <_qjs_bc_exit_qjs_bc_cached_get_length_15__315+0x10>
005c: cmp	w10, w2, uxth
0060: b.eq	0x3a6c <_qjs_bc_exit_qjs_bc_cached_get_length_3__316+0x10>
0064: ldrb	w10, [x9, #0x22]
0068: cmp	w10, #0x2
006c: b.ne	0x3a80 <_qjs_bc_exit_qjs_bc_cached_get_length_4__317+0x8>
0070: ldrb	w10, [x9, #0x23]
0074: cmp	x10, #0x2
0078: b.lo	0x3c10 <_qjs_bc_exit_qjs_bc_cached_get_length_10__325+0x8>
007c: ldr	x11, [x9, #0x48]
0080: sub	x9, x10, #0x1
0084: add	x0, x11, #0x20
0088: add	x10, x11, #0x34
008c: b	0x3954 <_qjs_bc_cached_get_length+0xa0>
0090: add	x0, x0, #0x20
0094: add	x10, x10, #0x20
0098: subs	x9, x9, #0x1
009c: b.eq	0x3c10 <_qjs_bc_exit_qjs_bc_cached_get_length_10__325+0x8>
00a0: ldur	x11, [x10, #-0x14]
00a4: cmp	x8, x11
00a8: b.ne	0x3944 <_qjs_bc_cached_get_length+0x90>
00ac: ldrh	w11, [x4, #0x12]
00b0: ldr	w2, [x10]
00b4: cmp	w2, w11
00b8: b.eq	0x398c <_qjs_bc_exit_qjs_bc_cached_get_length_13__312+0x8>
00bc: cmp	w11, w2, uxth
00c0: b.ne	0x3944 <_qjs_bc_cached_get_length+0x90>
00c4: mov	x8, #-0x1               ; =-1
00c8: stp	x4, x8, [x21, #-0x10]
00cc: mov	w1, #0x32               ; =50
00d0: b	0x3984 <_qjs_bc_exit_qjs_bc_cached_get_length_13__312>
00d4: brk	#0x1
00d8: ldr	x8, [x4, #0x20]
00dc: ldur	w9, [x10, #-0x8]
00e0: add	x8, x8, x9, lsl #4
00e4: ldp	x0, x1, [x8]
00e8: tbnz	x1, #0x3f, 0x39c4 <_qjs_bc_exit_qjs_bc_cached_get_length_12__313+0x10>
00ec: ldur	w8, [x4, #-0x4]
00f0: sub	w8, w8, #0x1
00f4: stur	w8, [x4, #-0x4]
00f8: cmp	w8, #0x0
00fc: b.le	0x39e4 <_qjs_bc_exit_qjs_bc_cached_get_length_12__313+0x30>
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
012c: b.gt	0x39b4 <_qjs_bc_exit_qjs_bc_cached_get_length_12__313>
0130: mov	x5, #-0x1               ; =-1
0134: b	0x39e8 <_qjs_bc_exit_qjs_bc_cached_get_length_11__314>
0138: brk	#0x1
013c: add	x8, x5, #0x7
0140: cmp	x8, #0x2
0144: b.hs	0x3b38 <_qjs_bc_exit_qjs_bc_cached_get_length_2__320+0x10>
0148: ldp	w9, w8, [x4, #-0x4]
014c: sub	w9, w9, #0x1
0150: stur	w9, [x4, #-0x4]
0154: and	x0, x8, #0x7fffffff
0158: cmp	w9, #0x0
015c: b.le	0x3b18 <_qjs_bc_exit_qjs_bc_cached_get_length_6__318+0x10>
0160: mov	x1, #0x0                ; =0
0164: ldrb	w9, [x20], #0x1
0168: ldr	x9, [x23, w9, uxtw #3]
016c: br	x9
0170: brk	#0x1
0174: ldr	x8, [x4, #0x20]
0178: ldr	w9, [x9, #0x34]
017c: add	x8, x8, x9, lsl #4
0180: ldp	x0, x1, [x8]
0184: tbz	x1, #0x3f, 0x3a48 <_qjs_bc_exit_qjs_bc_cached_get_length_15__315+0x30>
0188: ldur	w8, [x0, #-0x4]
018c: add	w8, w8, #0x1
0190: stur	w8, [x0, #-0x4]
0194: ldur	w8, [x4, #-0x4]
0198: sub	w8, w8, #0x1
019c: stur	w8, [x4, #-0x4]
01a0: cmp	w8, #0x0
01a4: b.le	0x3b24 <_qjs_bc_exit_qjs_bc_cached_get_length_14__319+0x8>
01a8: ldrb	w9, [x20], #0x1
01ac: ldr	x9, [x23, w9, uxtw #3]
01b0: br	x9
01b4: brk	#0x1
01b8: mov	x8, #-0x1               ; =-1
01bc: stp	x4, x8, [x21, #-0x10]
01c0: mov	w1, #0x32               ; =50
01c4: b	0x3a78 <_qjs_bc_exit_qjs_bc_cached_get_length_4__317>
01c8: brk	#0x1
01cc: cmp	w10, #0x3
01d0: b.ne	0x3b30 <_qjs_bc_exit_qjs_bc_cached_get_length_2__320+0x8>
01d4: ldr	x10, [x24, #0x5a8]
01d8: cbz	x10, 0x3b38 <_qjs_bc_exit_qjs_bc_cached_get_length_2__320+0x10>
01dc: ldrh	w9, [x4, #0x12]
01e0: lsr	x11, x8, #32
01e4: eor	w11, w11, w8
01e8: eor	w11, w11, w9, lsl #5
01ec: mov	w12, #0x32              ; =50
01f0: eor	w12, w11, w12
01f4: ubfiz	x13, x12, #5, #10
01f8: add	x0, x10, x13
01fc: ldr	x13, [x0]
0200: cmp	x8, x13
0204: b.ne	0x3b74 <_qjs_bc_exit_qjs_bc_cached_get_length_5__323+0x8>
0208: ldr	w13, [x0, #0x8]
020c: cmp	w13, #0x32
0210: b.ne	0x3b74 <_qjs_bc_exit_qjs_bc_cached_get_length_5__323+0x8>
0214: ldr	w2, [x0, #0x14]
0218: cmp	w2, w9
021c: b.ne	0x3b4c <_qjs_bc_exit_qjs_bc_cached_get_length_0__321+0x8>
0220: ldr	x8, [x4, #0x20]
0224: ldr	w9, [x0, #0xc]
0228: add	x8, x8, x9, lsl #4
022c: ldp	x0, x1, [x8]
0230: tbz	x1, #0x3f, 0x3af4 <_qjs_bc_exit_qjs_bc_cached_get_length_4__317+0x7c>
0234: ldur	w8, [x0, #-0x4]
0238: add	w8, w8, #0x1
023c: stur	w8, [x0, #-0x4]
0240: ldur	w8, [x4, #-0x4]
0244: sub	w8, w8, #0x1
0248: stur	w8, [x4, #-0x4]
024c: cmp	w8, #0x0
0250: b.le	0x3b68 <_qjs_bc_exit_qjs_bc_cached_get_length_7__322+0x8>
0254: ldrb	w9, [x20], #0x1
0258: ldr	x9, [x23, w9, uxtw #3]
025c: br	x9
0260: brk	#0x1
0264: mov	x1, #0x0                ; =0
0268: b	0x3b1c <_qjs_bc_exit_qjs_bc_cached_get_length_14__319>
026c: brk	#0x1
0270: mov	x5, #-0x1               ; =-1
0274: b	0x3b28 <_qjs_bc_exit_qjs_bc_cached_get_length_2__320>
0278: brk	#0x1
027c: cmp	w10, #0x4
0280: b.ne	0x3c10 <_qjs_bc_exit_qjs_bc_cached_get_length_10__325+0x8>
0284: mov	w2, #0x32               ; =50
0288: mov	x0, x4
028c: mov	x1, x5
0290: b	0x3b44 <_qjs_bc_exit_qjs_bc_cached_get_length_0__321>
0294: brk	#0x1
0298: cmp	w9, w2, uxth
029c: b.ne	0x3b74 <_qjs_bc_exit_qjs_bc_cached_get_length_5__323+0x8>
02a0: mov	x8, #-0x1               ; =-1
02a4: stp	x4, x8, [x21, #-0x10]
02a8: mov	w1, #0x32               ; =50
02ac: b	0x3b60 <_qjs_bc_exit_qjs_bc_cached_get_length_7__322>
02b0: brk	#0x1
02b4: mov	x5, #-0x1               ; =-1
02b8: b	0x3b6c <_qjs_bc_exit_qjs_bc_cached_get_length_5__323>
02bc: brk	#0x1
02c0: eor	w11, w12, w11, lsr #10
02c4: ubfiz	w11, w11, #5, #9
02c8: mov	w12, #0x3200            ; =12800
02cc: movk	w12, #0x1, lsl #16
02d0: eor	x11, x11, x12
02d4: add	x0, x10, x11
02d8: ldr	x10, [x0]
02dc: cmp	x8, x10
02e0: b.ne	0x3c10 <_qjs_bc_exit_qjs_bc_cached_get_length_10__325+0x8>
02e4: ldr	w8, [x0, #0x8]
02e8: cmp	w8, #0x32
02ec: b.ne	0x3c10 <_qjs_bc_exit_qjs_bc_cached_get_length_10__325+0x8>
02f0: ldr	w2, [x0, #0x14]
02f4: cmp	w2, w9
02f8: b.ne	0x3bf4 <_qjs_bc_exit_qjs_bc_cached_get_length_9__324+0x10>
02fc: ldr	x8, [x4, #0x20]
0300: ldr	w9, [x0, #0xc]
0304: add	x8, x8, x9, lsl #4
0308: ldp	x0, x1, [x8]
030c: tbz	x1, #0x3f, 0x3bd0 <_qjs_bc_exit_qjs_bc_cached_get_length_5__323+0x64>
0310: ldur	w8, [x0, #-0x4]
0314: add	w8, w8, #0x1
0318: stur	w8, [x0, #-0x4]
031c: ldur	w8, [x4, #-0x4]
0320: sub	w8, w8, #0x1
0324: stur	w8, [x4, #-0x4]
0328: cmp	w8, #0x0
032c: b.le	0x3c28 <_qjs_bc_exit_qjs_bc_cached_get_length_1__326+0x8>
0330: ldrb	w9, [x20], #0x1
0334: ldr	x9, [x23, w9, uxtw #3]
0338: br	x9
033c: brk	#0x1
0340: cmp	w9, w2, uxth
0344: b.ne	0x3c10 <_qjs_bc_exit_qjs_bc_cached_get_length_10__325+0x8>
0348: mov	x8, #-0x1               ; =-1
034c: stp	x4, x8, [x21, #-0x10]
0350: mov	w1, #0x32               ; =50
0354: b	0x3c08 <_qjs_bc_exit_qjs_bc_cached_get_length_10__325>
0358: brk	#0x1
035c: mov	x8, #-0x1               ; =-1
0360: stp	x4, x8, [x21, #-0x10]
0364: mov	w1, #0x32               ; =50
0368: mov	w2, #0x5                ; =5
036c: b	0x3c20 <_qjs_bc_exit_qjs_bc_cached_get_length_1__326>
0370: brk	#0x1
0374: mov	x5, #-0x1               ; =-1
0378: b	0x3c2c <_qjs_bc_exit_qjs_bc_cached_get_length_8__327>
037c: brk	#0x1
