0000: mov	x5, x1
0004: mov	x4, x0
0008: ldr	w9, [x20], #0x4
000c: cmn	x1, #0x1
0010: b.ne	0x3c64 <_qjs_bc_exit_qjs_bc_cached_get_length_13__322+0x8>
0014: ldr	x8, [x4, #0x18]
0018: ldr	x8, [x8, #0x38]
001c: cbz	x8, 0x3dfc <_qjs_bc_exit_qjs_bc_cached_get_length_4__330+0x10>
0020: ldur	x10, [x27, #-0x8]
0024: cbz	x10, 0x3edc <_qjs_bc_exit_qjs_bc_cached_get_length_12__335+0x8>
0028: ldr	w11, [x10]
002c: cmp	w9, w11
0030: b.hs	0x3dfc <_qjs_bc_exit_qjs_bc_cached_get_length_4__330+0x10>
0034: mov	w9, w9
0038: add	x9, x10, x9, lsl #5
003c: ldp	x11, x10, [x9, #0x18]
0040: cmp	x8, x11
0044: b.ne	0x3b58 <_qjs_bc_cached_get_length+0x54>
0048: ldrh	w11, [x4, #0x12]
004c: cmp	w10, w11, lsl #1
0050: b.eq	0x3c9c <_qjs_bc_exit_qjs_bc_cached_get_length_17__323+0x10>
0054: tbz	w10, #0x0, 0x3b88 <_qjs_bc_cached_get_length+0x84>
0058: ldr	x0, [x9, #0x28]
005c: ldr	x10, [x0]
0060: cmp	x8, x10
0064: b.ne	0x3b88 <_qjs_bc_cached_get_length+0x84>
0068: ldrh	w10, [x4, #0x12]
006c: ldr	w11, [x0, #0x14]
0070: cmp	w11, w10
0074: b.eq	0x3ce0 <_qjs_bc_exit_qjs_bc_cached_get_length_3__324+0x10>
0078: ldrh	w11, [x0, #0x10]
007c: cmp	w10, w11
0080: b.eq	0x3d24 <_qjs_bc_exit_qjs_bc_cached_get_length_5__325+0x10>
0084: ldrb	w10, [x9, #0x36]
0088: cmp	w10, #0x2
008c: b.ne	0x3d38 <_qjs_bc_exit_qjs_bc_cached_get_length_6__326+0x8>
0090: ldrb	w10, [x9, #0x37]
0094: cmp	x10, #0x2
0098: b.lo	0x3edc <_qjs_bc_exit_qjs_bc_cached_get_length_12__335+0x8>
009c: ldr	x11, [x9, #0x28]
00a0: sub	x9, x10, #0x1
00a4: add	x0, x11, #0x20
00a8: add	x10, x11, #0x34
00ac: b	0x3bc4 <_qjs_bc_cached_get_length+0xc0>
00b0: add	x0, x0, #0x20
00b4: add	x10, x10, #0x20
00b8: subs	x9, x9, #0x1
00bc: b.eq	0x3edc <_qjs_bc_exit_qjs_bc_cached_get_length_12__335+0x8>
00c0: ldur	x11, [x10, #-0x14]
00c4: cmp	x8, x11
00c8: b.ne	0x3bb4 <_qjs_bc_cached_get_length+0xb0>
00cc: ldrh	w11, [x4, #0x12]
00d0: ldr	w12, [x10]
00d4: cmp	w12, w11
00d8: b.eq	0x3c00 <_qjs_bc_exit_qjs_bc_cached_get_length_15__320+0x8>
00dc: ldurh	w12, [x10, #-0x4]
00e0: cmp	w11, w12
00e4: b.ne	0x3bb4 <_qjs_bc_cached_get_length+0xb0>
00e8: mov	x8, #-0x1               ; =-1
00ec: stp	x4, x8, [x21, #-0x10]
00f0: mov	w1, #0x32               ; =50
00f4: b	0x3bf8 <_qjs_bc_exit_qjs_bc_cached_get_length_15__320>
00f8: brk	#0x1
00fc: ldr	x8, [x4, #0x20]
0100: ldur	w9, [x10, #-0x8]
0104: add	x8, x8, x9, lsl #4
0108: ldp	x0, x1, [x8]
010c: tbnz	x1, #0x3f, 0x3c38 <_qjs_bc_exit_qjs_bc_cached_get_length_14__321+0x10>
0110: ldur	w8, [x4, #-0x4]
0114: sub	w8, w8, #0x1
0118: stur	w8, [x4, #-0x4]
011c: cmp	w8, #0x0
0120: b.le	0x3c58 <_qjs_bc_exit_qjs_bc_cached_get_length_14__321+0x30>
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
0150: b.gt	0x3c28 <_qjs_bc_exit_qjs_bc_cached_get_length_14__321>
0154: mov	x5, #-0x1               ; =-1
0158: b	0x3c5c <_qjs_bc_exit_qjs_bc_cached_get_length_13__322>
015c: brk	#0x1
0160: add	x8, x5, #0x7
0164: cmp	x8, #0x2
0168: b.hs	0x3dfc <_qjs_bc_exit_qjs_bc_cached_get_length_4__330+0x10>
016c: ldp	w9, w8, [x4, #-0x4]
0170: sub	w9, w9, #0x1
0174: stur	w9, [x4, #-0x4]
0178: and	x0, x8, #0x7fffffff
017c: cmp	w9, #0x0
0180: b.le	0x3dd0 <_qjs_bc_exit_qjs_bc_cached_get_length_8__327+0x10>
0184: mov	x1, #0x0                ; =0
0188: ldrb	w9, [x20], #0x1
018c: ldr	x9, [x23, w9, uxtw #3]
0190: br	x9
0194: brk	#0x1
0198: ldr	x8, [x4, #0x20]
019c: lsr	x9, x10, #32
01a0: add	x8, x8, x9, lsl #4
01a4: ldp	x0, x1, [x8]
01a8: tbz	x1, #0x3f, 0x3cbc <_qjs_bc_exit_qjs_bc_cached_get_length_17__323+0x30>
01ac: ldur	w8, [x0, #-0x4]
01b0: add	w8, w8, #0x1
01b4: stur	w8, [x0, #-0x4]
01b8: ldur	w8, [x4, #-0x4]
01bc: sub	w8, w8, #0x1
01c0: stur	w8, [x4, #-0x4]
01c4: cmp	w8, #0x0
01c8: b.le	0x3ddc <_qjs_bc_exit_qjs_bc_cached_get_length_16__328+0x8>
01cc: ldrb	w9, [x20], #0x1
01d0: ldr	x9, [x23, w9, uxtw #3]
01d4: br	x9
01d8: brk	#0x1
01dc: ldr	x8, [x4, #0x20]
01e0: ldr	w9, [x0, #0xc]
01e4: add	x8, x8, x9, lsl #4
01e8: ldp	x0, x1, [x8]
01ec: tbz	x1, #0x3f, 0x3d00 <_qjs_bc_exit_qjs_bc_cached_get_length_3__324+0x30>
01f0: ldur	w8, [x0, #-0x4]
01f4: add	w8, w8, #0x1
01f8: stur	w8, [x0, #-0x4]
01fc: ldur	w8, [x4, #-0x4]
0200: sub	w8, w8, #0x1
0204: stur	w8, [x4, #-0x4]
0208: cmp	w8, #0x0
020c: b.le	0x3de8 <_qjs_bc_exit_qjs_bc_cached_get_length_2__329+0x8>
0210: ldrb	w9, [x20], #0x1
0214: ldr	x9, [x23, w9, uxtw #3]
0218: br	x9
021c: brk	#0x1
0220: mov	x8, #-0x1               ; =-1
0224: stp	x4, x8, [x21, #-0x10]
0228: mov	w1, #0x32               ; =50
022c: b	0x3d30 <_qjs_bc_exit_qjs_bc_cached_get_length_6__326>
0230: brk	#0x1
0234: cmp	w10, #0x3
0238: b.ne	0x3df4 <_qjs_bc_exit_qjs_bc_cached_get_length_4__330+0x8>
023c: ldr	x10, [x24, #0x5a8]
0240: cbz	x10, 0x3dfc <_qjs_bc_exit_qjs_bc_cached_get_length_4__330+0x10>
0244: ldrh	w9, [x4, #0x12]
0248: lsr	x11, x8, #32
024c: eor	w11, w11, w8
0250: eor	w11, w11, w9, lsl #5
0254: mov	w12, #0x32              ; =50
0258: eor	w12, w11, w12
025c: ubfiz	x13, x12, #5, #10
0260: add	x0, x10, x13
0264: ldr	x13, [x0]
0268: cmp	x8, x13
026c: b.ne	0x3e3c <_qjs_bc_exit_qjs_bc_cached_get_length_7__333+0x8>
0270: ldr	w13, [x0, #0x8]
0274: cmp	w13, #0x32
0278: b.ne	0x3e3c <_qjs_bc_exit_qjs_bc_cached_get_length_7__333+0x8>
027c: ldr	w13, [x0, #0x14]
0280: cmp	w13, w9
0284: b.ne	0x3e10 <_qjs_bc_exit_qjs_bc_cached_get_length_0__331+0x8>
0288: ldr	x8, [x4, #0x20]
028c: ldr	w9, [x0, #0xc]
0290: add	x8, x8, x9, lsl #4
0294: ldp	x0, x1, [x8]
0298: tbz	x1, #0x3f, 0x3dac <_qjs_bc_exit_qjs_bc_cached_get_length_6__326+0x7c>
029c: ldur	w8, [x0, #-0x4]
02a0: add	w8, w8, #0x1
02a4: stur	w8, [x0, #-0x4]
02a8: ldur	w8, [x4, #-0x4]
02ac: sub	w8, w8, #0x1
02b0: stur	w8, [x4, #-0x4]
02b4: cmp	w8, #0x0
02b8: b.le	0x3e30 <_qjs_bc_exit_qjs_bc_cached_get_length_9__332+0x8>
02bc: ldrb	w9, [x20], #0x1
02c0: ldr	x9, [x23, w9, uxtw #3]
02c4: br	x9
02c8: brk	#0x1
02cc: mov	x1, #0x0                ; =0
02d0: b	0x3dd4 <_qjs_bc_exit_qjs_bc_cached_get_length_16__328>
02d4: brk	#0x1
02d8: mov	x5, #-0x1               ; =-1
02dc: b	0x3de0 <_qjs_bc_exit_qjs_bc_cached_get_length_2__329>
02e0: brk	#0x1
02e4: mov	x5, #-0x1               ; =-1
02e8: b	0x3dec <_qjs_bc_exit_qjs_bc_cached_get_length_4__330>
02ec: brk	#0x1
02f0: cmp	w10, #0x4
02f4: b.ne	0x3edc <_qjs_bc_exit_qjs_bc_cached_get_length_12__335+0x8>
02f8: mov	w2, #0x32               ; =50
02fc: mov	x0, x4
0300: mov	x1, x5
0304: b	0x3e08 <_qjs_bc_exit_qjs_bc_cached_get_length_0__331>
0308: brk	#0x1
030c: ldrh	w13, [x0, #0x10]
0310: cmp	w9, w13
0314: b.ne	0x3e3c <_qjs_bc_exit_qjs_bc_cached_get_length_7__333+0x8>
0318: mov	x8, #-0x1               ; =-1
031c: stp	x4, x8, [x21, #-0x10]
0320: mov	w1, #0x32               ; =50
0324: b	0x3e28 <_qjs_bc_exit_qjs_bc_cached_get_length_9__332>
0328: brk	#0x1
032c: mov	x5, #-0x1               ; =-1
0330: b	0x3e34 <_qjs_bc_exit_qjs_bc_cached_get_length_7__333>
0334: brk	#0x1
0338: eor	w11, w12, w11, lsr #10
033c: ubfiz	w11, w11, #5, #9
0340: mov	w12, #0x3200            ; =12800
0344: movk	w12, #0x1, lsl #16
0348: eor	x11, x11, x12
034c: add	x0, x10, x11
0350: ldr	x10, [x0]
0354: cmp	x8, x10
0358: b.ne	0x3edc <_qjs_bc_exit_qjs_bc_cached_get_length_12__335+0x8>
035c: ldr	w8, [x0, #0x8]
0360: cmp	w8, #0x32
0364: b.ne	0x3edc <_qjs_bc_exit_qjs_bc_cached_get_length_12__335+0x8>
0368: ldr	w8, [x0, #0x14]
036c: cmp	w8, w9
0370: b.ne	0x3ebc <_qjs_bc_exit_qjs_bc_cached_get_length_11__334+0x10>
0374: ldr	x8, [x4, #0x20]
0378: ldr	w9, [x0, #0xc]
037c: add	x8, x8, x9, lsl #4
0380: ldp	x0, x1, [x8]
0384: tbz	x1, #0x3f, 0x3e98 <_qjs_bc_exit_qjs_bc_cached_get_length_7__333+0x64>
0388: ldur	w8, [x0, #-0x4]
038c: add	w8, w8, #0x1
0390: stur	w8, [x0, #-0x4]
0394: ldur	w8, [x4, #-0x4]
0398: sub	w8, w8, #0x1
039c: stur	w8, [x4, #-0x4]
03a0: cmp	w8, #0x0
03a4: b.le	0x3ef4 <_qjs_bc_exit_qjs_bc_cached_get_length_1__336+0x8>
03a8: ldrb	w9, [x20], #0x1
03ac: ldr	x9, [x23, w9, uxtw #3]
03b0: br	x9
03b4: brk	#0x1
03b8: ldrh	w8, [x0, #0x10]
03bc: cmp	w9, w8
03c0: b.ne	0x3edc <_qjs_bc_exit_qjs_bc_cached_get_length_12__335+0x8>
03c4: mov	x8, #-0x1               ; =-1
03c8: stp	x4, x8, [x21, #-0x10]
03cc: mov	w1, #0x32               ; =50
03d0: b	0x3ed4 <_qjs_bc_exit_qjs_bc_cached_get_length_12__335>
03d4: brk	#0x1
03d8: mov	x8, #-0x1               ; =-1
03dc: stp	x4, x8, [x21, #-0x10]
03e0: mov	w1, #0x32               ; =50
03e4: mov	w2, #0x5                ; =5
03e8: b	0x3eec <_qjs_bc_exit_qjs_bc_cached_get_length_1__336>
03ec: brk	#0x1
03f0: mov	x5, #-0x1               ; =-1
03f4: b	0x3ef8 <_qjs_bc_exit_qjs_bc_cached_get_length_10__337>
03f8: brk	#0x1
