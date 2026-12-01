0000: ldp	x6, x2, [x21, #-0x20]
0004: ldr	w8, [x20], #0x4
0008: ldr	w11, [x20], #0x4
000c: cmn	x2, #0x1
0010: b.ne	0xc468 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0014: ldr	x10, [x6, #0x18]
0018: ldr	x9, [x10, #0x38]
001c: cbz	x9, 0xc0b0 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143+0x10>
0020: ldr	x12, [sp, #0x38]
0024: ldr	x12, [x12, #0x60]
0028: cbz	x12, 0xc468 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
002c: ldr	w13, [x12]
0030: cmp	w11, w13
0034: b.hs	0xc0b0 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143+0x10>
0038: mov	w11, w11
003c: add	x11, x12, x11, lsl #6
0040: mov	x3, x11
0044: ldr	x12, [x3, #0x28]!
0048: cmp	x9, x12
004c: b.ne	0xbf28 <_qjs_bc_cached_put_field+0x70>
0050: ldrh	w12, [x6, #0x12]
0054: orr	w13, w12, #0x10000
0058: ldr	w14, [x11, #0x3c]
005c: cmp	w14, w13
0060: b.eq	0xc1f8 <_qjs_bc_exit_qjs_bc_cached_put_field_16__1149+0x8>
0064: ldrh	w13, [x11, #0x38]
0068: cmp	w12, w13
006c: b.eq	0xc250 <_qjs_bc_exit_qjs_bc_cached_put_field_4__1150+0x14>
0070: ldrb	w12, [x11, #0x22]
0074: cmp	w12, #0x2
0078: b.eq	0xbff0 <_qjs_bc_exit_qjs_bc_cached_put_field_9__1142+0x14>
007c: cmp	w12, #0x3
0080: b.ne	0xc0a8 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143+0x8>
0084: ldr	x13, [x24, #0x5a8]
0088: cbz	x13, 0xc0b0 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143+0x10>
008c: mov	x10, x1
0090: ldrh	w11, [x6, #0x12]
0094: lsr	x12, x9, #32
0098: eor	w12, w12, w9
009c: eor	w12, w12, w11, lsl #5
00a0: eor	w14, w12, w8
00a4: ubfiz	w12, w14, #5, #10
00a8: add	x12, x13, x12
00ac: add	x3, x12, #0x8, lsl #12  ; =0x8000
00b0: ldr	x15, [x3]
00b4: cmp	x9, x15
00b8: b.ne	0xc358 <_qjs_bc_exit_qjs_bc_cached_put_field_2__1156+0x8>
00bc: mov	w15, #0x8008            ; =32776
00c0: ldr	w15, [x12, x15]
00c4: cmp	w15, w8
00c8: b.ne	0xc358 <_qjs_bc_exit_qjs_bc_cached_put_field_2__1156+0x8>
00cc: orr	w15, w11, #0x10000
00d0: mov	w16, #0x8014            ; =32788
00d4: ldr	w16, [x12, x16]
00d8: cmp	w16, w15
00dc: b.ne	0xc29c <_qjs_bc_exit_qjs_bc_cached_put_field_5__1151+0x8>
00e0: mov	w8, #0x800c             ; =32780
00e4: ldr	w8, [x12, x8]
00e8: ldr	x9, [x6, #0x20]
00ec: add	x8, x9, x8, lsl #4
00f0: ldp	x4, x5, [x8]
00f4: stp	x0, x10, [x8]
00f8: tbz	x5, #0x3f, 0xbfc8 <_qjs_bc_cached_put_field+0x110>
00fc: ldur	w8, [x4, #-0x4]
0100: sub	w8, w8, #0x1
0104: stur	w8, [x4, #-0x4]
0108: cmp	w8, #0x0
010c: b.le	0xc308 <_qjs_bc_exit_qjs_bc_cached_put_field_10__1152+0x8>
0110: ldur	w8, [x6, #-0x4]
0114: sub	w8, w8, #0x1
0118: stur	w8, [x6, #-0x4]
011c: cmp	w8, #0x0
0120: b.le	0xc314 <_qjs_bc_exit_qjs_bc_cached_put_field_6__1153+0x8>
0124: sub	x21, x21, #0x20
0128: ldrb	w9, [x20], #0x1
012c: ldr	x9, [x22, w9, uxtw #3]
0130: br	x9
0134: brk	#0x1
0138: ldrb	w12, [x11, #0x23]
013c: cmp	x12, #0x2
0140: b.lo	0xc468 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0144: mov	x10, #0x0               ; =0
0148: ldr	x11, [x11, #0x48]
014c: lsl	x12, x12, #5
0150: sub	x12, x12, #0x20
0154: b	0xc01c <_qjs_bc_exit_qjs_bc_cached_put_field_9__1142+0x40>
0158: add	x10, x10, #0x20
015c: cmp	x12, x10
0160: b.eq	0xc468 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0164: add	x14, x11, x10
0168: ldr	x13, [x14, #0x20]
016c: cmp	x9, x13
0170: b.ne	0xc010 <_qjs_bc_exit_qjs_bc_cached_put_field_9__1142+0x34>
0174: ldrh	w13, [x6, #0x12]
0178: orr	w15, w13, #0x10000
017c: ldr	w14, [x14, #0x34]
0180: cmp	w14, w15
0184: b.eq	0xc178 <_qjs_bc_exit_qjs_bc_cached_put_field_21__1146+0x8>
0188: add	x14, x11, x10
018c: ldrh	w15, [x14, #0x30]
0190: cmp	w13, w15
0194: b.ne	0xc010 <_qjs_bc_exit_qjs_bc_cached_put_field_9__1142+0x34>
0198: ldrb	w9, [x14, #0x32]
019c: cmp	w13, #0x1
01a0: ccmp	w9, #0x7, #0x0, eq
01a4: b.ne	0xc468 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
01a8: ldrb	w9, [x6, #0x10]
01ac: mov	w12, #0xa               ; =10
01b0: and	w9, w9, w12
01b4: cmp	w9, #0x2
01b8: b.ne	0xc468 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
01bc: add	x9, x11, x10
01c0: ldr	x9, [x9, #0x38]
01c4: cbz	x9, 0xc468 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
01c8: ldr	w9, [x9, #0x4]
01cc: cmp	w9, #0x1
01d0: b.ne	0xc468 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
01d4: stp	x0, x1, [x21, #-0x10]
01d8: add	x8, x11, x10
01dc: add	x3, x8, #0x20
01e0: mov	x1, x6
01e4: mov	x2, #-0x1               ; =-1
01e8: b	0xc0a0 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143>
01ec: brk	#0x1
01f0: cmp	w12, #0x4
01f4: b.ne	0xc468 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
01f8: ldr	w9, [x10, #0x18]
01fc: and	w12, w9, w8
0200: add	x11, x10, #0x48
0204: ldr	w10, [x11, w12, uxtw #2]
0208: cbz	w10, 0xc468 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
020c: add	x9, x11, x9, lsl #2
0210: add	x9, x9, #0x4
0214: sub	w10, w10, #0x1
0218: add	x12, x9, w10, uxtw #3
021c: ldp	w11, w12, [x12]
0220: cmp	w12, w8
0224: b.eq	0xc0ec <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143+0x4c>
0228: ands	w10, w11, #0x3ffffff
022c: b.ne	0xc0cc <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143+0x2c>
0230: b	0xc468 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0234: mov	w9, #-0x18000000        ; =-402653184
0238: and	w9, w11, w9
023c: mov	w11, #0x8000000         ; =134217728
0240: cmp	w9, w11
0244: b.ne	0xc468 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0248: ldr	x8, [x6, #0x20]
024c: add	x8, x8, x10, lsl #4
0250: ldp	x4, x5, [x8]
0254: stp	x0, x1, [x8]
0258: tbz	x5, #0x3f, 0xc128 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143+0x88>
025c: ldur	w8, [x4, #-0x4]
0260: sub	w8, w8, #0x1
0264: stur	w8, [x4, #-0x4]
0268: cmp	w8, #0x0
026c: b.le	0xc16c <_qjs_bc_exit_qjs_bc_cached_put_field_22__1145+0x8>
0270: ldur	w8, [x6, #-0x4]
0274: sub	w8, w8, #0x1
0278: stur	w8, [x6, #-0x4]
027c: cmp	w8, #0x0
0280: b.le	0xc150 <_qjs_bc_exit_qjs_bc_cached_put_field_24__1144+0x14>
0284: sub	x21, x21, #0x20
0288: ldrb	w9, [x20], #0x1
028c: ldr	x9, [x22, w9, uxtw #3]
0290: br	x9
0294: brk	#0x1
0298: stp	x0, x1, [x21, #-0x10]
029c: mov	x0, #0x0                ; =0
02a0: mov	x1, #0x0                ; =0
02a4: mov	x4, x6
02a8: mov	x5, #-0x1               ; =-1
02ac: b	0xc164 <_qjs_bc_exit_qjs_bc_cached_put_field_22__1145>
02b0: brk	#0x1
02b4: stp	x0, x1, [x21, #-0x10]
02b8: b	0xc170 <_qjs_bc_exit_qjs_bc_cached_put_field_21__1146>
02bc: brk	#0x1
02c0: ldr	x8, [x6, #0x20]
02c4: add	x9, x11, x10
02c8: ldr	w9, [x9, #0x2c]
02cc: add	x8, x8, x9, lsl #4
02d0: ldp	x4, x5, [x8]
02d4: stp	x0, x1, [x8]
02d8: tbz	x5, #0x3f, 0xc1a8 <_qjs_bc_exit_qjs_bc_cached_put_field_21__1146+0x38>
02dc: ldur	w8, [x4, #-0x4]
02e0: sub	w8, w8, #0x1
02e4: stur	w8, [x4, #-0x4]
02e8: cmp	w8, #0x0
02ec: b.le	0xc1ec <_qjs_bc_exit_qjs_bc_cached_put_field_17__1148+0x8>
02f0: ldur	w8, [x6, #-0x4]
02f4: sub	w8, w8, #0x1
02f8: stur	w8, [x6, #-0x4]
02fc: cmp	w8, #0x0
0300: b.le	0xc1d0 <_qjs_bc_exit_qjs_bc_cached_put_field_19__1147+0x14>
0304: sub	x21, x21, #0x20
0308: ldrb	w9, [x20], #0x1
030c: ldr	x9, [x22, w9, uxtw #3]
0310: br	x9
0314: brk	#0x1
0318: stp	x0, x1, [x21, #-0x10]
031c: mov	x0, #0x0                ; =0
0320: mov	x1, #0x0                ; =0
0324: mov	x4, x6
0328: mov	x5, #-0x1               ; =-1
032c: b	0xc1e4 <_qjs_bc_exit_qjs_bc_cached_put_field_17__1148>
0330: brk	#0x1
0334: stp	x0, x1, [x21, #-0x10]
0338: b	0xc1f0 <_qjs_bc_exit_qjs_bc_cached_put_field_16__1149>
033c: brk	#0x1
0340: ldr	x8, [x6, #0x20]
0344: ldr	w9, [x11, #0x34]
0348: add	x9, x8, x9, lsl #4
034c: ldp	x4, x5, [x9]
0350: stp	x0, x1, [x9]
0354: mov	x8, x1
0358: tbz	x5, #0x3f, 0xc228 <_qjs_bc_exit_qjs_bc_cached_put_field_16__1149+0x38>
035c: ldur	w9, [x4, #-0x4]
0360: sub	w9, w9, #0x1
0364: stur	w9, [x4, #-0x4]
0368: cmp	w9, #0x0
036c: b.le	0xc330 <_qjs_bc_exit_qjs_bc_cached_put_field_7__1154+0x8>
0370: ldur	w9, [x6, #-0x4]
0374: sub	w9, w9, #0x1
0378: stur	w9, [x6, #-0x4]
037c: cmp	w9, #0x0
0380: b.le	0xc33c <_qjs_bc_exit_qjs_bc_cached_put_field_1__1155+0x8>
0384: sub	x21, x21, #0x20
0388: ldrb	w9, [x20], #0x1
038c: ldr	x9, [x22, w9, uxtw #3]
0390: br	x9
0394: brk	#0x1
0398: ldrb	w9, [x11, #0x3a]
039c: cmp	w12, #0x1
03a0: ccmp	w9, #0x7, #0x0, eq
03a4: b.ne	0xc468 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
03a8: ldrb	w9, [x6, #0x10]
03ac: mov	w10, #0xa               ; =10
03b0: and	w9, w9, w10
03b4: cmp	w9, #0x2
03b8: b.ne	0xc468 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
03bc: ldr	x9, [x11, #0x40]
03c0: cbz	x9, 0xc468 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
03c4: ldr	w9, [x9, #0x4]
03c8: cmp	w9, #0x1
03cc: b.ne	0xc468 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
03d0: stp	x0, x1, [x21, #-0x10]
03d4: mov	x1, x6
03d8: mov	x2, #-0x1               ; =-1
03dc: b	0xc294 <_qjs_bc_exit_qjs_bc_cached_put_field_5__1151>
03e0: brk	#0x1
03e4: mov	w15, #0x8010            ; =32784
03e8: ldrh	w15, [x12, x15]
03ec: cmp	w11, w15
03f0: b.ne	0xc358 <_qjs_bc_exit_qjs_bc_cached_put_field_2__1156+0x8>
03f4: cmp	w11, #0x1
03f8: mov	x1, x10
03fc: b.ne	0xc468 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0400: mov	w9, #0x8012             ; =32786
0404: ldrb	w9, [x12, x9]
0408: cmp	w9, #0x7
040c: b.ne	0xc468 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0410: ldrb	w9, [x6, #0x10]
0414: mov	w10, #0xa               ; =10
0418: and	w9, w9, w10
041c: cmp	w9, #0x2
0420: b.ne	0xc468 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0424: mov	w9, #0x8018             ; =32792
0428: ldr	x9, [x12, x9]
042c: cbz	x9, 0xc468 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0430: ldr	w9, [x9, #0x4]
0434: cmp	w9, #0x1
0438: b.ne	0xc468 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
043c: stp	x0, x1, [x21, #-0x10]
0440: mov	x1, x6
0444: mov	x2, #-0x1               ; =-1
0448: b	0xc300 <_qjs_bc_exit_qjs_bc_cached_put_field_10__1152>
044c: brk	#0x1
0450: stp	x0, x10, [x21, #-0x10]
0454: b	0xc30c <_qjs_bc_exit_qjs_bc_cached_put_field_6__1153>
0458: brk	#0x1
045c: stp	x0, x10, [x21, #-0x10]
0460: mov	x0, #0x0                ; =0
0464: mov	x1, #0x0                ; =0
0468: mov	x4, x6
046c: mov	x5, #-0x1               ; =-1
0470: b	0xc328 <_qjs_bc_exit_qjs_bc_cached_put_field_7__1154>
0474: brk	#0x1
0478: stp	x0, x8, [x21, #-0x10]
047c: b	0xc334 <_qjs_bc_exit_qjs_bc_cached_put_field_1__1155>
0480: brk	#0x1
0484: stp	x0, x8, [x21, #-0x10]
0488: mov	x0, #0x0                ; =0
048c: mov	x1, #0x0                ; =0
0490: mov	x4, x6
0494: mov	x5, #-0x1               ; =-1
0498: b	0xc350 <_qjs_bc_exit_qjs_bc_cached_put_field_2__1156>
049c: brk	#0x1
04a0: lsl	w12, w8, #3
04a4: eor	w12, w12, w14, lsr #10
04a8: eor	w12, w12, w14
04ac: ubfiz	w12, w12, #5, #9
04b0: add	x12, x13, x12
04b4: add	x3, x12, #0x14, lsl #12 ; =0x14000
04b8: ldr	x13, [x3]
04bc: cmp	x9, x13
04c0: mov	x1, x10
04c4: b.ne	0xc468 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
04c8: add	x9, x12, #0x14, lsl #12 ; =0x14000
04cc: ldr	w9, [x9, #0x8]
04d0: cmp	w9, w8
04d4: b.ne	0xc468 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
04d8: orr	w9, w11, #0x10000
04dc: add	x13, x12, #0x14, lsl #12 ; =0x14000
04e0: ldr	w13, [x13, #0x14]
04e4: cmp	w13, w9
04e8: b.ne	0xc3fc <_qjs_bc_exit_qjs_bc_cached_put_field_14__1157+0x14>
04ec: add	x8, x12, #0x14, lsl #12 ; =0x14000
04f0: ldr	w8, [x8, #0xc]
04f4: ldr	x9, [x6, #0x20]
04f8: add	x8, x9, x8, lsl #4
04fc: ldp	x4, x5, [x8]
0500: stp	x0, x10, [x8]
0504: tbz	x5, #0x3f, 0xc3d4 <_qjs_bc_exit_qjs_bc_cached_put_field_2__1156+0x84>
0508: ldur	w8, [x4, #-0x4]
050c: sub	w8, w8, #0x1
0510: stur	w8, [x4, #-0x4]
0514: cmp	w8, #0x0
0518: b.le	0xc488 <_qjs_bc_exit_qjs_bc_cached_put_field_0__1159+0x8>
051c: ldur	w8, [x6, #-0x4]
0520: sub	w8, w8, #0x1
0524: stur	w8, [x6, #-0x4]
0528: cmp	w8, #0x0
052c: b.le	0xc494 <_qjs_bc_exit_qjs_bc_cached_put_field_11__1160+0x8>
0530: sub	x21, x21, #0x20
0534: ldrb	w9, [x20], #0x1
0538: ldr	x9, [x22, w9, uxtw #3]
053c: br	x9
0540: brk	#0x1
0544: add	x9, x12, #0x14, lsl #12 ; =0x14000
0548: ldrh	w9, [x9, #0x10]
054c: cmp	w11, w9
0550: mov	x1, x10
0554: b.ne	0xc468 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0558: cmp	w11, #0x1
055c: b.ne	0xc468 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0560: add	x9, x12, #0x14, lsl #12 ; =0x14000
0564: ldrb	w9, [x9, #0x12]
0568: cmp	w9, #0x7
056c: b.ne	0xc468 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0570: ldrb	w9, [x6, #0x10]
0574: mov	w10, #0xa               ; =10
0578: and	w9, w9, w10
057c: cmp	w9, #0x2
0580: b.ne	0xc468 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0584: add	x9, x12, #0x10, lsl #12 ; =0x10000
0588: ldr	x9, [x9, #0x4018]
058c: cbz	x9, 0xc468 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0590: ldr	w9, [x9, #0x4]
0594: cmp	w9, #0x1
0598: b.ne	0xc468 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
059c: stp	x0, x1, [x21, #-0x10]
05a0: mov	x1, x6
05a4: mov	x2, #-0x1               ; =-1
05a8: b	0xc460 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158>
05ac: brk	#0x1
05b0: stp	x0, x1, [x21, #-0x10]
05b4: mov	w3, w8
05b8: mov	x5, x1
05bc: mov	x1, x6
05c0: mov	x4, x0
05c4: mov	x7, x2
05c8: b	0xc480 <_qjs_bc_exit_qjs_bc_cached_put_field_0__1159>
05cc: brk	#0x1
05d0: stp	x0, x10, [x21, #-0x10]
05d4: b	0xc48c <_qjs_bc_exit_qjs_bc_cached_put_field_11__1160>
05d8: brk	#0x1
05dc: stp	x0, x10, [x21, #-0x10]
05e0: mov	x0, #0x0                ; =0
05e4: mov	x1, #0x0                ; =0
05e8: mov	x4, x6
05ec: mov	x5, #-0x1               ; =-1
05f0: b	0xc4a8 <_qjs_bc_exit_qjs_bc_cached_put_field_12__1161>
05f4: brk	#0x1
