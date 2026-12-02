0000: mov	x5, x1
0004: mov	x4, x0
0008: ldr	w9, [x20], #0x4
000c: cmn	x1, #0x1
0010: b.ne	0x3c94 <_qjs_bc_exit_qjs_bc_cached_get_length_13__322+0x8>
0014: ldr	x8, [x4, #0x18]
0018: ldr	x8, [x8, #0x38]
001c: cbz	x8, 0x3e2c <_qjs_bc_exit_qjs_bc_cached_get_length_4__330+0x10>
0020: ldur	x10, [x27, #-0x8]
0024: cbz	x10, 0x3f0c <_qjs_bc_exit_qjs_bc_cached_get_length_12__335+0x8>
0028: ldr	w11, [x10]
002c: cmp	w9, w11
0030: b.hs	0x3e2c <_qjs_bc_exit_qjs_bc_cached_get_length_4__330+0x10>
0034: add	x11, x10, w9, uxtw #4
0038: ldr	x12, [x11, #0x20]
003c: cmp	x8, x12
0040: b.ne	0x3b80 <_qjs_bc_cached_get_length+0x54>
0044: ldr	x11, [x11, #0x28]
0048: ldrh	w12, [x4, #0x12]
004c: cmp	w11, w12
0050: b.eq	0x3ccc <_qjs_bc_exit_qjs_bc_cached_get_length_17__323+0x10>
0054: mov	w9, w9
0058: ldr	x10, [x10, #0x18]
005c: add	x9, x10, x9, lsl #6
0060: mov	x0, x9
0064: ldr	x10, [x0, #0x10]!
0068: cmp	x8, x10
006c: b.ne	0x3bb8 <_qjs_bc_cached_get_length+0x8c>
0070: ldrh	w10, [x4, #0x12]
0074: ldr	w11, [x9, #0x24]
0078: cmp	w11, w10
007c: b.eq	0x3d10 <_qjs_bc_exit_qjs_bc_cached_get_length_3__324+0x10>
0080: ldrh	w11, [x9, #0x20]
0084: cmp	w10, w11
0088: b.eq	0x3d54 <_qjs_bc_exit_qjs_bc_cached_get_length_5__325+0x10>
008c: ldrb	w10, [x9, #0xa]
0090: cmp	w10, #0x2
0094: b.ne	0x3d68 <_qjs_bc_exit_qjs_bc_cached_get_length_6__326+0x8>
0098: ldrb	w10, [x9, #0xb]
009c: cmp	x10, #0x2
00a0: b.lo	0x3f0c <_qjs_bc_exit_qjs_bc_cached_get_length_12__335+0x8>
00a4: ldr	x11, [x9, #0x30]
00a8: sub	x9, x10, #0x1
00ac: add	x0, x11, #0x20
00b0: add	x10, x11, #0x34
00b4: b	0x3bf4 <_qjs_bc_cached_get_length+0xc8>
00b8: add	x0, x0, #0x20
00bc: add	x10, x10, #0x20
00c0: subs	x9, x9, #0x1
00c4: b.eq	0x3f0c <_qjs_bc_exit_qjs_bc_cached_get_length_12__335+0x8>
00c8: ldur	x11, [x10, #-0x14]
00cc: cmp	x8, x11
00d0: b.ne	0x3be4 <_qjs_bc_cached_get_length+0xb8>
00d4: ldrh	w11, [x4, #0x12]
00d8: ldr	w12, [x10]
00dc: cmp	w12, w11
00e0: b.eq	0x3c30 <_qjs_bc_exit_qjs_bc_cached_get_length_15__320+0x8>
00e4: ldurh	w12, [x10, #-0x4]
00e8: cmp	w11, w12
00ec: b.ne	0x3be4 <_qjs_bc_cached_get_length+0xb8>
00f0: mov	x8, #-0x1               ; =-1
00f4: stp	x4, x8, [x21, #-0x10]
00f8: mov	w1, #0x32               ; =50
00fc: b	0x3c28 <_qjs_bc_exit_qjs_bc_cached_get_length_15__320>
0100: brk	#0x1
0104: ldr	x8, [x4, #0x20]
0108: ldur	w9, [x10, #-0x8]
010c: add	x8, x8, x9, lsl #4
0110: ldp	x0, x1, [x8]
0114: tbnz	x1, #0x3f, 0x3c68 <_qjs_bc_exit_qjs_bc_cached_get_length_14__321+0x10>
0118: ldur	w8, [x4, #-0x4]
011c: sub	w8, w8, #0x1
0120: stur	w8, [x4, #-0x4]
0124: cmp	w8, #0x0
0128: b.le	0x3c88 <_qjs_bc_exit_qjs_bc_cached_get_length_14__321+0x30>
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
0158: b.gt	0x3c58 <_qjs_bc_exit_qjs_bc_cached_get_length_14__321>
015c: mov	x5, #-0x1               ; =-1
0160: b	0x3c8c <_qjs_bc_exit_qjs_bc_cached_get_length_13__322>
0164: brk	#0x1
0168: add	x8, x5, #0x7
016c: cmp	x8, #0x2
0170: b.hs	0x3e2c <_qjs_bc_exit_qjs_bc_cached_get_length_4__330+0x10>
0174: ldp	w9, w8, [x4, #-0x4]
0178: sub	w9, w9, #0x1
017c: stur	w9, [x4, #-0x4]
0180: and	x0, x8, #0x7fffffff
0184: cmp	w9, #0x0
0188: b.le	0x3e00 <_qjs_bc_exit_qjs_bc_cached_get_length_8__327+0x10>
018c: mov	x1, #0x0                ; =0
0190: ldrb	w9, [x20], #0x1
0194: ldr	x9, [x23, w9, uxtw #3]
0198: br	x9
019c: brk	#0x1
01a0: ldr	x8, [x4, #0x20]
01a4: lsr	x9, x11, #32
01a8: add	x8, x8, x9, lsl #4
01ac: ldp	x0, x1, [x8]
01b0: tbz	x1, #0x3f, 0x3cec <_qjs_bc_exit_qjs_bc_cached_get_length_17__323+0x30>
01b4: ldur	w8, [x0, #-0x4]
01b8: add	w8, w8, #0x1
01bc: stur	w8, [x0, #-0x4]
01c0: ldur	w8, [x4, #-0x4]
01c4: sub	w8, w8, #0x1
01c8: stur	w8, [x4, #-0x4]
01cc: cmp	w8, #0x0
01d0: b.le	0x3e0c <_qjs_bc_exit_qjs_bc_cached_get_length_16__328+0x8>
01d4: ldrb	w9, [x20], #0x1
01d8: ldr	x9, [x23, w9, uxtw #3]
01dc: br	x9
01e0: brk	#0x1
01e4: ldr	x8, [x4, #0x20]
01e8: ldr	w9, [x9, #0x1c]
01ec: add	x8, x8, x9, lsl #4
01f0: ldp	x0, x1, [x8]
01f4: tbz	x1, #0x3f, 0x3d30 <_qjs_bc_exit_qjs_bc_cached_get_length_3__324+0x30>
01f8: ldur	w8, [x0, #-0x4]
01fc: add	w8, w8, #0x1
0200: stur	w8, [x0, #-0x4]
0204: ldur	w8, [x4, #-0x4]
0208: sub	w8, w8, #0x1
020c: stur	w8, [x4, #-0x4]
0210: cmp	w8, #0x0
0214: b.le	0x3e18 <_qjs_bc_exit_qjs_bc_cached_get_length_2__329+0x8>
0218: ldrb	w9, [x20], #0x1
021c: ldr	x9, [x23, w9, uxtw #3]
0220: br	x9
0224: brk	#0x1
0228: mov	x8, #-0x1               ; =-1
022c: stp	x4, x8, [x21, #-0x10]
0230: mov	w1, #0x32               ; =50
0234: b	0x3d60 <_qjs_bc_exit_qjs_bc_cached_get_length_6__326>
0238: brk	#0x1
023c: cmp	w10, #0x3
0240: b.ne	0x3e24 <_qjs_bc_exit_qjs_bc_cached_get_length_4__330+0x8>
0244: ldr	x10, [x24, #0x5a8]
0248: cbz	x10, 0x3e2c <_qjs_bc_exit_qjs_bc_cached_get_length_4__330+0x10>
024c: ldrh	w9, [x4, #0x12]
0250: lsr	x11, x8, #32
0254: eor	w11, w11, w8
0258: eor	w11, w11, w9, lsl #5
025c: mov	w12, #0x32              ; =50
0260: eor	w12, w11, w12
0264: ubfiz	x13, x12, #5, #10
0268: add	x0, x10, x13
026c: ldr	x13, [x0]
0270: cmp	x8, x13
0274: b.ne	0x3e6c <_qjs_bc_exit_qjs_bc_cached_get_length_7__333+0x8>
0278: ldr	w13, [x0, #0x8]
027c: cmp	w13, #0x32
0280: b.ne	0x3e6c <_qjs_bc_exit_qjs_bc_cached_get_length_7__333+0x8>
0284: ldr	w13, [x0, #0x14]
0288: cmp	w13, w9
028c: b.ne	0x3e40 <_qjs_bc_exit_qjs_bc_cached_get_length_0__331+0x8>
0290: ldr	x8, [x4, #0x20]
0294: ldr	w9, [x0, #0xc]
0298: add	x8, x8, x9, lsl #4
029c: ldp	x0, x1, [x8]
02a0: tbz	x1, #0x3f, 0x3ddc <_qjs_bc_exit_qjs_bc_cached_get_length_6__326+0x7c>
02a4: ldur	w8, [x0, #-0x4]
02a8: add	w8, w8, #0x1
02ac: stur	w8, [x0, #-0x4]
02b0: ldur	w8, [x4, #-0x4]
02b4: sub	w8, w8, #0x1
02b8: stur	w8, [x4, #-0x4]
02bc: cmp	w8, #0x0
02c0: b.le	0x3e60 <_qjs_bc_exit_qjs_bc_cached_get_length_9__332+0x8>
02c4: ldrb	w9, [x20], #0x1
02c8: ldr	x9, [x23, w9, uxtw #3]
02cc: br	x9
02d0: brk	#0x1
02d4: mov	x1, #0x0                ; =0
02d8: b	0x3e04 <_qjs_bc_exit_qjs_bc_cached_get_length_16__328>
02dc: brk	#0x1
02e0: mov	x5, #-0x1               ; =-1
02e4: b	0x3e10 <_qjs_bc_exit_qjs_bc_cached_get_length_2__329>
02e8: brk	#0x1
02ec: mov	x5, #-0x1               ; =-1
02f0: b	0x3e1c <_qjs_bc_exit_qjs_bc_cached_get_length_4__330>
02f4: brk	#0x1
02f8: cmp	w10, #0x4
02fc: b.ne	0x3f0c <_qjs_bc_exit_qjs_bc_cached_get_length_12__335+0x8>
0300: mov	w2, #0x32               ; =50
0304: mov	x0, x4
0308: mov	x1, x5
030c: b	0x3e38 <_qjs_bc_exit_qjs_bc_cached_get_length_0__331>
0310: brk	#0x1
0314: ldrh	w13, [x0, #0x10]
0318: cmp	w9, w13
031c: b.ne	0x3e6c <_qjs_bc_exit_qjs_bc_cached_get_length_7__333+0x8>
0320: mov	x8, #-0x1               ; =-1
0324: stp	x4, x8, [x21, #-0x10]
0328: mov	w1, #0x32               ; =50
032c: b	0x3e58 <_qjs_bc_exit_qjs_bc_cached_get_length_9__332>
0330: brk	#0x1
0334: mov	x5, #-0x1               ; =-1
0338: b	0x3e64 <_qjs_bc_exit_qjs_bc_cached_get_length_7__333>
033c: brk	#0x1
0340: eor	w11, w12, w11, lsr #10
0344: ubfiz	w11, w11, #5, #9
0348: mov	w12, #0x3200            ; =12800
034c: movk	w12, #0x1, lsl #16
0350: eor	x11, x11, x12
0354: add	x0, x10, x11
0358: ldr	x10, [x0]
035c: cmp	x8, x10
0360: b.ne	0x3f0c <_qjs_bc_exit_qjs_bc_cached_get_length_12__335+0x8>
0364: ldr	w8, [x0, #0x8]
0368: cmp	w8, #0x32
036c: b.ne	0x3f0c <_qjs_bc_exit_qjs_bc_cached_get_length_12__335+0x8>
0370: ldr	w8, [x0, #0x14]
0374: cmp	w8, w9
0378: b.ne	0x3eec <_qjs_bc_exit_qjs_bc_cached_get_length_11__334+0x10>
037c: ldr	x8, [x4, #0x20]
0380: ldr	w9, [x0, #0xc]
0384: add	x8, x8, x9, lsl #4
0388: ldp	x0, x1, [x8]
038c: tbz	x1, #0x3f, 0x3ec8 <_qjs_bc_exit_qjs_bc_cached_get_length_7__333+0x64>
0390: ldur	w8, [x0, #-0x4]
0394: add	w8, w8, #0x1
0398: stur	w8, [x0, #-0x4]
039c: ldur	w8, [x4, #-0x4]
03a0: sub	w8, w8, #0x1
03a4: stur	w8, [x4, #-0x4]
03a8: cmp	w8, #0x0
03ac: b.le	0x3f24 <_qjs_bc_exit_qjs_bc_cached_get_length_1__336+0x8>
03b0: ldrb	w9, [x20], #0x1
03b4: ldr	x9, [x23, w9, uxtw #3]
03b8: br	x9
03bc: brk	#0x1
03c0: ldrh	w8, [x0, #0x10]
03c4: cmp	w9, w8
03c8: b.ne	0x3f0c <_qjs_bc_exit_qjs_bc_cached_get_length_12__335+0x8>
03cc: mov	x8, #-0x1               ; =-1
03d0: stp	x4, x8, [x21, #-0x10]
03d4: mov	w1, #0x32               ; =50
03d8: b	0x3f04 <_qjs_bc_exit_qjs_bc_cached_get_length_12__335>
03dc: brk	#0x1
03e0: mov	x8, #-0x1               ; =-1
03e4: stp	x4, x8, [x21, #-0x10]
03e8: mov	w1, #0x32               ; =50
03ec: mov	w2, #0x5                ; =5
03f0: b	0x3f1c <_qjs_bc_exit_qjs_bc_cached_get_length_1__336>
03f4: brk	#0x1
03f8: mov	x5, #-0x1               ; =-1
03fc: b	0x3f28 <_qjs_bc_exit_qjs_bc_cached_get_length_10__337>
0400: brk	#0x1
