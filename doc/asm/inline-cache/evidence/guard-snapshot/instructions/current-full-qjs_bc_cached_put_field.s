0000: ldp	x6, x2, [x21, #-0x20]
0004: ldr	w8, [x20], #0x4
0008: ldr	w11, [x20], #0x4
000c: cmn	x2, #0x1
0010: b.ne	0xc3c0 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0014: ldr	x9, [x6, #0x18]
0018: ldr	x10, [x9, #0x38]
001c: cbz	x10, 0xc008 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143+0x10>
0020: ldur	x12, [x27, #-0x8]
0024: cbz	x12, 0xc3c0 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0028: ldr	w13, [x12]
002c: cmp	w11, w13
0030: b.hs	0xc008 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143+0x10>
0034: mov	w11, w11
0038: add	x11, x12, x11, lsl #6
003c: mov	x3, x11
0040: ldr	x12, [x3, #0x28]!
0044: cmp	x10, x12
0048: b.ne	0xbe80 <_qjs_bc_cached_put_field+0x6c>
004c: ldrh	w12, [x6, #0x12]
0050: orr	w13, w12, #0x10000
0054: ldr	w14, [x11, #0x3c]
0058: cmp	w14, w13
005c: b.eq	0xc150 <_qjs_bc_exit_qjs_bc_cached_put_field_16__1149+0x8>
0060: ldrh	w13, [x11, #0x38]
0064: cmp	w12, w13
0068: b.eq	0xc1a8 <_qjs_bc_exit_qjs_bc_cached_put_field_4__1150+0x14>
006c: ldrb	w12, [x11, #0x22]
0070: cmp	w12, #0x2
0074: b.eq	0xbf48 <_qjs_bc_exit_qjs_bc_cached_put_field_9__1142+0x14>
0078: cmp	w12, #0x3
007c: b.ne	0xc000 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143+0x8>
0080: ldr	x13, [x24, #0x5a8]
0084: cbz	x13, 0xc008 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143+0x10>
0088: mov	x9, x1
008c: ldrh	w11, [x6, #0x12]
0090: lsr	x12, x10, #32
0094: eor	w12, w12, w10
0098: eor	w12, w12, w11, lsl #5
009c: eor	w14, w12, w8
00a0: ubfiz	w12, w14, #5, #10
00a4: add	x12, x13, x12
00a8: add	x3, x12, #0x8, lsl #12  ; =0x8000
00ac: ldr	x15, [x3]
00b0: cmp	x10, x15
00b4: b.ne	0xc2b0 <_qjs_bc_exit_qjs_bc_cached_put_field_2__1156+0x8>
00b8: mov	w15, #0x8008            ; =32776
00bc: ldr	w15, [x12, x15]
00c0: cmp	w15, w8
00c4: b.ne	0xc2b0 <_qjs_bc_exit_qjs_bc_cached_put_field_2__1156+0x8>
00c8: orr	w15, w11, #0x10000
00cc: mov	w16, #0x8014            ; =32788
00d0: ldr	w16, [x12, x16]
00d4: cmp	w16, w15
00d8: b.ne	0xc1f4 <_qjs_bc_exit_qjs_bc_cached_put_field_5__1151+0x8>
00dc: mov	w8, #0x800c             ; =32780
00e0: ldr	w8, [x12, x8]
00e4: ldr	x10, [x6, #0x20]
00e8: add	x8, x10, x8, lsl #4
00ec: ldp	x4, x5, [x8]
00f0: stp	x0, x9, [x8]
00f4: tbz	x5, #0x3f, 0xbf20 <_qjs_bc_cached_put_field+0x10c>
00f8: ldur	w8, [x4, #-0x4]
00fc: sub	w8, w8, #0x1
0100: stur	w8, [x4, #-0x4]
0104: cmp	w8, #0x0
0108: b.le	0xc260 <_qjs_bc_exit_qjs_bc_cached_put_field_10__1152+0x8>
010c: ldur	w8, [x6, #-0x4]
0110: sub	w8, w8, #0x1
0114: stur	w8, [x6, #-0x4]
0118: cmp	w8, #0x0
011c: b.le	0xc26c <_qjs_bc_exit_qjs_bc_cached_put_field_6__1153+0x8>
0120: sub	x21, x21, #0x20
0124: ldrb	w9, [x20], #0x1
0128: ldr	x9, [x22, w9, uxtw #3]
012c: br	x9
0130: brk	#0x1
0134: ldrb	w12, [x11, #0x23]
0138: cmp	x12, #0x2
013c: b.lo	0xc3c0 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0140: mov	x9, #0x0                ; =0
0144: ldr	x11, [x11, #0x48]
0148: lsl	x12, x12, #5
014c: sub	x12, x12, #0x20
0150: b	0xbf74 <_qjs_bc_exit_qjs_bc_cached_put_field_9__1142+0x40>
0154: add	x9, x9, #0x20
0158: cmp	x12, x9
015c: b.eq	0xc3c0 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0160: add	x14, x11, x9
0164: ldr	x13, [x14, #0x20]
0168: cmp	x10, x13
016c: b.ne	0xbf68 <_qjs_bc_exit_qjs_bc_cached_put_field_9__1142+0x34>
0170: ldrh	w13, [x6, #0x12]
0174: orr	w15, w13, #0x10000
0178: ldr	w14, [x14, #0x34]
017c: cmp	w14, w15
0180: b.eq	0xc0d0 <_qjs_bc_exit_qjs_bc_cached_put_field_21__1146+0x8>
0184: add	x14, x11, x9
0188: ldrh	w15, [x14, #0x30]
018c: cmp	w13, w15
0190: b.ne	0xbf68 <_qjs_bc_exit_qjs_bc_cached_put_field_9__1142+0x34>
0194: ldrb	w10, [x14, #0x32]
0198: cmp	w13, #0x1
019c: ccmp	w10, #0x7, #0x0, eq
01a0: b.ne	0xc3c0 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
01a4: ldrb	w10, [x6, #0x10]
01a8: mov	w12, #0xa               ; =10
01ac: and	w10, w10, w12
01b0: cmp	w10, #0x2
01b4: b.ne	0xc3c0 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
01b8: add	x10, x11, x9
01bc: ldr	x10, [x10, #0x38]
01c0: cbz	x10, 0xc3c0 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
01c4: ldr	w10, [x10, #0x4]
01c8: cmp	w10, #0x1
01cc: b.ne	0xc3c0 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
01d0: stp	x0, x1, [x21, #-0x10]
01d4: add	x8, x11, x9
01d8: add	x3, x8, #0x20
01dc: mov	x1, x6
01e0: mov	x2, #-0x1               ; =-1
01e4: b	0xbff8 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143>
01e8: brk	#0x1
01ec: cmp	w12, #0x4
01f0: b.ne	0xc3c0 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
01f4: ldr	w11, [x9, #0x18]
01f8: and	w10, w11, w8
01fc: add	x9, x9, #0x48
0200: ldr	w10, [x9, w10, uxtw #2]
0204: cbz	w10, 0xc3c0 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0208: add	x9, x9, x11, lsl #2
020c: add	x9, x9, #0x4
0210: sub	w10, w10, #0x1
0214: add	x12, x9, w10, uxtw #3
0218: ldp	w11, w12, [x12]
021c: cmp	w12, w8
0220: b.eq	0xc044 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143+0x4c>
0224: ands	w10, w11, #0x3ffffff
0228: b.ne	0xc024 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143+0x2c>
022c: b	0xc3c0 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0230: mov	w9, #-0x18000000        ; =-402653184
0234: and	w9, w11, w9
0238: mov	w11, #0x8000000         ; =134217728
023c: cmp	w9, w11
0240: b.ne	0xc3c0 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0244: ldr	x8, [x6, #0x20]
0248: add	x8, x8, x10, lsl #4
024c: ldp	x4, x5, [x8]
0250: stp	x0, x1, [x8]
0254: tbz	x5, #0x3f, 0xc080 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143+0x88>
0258: ldur	w8, [x4, #-0x4]
025c: sub	w8, w8, #0x1
0260: stur	w8, [x4, #-0x4]
0264: cmp	w8, #0x0
0268: b.le	0xc0c4 <_qjs_bc_exit_qjs_bc_cached_put_field_22__1145+0x8>
026c: ldur	w8, [x6, #-0x4]
0270: sub	w8, w8, #0x1
0274: stur	w8, [x6, #-0x4]
0278: cmp	w8, #0x0
027c: b.le	0xc0a8 <_qjs_bc_exit_qjs_bc_cached_put_field_24__1144+0x14>
0280: sub	x21, x21, #0x20
0284: ldrb	w9, [x20], #0x1
0288: ldr	x9, [x22, w9, uxtw #3]
028c: br	x9
0290: brk	#0x1
0294: stp	x0, x1, [x21, #-0x10]
0298: mov	x0, #0x0                ; =0
029c: mov	x1, #0x0                ; =0
02a0: mov	x4, x6
02a4: mov	x5, #-0x1               ; =-1
02a8: b	0xc0bc <_qjs_bc_exit_qjs_bc_cached_put_field_22__1145>
02ac: brk	#0x1
02b0: stp	x0, x1, [x21, #-0x10]
02b4: b	0xc0c8 <_qjs_bc_exit_qjs_bc_cached_put_field_21__1146>
02b8: brk	#0x1
02bc: ldr	x8, [x6, #0x20]
02c0: add	x9, x11, x9
02c4: ldr	w9, [x9, #0x2c]
02c8: add	x8, x8, x9, lsl #4
02cc: ldp	x4, x5, [x8]
02d0: stp	x0, x1, [x8]
02d4: tbz	x5, #0x3f, 0xc100 <_qjs_bc_exit_qjs_bc_cached_put_field_21__1146+0x38>
02d8: ldur	w8, [x4, #-0x4]
02dc: sub	w8, w8, #0x1
02e0: stur	w8, [x4, #-0x4]
02e4: cmp	w8, #0x0
02e8: b.le	0xc144 <_qjs_bc_exit_qjs_bc_cached_put_field_17__1148+0x8>
02ec: ldur	w8, [x6, #-0x4]
02f0: sub	w8, w8, #0x1
02f4: stur	w8, [x6, #-0x4]
02f8: cmp	w8, #0x0
02fc: b.le	0xc128 <_qjs_bc_exit_qjs_bc_cached_put_field_19__1147+0x14>
0300: sub	x21, x21, #0x20
0304: ldrb	w9, [x20], #0x1
0308: ldr	x9, [x22, w9, uxtw #3]
030c: br	x9
0310: brk	#0x1
0314: stp	x0, x1, [x21, #-0x10]
0318: mov	x0, #0x0                ; =0
031c: mov	x1, #0x0                ; =0
0320: mov	x4, x6
0324: mov	x5, #-0x1               ; =-1
0328: b	0xc13c <_qjs_bc_exit_qjs_bc_cached_put_field_17__1148>
032c: brk	#0x1
0330: stp	x0, x1, [x21, #-0x10]
0334: b	0xc148 <_qjs_bc_exit_qjs_bc_cached_put_field_16__1149>
0338: brk	#0x1
033c: ldr	x8, [x6, #0x20]
0340: ldr	w9, [x11, #0x34]
0344: add	x9, x8, x9, lsl #4
0348: ldp	x4, x5, [x9]
034c: stp	x0, x1, [x9]
0350: mov	x8, x1
0354: tbz	x5, #0x3f, 0xc180 <_qjs_bc_exit_qjs_bc_cached_put_field_16__1149+0x38>
0358: ldur	w9, [x4, #-0x4]
035c: sub	w9, w9, #0x1
0360: stur	w9, [x4, #-0x4]
0364: cmp	w9, #0x0
0368: b.le	0xc288 <_qjs_bc_exit_qjs_bc_cached_put_field_7__1154+0x8>
036c: ldur	w9, [x6, #-0x4]
0370: sub	w9, w9, #0x1
0374: stur	w9, [x6, #-0x4]
0378: cmp	w9, #0x0
037c: b.le	0xc294 <_qjs_bc_exit_qjs_bc_cached_put_field_1__1155+0x8>
0380: sub	x21, x21, #0x20
0384: ldrb	w9, [x20], #0x1
0388: ldr	x9, [x22, w9, uxtw #3]
038c: br	x9
0390: brk	#0x1
0394: ldrb	w9, [x11, #0x3a]
0398: cmp	w12, #0x1
039c: ccmp	w9, #0x7, #0x0, eq
03a0: b.ne	0xc3c0 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
03a4: ldrb	w9, [x6, #0x10]
03a8: mov	w10, #0xa               ; =10
03ac: and	w9, w9, w10
03b0: cmp	w9, #0x2
03b4: b.ne	0xc3c0 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
03b8: ldr	x9, [x11, #0x40]
03bc: cbz	x9, 0xc3c0 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
03c0: ldr	w9, [x9, #0x4]
03c4: cmp	w9, #0x1
03c8: b.ne	0xc3c0 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
03cc: stp	x0, x1, [x21, #-0x10]
03d0: mov	x1, x6
03d4: mov	x2, #-0x1               ; =-1
03d8: b	0xc1ec <_qjs_bc_exit_qjs_bc_cached_put_field_5__1151>
03dc: brk	#0x1
03e0: mov	w15, #0x8010            ; =32784
03e4: ldrh	w15, [x12, x15]
03e8: cmp	w11, w15
03ec: b.ne	0xc2b0 <_qjs_bc_exit_qjs_bc_cached_put_field_2__1156+0x8>
03f0: cmp	w11, #0x1
03f4: mov	x1, x9
03f8: b.ne	0xc3c0 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
03fc: mov	w9, #0x8012             ; =32786
0400: ldrb	w9, [x12, x9]
0404: cmp	w9, #0x7
0408: b.ne	0xc3c0 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
040c: ldrb	w9, [x6, #0x10]
0410: mov	w10, #0xa               ; =10
0414: and	w9, w9, w10
0418: cmp	w9, #0x2
041c: b.ne	0xc3c0 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0420: mov	w9, #0x8018             ; =32792
0424: ldr	x9, [x12, x9]
0428: cbz	x9, 0xc3c0 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
042c: ldr	w9, [x9, #0x4]
0430: cmp	w9, #0x1
0434: b.ne	0xc3c0 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0438: stp	x0, x1, [x21, #-0x10]
043c: mov	x1, x6
0440: mov	x2, #-0x1               ; =-1
0444: b	0xc258 <_qjs_bc_exit_qjs_bc_cached_put_field_10__1152>
0448: brk	#0x1
044c: stp	x0, x9, [x21, #-0x10]
0450: b	0xc264 <_qjs_bc_exit_qjs_bc_cached_put_field_6__1153>
0454: brk	#0x1
0458: stp	x0, x9, [x21, #-0x10]
045c: mov	x0, #0x0                ; =0
0460: mov	x1, #0x0                ; =0
0464: mov	x4, x6
0468: mov	x5, #-0x1               ; =-1
046c: b	0xc280 <_qjs_bc_exit_qjs_bc_cached_put_field_7__1154>
0470: brk	#0x1
0474: stp	x0, x8, [x21, #-0x10]
0478: b	0xc28c <_qjs_bc_exit_qjs_bc_cached_put_field_1__1155>
047c: brk	#0x1
0480: stp	x0, x8, [x21, #-0x10]
0484: mov	x0, #0x0                ; =0
0488: mov	x1, #0x0                ; =0
048c: mov	x4, x6
0490: mov	x5, #-0x1               ; =-1
0494: b	0xc2a8 <_qjs_bc_exit_qjs_bc_cached_put_field_2__1156>
0498: brk	#0x1
049c: lsl	w12, w8, #3
04a0: eor	w12, w12, w14, lsr #10
04a4: eor	w12, w12, w14
04a8: ubfiz	w12, w12, #5, #9
04ac: add	x12, x13, x12
04b0: add	x3, x12, #0x14, lsl #12 ; =0x14000
04b4: ldr	x13, [x3]
04b8: cmp	x10, x13
04bc: mov	x1, x9
04c0: b.ne	0xc3c0 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
04c4: add	x10, x12, #0x14, lsl #12 ; =0x14000
04c8: ldr	w10, [x10, #0x8]
04cc: cmp	w10, w8
04d0: b.ne	0xc3c0 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
04d4: orr	w10, w11, #0x10000
04d8: add	x13, x12, #0x14, lsl #12 ; =0x14000
04dc: ldr	w13, [x13, #0x14]
04e0: cmp	w13, w10
04e4: b.ne	0xc354 <_qjs_bc_exit_qjs_bc_cached_put_field_14__1157+0x14>
04e8: add	x8, x12, #0x14, lsl #12 ; =0x14000
04ec: ldr	w8, [x8, #0xc]
04f0: ldr	x10, [x6, #0x20]
04f4: add	x8, x10, x8, lsl #4
04f8: ldp	x4, x5, [x8]
04fc: stp	x0, x9, [x8]
0500: tbz	x5, #0x3f, 0xc32c <_qjs_bc_exit_qjs_bc_cached_put_field_2__1156+0x84>
0504: ldur	w8, [x4, #-0x4]
0508: sub	w8, w8, #0x1
050c: stur	w8, [x4, #-0x4]
0510: cmp	w8, #0x0
0514: b.le	0xc3e0 <_qjs_bc_exit_qjs_bc_cached_put_field_0__1159+0x8>
0518: ldur	w8, [x6, #-0x4]
051c: sub	w8, w8, #0x1
0520: stur	w8, [x6, #-0x4]
0524: cmp	w8, #0x0
0528: b.le	0xc3ec <_qjs_bc_exit_qjs_bc_cached_put_field_11__1160+0x8>
052c: sub	x21, x21, #0x20
0530: ldrb	w9, [x20], #0x1
0534: ldr	x9, [x22, w9, uxtw #3]
0538: br	x9
053c: brk	#0x1
0540: add	x10, x12, #0x14, lsl #12 ; =0x14000
0544: ldrh	w10, [x10, #0x10]
0548: cmp	w11, w10
054c: mov	x1, x9
0550: b.ne	0xc3c0 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0554: cmp	w11, #0x1
0558: b.ne	0xc3c0 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
055c: add	x9, x12, #0x14, lsl #12 ; =0x14000
0560: ldrb	w9, [x9, #0x12]
0564: cmp	w9, #0x7
0568: b.ne	0xc3c0 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
056c: ldrb	w9, [x6, #0x10]
0570: mov	w10, #0xa               ; =10
0574: and	w9, w9, w10
0578: cmp	w9, #0x2
057c: b.ne	0xc3c0 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0580: add	x9, x12, #0x10, lsl #12 ; =0x10000
0584: ldr	x9, [x9, #0x4018]
0588: cbz	x9, 0xc3c0 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
058c: ldr	w9, [x9, #0x4]
0590: cmp	w9, #0x1
0594: b.ne	0xc3c0 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0598: stp	x0, x1, [x21, #-0x10]
059c: mov	x1, x6
05a0: mov	x2, #-0x1               ; =-1
05a4: b	0xc3b8 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158>
05a8: brk	#0x1
05ac: stp	x0, x1, [x21, #-0x10]
05b0: mov	w3, w8
05b4: mov	x5, x1
05b8: mov	x1, x6
05bc: mov	x4, x0
05c0: mov	x7, x2
05c4: b	0xc3d8 <_qjs_bc_exit_qjs_bc_cached_put_field_0__1159>
05c8: brk	#0x1
05cc: stp	x0, x9, [x21, #-0x10]
05d0: b	0xc3e4 <_qjs_bc_exit_qjs_bc_cached_put_field_11__1160>
05d4: brk	#0x1
05d8: stp	x0, x9, [x21, #-0x10]
05dc: mov	x0, #0x0                ; =0
05e0: mov	x1, #0x0                ; =0
05e4: mov	x4, x6
05e8: mov	x5, #-0x1               ; =-1
05ec: b	0xc400 <_qjs_bc_exit_qjs_bc_cached_put_field_12__1161>
05f0: brk	#0x1
