0000: ldp	x4, x5, [x21, #-0x10]
0004: ldp	x6, x2, [x21, #-0x20]
0008: ldr	w8, [x20], #0x4
000c: ldr	w11, [x20], #0x4
0010: cmn	x2, #0x1
0014: b.ne	0x72c0 <_qjs_bc_exit_qjs_asm_handler_put_field_15__671+0x8>
0018: ldr	x10, [x6, #0x18]
001c: ldr	x9, [x10, #0x38]
0020: cbz	x9, 0x6f24 <_qjs_bc_exit_qjs_asm_handler_put_field_20__656+0x10>
0024: ldur	x12, [x27, #-0x8]
0028: cbz	x12, 0x72c0 <_qjs_bc_exit_qjs_asm_handler_put_field_15__671+0x8>
002c: ldr	w13, [x12]
0030: cmp	w11, w13
0034: b.hs	0x6f24 <_qjs_bc_exit_qjs_asm_handler_put_field_20__656+0x10>
0038: mov	w11, w11
003c: add	x11, x12, x11, lsl #6
0040: mov	x3, x11
0044: ldr	x12, [x3, #0x28]!
0048: cmp	x9, x12
004c: b.ne	0x6da4 <_qjs_asm_handler_put_field+0x70>
0050: ldrh	w12, [x6, #0x12]
0054: orr	w13, w12, #0x10000
0058: ldr	w14, [x11, #0x3c]
005c: cmp	w14, w13
0060: b.eq	0x706c <_qjs_bc_exit_qjs_asm_handler_put_field_16__662+0x8>
0064: ldrh	w13, [x11, #0x38]
0068: cmp	w12, w13
006c: b.eq	0x70c0 <_qjs_bc_exit_qjs_asm_handler_put_field_4__663+0x14>
0070: ldrb	w12, [x11, #0x22]
0074: cmp	w12, #0x2
0078: b.eq	0x6e68 <_qjs_bc_exit_qjs_asm_handler_put_field_9__655+0x14>
007c: cmp	w12, #0x3
0080: b.ne	0x6f1c <_qjs_bc_exit_qjs_asm_handler_put_field_20__656+0x8>
0084: ldr	x12, [x24, #0x5a8]
0088: cbz	x12, 0x6f24 <_qjs_bc_exit_qjs_asm_handler_put_field_20__656+0x10>
008c: ldrh	w10, [x6, #0x12]
0090: lsr	x11, x9, #32
0094: eor	w11, w11, w9
0098: eor	w11, w11, w10, lsl #5
009c: eor	w13, w11, w8
00a0: ubfiz	w11, w13, #5, #10
00a4: add	x11, x12, x11
00a8: add	x3, x11, #0x8, lsl #12  ; =0x8000
00ac: ldr	x14, [x3]
00b0: cmp	x9, x14
00b4: b.ne	0x71bc <_qjs_bc_exit_qjs_asm_handler_put_field_2__669+0x8>
00b8: mov	w14, #0x8008            ; =32776
00bc: ldr	w14, [x11, x14]
00c0: cmp	w14, w8
00c4: b.ne	0x71bc <_qjs_bc_exit_qjs_asm_handler_put_field_2__669+0x8>
00c8: orr	w14, w10, #0x10000
00cc: mov	w15, #0x8014            ; =32788
00d0: ldr	w15, [x11, x15]
00d4: cmp	w15, w14
00d8: b.ne	0x7108 <_qjs_bc_exit_qjs_asm_handler_put_field_5__664+0x8>
00dc: mov	w8, #0x800c             ; =32780
00e0: ldr	w8, [x11, x8]
00e4: ldr	x9, [x6, #0x20]
00e8: add	x10, x9, x8, lsl #4
00ec: ldp	x8, x9, [x10]
00f0: stp	x4, x5, [x10]
00f4: tbz	x9, #0x3f, 0x6e40 <_qjs_asm_handler_put_field+0x10c>
00f8: ldur	w10, [x8, #-0x4]
00fc: sub	w10, w10, #0x1
0100: stur	w10, [x8, #-0x4]
0104: cmp	w10, #0x0
0108: b.le	0x716c <_qjs_bc_exit_qjs_asm_handler_put_field_10__665+0x8>
010c: ldur	w8, [x6, #-0x4]
0110: sub	w8, w8, #0x1
0114: stur	w8, [x6, #-0x4]
0118: cmp	w8, #0x0
011c: b.le	0x717c <_qjs_bc_exit_qjs_asm_handler_put_field_6__666+0x8>
0120: sub	x21, x21, #0x20
0124: ldrb	w23, [x20], #0x1
0128: ldr	x9, [x22, w23, uxtw #3]
012c: br	x9
0130: brk	#0x1
0134: ldrb	w12, [x11, #0x23]
0138: cmp	x12, #0x2
013c: b.lo	0x72c0 <_qjs_bc_exit_qjs_asm_handler_put_field_15__671+0x8>
0140: mov	x10, #0x0               ; =0
0144: ldr	x11, [x11, #0x48]
0148: lsl	x12, x12, #5
014c: sub	x12, x12, #0x20
0150: b	0x6e94 <_qjs_bc_exit_qjs_asm_handler_put_field_9__655+0x40>
0154: add	x10, x10, #0x20
0158: cmp	x12, x10
015c: b.eq	0x72c0 <_qjs_bc_exit_qjs_asm_handler_put_field_15__671+0x8>
0160: add	x14, x11, x10
0164: ldr	x13, [x14, #0x20]
0168: cmp	x9, x13
016c: b.ne	0x6e88 <_qjs_bc_exit_qjs_asm_handler_put_field_9__655+0x34>
0170: ldrh	w13, [x6, #0x12]
0174: orr	w15, w13, #0x10000
0178: ldr	w14, [x14, #0x34]
017c: cmp	w14, w15
0180: b.eq	0x6fec <_qjs_bc_exit_qjs_asm_handler_put_field_21__659+0x8>
0184: add	x14, x11, x10
0188: ldrh	w15, [x14, #0x30]
018c: cmp	w13, w15
0190: b.ne	0x6e88 <_qjs_bc_exit_qjs_asm_handler_put_field_9__655+0x34>
0194: ldrb	w9, [x14, #0x32]
0198: cmp	w13, #0x1
019c: ccmp	w9, #0x7, #0x0, eq
01a0: b.ne	0x72c0 <_qjs_bc_exit_qjs_asm_handler_put_field_15__671+0x8>
01a4: ldrb	w9, [x6, #0x10]
01a8: mov	w12, #0xa               ; =10
01ac: and	w9, w9, w12
01b0: cmp	w9, #0x2
01b4: b.ne	0x72c0 <_qjs_bc_exit_qjs_asm_handler_put_field_15__671+0x8>
01b8: add	x9, x11, x10
01bc: ldr	x9, [x9, #0x38]
01c0: cbz	x9, 0x72c0 <_qjs_bc_exit_qjs_asm_handler_put_field_15__671+0x8>
01c4: ldr	w9, [x9, #0x4]
01c8: cmp	w9, #0x1
01cc: b.ne	0x72c0 <_qjs_bc_exit_qjs_asm_handler_put_field_15__671+0x8>
01d0: add	x8, x11, x10
01d4: add	x3, x8, #0x20
01d8: mov	x1, x6
01dc: mov	x2, #-0x1               ; =-1
01e0: b	0x6f14 <_qjs_bc_exit_qjs_asm_handler_put_field_20__656>
01e4: brk	#0x1
01e8: cmp	w12, #0x4
01ec: b.ne	0x72c0 <_qjs_bc_exit_qjs_asm_handler_put_field_15__671+0x8>
01f0: ldr	w9, [x10, #0x18]
01f4: and	w12, w9, w8
01f8: add	x11, x10, #0x48
01fc: ldr	w10, [x11, w12, uxtw #2]
0200: cbz	w10, 0x72c0 <_qjs_bc_exit_qjs_asm_handler_put_field_15__671+0x8>
0204: add	x9, x11, x9, lsl #2
0208: add	x9, x9, #0x4
020c: sub	w10, w10, #0x1
0210: add	x12, x9, w10, uxtw #3
0214: ldp	w11, w12, [x12]
0218: cmp	w12, w8
021c: b.eq	0x6f60 <_qjs_bc_exit_qjs_asm_handler_put_field_20__656+0x4c>
0220: ands	w10, w11, #0x3ffffff
0224: b.ne	0x6f40 <_qjs_bc_exit_qjs_asm_handler_put_field_20__656+0x2c>
0228: b	0x72c0 <_qjs_bc_exit_qjs_asm_handler_put_field_15__671+0x8>
022c: mov	w9, #-0x18000000        ; =-402653184
0230: and	w9, w11, w9
0234: mov	w11, #0x8000000         ; =134217728
0238: cmp	w9, w11
023c: b.ne	0x72c0 <_qjs_bc_exit_qjs_asm_handler_put_field_15__671+0x8>
0240: ldr	x8, [x6, #0x20]
0244: add	x10, x8, x10, lsl #4
0248: ldp	x8, x9, [x10]
024c: stp	x4, x5, [x10]
0250: tbz	x9, #0x3f, 0x6f9c <_qjs_bc_exit_qjs_asm_handler_put_field_20__656+0x88>
0254: ldur	w10, [x8, #-0x4]
0258: sub	w10, w10, #0x1
025c: stur	w10, [x8, #-0x4]
0260: cmp	w10, #0x0
0264: b.le	0x6fdc <_qjs_bc_exit_qjs_asm_handler_put_field_22__658+0x8>
0268: ldur	w8, [x6, #-0x4]
026c: sub	w8, w8, #0x1
0270: stur	w8, [x6, #-0x4]
0274: cmp	w8, #0x0
0278: b.le	0x6fc4 <_qjs_bc_exit_qjs_asm_handler_put_field_24__657+0x14>
027c: sub	x21, x21, #0x20
0280: ldrb	w23, [x20], #0x1
0284: ldr	x9, [x22, w23, uxtw #3]
0288: br	x9
028c: brk	#0x1
0290: mov	x0, #0x0                ; =0
0294: mov	x1, #0x0                ; =0
0298: mov	x4, x6
029c: mov	x5, #-0x1               ; =-1
02a0: b	0x6fd4 <_qjs_bc_exit_qjs_asm_handler_put_field_22__658>
02a4: brk	#0x1
02a8: mov	x4, x8
02ac: mov	x5, x9
02b0: b	0x6fe4 <_qjs_bc_exit_qjs_asm_handler_put_field_21__659>
02b4: brk	#0x1
02b8: ldr	x8, [x6, #0x20]
02bc: add	x9, x11, x10
02c0: ldr	w9, [x9, #0x2c]
02c4: add	x10, x8, x9, lsl #4
02c8: ldp	x8, x9, [x10]
02cc: stp	x4, x5, [x10]
02d0: tbz	x9, #0x3f, 0x701c <_qjs_bc_exit_qjs_asm_handler_put_field_21__659+0x38>
02d4: ldur	w10, [x8, #-0x4]
02d8: sub	w10, w10, #0x1
02dc: stur	w10, [x8, #-0x4]
02e0: cmp	w10, #0x0
02e4: b.le	0x705c <_qjs_bc_exit_qjs_asm_handler_put_field_17__661+0x8>
02e8: ldur	w8, [x6, #-0x4]
02ec: sub	w8, w8, #0x1
02f0: stur	w8, [x6, #-0x4]
02f4: cmp	w8, #0x0
02f8: b.le	0x7044 <_qjs_bc_exit_qjs_asm_handler_put_field_19__660+0x14>
02fc: sub	x21, x21, #0x20
0300: ldrb	w23, [x20], #0x1
0304: ldr	x9, [x22, w23, uxtw #3]
0308: br	x9
030c: brk	#0x1
0310: mov	x0, #0x0                ; =0
0314: mov	x1, #0x0                ; =0
0318: mov	x4, x6
031c: mov	x5, #-0x1               ; =-1
0320: b	0x7054 <_qjs_bc_exit_qjs_asm_handler_put_field_17__661>
0324: brk	#0x1
0328: mov	x4, x8
032c: mov	x5, x9
0330: b	0x7064 <_qjs_bc_exit_qjs_asm_handler_put_field_16__662>
0334: brk	#0x1
0338: ldr	x8, [x6, #0x20]
033c: ldr	w9, [x11, #0x34]
0340: add	x10, x8, x9, lsl #4
0344: ldp	x8, x9, [x10]
0348: stp	x4, x5, [x10]
034c: tbz	x9, #0x3f, 0x7098 <_qjs_bc_exit_qjs_asm_handler_put_field_16__662+0x34>
0350: ldur	w10, [x8, #-0x4]
0354: sub	w10, w10, #0x1
0358: stur	w10, [x8, #-0x4]
035c: cmp	w10, #0x0
0360: b.le	0x7194 <_qjs_bc_exit_qjs_asm_handler_put_field_7__667+0x8>
0364: ldur	w8, [x6, #-0x4]
0368: sub	w8, w8, #0x1
036c: stur	w8, [x6, #-0x4]
0370: cmp	w8, #0x0
0374: b.le	0x71a4 <_qjs_bc_exit_qjs_asm_handler_put_field_1__668+0x8>
0378: sub	x21, x21, #0x20
037c: ldrb	w23, [x20], #0x1
0380: ldr	x9, [x22, w23, uxtw #3]
0384: br	x9
0388: brk	#0x1
038c: ldrb	w9, [x11, #0x3a]
0390: cmp	w12, #0x1
0394: ccmp	w9, #0x7, #0x0, eq
0398: b.ne	0x72c0 <_qjs_bc_exit_qjs_asm_handler_put_field_15__671+0x8>
039c: ldrb	w9, [x6, #0x10]
03a0: mov	w10, #0xa               ; =10
03a4: and	w9, w9, w10
03a8: cmp	w9, #0x2
03ac: b.ne	0x72c0 <_qjs_bc_exit_qjs_asm_handler_put_field_15__671+0x8>
03b0: ldr	x9, [x11, #0x40]
03b4: cbz	x9, 0x72c0 <_qjs_bc_exit_qjs_asm_handler_put_field_15__671+0x8>
03b8: ldr	w9, [x9, #0x4]
03bc: cmp	w9, #0x1
03c0: b.ne	0x72c0 <_qjs_bc_exit_qjs_asm_handler_put_field_15__671+0x8>
03c4: mov	x1, x6
03c8: mov	x2, #-0x1               ; =-1
03cc: b	0x7100 <_qjs_bc_exit_qjs_asm_handler_put_field_5__664>
03d0: brk	#0x1
03d4: mov	w14, #0x8010            ; =32784
03d8: ldrh	w14, [x11, x14]
03dc: cmp	w10, w14
03e0: b.ne	0x71bc <_qjs_bc_exit_qjs_asm_handler_put_field_2__669+0x8>
03e4: cmp	w10, #0x1
03e8: b.ne	0x72c0 <_qjs_bc_exit_qjs_asm_handler_put_field_15__671+0x8>
03ec: mov	w9, #0x8012             ; =32786
03f0: ldrb	w9, [x11, x9]
03f4: cmp	w9, #0x7
03f8: b.ne	0x72c0 <_qjs_bc_exit_qjs_asm_handler_put_field_15__671+0x8>
03fc: ldrb	w9, [x6, #0x10]
0400: mov	w10, #0xa               ; =10
0404: and	w9, w9, w10
0408: cmp	w9, #0x2
040c: b.ne	0x72c0 <_qjs_bc_exit_qjs_asm_handler_put_field_15__671+0x8>
0410: mov	w9, #0x8018             ; =32792
0414: ldr	x9, [x11, x9]
0418: cbz	x9, 0x72c0 <_qjs_bc_exit_qjs_asm_handler_put_field_15__671+0x8>
041c: ldr	w9, [x9, #0x4]
0420: cmp	w9, #0x1
0424: b.ne	0x72c0 <_qjs_bc_exit_qjs_asm_handler_put_field_15__671+0x8>
0428: mov	x1, x6
042c: mov	x2, #-0x1               ; =-1
0430: b	0x7164 <_qjs_bc_exit_qjs_asm_handler_put_field_10__665>
0434: brk	#0x1
0438: mov	x4, x8
043c: mov	x5, x9
0440: b	0x7174 <_qjs_bc_exit_qjs_asm_handler_put_field_6__666>
0444: brk	#0x1
0448: mov	x0, #0x0                ; =0
044c: mov	x1, #0x0                ; =0
0450: mov	x4, x6
0454: mov	x5, #-0x1               ; =-1
0458: b	0x718c <_qjs_bc_exit_qjs_asm_handler_put_field_7__667>
045c: brk	#0x1
0460: mov	x4, x8
0464: mov	x5, x9
0468: b	0x719c <_qjs_bc_exit_qjs_asm_handler_put_field_1__668>
046c: brk	#0x1
0470: mov	x0, #0x0                ; =0
0474: mov	x1, #0x0                ; =0
0478: mov	x4, x6
047c: mov	x5, #-0x1               ; =-1
0480: b	0x71b4 <_qjs_bc_exit_qjs_asm_handler_put_field_2__669>
0484: brk	#0x1
0488: lsl	w11, w8, #3
048c: eor	w11, w11, w13, lsr #10
0490: eor	w11, w11, w13
0494: ubfiz	w11, w11, #5, #9
0498: add	x11, x12, x11
049c: add	x3, x11, #0x14, lsl #12 ; =0x14000
04a0: ldr	x12, [x3]
04a4: cmp	x9, x12
04a8: b.ne	0x72c0 <_qjs_bc_exit_qjs_asm_handler_put_field_15__671+0x8>
04ac: add	x9, x11, #0x14, lsl #12 ; =0x14000
04b0: ldr	w9, [x9, #0x8]
04b4: cmp	w9, w8
04b8: b.ne	0x72c0 <_qjs_bc_exit_qjs_asm_handler_put_field_15__671+0x8>
04bc: orr	w9, w10, #0x10000
04c0: add	x12, x11, #0x14, lsl #12 ; =0x14000
04c4: ldr	w12, [x12, #0x14]
04c8: cmp	w12, w9
04cc: b.ne	0x725c <_qjs_bc_exit_qjs_asm_handler_put_field_14__670+0x14>
04d0: add	x8, x11, #0x14, lsl #12 ; =0x14000
04d4: ldr	w8, [x8, #0xc]
04d8: ldr	x9, [x6, #0x20]
04dc: add	x10, x9, x8, lsl #4
04e0: ldp	x8, x9, [x10]
04e4: stp	x4, x5, [x10]
04e8: tbz	x9, #0x3f, 0x7234 <_qjs_bc_exit_qjs_asm_handler_put_field_2__669+0x80>
04ec: ldur	w10, [x8, #-0x4]
04f0: sub	w10, w10, #0x1
04f4: stur	w10, [x8, #-0x4]
04f8: cmp	w10, #0x0
04fc: b.le	0x72d4 <_qjs_bc_exit_qjs_asm_handler_put_field_0__672+0x8>
0500: ldur	w8, [x6, #-0x4]
0504: sub	w8, w8, #0x1
0508: stur	w8, [x6, #-0x4]
050c: cmp	w8, #0x0
0510: b.le	0x72e4 <_qjs_bc_exit_qjs_asm_handler_put_field_11__673+0x8>
0514: sub	x21, x21, #0x20
0518: ldrb	w23, [x20], #0x1
051c: ldr	x9, [x22, w23, uxtw #3]
0520: br	x9
0524: brk	#0x1
0528: add	x9, x11, #0x14, lsl #12 ; =0x14000
052c: ldrh	w9, [x9, #0x10]
0530: cmp	w10, w9
0534: b.ne	0x72c0 <_qjs_bc_exit_qjs_asm_handler_put_field_15__671+0x8>
0538: cmp	w10, #0x1
053c: b.ne	0x72c0 <_qjs_bc_exit_qjs_asm_handler_put_field_15__671+0x8>
0540: add	x9, x11, #0x14, lsl #12 ; =0x14000
0544: ldrb	w9, [x9, #0x12]
0548: cmp	w9, #0x7
054c: b.ne	0x72c0 <_qjs_bc_exit_qjs_asm_handler_put_field_15__671+0x8>
0550: ldrb	w9, [x6, #0x10]
0554: mov	w10, #0xa               ; =10
0558: and	w9, w9, w10
055c: cmp	w9, #0x2
0560: b.ne	0x72c0 <_qjs_bc_exit_qjs_asm_handler_put_field_15__671+0x8>
0564: add	x9, x11, #0x10, lsl #12 ; =0x10000
0568: ldr	x9, [x9, #0x4018]
056c: cbz	x9, 0x72c0 <_qjs_bc_exit_qjs_asm_handler_put_field_15__671+0x8>
0570: ldr	w9, [x9, #0x4]
0574: cmp	w9, #0x1
0578: b.ne	0x72c0 <_qjs_bc_exit_qjs_asm_handler_put_field_15__671+0x8>
057c: mov	x1, x6
0580: mov	x2, #-0x1               ; =-1
0584: b	0x72b8 <_qjs_bc_exit_qjs_asm_handler_put_field_15__671>
0588: brk	#0x1
058c: mov	w3, w8
0590: mov	x1, x6
0594: mov	x7, x2
0598: b	0x72cc <_qjs_bc_exit_qjs_asm_handler_put_field_0__672>
059c: brk	#0x1
05a0: mov	x4, x8
05a4: mov	x5, x9
05a8: b	0x72dc <_qjs_bc_exit_qjs_asm_handler_put_field_11__673>
05ac: brk	#0x1
05b0: mov	x0, #0x0                ; =0
05b4: mov	x1, #0x0                ; =0
05b8: mov	x4, x6
05bc: mov	x5, #-0x1               ; =-1
05c0: b	0x72f4 <_qjs_bc_exit_qjs_asm_handler_put_field_12__674>
05c4: brk	#0x1
