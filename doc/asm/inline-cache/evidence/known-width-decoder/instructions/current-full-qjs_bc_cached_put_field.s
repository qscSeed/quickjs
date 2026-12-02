0000: ldp	x6, x2, [x21, #-0x20]
0004: ldr	w8, [x20], #0x4
0008: ldr	w11, [x20], #0x4
000c: cmn	x2, #0x1
0010: b.ne	0xc41c <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0014: ldr	x9, [x6, #0x18]
0018: ldr	x10, [x9, #0x38]
001c: cbz	x10, 0xc064 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143+0x10>
0020: ldur	x12, [x27, #-0x8]
0024: cbz	x12, 0xc41c <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0028: ldr	w13, [x12]
002c: cmp	w13, w11
0030: b.ls	0xc064 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143+0x10>
0034: add	x11, x12, x11, lsl #6
0038: mov	x3, x11
003c: ldr	x12, [x3, #0x28]!
0040: cmp	x10, x12
0044: b.ne	0xbedc <_qjs_bc_cached_put_field+0x68>
0048: ldrh	w12, [x6, #0x12]
004c: orr	w13, w12, #0x10000
0050: ldr	w14, [x11, #0x3c]
0054: cmp	w14, w13
0058: b.eq	0xc1ac <_qjs_bc_exit_qjs_bc_cached_put_field_16__1149+0x8>
005c: ldrh	w13, [x11, #0x38]
0060: cmp	w12, w13
0064: b.eq	0xc204 <_qjs_bc_exit_qjs_bc_cached_put_field_4__1150+0x14>
0068: ldrb	w12, [x11, #0x22]
006c: cmp	w12, #0x2
0070: b.eq	0xbfa4 <_qjs_bc_exit_qjs_bc_cached_put_field_9__1142+0x14>
0074: cmp	w12, #0x3
0078: b.ne	0xc05c <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143+0x8>
007c: ldr	x13, [x24, #0x5a8]
0080: cbz	x13, 0xc064 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143+0x10>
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
00b0: b.ne	0xc30c <_qjs_bc_exit_qjs_bc_cached_put_field_2__1156+0x8>
00b4: mov	w15, #0x8008            ; =32776
00b8: ldr	w15, [x12, x15]
00bc: cmp	w15, w8
00c0: b.ne	0xc30c <_qjs_bc_exit_qjs_bc_cached_put_field_2__1156+0x8>
00c4: orr	w15, w11, #0x10000
00c8: mov	w16, #0x8014            ; =32788
00cc: ldr	w16, [x12, x16]
00d0: cmp	w16, w15
00d4: b.ne	0xc250 <_qjs_bc_exit_qjs_bc_cached_put_field_5__1151+0x8>
00d8: mov	w8, #0x800c             ; =32780
00dc: ldr	w8, [x12, x8]
00e0: ldr	x10, [x6, #0x20]
00e4: add	x8, x10, x8, lsl #4
00e8: ldp	x4, x5, [x8]
00ec: stp	x0, x9, [x8]
00f0: tbz	x5, #0x3f, 0xbf7c <_qjs_bc_cached_put_field+0x108>
00f4: ldur	w8, [x4, #-0x4]
00f8: sub	w8, w8, #0x1
00fc: stur	w8, [x4, #-0x4]
0100: cmp	w8, #0x0
0104: b.le	0xc2bc <_qjs_bc_exit_qjs_bc_cached_put_field_10__1152+0x8>
0108: ldur	w8, [x6, #-0x4]
010c: sub	w8, w8, #0x1
0110: stur	w8, [x6, #-0x4]
0114: cmp	w8, #0x0
0118: b.le	0xc2c8 <_qjs_bc_exit_qjs_bc_cached_put_field_6__1153+0x8>
011c: sub	x21, x21, #0x20
0120: ldrb	w9, [x20], #0x1
0124: ldr	x9, [x22, w9, uxtw #3]
0128: br	x9
012c: brk	#0x1
0130: ldrb	w12, [x11, #0x23]
0134: cmp	x12, #0x2
0138: b.lo	0xc41c <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
013c: mov	x9, #0x0                ; =0
0140: ldr	x11, [x11, #0x48]
0144: lsl	x12, x12, #5
0148: sub	x12, x12, #0x20
014c: b	0xbfd0 <_qjs_bc_exit_qjs_bc_cached_put_field_9__1142+0x40>
0150: add	x9, x9, #0x20
0154: cmp	x12, x9
0158: b.eq	0xc41c <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
015c: add	x14, x11, x9
0160: ldr	x13, [x14, #0x20]
0164: cmp	x10, x13
0168: b.ne	0xbfc4 <_qjs_bc_exit_qjs_bc_cached_put_field_9__1142+0x34>
016c: ldrh	w13, [x6, #0x12]
0170: orr	w15, w13, #0x10000
0174: ldr	w14, [x14, #0x34]
0178: cmp	w14, w15
017c: b.eq	0xc12c <_qjs_bc_exit_qjs_bc_cached_put_field_21__1146+0x8>
0180: add	x14, x11, x9
0184: ldrh	w15, [x14, #0x30]
0188: cmp	w13, w15
018c: b.ne	0xbfc4 <_qjs_bc_exit_qjs_bc_cached_put_field_9__1142+0x34>
0190: ldrb	w10, [x14, #0x32]
0194: cmp	w13, #0x1
0198: ccmp	w10, #0x7, #0x0, eq
019c: b.ne	0xc41c <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
01a0: ldrb	w10, [x6, #0x10]
01a4: mov	w12, #0xa               ; =10
01a8: and	w10, w10, w12
01ac: cmp	w10, #0x2
01b0: b.ne	0xc41c <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
01b4: add	x10, x11, x9
01b8: ldr	x10, [x10, #0x38]
01bc: cbz	x10, 0xc41c <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
01c0: ldr	w10, [x10, #0x4]
01c4: cmp	w10, #0x1
01c8: b.ne	0xc41c <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
01cc: stp	x0, x1, [x21, #-0x10]
01d0: add	x8, x11, x9
01d4: add	x3, x8, #0x20
01d8: mov	x1, x6
01dc: mov	x2, #-0x1               ; =-1
01e0: b	0xc054 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143>
01e4: brk	#0x1
01e8: cmp	w12, #0x4
01ec: b.ne	0xc41c <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
01f0: ldr	w11, [x9, #0x18]
01f4: and	w10, w11, w8
01f8: add	x9, x9, #0x48
01fc: ldr	w10, [x9, w10, uxtw #2]
0200: cbz	w10, 0xc41c <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0204: add	x9, x9, x11, lsl #2
0208: add	x9, x9, #0x4
020c: sub	w10, w10, #0x1
0210: add	x12, x9, w10, uxtw #3
0214: ldp	w11, w12, [x12]
0218: cmp	w12, w8
021c: b.eq	0xc0a0 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143+0x4c>
0220: ands	w10, w11, #0x3ffffff
0224: b.ne	0xc080 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143+0x2c>
0228: b	0xc41c <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
022c: mov	w9, #-0x18000000        ; =-402653184
0230: and	w9, w11, w9
0234: mov	w11, #0x8000000         ; =134217728
0238: cmp	w9, w11
023c: b.ne	0xc41c <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0240: ldr	x8, [x6, #0x20]
0244: add	x8, x8, x10, lsl #4
0248: ldp	x4, x5, [x8]
024c: stp	x0, x1, [x8]
0250: tbz	x5, #0x3f, 0xc0dc <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143+0x88>
0254: ldur	w8, [x4, #-0x4]
0258: sub	w8, w8, #0x1
025c: stur	w8, [x4, #-0x4]
0260: cmp	w8, #0x0
0264: b.le	0xc120 <_qjs_bc_exit_qjs_bc_cached_put_field_22__1145+0x8>
0268: ldur	w8, [x6, #-0x4]
026c: sub	w8, w8, #0x1
0270: stur	w8, [x6, #-0x4]
0274: cmp	w8, #0x0
0278: b.le	0xc104 <_qjs_bc_exit_qjs_bc_cached_put_field_24__1144+0x14>
027c: sub	x21, x21, #0x20
0280: ldrb	w9, [x20], #0x1
0284: ldr	x9, [x22, w9, uxtw #3]
0288: br	x9
028c: brk	#0x1
0290: stp	x0, x1, [x21, #-0x10]
0294: mov	x0, #0x0                ; =0
0298: mov	x1, #0x0                ; =0
029c: mov	x4, x6
02a0: mov	x5, #-0x1               ; =-1
02a4: b	0xc118 <_qjs_bc_exit_qjs_bc_cached_put_field_22__1145>
02a8: brk	#0x1
02ac: stp	x0, x1, [x21, #-0x10]
02b0: b	0xc124 <_qjs_bc_exit_qjs_bc_cached_put_field_21__1146>
02b4: brk	#0x1
02b8: ldr	x8, [x6, #0x20]
02bc: add	x9, x11, x9
02c0: ldr	w9, [x9, #0x2c]
02c4: add	x8, x8, x9, lsl #4
02c8: ldp	x4, x5, [x8]
02cc: stp	x0, x1, [x8]
02d0: tbz	x5, #0x3f, 0xc15c <_qjs_bc_exit_qjs_bc_cached_put_field_21__1146+0x38>
02d4: ldur	w8, [x4, #-0x4]
02d8: sub	w8, w8, #0x1
02dc: stur	w8, [x4, #-0x4]
02e0: cmp	w8, #0x0
02e4: b.le	0xc1a0 <_qjs_bc_exit_qjs_bc_cached_put_field_17__1148+0x8>
02e8: ldur	w8, [x6, #-0x4]
02ec: sub	w8, w8, #0x1
02f0: stur	w8, [x6, #-0x4]
02f4: cmp	w8, #0x0
02f8: b.le	0xc184 <_qjs_bc_exit_qjs_bc_cached_put_field_19__1147+0x14>
02fc: sub	x21, x21, #0x20
0300: ldrb	w9, [x20], #0x1
0304: ldr	x9, [x22, w9, uxtw #3]
0308: br	x9
030c: brk	#0x1
0310: stp	x0, x1, [x21, #-0x10]
0314: mov	x0, #0x0                ; =0
0318: mov	x1, #0x0                ; =0
031c: mov	x4, x6
0320: mov	x5, #-0x1               ; =-1
0324: b	0xc198 <_qjs_bc_exit_qjs_bc_cached_put_field_17__1148>
0328: brk	#0x1
032c: stp	x0, x1, [x21, #-0x10]
0330: b	0xc1a4 <_qjs_bc_exit_qjs_bc_cached_put_field_16__1149>
0334: brk	#0x1
0338: ldr	x8, [x6, #0x20]
033c: ldr	w9, [x11, #0x34]
0340: add	x9, x8, x9, lsl #4
0344: ldp	x4, x5, [x9]
0348: stp	x0, x1, [x9]
034c: mov	x8, x1
0350: tbz	x5, #0x3f, 0xc1dc <_qjs_bc_exit_qjs_bc_cached_put_field_16__1149+0x38>
0354: ldur	w9, [x4, #-0x4]
0358: sub	w9, w9, #0x1
035c: stur	w9, [x4, #-0x4]
0360: cmp	w9, #0x0
0364: b.le	0xc2e4 <_qjs_bc_exit_qjs_bc_cached_put_field_7__1154+0x8>
0368: ldur	w9, [x6, #-0x4]
036c: sub	w9, w9, #0x1
0370: stur	w9, [x6, #-0x4]
0374: cmp	w9, #0x0
0378: b.le	0xc2f0 <_qjs_bc_exit_qjs_bc_cached_put_field_1__1155+0x8>
037c: sub	x21, x21, #0x20
0380: ldrb	w9, [x20], #0x1
0384: ldr	x9, [x22, w9, uxtw #3]
0388: br	x9
038c: brk	#0x1
0390: ldrb	w9, [x11, #0x3a]
0394: cmp	w12, #0x1
0398: ccmp	w9, #0x7, #0x0, eq
039c: b.ne	0xc41c <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
03a0: ldrb	w9, [x6, #0x10]
03a4: mov	w10, #0xa               ; =10
03a8: and	w9, w9, w10
03ac: cmp	w9, #0x2
03b0: b.ne	0xc41c <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
03b4: ldr	x9, [x11, #0x40]
03b8: cbz	x9, 0xc41c <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
03bc: ldr	w9, [x9, #0x4]
03c0: cmp	w9, #0x1
03c4: b.ne	0xc41c <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
03c8: stp	x0, x1, [x21, #-0x10]
03cc: mov	x1, x6
03d0: mov	x2, #-0x1               ; =-1
03d4: b	0xc248 <_qjs_bc_exit_qjs_bc_cached_put_field_5__1151>
03d8: brk	#0x1
03dc: mov	w15, #0x8010            ; =32784
03e0: ldrh	w15, [x12, x15]
03e4: cmp	w11, w15
03e8: b.ne	0xc30c <_qjs_bc_exit_qjs_bc_cached_put_field_2__1156+0x8>
03ec: cmp	w11, #0x1
03f0: mov	x1, x9
03f4: b.ne	0xc41c <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
03f8: mov	w9, #0x8012             ; =32786
03fc: ldrb	w9, [x12, x9]
0400: cmp	w9, #0x7
0404: b.ne	0xc41c <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0408: ldrb	w9, [x6, #0x10]
040c: mov	w10, #0xa               ; =10
0410: and	w9, w9, w10
0414: cmp	w9, #0x2
0418: b.ne	0xc41c <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
041c: mov	w9, #0x8018             ; =32792
0420: ldr	x9, [x12, x9]
0424: cbz	x9, 0xc41c <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0428: ldr	w9, [x9, #0x4]
042c: cmp	w9, #0x1
0430: b.ne	0xc41c <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0434: stp	x0, x1, [x21, #-0x10]
0438: mov	x1, x6
043c: mov	x2, #-0x1               ; =-1
0440: b	0xc2b4 <_qjs_bc_exit_qjs_bc_cached_put_field_10__1152>
0444: brk	#0x1
0448: stp	x0, x9, [x21, #-0x10]
044c: b	0xc2c0 <_qjs_bc_exit_qjs_bc_cached_put_field_6__1153>
0450: brk	#0x1
0454: stp	x0, x9, [x21, #-0x10]
0458: mov	x0, #0x0                ; =0
045c: mov	x1, #0x0                ; =0
0460: mov	x4, x6
0464: mov	x5, #-0x1               ; =-1
0468: b	0xc2dc <_qjs_bc_exit_qjs_bc_cached_put_field_7__1154>
046c: brk	#0x1
0470: stp	x0, x8, [x21, #-0x10]
0474: b	0xc2e8 <_qjs_bc_exit_qjs_bc_cached_put_field_1__1155>
0478: brk	#0x1
047c: stp	x0, x8, [x21, #-0x10]
0480: mov	x0, #0x0                ; =0
0484: mov	x1, #0x0                ; =0
0488: mov	x4, x6
048c: mov	x5, #-0x1               ; =-1
0490: b	0xc304 <_qjs_bc_exit_qjs_bc_cached_put_field_2__1156>
0494: brk	#0x1
0498: lsl	w12, w8, #3
049c: eor	w12, w12, w14, lsr #10
04a0: eor	w12, w12, w14
04a4: ubfiz	w12, w12, #5, #9
04a8: add	x12, x13, x12
04ac: add	x3, x12, #0x14, lsl #12 ; =0x14000
04b0: ldr	x13, [x3]
04b4: cmp	x10, x13
04b8: mov	x1, x9
04bc: b.ne	0xc41c <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
04c0: add	x10, x12, #0x14, lsl #12 ; =0x14000
04c4: ldr	w10, [x10, #0x8]
04c8: cmp	w10, w8
04cc: b.ne	0xc41c <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
04d0: orr	w10, w11, #0x10000
04d4: add	x13, x12, #0x14, lsl #12 ; =0x14000
04d8: ldr	w13, [x13, #0x14]
04dc: cmp	w13, w10
04e0: b.ne	0xc3b0 <_qjs_bc_exit_qjs_bc_cached_put_field_14__1157+0x14>
04e4: add	x8, x12, #0x14, lsl #12 ; =0x14000
04e8: ldr	w8, [x8, #0xc]
04ec: ldr	x10, [x6, #0x20]
04f0: add	x8, x10, x8, lsl #4
04f4: ldp	x4, x5, [x8]
04f8: stp	x0, x9, [x8]
04fc: tbz	x5, #0x3f, 0xc388 <_qjs_bc_exit_qjs_bc_cached_put_field_2__1156+0x84>
0500: ldur	w8, [x4, #-0x4]
0504: sub	w8, w8, #0x1
0508: stur	w8, [x4, #-0x4]
050c: cmp	w8, #0x0
0510: b.le	0xc43c <_qjs_bc_exit_qjs_bc_cached_put_field_0__1159+0x8>
0514: ldur	w8, [x6, #-0x4]
0518: sub	w8, w8, #0x1
051c: stur	w8, [x6, #-0x4]
0520: cmp	w8, #0x0
0524: b.le	0xc448 <_qjs_bc_exit_qjs_bc_cached_put_field_11__1160+0x8>
0528: sub	x21, x21, #0x20
052c: ldrb	w9, [x20], #0x1
0530: ldr	x9, [x22, w9, uxtw #3]
0534: br	x9
0538: brk	#0x1
053c: add	x10, x12, #0x14, lsl #12 ; =0x14000
0540: ldrh	w10, [x10, #0x10]
0544: cmp	w11, w10
0548: mov	x1, x9
054c: b.ne	0xc41c <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0550: cmp	w11, #0x1
0554: b.ne	0xc41c <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0558: add	x9, x12, #0x14, lsl #12 ; =0x14000
055c: ldrb	w9, [x9, #0x12]
0560: cmp	w9, #0x7
0564: b.ne	0xc41c <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0568: ldrb	w9, [x6, #0x10]
056c: mov	w10, #0xa               ; =10
0570: and	w9, w9, w10
0574: cmp	w9, #0x2
0578: b.ne	0xc41c <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
057c: add	x9, x12, #0x10, lsl #12 ; =0x10000
0580: ldr	x9, [x9, #0x4018]
0584: cbz	x9, 0xc41c <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0588: ldr	w9, [x9, #0x4]
058c: cmp	w9, #0x1
0590: b.ne	0xc41c <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
0594: stp	x0, x1, [x21, #-0x10]
0598: mov	x1, x6
059c: mov	x2, #-0x1               ; =-1
05a0: b	0xc414 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158>
05a4: brk	#0x1
05a8: stp	x0, x1, [x21, #-0x10]
05ac: mov	w3, w8
05b0: mov	x5, x1
05b4: mov	x1, x6
05b8: mov	x4, x0
05bc: mov	x7, x2
05c0: b	0xc434 <_qjs_bc_exit_qjs_bc_cached_put_field_0__1159>
05c4: brk	#0x1
05c8: stp	x0, x9, [x21, #-0x10]
05cc: b	0xc440 <_qjs_bc_exit_qjs_bc_cached_put_field_11__1160>
05d0: brk	#0x1
05d4: stp	x0, x9, [x21, #-0x10]
05d8: mov	x0, #0x0                ; =0
05dc: mov	x1, #0x0                ; =0
05e0: mov	x4, x6
05e4: mov	x5, #-0x1               ; =-1
05e8: b	0xc45c <_qjs_bc_exit_qjs_bc_cached_put_field_12__1161>
05ec: brk	#0x1
