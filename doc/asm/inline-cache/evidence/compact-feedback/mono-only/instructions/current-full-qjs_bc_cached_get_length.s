0000: mov	x5, x1
0004: mov	x4, x0
0008: ldr	w9, [x20], #0x4
000c: cmn	x1, #0x1
0010: b.ne	0x3c7c <_qjs_bc_exit_qjs_bc_cached_get_length_13__322+0x8>
0014: ldr	x8, [x4, #0x18]
0018: ldr	x8, [x8, #0x38]
001c: cbz	x8, 0x3e14 <_qjs_bc_exit_qjs_bc_cached_get_length_4__330+0x10>
0020: ldur	x10, [x27, #-0x8]
0024: cbz	x10, 0x3ef4 <_qjs_bc_exit_qjs_bc_cached_get_length_12__335+0x8>
0028: ldr	w11, [x10]
002c: cmp	w9, w11
0030: b.hs	0x3e14 <_qjs_bc_exit_qjs_bc_cached_get_length_4__330+0x10>
0034: mov	w9, w9
0038: add	x10, x10, x9, lsl #5
003c: ldp	x11, x9, [x10, #0x18]
0040: cmp	x8, x11
0044: b.ne	0x3b6c <_qjs_bc_cached_get_length+0x54>
0048: ldrh	w11, [x4, #0x12]
004c: cmp	w9, w11, lsl #1
0050: b.eq	0x3cb4 <_qjs_bc_exit_qjs_bc_cached_get_length_17__323+0x10>
0054: tbz	w9, #0x0, 0x3b9c <_qjs_bc_cached_get_length+0x84>
0058: and	x0, x9, #0xfffffffffffffffe
005c: ldr	x11, [x0]
0060: cmp	x8, x11
0064: b.ne	0x3b9c <_qjs_bc_cached_get_length+0x84>
0068: ldrh	w11, [x4, #0x12]
006c: ldr	w12, [x0, #0x14]
0070: cmp	w12, w11
0074: b.eq	0x3cf8 <_qjs_bc_exit_qjs_bc_cached_get_length_3__324+0x10>
0078: ldrh	w12, [x0, #0x10]
007c: cmp	w11, w12
0080: b.eq	0x3d3c <_qjs_bc_exit_qjs_bc_cached_get_length_5__325+0x10>
0084: ldrb	w11, [x10, #0x32]
0088: cmp	w11, #0x2
008c: b.ne	0x3d50 <_qjs_bc_exit_qjs_bc_cached_get_length_6__326+0x8>
0090: tbz	w9, #0x0, 0x3ef4 <_qjs_bc_exit_qjs_bc_cached_get_length_12__335+0x8>
0094: ldrb	w10, [x10, #0x33]
0098: cmp	x10, #0x2
009c: b.lo	0x3ef4 <_qjs_bc_exit_qjs_bc_cached_get_length_12__335+0x8>
00a0: and	x11, x9, #0xfffffffffffffffe
00a4: sub	x9, x10, #0x1
00a8: add	x0, x11, #0x20
00ac: add	x10, x11, #0x34
00b0: b	0x3bdc <_qjs_bc_cached_get_length+0xc4>
00b4: add	x0, x0, #0x20
00b8: add	x10, x10, #0x20
00bc: subs	x9, x9, #0x1
00c0: b.eq	0x3ef4 <_qjs_bc_exit_qjs_bc_cached_get_length_12__335+0x8>
00c4: ldur	x11, [x10, #-0x14]
00c8: cmp	x8, x11
00cc: b.ne	0x3bcc <_qjs_bc_cached_get_length+0xb4>
00d0: ldrh	w11, [x4, #0x12]
00d4: ldr	w12, [x10]
00d8: cmp	w12, w11
00dc: b.eq	0x3c18 <_qjs_bc_exit_qjs_bc_cached_get_length_15__320+0x8>
00e0: ldurh	w12, [x10, #-0x4]
00e4: cmp	w11, w12
00e8: b.ne	0x3bcc <_qjs_bc_cached_get_length+0xb4>
00ec: mov	x8, #-0x1               ; =-1
00f0: stp	x4, x8, [x21, #-0x10]
00f4: mov	w1, #0x32               ; =50
00f8: b	0x3c10 <_qjs_bc_exit_qjs_bc_cached_get_length_15__320>
00fc: brk	#0x1
0100: ldr	x8, [x4, #0x20]
0104: ldur	w9, [x10, #-0x8]
0108: add	x8, x8, x9, lsl #4
010c: ldp	x0, x1, [x8]
0110: tbnz	x1, #0x3f, 0x3c50 <_qjs_bc_exit_qjs_bc_cached_get_length_14__321+0x10>
0114: ldur	w8, [x4, #-0x4]
0118: sub	w8, w8, #0x1
011c: stur	w8, [x4, #-0x4]
0120: cmp	w8, #0x0
0124: b.le	0x3c70 <_qjs_bc_exit_qjs_bc_cached_get_length_14__321+0x30>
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
0154: b.gt	0x3c40 <_qjs_bc_exit_qjs_bc_cached_get_length_14__321>
0158: mov	x5, #-0x1               ; =-1
015c: b	0x3c74 <_qjs_bc_exit_qjs_bc_cached_get_length_13__322>
0160: brk	#0x1
0164: add	x8, x5, #0x7
0168: cmp	x8, #0x2
016c: b.hs	0x3e14 <_qjs_bc_exit_qjs_bc_cached_get_length_4__330+0x10>
0170: ldp	w9, w8, [x4, #-0x4]
0174: sub	w9, w9, #0x1
0178: stur	w9, [x4, #-0x4]
017c: and	x0, x8, #0x7fffffff
0180: cmp	w9, #0x0
0184: b.le	0x3de8 <_qjs_bc_exit_qjs_bc_cached_get_length_8__327+0x10>
0188: mov	x1, #0x0                ; =0
018c: ldrb	w9, [x20], #0x1
0190: ldr	x9, [x23, w9, uxtw #3]
0194: br	x9
0198: brk	#0x1
019c: ldr	x8, [x4, #0x20]
01a0: lsr	x9, x9, #32
01a4: add	x8, x8, x9, lsl #4
01a8: ldp	x0, x1, [x8]
01ac: tbz	x1, #0x3f, 0x3cd4 <_qjs_bc_exit_qjs_bc_cached_get_length_17__323+0x30>
01b0: ldur	w8, [x0, #-0x4]
01b4: add	w8, w8, #0x1
01b8: stur	w8, [x0, #-0x4]
01bc: ldur	w8, [x4, #-0x4]
01c0: sub	w8, w8, #0x1
01c4: stur	w8, [x4, #-0x4]
01c8: cmp	w8, #0x0
01cc: b.le	0x3df4 <_qjs_bc_exit_qjs_bc_cached_get_length_16__328+0x8>
01d0: ldrb	w9, [x20], #0x1
01d4: ldr	x9, [x23, w9, uxtw #3]
01d8: br	x9
01dc: brk	#0x1
01e0: ldr	x8, [x4, #0x20]
01e4: ldr	w9, [x0, #0xc]
01e8: add	x8, x8, x9, lsl #4
01ec: ldp	x0, x1, [x8]
01f0: tbz	x1, #0x3f, 0x3d18 <_qjs_bc_exit_qjs_bc_cached_get_length_3__324+0x30>
01f4: ldur	w8, [x0, #-0x4]
01f8: add	w8, w8, #0x1
01fc: stur	w8, [x0, #-0x4]
0200: ldur	w8, [x4, #-0x4]
0204: sub	w8, w8, #0x1
0208: stur	w8, [x4, #-0x4]
020c: cmp	w8, #0x0
0210: b.le	0x3e00 <_qjs_bc_exit_qjs_bc_cached_get_length_2__329+0x8>
0214: ldrb	w9, [x20], #0x1
0218: ldr	x9, [x23, w9, uxtw #3]
021c: br	x9
0220: brk	#0x1
0224: mov	x8, #-0x1               ; =-1
0228: stp	x4, x8, [x21, #-0x10]
022c: mov	w1, #0x32               ; =50
0230: b	0x3d48 <_qjs_bc_exit_qjs_bc_cached_get_length_6__326>
0234: brk	#0x1
0238: cmp	w11, #0x3
023c: b.ne	0x3e0c <_qjs_bc_exit_qjs_bc_cached_get_length_4__330+0x8>
0240: ldr	x10, [x24, #0x5a8]
0244: cbz	x10, 0x3e14 <_qjs_bc_exit_qjs_bc_cached_get_length_4__330+0x10>
0248: ldrh	w9, [x4, #0x12]
024c: lsr	x11, x8, #32
0250: eor	w11, w11, w8
0254: eor	w11, w11, w9, lsl #5
0258: mov	w12, #0x32              ; =50
025c: eor	w12, w11, w12
0260: ubfiz	x13, x12, #5, #10
0264: add	x0, x10, x13
0268: ldr	x13, [x0]
026c: cmp	x8, x13
0270: b.ne	0x3e54 <_qjs_bc_exit_qjs_bc_cached_get_length_7__333+0x8>
0274: ldr	w13, [x0, #0x8]
0278: cmp	w13, #0x32
027c: b.ne	0x3e54 <_qjs_bc_exit_qjs_bc_cached_get_length_7__333+0x8>
0280: ldr	w13, [x0, #0x14]
0284: cmp	w13, w9
0288: b.ne	0x3e28 <_qjs_bc_exit_qjs_bc_cached_get_length_0__331+0x8>
028c: ldr	x8, [x4, #0x20]
0290: ldr	w9, [x0, #0xc]
0294: add	x8, x8, x9, lsl #4
0298: ldp	x0, x1, [x8]
029c: tbz	x1, #0x3f, 0x3dc4 <_qjs_bc_exit_qjs_bc_cached_get_length_6__326+0x7c>
02a0: ldur	w8, [x0, #-0x4]
02a4: add	w8, w8, #0x1
02a8: stur	w8, [x0, #-0x4]
02ac: ldur	w8, [x4, #-0x4]
02b0: sub	w8, w8, #0x1
02b4: stur	w8, [x4, #-0x4]
02b8: cmp	w8, #0x0
02bc: b.le	0x3e48 <_qjs_bc_exit_qjs_bc_cached_get_length_9__332+0x8>
02c0: ldrb	w9, [x20], #0x1
02c4: ldr	x9, [x23, w9, uxtw #3]
02c8: br	x9
02cc: brk	#0x1
02d0: mov	x1, #0x0                ; =0
02d4: b	0x3dec <_qjs_bc_exit_qjs_bc_cached_get_length_16__328>
02d8: brk	#0x1
02dc: mov	x5, #-0x1               ; =-1
02e0: b	0x3df8 <_qjs_bc_exit_qjs_bc_cached_get_length_2__329>
02e4: brk	#0x1
02e8: mov	x5, #-0x1               ; =-1
02ec: b	0x3e04 <_qjs_bc_exit_qjs_bc_cached_get_length_4__330>
02f0: brk	#0x1
02f4: cmp	w11, #0x4
02f8: b.ne	0x3ef4 <_qjs_bc_exit_qjs_bc_cached_get_length_12__335+0x8>
02fc: mov	w2, #0x32               ; =50
0300: mov	x0, x4
0304: mov	x1, x5
0308: b	0x3e20 <_qjs_bc_exit_qjs_bc_cached_get_length_0__331>
030c: brk	#0x1
0310: ldrh	w13, [x0, #0x10]
0314: cmp	w9, w13
0318: b.ne	0x3e54 <_qjs_bc_exit_qjs_bc_cached_get_length_7__333+0x8>
031c: mov	x8, #-0x1               ; =-1
0320: stp	x4, x8, [x21, #-0x10]
0324: mov	w1, #0x32               ; =50
0328: b	0x3e40 <_qjs_bc_exit_qjs_bc_cached_get_length_9__332>
032c: brk	#0x1
0330: mov	x5, #-0x1               ; =-1
0334: b	0x3e4c <_qjs_bc_exit_qjs_bc_cached_get_length_7__333>
0338: brk	#0x1
033c: eor	w11, w12, w11, lsr #10
0340: ubfiz	w11, w11, #5, #9
0344: mov	w12, #0x3200            ; =12800
0348: movk	w12, #0x1, lsl #16
034c: eor	x11, x11, x12
0350: add	x0, x10, x11
0354: ldr	x10, [x0]
0358: cmp	x8, x10
035c: b.ne	0x3ef4 <_qjs_bc_exit_qjs_bc_cached_get_length_12__335+0x8>
0360: ldr	w8, [x0, #0x8]
0364: cmp	w8, #0x32
0368: b.ne	0x3ef4 <_qjs_bc_exit_qjs_bc_cached_get_length_12__335+0x8>
036c: ldr	w8, [x0, #0x14]
0370: cmp	w8, w9
0374: b.ne	0x3ed4 <_qjs_bc_exit_qjs_bc_cached_get_length_11__334+0x10>
0378: ldr	x8, [x4, #0x20]
037c: ldr	w9, [x0, #0xc]
0380: add	x8, x8, x9, lsl #4
0384: ldp	x0, x1, [x8]
0388: tbz	x1, #0x3f, 0x3eb0 <_qjs_bc_exit_qjs_bc_cached_get_length_7__333+0x64>
038c: ldur	w8, [x0, #-0x4]
0390: add	w8, w8, #0x1
0394: stur	w8, [x0, #-0x4]
0398: ldur	w8, [x4, #-0x4]
039c: sub	w8, w8, #0x1
03a0: stur	w8, [x4, #-0x4]
03a4: cmp	w8, #0x0
03a8: b.le	0x3f0c <_qjs_bc_exit_qjs_bc_cached_get_length_1__336+0x8>
03ac: ldrb	w9, [x20], #0x1
03b0: ldr	x9, [x23, w9, uxtw #3]
03b4: br	x9
03b8: brk	#0x1
03bc: ldrh	w8, [x0, #0x10]
03c0: cmp	w9, w8
03c4: b.ne	0x3ef4 <_qjs_bc_exit_qjs_bc_cached_get_length_12__335+0x8>
03c8: mov	x8, #-0x1               ; =-1
03cc: stp	x4, x8, [x21, #-0x10]
03d0: mov	w1, #0x32               ; =50
03d4: b	0x3eec <_qjs_bc_exit_qjs_bc_cached_get_length_12__335>
03d8: brk	#0x1
03dc: mov	x8, #-0x1               ; =-1
03e0: stp	x4, x8, [x21, #-0x10]
03e4: mov	w1, #0x32               ; =50
03e8: mov	w2, #0x5                ; =5
03ec: b	0x3f04 <_qjs_bc_exit_qjs_bc_cached_get_length_1__336>
03f0: brk	#0x1
03f4: mov	x5, #-0x1               ; =-1
03f8: b	0x3f10 <_qjs_bc_exit_qjs_bc_cached_get_length_10__337>
03fc: brk	#0x1
