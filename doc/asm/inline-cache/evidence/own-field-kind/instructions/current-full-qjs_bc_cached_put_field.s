0000: ldp	x6, x2, [x21, #-0x20]
0004: ldr	w8, [x20], #0x4
0008: ldr	w11, [x20], #0x4
000c: cmn	x2, #0x1
0010: b.ne	0xc370 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0014: ldr	x9, [x6, #0x18]
0018: ldr	x10, [x9, #0x38]
001c: cbz	x10, 0xbfd8 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143+0x10>
0020: ldur	x12, [x27, #-0x8]
0024: cbz	x12, 0xc370 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0028: ldr	w13, [x12]
002c: cmp	w11, w13
0030: b.hs	0xbfd8 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143+0x10>
0034: mov	w11, w11
0038: add	x11, x12, x11, lsl #6
003c: mov	x3, x11
0040: ldr	x12, [x3, #0x28]!
0044: cmp	x10, x12
0048: b.ne	0xbe5c <_qjs_bc_cached_put_field+0x68>
004c: ldrb	w12, [x11, #0x3a]
0050: cmp	w12, #0x1
0054: b.eq	0xc120 <_qjs_bc_exit_qjs_bc_cached_put_field_16__1149+0x8>
0058: ldrh	w13, [x6, #0x12]
005c: ldrh	w14, [x11, #0x38]
0060: cmp	w13, w14
0064: b.eq	0xc178 <_qjs_bc_exit_qjs_bc_cached_put_field_4__1150+0x14>
0068: ldrb	w12, [x11, #0x22]
006c: cmp	w12, #0x2
0070: b.eq	0xbf20 <_qjs_bc_exit_qjs_bc_cached_put_field_9__1142+0x14>
0074: cmp	w12, #0x3
0078: b.ne	0xbfd0 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143+0x8>
007c: ldr	x13, [x24, #0x5a8]
0080: cbz	x13, 0xbfd8 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143+0x10>
0084: mov	x9, x1
0088: ldrh	w11, [x6, #0x12]
008c: lsr	x12, x10, #32
0090: eor	w12, w12, w10
0094: eor	w12, w12, w11, lsl #5
0098: eor	w14, w12, w8
009c: ubfiz	w12, w14, #5, #10
00a0: add	x12, x13, x12
00a4: add	x3, x12, #0x8, lsl #12  ; =0x8000
00a8: ldr	x15, [x3]
00ac: cmp	x10, x15
00b0: b.ne	0xc274 <_qjs_bc_exit_qjs_bc_cached_put_field_2__1156+0x8>
00b4: mov	w15, #0x8008            ; =32776
00b8: ldr	w15, [x12, x15]
00bc: cmp	w15, w8
00c0: b.ne	0xc274 <_qjs_bc_exit_qjs_bc_cached_put_field_2__1156+0x8>
00c4: mov	w15, #0x8012            ; =32786
00c8: ldrb	w15, [x12, x15]
00cc: cmp	w15, #0x1
00d0: b.ne	0xc1c0 <_qjs_bc_exit_qjs_bc_cached_put_field_5__1151+0x8>
00d4: mov	w8, #0x800c             ; =32780
00d8: ldr	w8, [x12, x8]
00dc: ldr	x10, [x6, #0x20]
00e0: add	x8, x10, x8, lsl #4
00e4: ldp	x4, x5, [x8]
00e8: stp	x0, x9, [x8]
00ec: tbz	x5, #0x3f, 0xbef8 <_qjs_bc_cached_put_field+0x104>
00f0: ldur	w8, [x4, #-0x4]
00f4: sub	w8, w8, #0x1
00f8: stur	w8, [x4, #-0x4]
00fc: cmp	w8, #0x0
0100: b.le	0xc224 <_qjs_bc_exit_qjs_bc_cached_put_field_10__1152+0x8>
0104: ldur	w8, [x6, #-0x4]
0108: sub	w8, w8, #0x1
010c: stur	w8, [x6, #-0x4]
0110: cmp	w8, #0x0
0114: b.le	0xc230 <_qjs_bc_exit_qjs_bc_cached_put_field_6__1153+0x8>
0118: sub	x21, x21, #0x20
011c: ldrb	w9, [x20], #0x1
0120: ldr	x9, [x22, w9, uxtw #3]
0124: br	x9
0128: brk	#0x1
012c: ldrb	w12, [x11, #0x23]
0130: cmp	x12, #0x2
0134: b.lo	0xc370 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0138: mov	x9, #0x0                ; =0
013c: ldr	x11, [x11, #0x48]
0140: lsl	x12, x12, #5
0144: sub	x12, x12, #0x20
0148: b	0xbf4c <_qjs_bc_exit_qjs_bc_cached_put_field_9__1142+0x40>
014c: add	x9, x9, #0x20
0150: cmp	x12, x9
0154: b.eq	0xc370 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0158: add	x13, x11, x9
015c: ldr	x14, [x13, #0x20]
0160: cmp	x10, x14
0164: b.ne	0xbf40 <_qjs_bc_exit_qjs_bc_cached_put_field_9__1142+0x34>
0168: ldrb	w13, [x13, #0x32]
016c: cmp	w13, #0x1
0170: b.eq	0xc0a0 <_qjs_bc_exit_qjs_bc_cached_put_field_21__1146+0x8>
0174: ldrh	w14, [x6, #0x12]
0178: add	x15, x11, x9
017c: ldrh	w15, [x15, #0x30]
0180: cmp	w14, w15
0184: b.ne	0xbf40 <_qjs_bc_exit_qjs_bc_cached_put_field_9__1142+0x34>
0188: cmp	w13, #0x7
018c: ccmp	w14, #0x1, #0x0, eq
0190: b.ne	0xc370 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0194: ldrb	w10, [x6, #0x10]
0198: mov	w12, #0xa               ; =10
019c: and	w10, w10, w12
01a0: cmp	w10, #0x2
01a4: b.ne	0xc370 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
01a8: add	x10, x11, x9
01ac: ldr	x10, [x10, #0x38]
01b0: cbz	x10, 0xc370 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
01b4: ldr	w10, [x10, #0x4]
01b8: cmp	w10, #0x1
01bc: b.ne	0xc370 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
01c0: stp	x0, x1, [x21, #-0x10]
01c4: add	x8, x11, x9
01c8: add	x3, x8, #0x20
01cc: mov	x1, x6
01d0: mov	x2, #-0x1               ; =-1
01d4: b	0xbfc8 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143>
01d8: brk	#0x1
01dc: cmp	w12, #0x4
01e0: b.ne	0xc370 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
01e4: ldr	w11, [x9, #0x18]
01e8: and	w10, w11, w8
01ec: add	x9, x9, #0x48
01f0: ldr	w10, [x9, w10, uxtw #2]
01f4: cbz	w10, 0xc370 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
01f8: add	x9, x9, x11, lsl #2
01fc: add	x9, x9, #0x4
0200: sub	w10, w10, #0x1
0204: add	x12, x9, w10, uxtw #3
0208: ldp	w11, w12, [x12]
020c: cmp	w12, w8
0210: b.eq	0xc014 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143+0x4c>
0214: ands	w10, w11, #0x3ffffff
0218: b.ne	0xbff4 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143+0x2c>
021c: b	0xc370 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0220: mov	w9, #-0x18000000        ; =-402653184
0224: and	w9, w11, w9
0228: mov	w11, #0x8000000         ; =134217728
022c: cmp	w9, w11
0230: b.ne	0xc370 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0234: ldr	x8, [x6, #0x20]
0238: add	x8, x8, x10, lsl #4
023c: ldp	x4, x5, [x8]
0240: stp	x0, x1, [x8]
0244: tbz	x5, #0x3f, 0xc050 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143+0x88>
0248: ldur	w8, [x4, #-0x4]
024c: sub	w8, w8, #0x1
0250: stur	w8, [x4, #-0x4]
0254: cmp	w8, #0x0
0258: b.le	0xc094 <_qjs_bc_exit_qjs_bc_cached_put_field_22__1145+0x8>
025c: ldur	w8, [x6, #-0x4]
0260: sub	w8, w8, #0x1
0264: stur	w8, [x6, #-0x4]
0268: cmp	w8, #0x0
026c: b.le	0xc078 <_qjs_bc_exit_qjs_bc_cached_put_field_24__1144+0x14>
0270: sub	x21, x21, #0x20
0274: ldrb	w9, [x20], #0x1
0278: ldr	x9, [x22, w9, uxtw #3]
027c: br	x9
0280: brk	#0x1
0284: stp	x0, x1, [x21, #-0x10]
0288: mov	x0, #0x0                ; =0
028c: mov	x1, #0x0                ; =0
0290: mov	x4, x6
0294: mov	x5, #-0x1               ; =-1
0298: b	0xc08c <_qjs_bc_exit_qjs_bc_cached_put_field_22__1145>
029c: brk	#0x1
02a0: stp	x0, x1, [x21, #-0x10]
02a4: b	0xc098 <_qjs_bc_exit_qjs_bc_cached_put_field_21__1146>
02a8: brk	#0x1
02ac: ldr	x8, [x6, #0x20]
02b0: add	x9, x11, x9
02b4: ldr	w9, [x9, #0x2c]
02b8: add	x8, x8, x9, lsl #4
02bc: ldp	x4, x5, [x8]
02c0: stp	x0, x1, [x8]
02c4: tbz	x5, #0x3f, 0xc0d0 <_qjs_bc_exit_qjs_bc_cached_put_field_21__1146+0x38>
02c8: ldur	w8, [x4, #-0x4]
02cc: sub	w8, w8, #0x1
02d0: stur	w8, [x4, #-0x4]
02d4: cmp	w8, #0x0
02d8: b.le	0xc114 <_qjs_bc_exit_qjs_bc_cached_put_field_17__1148+0x8>
02dc: ldur	w8, [x6, #-0x4]
02e0: sub	w8, w8, #0x1
02e4: stur	w8, [x6, #-0x4]
02e8: cmp	w8, #0x0
02ec: b.le	0xc0f8 <_qjs_bc_exit_qjs_bc_cached_put_field_19__1147+0x14>
02f0: sub	x21, x21, #0x20
02f4: ldrb	w9, [x20], #0x1
02f8: ldr	x9, [x22, w9, uxtw #3]
02fc: br	x9
0300: brk	#0x1
0304: stp	x0, x1, [x21, #-0x10]
0308: mov	x0, #0x0                ; =0
030c: mov	x1, #0x0                ; =0
0310: mov	x4, x6
0314: mov	x5, #-0x1               ; =-1
0318: b	0xc10c <_qjs_bc_exit_qjs_bc_cached_put_field_17__1148>
031c: brk	#0x1
0320: stp	x0, x1, [x21, #-0x10]
0324: b	0xc118 <_qjs_bc_exit_qjs_bc_cached_put_field_16__1149>
0328: brk	#0x1
032c: ldr	x8, [x6, #0x20]
0330: ldr	w9, [x11, #0x34]
0334: add	x9, x8, x9, lsl #4
0338: ldp	x4, x5, [x9]
033c: stp	x0, x1, [x9]
0340: mov	x8, x1
0344: tbz	x5, #0x3f, 0xc150 <_qjs_bc_exit_qjs_bc_cached_put_field_16__1149+0x38>
0348: ldur	w9, [x4, #-0x4]
034c: sub	w9, w9, #0x1
0350: stur	w9, [x4, #-0x4]
0354: cmp	w9, #0x0
0358: b.le	0xc24c <_qjs_bc_exit_qjs_bc_cached_put_field_7__1154+0x8>
035c: ldur	w9, [x6, #-0x4]
0360: sub	w9, w9, #0x1
0364: stur	w9, [x6, #-0x4]
0368: cmp	w9, #0x0
036c: b.le	0xc258 <_qjs_bc_exit_qjs_bc_cached_put_field_1__1155+0x8>
0370: sub	x21, x21, #0x20
0374: ldrb	w9, [x20], #0x1
0378: ldr	x9, [x22, w9, uxtw #3]
037c: br	x9
0380: brk	#0x1
0384: cmp	w12, #0x7
0388: ccmp	w13, #0x1, #0x0, eq
038c: b.ne	0xc370 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0390: ldrb	w9, [x6, #0x10]
0394: mov	w10, #0xa               ; =10
0398: and	w9, w9, w10
039c: cmp	w9, #0x2
03a0: b.ne	0xc370 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
03a4: ldr	x9, [x11, #0x40]
03a8: cbz	x9, 0xc370 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
03ac: ldr	w9, [x9, #0x4]
03b0: cmp	w9, #0x1
03b4: b.ne	0xc370 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
03b8: stp	x0, x1, [x21, #-0x10]
03bc: mov	x1, x6
03c0: mov	x2, #-0x1               ; =-1
03c4: b	0xc1b8 <_qjs_bc_exit_qjs_bc_cached_put_field_5__1151>
03c8: brk	#0x1
03cc: mov	w16, #0x8010            ; =32784
03d0: ldrh	w16, [x12, x16]
03d4: cmp	w11, w16
03d8: b.ne	0xc274 <_qjs_bc_exit_qjs_bc_cached_put_field_2__1156+0x8>
03dc: cmp	w11, #0x1
03e0: mov	x1, x9
03e4: b.ne	0xc370 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
03e8: cmp	w15, #0x7
03ec: b.ne	0xc370 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
03f0: ldrb	w9, [x6, #0x10]
03f4: mov	w10, #0xa               ; =10
03f8: and	w9, w9, w10
03fc: cmp	w9, #0x2
0400: b.ne	0xc370 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0404: mov	w9, #0x8018             ; =32792
0408: ldr	x9, [x12, x9]
040c: cbz	x9, 0xc370 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0410: ldr	w9, [x9, #0x4]
0414: cmp	w9, #0x1
0418: b.ne	0xc370 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
041c: stp	x0, x1, [x21, #-0x10]
0420: mov	x1, x6
0424: mov	x2, #-0x1               ; =-1
0428: b	0xc21c <_qjs_bc_exit_qjs_bc_cached_put_field_10__1152>
042c: brk	#0x1
0430: stp	x0, x9, [x21, #-0x10]
0434: b	0xc228 <_qjs_bc_exit_qjs_bc_cached_put_field_6__1153>
0438: brk	#0x1
043c: stp	x0, x9, [x21, #-0x10]
0440: mov	x0, #0x0                ; =0
0444: mov	x1, #0x0                ; =0
0448: mov	x4, x6
044c: mov	x5, #-0x1               ; =-1
0450: b	0xc244 <_qjs_bc_exit_qjs_bc_cached_put_field_7__1154>
0454: brk	#0x1
0458: stp	x0, x8, [x21, #-0x10]
045c: b	0xc250 <_qjs_bc_exit_qjs_bc_cached_put_field_1__1155>
0460: brk	#0x1
0464: stp	x0, x8, [x21, #-0x10]
0468: mov	x0, #0x0                ; =0
046c: mov	x1, #0x0                ; =0
0470: mov	x4, x6
0474: mov	x5, #-0x1               ; =-1
0478: b	0xc26c <_qjs_bc_exit_qjs_bc_cached_put_field_2__1156>
047c: brk	#0x1
0480: lsl	w12, w8, #3
0484: eor	w12, w12, w14, lsr #10
0488: eor	w12, w12, w14
048c: ubfiz	w12, w12, #5, #9
0490: add	x12, x13, x12
0494: add	x3, x12, #0x14, lsl #12 ; =0x14000
0498: ldr	x13, [x3]
049c: cmp	x10, x13
04a0: mov	x1, x9
04a4: b.ne	0xc370 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
04a8: add	x10, x12, #0x14, lsl #12 ; =0x14000
04ac: ldr	w10, [x10, #0x8]
04b0: cmp	w10, w8
04b4: b.ne	0xc370 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
04b8: add	x10, x12, #0x14, lsl #12 ; =0x14000
04bc: ldrb	w10, [x10, #0x12]
04c0: cmp	w10, #0x1
04c4: b.ne	0xc314 <_qjs_bc_exit_qjs_bc_cached_put_field_14__1157+0x14>
04c8: add	x8, x12, #0x14, lsl #12 ; =0x14000
04cc: ldr	w8, [x8, #0xc]
04d0: ldr	x10, [x6, #0x20]
04d4: add	x8, x10, x8, lsl #4
04d8: ldp	x4, x5, [x8]
04dc: stp	x0, x9, [x8]
04e0: tbz	x5, #0x3f, 0xc2ec <_qjs_bc_exit_qjs_bc_cached_put_field_2__1156+0x80>
04e4: ldur	w8, [x4, #-0x4]
04e8: sub	w8, w8, #0x1
04ec: stur	w8, [x4, #-0x4]
04f0: cmp	w8, #0x0
04f4: b.le	0xc390 <_qjs_bc_exit_qjs_bc_cached_put_field_0__1159+0x8>
04f8: ldur	w8, [x6, #-0x4]
04fc: sub	w8, w8, #0x1
0500: stur	w8, [x6, #-0x4]
0504: cmp	w8, #0x0
0508: b.le	0xc39c <_qjs_bc_exit_qjs_bc_cached_put_field_11__1160+0x8>
050c: sub	x21, x21, #0x20
0510: ldrb	w9, [x20], #0x1
0514: ldr	x9, [x22, w9, uxtw #3]
0518: br	x9
051c: brk	#0x1
0520: add	x13, x12, #0x14, lsl #12 ; =0x14000
0524: ldrh	w13, [x13, #0x10]
0528: cmp	w10, #0x7
052c: ccmp	w11, #0x1, #0x0, eq
0530: ccmp	w13, #0x1, #0x0, eq
0534: mov	x1, x9
0538: b.ne	0xc370 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
053c: ldrb	w9, [x6, #0x10]
0540: mov	w10, #0xa               ; =10
0544: and	w9, w9, w10
0548: cmp	w9, #0x2
054c: b.ne	0xc370 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0550: add	x9, x12, #0x10, lsl #12 ; =0x10000
0554: ldr	x9, [x9, #0x4018]
0558: cbz	x9, 0xc370 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
055c: ldr	w9, [x9, #0x4]
0560: cmp	w9, #0x1
0564: b.ne	0xc370 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0568: stp	x0, x1, [x21, #-0x10]
056c: mov	x1, x6
0570: mov	x2, #-0x1               ; =-1
0574: b	0xc368 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158>
0578: brk	#0x1
057c: stp	x0, x1, [x21, #-0x10]
0580: mov	w3, w8
0584: mov	x5, x1
0588: mov	x1, x6
058c: mov	x4, x0
0590: mov	x7, x2
0594: b	0xc388 <_qjs_bc_exit_qjs_bc_cached_put_field_0__1159>
0598: brk	#0x1
059c: stp	x0, x9, [x21, #-0x10]
05a0: b	0xc394 <_qjs_bc_exit_qjs_bc_cached_put_field_11__1160>
05a4: brk	#0x1
05a8: stp	x0, x9, [x21, #-0x10]
05ac: mov	x0, #0x0                ; =0
05b0: mov	x1, #0x0                ; =0
05b4: mov	x4, x6
05b8: mov	x5, #-0x1               ; =-1
05bc: b	0xc3b0 <_qjs_bc_exit_qjs_bc_cached_put_field_12__1161>
05c0: brk	#0x1
