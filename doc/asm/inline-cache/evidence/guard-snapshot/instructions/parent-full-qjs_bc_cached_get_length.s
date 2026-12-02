0000: mov	x5, x1
0004: mov	x4, x0
0008: ldr	w9, [x20], #0x4
000c: cmn	x1, #0x1
0010: b.ne	0x3a58 <_qjs_bc_exit_qjs_bc_cached_get_length_11__314+0x8>
0014: ldr	x8, [x4, #0x18]
0018: ldr	x8, [x8, #0x38]
001c: cbz	x8, 0x3ba0 <_qjs_bc_exit_qjs_bc_cached_get_length_2__320+0x10>
0020: ldur	x10, [x27, #-0x8]
0024: cbz	x10, 0x3c80 <_qjs_bc_exit_qjs_bc_cached_get_length_10__325+0x8>
0028: ldr	w11, [x10]
002c: cmp	w9, w11
0030: b.hs	0x3ba0 <_qjs_bc_exit_qjs_bc_cached_get_length_2__320+0x10>
0034: mov	w9, w9
0038: add	x9, x10, x9, lsl #6
003c: mov	x0, x9
0040: ldr	x10, [x0, #0x28]!
0044: cmp	x8, x10
0048: b.ne	0x397c <_qjs_bc_cached_get_length+0x68>
004c: ldrh	w10, [x4, #0x12]
0050: ldr	w11, [x9, #0x3c]
0054: cmp	w11, w10
0058: b.eq	0x3a90 <_qjs_bc_exit_qjs_bc_cached_get_length_15__315+0x10>
005c: ldrh	w11, [x9, #0x38]
0060: cmp	w10, w11
0064: b.eq	0x3ad4 <_qjs_bc_exit_qjs_bc_cached_get_length_3__316+0x10>
0068: ldrb	w10, [x9, #0x22]
006c: cmp	w10, #0x2
0070: b.ne	0x3ae8 <_qjs_bc_exit_qjs_bc_cached_get_length_4__317+0x8>
0074: ldrb	w10, [x9, #0x23]
0078: cmp	x10, #0x2
007c: b.lo	0x3c80 <_qjs_bc_exit_qjs_bc_cached_get_length_10__325+0x8>
0080: ldr	x11, [x9, #0x48]
0084: sub	x9, x10, #0x1
0088: add	x0, x11, #0x20
008c: add	x10, x11, #0x34
0090: b	0x39b8 <_qjs_bc_cached_get_length+0xa4>
0094: add	x0, x0, #0x20
0098: add	x10, x10, #0x20
009c: subs	x9, x9, #0x1
00a0: b.eq	0x3c80 <_qjs_bc_exit_qjs_bc_cached_get_length_10__325+0x8>
00a4: ldur	x11, [x10, #-0x14]
00a8: cmp	x8, x11
00ac: b.ne	0x39a8 <_qjs_bc_cached_get_length+0x94>
00b0: ldrh	w11, [x4, #0x12]
00b4: ldr	w12, [x10]
00b8: cmp	w12, w11
00bc: b.eq	0x39f4 <_qjs_bc_exit_qjs_bc_cached_get_length_13__312+0x8>
00c0: ldurh	w12, [x10, #-0x4]
00c4: cmp	w11, w12
00c8: b.ne	0x39a8 <_qjs_bc_cached_get_length+0x94>
00cc: mov	x8, #-0x1               ; =-1
00d0: stp	x4, x8, [x21, #-0x10]
00d4: mov	w1, #0x32               ; =50
00d8: b	0x39ec <_qjs_bc_exit_qjs_bc_cached_get_length_13__312>
00dc: brk	#0x1
00e0: ldr	x8, [x4, #0x20]
00e4: ldur	w9, [x10, #-0x8]
00e8: add	x8, x8, x9, lsl #4
00ec: ldp	x0, x1, [x8]
00f0: tbnz	x1, #0x3f, 0x3a2c <_qjs_bc_exit_qjs_bc_cached_get_length_12__313+0x10>
00f4: ldur	w8, [x4, #-0x4]
00f8: sub	w8, w8, #0x1
00fc: stur	w8, [x4, #-0x4]
0100: cmp	w8, #0x0
0104: b.le	0x3a4c <_qjs_bc_exit_qjs_bc_cached_get_length_12__313+0x30>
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
0134: b.gt	0x3a1c <_qjs_bc_exit_qjs_bc_cached_get_length_12__313>
0138: mov	x5, #-0x1               ; =-1
013c: b	0x3a50 <_qjs_bc_exit_qjs_bc_cached_get_length_11__314>
0140: brk	#0x1
0144: add	x8, x5, #0x7
0148: cmp	x8, #0x2
014c: b.hs	0x3ba0 <_qjs_bc_exit_qjs_bc_cached_get_length_2__320+0x10>
0150: ldp	w9, w8, [x4, #-0x4]
0154: sub	w9, w9, #0x1
0158: stur	w9, [x4, #-0x4]
015c: and	x0, x8, #0x7fffffff
0160: cmp	w9, #0x0
0164: b.le	0x3b80 <_qjs_bc_exit_qjs_bc_cached_get_length_6__318+0x10>
0168: mov	x1, #0x0                ; =0
016c: ldrb	w9, [x20], #0x1
0170: ldr	x9, [x23, w9, uxtw #3]
0174: br	x9
0178: brk	#0x1
017c: ldr	x8, [x4, #0x20]
0180: ldr	w9, [x9, #0x34]
0184: add	x8, x8, x9, lsl #4
0188: ldp	x0, x1, [x8]
018c: tbz	x1, #0x3f, 0x3ab0 <_qjs_bc_exit_qjs_bc_cached_get_length_15__315+0x30>
0190: ldur	w8, [x0, #-0x4]
0194: add	w8, w8, #0x1
0198: stur	w8, [x0, #-0x4]
019c: ldur	w8, [x4, #-0x4]
01a0: sub	w8, w8, #0x1
01a4: stur	w8, [x4, #-0x4]
01a8: cmp	w8, #0x0
01ac: b.le	0x3b8c <_qjs_bc_exit_qjs_bc_cached_get_length_14__319+0x8>
01b0: ldrb	w9, [x20], #0x1
01b4: ldr	x9, [x23, w9, uxtw #3]
01b8: br	x9
01bc: brk	#0x1
01c0: mov	x8, #-0x1               ; =-1
01c4: stp	x4, x8, [x21, #-0x10]
01c8: mov	w1, #0x32               ; =50
01cc: b	0x3ae0 <_qjs_bc_exit_qjs_bc_cached_get_length_4__317>
01d0: brk	#0x1
01d4: cmp	w10, #0x3
01d8: b.ne	0x3b98 <_qjs_bc_exit_qjs_bc_cached_get_length_2__320+0x8>
01dc: ldr	x10, [x24, #0x5a8]
01e0: cbz	x10, 0x3ba0 <_qjs_bc_exit_qjs_bc_cached_get_length_2__320+0x10>
01e4: ldrh	w9, [x4, #0x12]
01e8: lsr	x11, x8, #32
01ec: eor	w11, w11, w8
01f0: eor	w11, w11, w9, lsl #5
01f4: mov	w12, #0x32              ; =50
01f8: eor	w12, w11, w12
01fc: ubfiz	x13, x12, #5, #10
0200: add	x0, x10, x13
0204: ldr	x13, [x0]
0208: cmp	x8, x13
020c: b.ne	0x3be0 <_qjs_bc_exit_qjs_bc_cached_get_length_5__323+0x8>
0210: ldr	w13, [x0, #0x8]
0214: cmp	w13, #0x32
0218: b.ne	0x3be0 <_qjs_bc_exit_qjs_bc_cached_get_length_5__323+0x8>
021c: ldr	w13, [x0, #0x14]
0220: cmp	w13, w9
0224: b.ne	0x3bb4 <_qjs_bc_exit_qjs_bc_cached_get_length_0__321+0x8>
0228: ldr	x8, [x4, #0x20]
022c: ldr	w9, [x0, #0xc]
0230: add	x8, x8, x9, lsl #4
0234: ldp	x0, x1, [x8]
0238: tbz	x1, #0x3f, 0x3b5c <_qjs_bc_exit_qjs_bc_cached_get_length_4__317+0x7c>
023c: ldur	w8, [x0, #-0x4]
0240: add	w8, w8, #0x1
0244: stur	w8, [x0, #-0x4]
0248: ldur	w8, [x4, #-0x4]
024c: sub	w8, w8, #0x1
0250: stur	w8, [x4, #-0x4]
0254: cmp	w8, #0x0
0258: b.le	0x3bd4 <_qjs_bc_exit_qjs_bc_cached_get_length_7__322+0x8>
025c: ldrb	w9, [x20], #0x1
0260: ldr	x9, [x23, w9, uxtw #3]
0264: br	x9
0268: brk	#0x1
026c: mov	x1, #0x0                ; =0
0270: b	0x3b84 <_qjs_bc_exit_qjs_bc_cached_get_length_14__319>
0274: brk	#0x1
0278: mov	x5, #-0x1               ; =-1
027c: b	0x3b90 <_qjs_bc_exit_qjs_bc_cached_get_length_2__320>
0280: brk	#0x1
0284: cmp	w10, #0x4
0288: b.ne	0x3c80 <_qjs_bc_exit_qjs_bc_cached_get_length_10__325+0x8>
028c: mov	w2, #0x32               ; =50
0290: mov	x0, x4
0294: mov	x1, x5
0298: b	0x3bac <_qjs_bc_exit_qjs_bc_cached_get_length_0__321>
029c: brk	#0x1
02a0: ldrh	w13, [x0, #0x10]
02a4: cmp	w9, w13
02a8: b.ne	0x3be0 <_qjs_bc_exit_qjs_bc_cached_get_length_5__323+0x8>
02ac: mov	x8, #-0x1               ; =-1
02b0: stp	x4, x8, [x21, #-0x10]
02b4: mov	w1, #0x32               ; =50
02b8: b	0x3bcc <_qjs_bc_exit_qjs_bc_cached_get_length_7__322>
02bc: brk	#0x1
02c0: mov	x5, #-0x1               ; =-1
02c4: b	0x3bd8 <_qjs_bc_exit_qjs_bc_cached_get_length_5__323>
02c8: brk	#0x1
02cc: eor	w11, w12, w11, lsr #10
02d0: ubfiz	w11, w11, #5, #9
02d4: mov	w12, #0x3200            ; =12800
02d8: movk	w12, #0x1, lsl #16
02dc: eor	x11, x11, x12
02e0: add	x0, x10, x11
02e4: ldr	x10, [x0]
02e8: cmp	x8, x10
02ec: b.ne	0x3c80 <_qjs_bc_exit_qjs_bc_cached_get_length_10__325+0x8>
02f0: ldr	w8, [x0, #0x8]
02f4: cmp	w8, #0x32
02f8: b.ne	0x3c80 <_qjs_bc_exit_qjs_bc_cached_get_length_10__325+0x8>
02fc: ldr	w8, [x0, #0x14]
0300: cmp	w8, w9
0304: b.ne	0x3c60 <_qjs_bc_exit_qjs_bc_cached_get_length_9__324+0x10>
0308: ldr	x8, [x4, #0x20]
030c: ldr	w9, [x0, #0xc]
0310: add	x8, x8, x9, lsl #4
0314: ldp	x0, x1, [x8]
0318: tbz	x1, #0x3f, 0x3c3c <_qjs_bc_exit_qjs_bc_cached_get_length_5__323+0x64>
031c: ldur	w8, [x0, #-0x4]
0320: add	w8, w8, #0x1
0324: stur	w8, [x0, #-0x4]
0328: ldur	w8, [x4, #-0x4]
032c: sub	w8, w8, #0x1
0330: stur	w8, [x4, #-0x4]
0334: cmp	w8, #0x0
0338: b.le	0x3c98 <_qjs_bc_exit_qjs_bc_cached_get_length_1__326+0x8>
033c: ldrb	w9, [x20], #0x1
0340: ldr	x9, [x23, w9, uxtw #3]
0344: br	x9
0348: brk	#0x1
034c: ldrh	w8, [x0, #0x10]
0350: cmp	w9, w8
0354: b.ne	0x3c80 <_qjs_bc_exit_qjs_bc_cached_get_length_10__325+0x8>
0358: mov	x8, #-0x1               ; =-1
035c: stp	x4, x8, [x21, #-0x10]
0360: mov	w1, #0x32               ; =50
0364: b	0x3c78 <_qjs_bc_exit_qjs_bc_cached_get_length_10__325>
0368: brk	#0x1
036c: mov	x8, #-0x1               ; =-1
0370: stp	x4, x8, [x21, #-0x10]
0374: mov	w1, #0x32               ; =50
0378: mov	w2, #0x5                ; =5
037c: b	0x3c90 <_qjs_bc_exit_qjs_bc_cached_get_length_1__326>
0380: brk	#0x1
0384: mov	x5, #-0x1               ; =-1
0388: b	0x3c9c <_qjs_bc_exit_qjs_bc_cached_get_length_8__327>
038c: brk	#0x1
