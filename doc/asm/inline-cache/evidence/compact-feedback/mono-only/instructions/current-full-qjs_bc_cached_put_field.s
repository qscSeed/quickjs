0000: ldp	x6, x2, [x21, #-0x20]
0004: ldr	w8, [x20], #0x4
0008: ldr	w11, [x20], #0x4
000c: cmn	x2, #0x1
0010: b.ne	0xc828 <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
0014: ldr	x10, [x6, #0x18]
0018: ldr	x9, [x10, #0x38]
001c: cbz	x9, 0xc3ec <_qjs_bc_exit_qjs_bc_cached_put_field_24__1156+0x10>
0020: ldur	x12, [x27, #-0x8]
0024: cbz	x12, 0xc828 <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
0028: ldr	w13, [x12]
002c: cmp	w11, w13
0030: b.hs	0xc3ec <_qjs_bc_exit_qjs_bc_cached_put_field_24__1156+0x10>
0034: mov	w11, w11
0038: add	x12, x12, x11, lsl #5
003c: ldp	x13, x11, [x12, #0x18]
0040: cmp	x9, x13
0044: b.ne	0xc22c <_qjs_bc_cached_put_field+0x5c>
0048: ldrh	w13, [x6, #0x12]
004c: mov	w14, #0x20000           ; =131072
0050: orr	w13, w14, w13, lsl #1
0054: cmp	w13, w11
0058: b.eq	0xc534 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1162+0x8>
005c: tbz	w11, #0x0, 0xc260 <_qjs_bc_cached_put_field+0x90>
0060: and	x3, x11, #0xfffffffffffffffe
0064: ldr	x13, [x3]
0068: cmp	x9, x13
006c: b.ne	0xc260 <_qjs_bc_cached_put_field+0x90>
0070: ldrh	w13, [x6, #0x12]
0074: orr	w14, w13, #0x10000
0078: ldr	w15, [x3, #0x14]
007c: cmp	w15, w14
0080: b.eq	0xc58c <_qjs_bc_exit_qjs_bc_cached_put_field_4__1163+0x14>
0084: ldrh	w14, [x3, #0x10]
0088: cmp	w13, w14
008c: b.eq	0xc5e4 <_qjs_bc_exit_qjs_bc_cached_put_field_8__1164+0x14>
0090: ldrb	w13, [x12, #0x32]
0094: cmp	w13, #0x2
0098: b.eq	0xc328 <_qjs_bc_exit_qjs_bc_cached_put_field_13__1155+0x14>
009c: cmp	w13, #0x3
00a0: b.ne	0xc3e4 <_qjs_bc_exit_qjs_bc_cached_put_field_24__1156+0x8>
00a4: ldr	x13, [x24, #0x5a8]
00a8: cbz	x13, 0xc3ec <_qjs_bc_exit_qjs_bc_cached_put_field_24__1156+0x10>
00ac: mov	x10, x1
00b0: ldrh	w11, [x6, #0x12]
00b4: lsr	x12, x9, #32
00b8: eor	w12, w12, w9
00bc: eor	w12, w12, w11, lsl #5
00c0: eor	w14, w12, w8
00c4: ubfiz	w12, w14, #5, #10
00c8: add	x12, x13, x12
00cc: add	x3, x12, #0x8, lsl #12  ; =0x8000
00d0: ldr	x15, [x3]
00d4: cmp	x9, x15
00d8: b.ne	0xc718 <_qjs_bc_exit_qjs_bc_cached_put_field_6__1172+0x8>
00dc: mov	w15, #0x8008            ; =32776
00e0: ldr	w15, [x12, x15]
00e4: cmp	w15, w8
00e8: b.ne	0xc718 <_qjs_bc_exit_qjs_bc_cached_put_field_6__1172+0x8>
00ec: orr	w15, w11, #0x10000
00f0: mov	w16, #0x8014            ; =32788
00f4: ldr	w16, [x12, x16]
00f8: cmp	w16, w15
00fc: b.ne	0xc634 <_qjs_bc_exit_qjs_bc_cached_put_field_9__1165+0x8>
0100: mov	w8, #0x800c             ; =32780
0104: ldr	w8, [x12, x8]
0108: ldr	x9, [x6, #0x20]
010c: add	x8, x9, x8, lsl #4
0110: ldp	x4, x5, [x8]
0114: stp	x0, x10, [x8]
0118: tbz	x5, #0x3f, 0xc300 <_qjs_bc_cached_put_field+0x130>
011c: ldur	w8, [x4, #-0x4]
0120: sub	w8, w8, #0x1
0124: stur	w8, [x4, #-0x4]
0128: cmp	w8, #0x0
012c: b.le	0xc6a0 <_qjs_bc_exit_qjs_bc_cached_put_field_14__1166+0x8>
0130: ldur	w8, [x6, #-0x4]
0134: sub	w8, w8, #0x1
0138: stur	w8, [x6, #-0x4]
013c: cmp	w8, #0x0
0140: b.le	0xc6ac <_qjs_bc_exit_qjs_bc_cached_put_field_10__1167+0x8>
0144: sub	x21, x21, #0x20
0148: ldrb	w9, [x20], #0x1
014c: ldr	x9, [x22, w9, uxtw #3]
0150: br	x9
0154: brk	#0x1
0158: tbz	w11, #0x0, 0xc828 <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
015c: ldrb	w12, [x12, #0x33]
0160: cmp	x12, #0x2
0164: b.lo	0xc828 <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
0168: mov	x10, #0x0               ; =0
016c: and	x11, x11, #0xfffffffffffffffe
0170: lsl	x12, x12, #5
0174: sub	x12, x12, #0x20
0178: b	0xc358 <_qjs_bc_exit_qjs_bc_cached_put_field_13__1155+0x44>
017c: add	x10, x10, #0x20
0180: cmp	x12, x10
0184: b.eq	0xc828 <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
0188: add	x14, x11, x10
018c: ldr	x13, [x14, #0x20]
0190: cmp	x9, x13
0194: b.ne	0xc34c <_qjs_bc_exit_qjs_bc_cached_put_field_13__1155+0x38>
0198: ldrh	w13, [x6, #0x12]
019c: orr	w15, w13, #0x10000
01a0: ldr	w14, [x14, #0x34]
01a4: cmp	w14, w15
01a8: b.eq	0xc4b4 <_qjs_bc_exit_qjs_bc_cached_put_field_25__1159+0x8>
01ac: add	x14, x11, x10
01b0: ldrh	w15, [x14, #0x30]
01b4: cmp	w13, w15
01b8: b.ne	0xc34c <_qjs_bc_exit_qjs_bc_cached_put_field_13__1155+0x38>
01bc: ldrb	w9, [x14, #0x32]
01c0: cmp	w13, #0x1
01c4: ccmp	w9, #0x7, #0x0, eq
01c8: b.ne	0xc828 <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
01cc: ldrb	w9, [x6, #0x10]
01d0: mov	w12, #0xa               ; =10
01d4: and	w9, w9, w12
01d8: cmp	w9, #0x2
01dc: b.ne	0xc828 <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
01e0: add	x9, x11, x10
01e4: ldr	x9, [x9, #0x38]
01e8: cbz	x9, 0xc828 <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
01ec: ldr	w9, [x9, #0x4]
01f0: cmp	w9, #0x1
01f4: b.ne	0xc828 <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
01f8: stp	x0, x1, [x21, #-0x10]
01fc: add	x8, x11, x10
0200: add	x3, x8, #0x20
0204: mov	x1, x6
0208: mov	x2, #-0x1               ; =-1
020c: b	0xc3dc <_qjs_bc_exit_qjs_bc_cached_put_field_24__1156>
0210: brk	#0x1
0214: cmp	w13, #0x4
0218: b.ne	0xc828 <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
021c: ldr	w9, [x10, #0x18]
0220: and	w12, w9, w8
0224: add	x11, x10, #0x48
0228: ldr	w10, [x11, w12, uxtw #2]
022c: cbz	w10, 0xc828 <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
0230: add	x9, x11, x9, lsl #2
0234: add	x9, x9, #0x4
0238: sub	w10, w10, #0x1
023c: add	x12, x9, w10, uxtw #3
0240: ldp	w11, w12, [x12]
0244: cmp	w12, w8
0248: b.eq	0xc428 <_qjs_bc_exit_qjs_bc_cached_put_field_24__1156+0x4c>
024c: ands	w10, w11, #0x3ffffff
0250: b.ne	0xc408 <_qjs_bc_exit_qjs_bc_cached_put_field_24__1156+0x2c>
0254: b	0xc828 <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
0258: mov	w9, #-0x18000000        ; =-402653184
025c: and	w9, w11, w9
0260: mov	w11, #0x8000000         ; =134217728
0264: cmp	w9, w11
0268: b.ne	0xc828 <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
026c: ldr	x8, [x6, #0x20]
0270: add	x8, x8, x10, lsl #4
0274: ldp	x4, x5, [x8]
0278: stp	x0, x1, [x8]
027c: tbz	x5, #0x3f, 0xc464 <_qjs_bc_exit_qjs_bc_cached_put_field_24__1156+0x88>
0280: ldur	w8, [x4, #-0x4]
0284: sub	w8, w8, #0x1
0288: stur	w8, [x4, #-0x4]
028c: cmp	w8, #0x0
0290: b.le	0xc4a8 <_qjs_bc_exit_qjs_bc_cached_put_field_26__1158+0x8>
0294: ldur	w8, [x6, #-0x4]
0298: sub	w8, w8, #0x1
029c: stur	w8, [x6, #-0x4]
02a0: cmp	w8, #0x0
02a4: b.le	0xc48c <_qjs_bc_exit_qjs_bc_cached_put_field_28__1157+0x14>
02a8: sub	x21, x21, #0x20
02ac: ldrb	w9, [x20], #0x1
02b0: ldr	x9, [x22, w9, uxtw #3]
02b4: br	x9
02b8: brk	#0x1
02bc: stp	x0, x1, [x21, #-0x10]
02c0: mov	x0, #0x0                ; =0
02c4: mov	x1, #0x0                ; =0
02c8: mov	x4, x6
02cc: mov	x5, #-0x1               ; =-1
02d0: b	0xc4a0 <_qjs_bc_exit_qjs_bc_cached_put_field_26__1158>
02d4: brk	#0x1
02d8: stp	x0, x1, [x21, #-0x10]
02dc: b	0xc4ac <_qjs_bc_exit_qjs_bc_cached_put_field_25__1159>
02e0: brk	#0x1
02e4: ldr	x8, [x6, #0x20]
02e8: add	x9, x11, x10
02ec: ldr	w9, [x9, #0x2c]
02f0: add	x8, x8, x9, lsl #4
02f4: ldp	x4, x5, [x8]
02f8: stp	x0, x1, [x8]
02fc: tbz	x5, #0x3f, 0xc4e4 <_qjs_bc_exit_qjs_bc_cached_put_field_25__1159+0x38>
0300: ldur	w8, [x4, #-0x4]
0304: sub	w8, w8, #0x1
0308: stur	w8, [x4, #-0x4]
030c: cmp	w8, #0x0
0310: b.le	0xc528 <_qjs_bc_exit_qjs_bc_cached_put_field_21__1161+0x8>
0314: ldur	w8, [x6, #-0x4]
0318: sub	w8, w8, #0x1
031c: stur	w8, [x6, #-0x4]
0320: cmp	w8, #0x0
0324: b.le	0xc50c <_qjs_bc_exit_qjs_bc_cached_put_field_23__1160+0x14>
0328: sub	x21, x21, #0x20
032c: ldrb	w9, [x20], #0x1
0330: ldr	x9, [x22, w9, uxtw #3]
0334: br	x9
0338: brk	#0x1
033c: stp	x0, x1, [x21, #-0x10]
0340: mov	x0, #0x0                ; =0
0344: mov	x1, #0x0                ; =0
0348: mov	x4, x6
034c: mov	x5, #-0x1               ; =-1
0350: b	0xc520 <_qjs_bc_exit_qjs_bc_cached_put_field_21__1161>
0354: brk	#0x1
0358: stp	x0, x1, [x21, #-0x10]
035c: b	0xc52c <_qjs_bc_exit_qjs_bc_cached_put_field_20__1162>
0360: brk	#0x1
0364: ldr	x8, [x6, #0x20]
0368: lsr	x9, x11, #32
036c: add	x9, x8, x9, lsl #4
0370: ldp	x4, x5, [x9]
0374: stp	x0, x1, [x9]
0378: mov	x8, x1
037c: tbz	x5, #0x3f, 0xc564 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1162+0x38>
0380: ldur	w9, [x4, #-0x4]
0384: sub	w9, w9, #0x1
0388: stur	w9, [x4, #-0x4]
038c: cmp	w9, #0x0
0390: b.le	0xc6c8 <_qjs_bc_exit_qjs_bc_cached_put_field_11__1168+0x8>
0394: ldur	w9, [x6, #-0x4]
0398: sub	w9, w9, #0x1
039c: stur	w9, [x6, #-0x4]
03a0: cmp	w9, #0x0
03a4: b.le	0xc6d4 <_qjs_bc_exit_qjs_bc_cached_put_field_1__1169+0x8>
03a8: sub	x21, x21, #0x20
03ac: ldrb	w9, [x20], #0x1
03b0: ldr	x9, [x22, w9, uxtw #3]
03b4: br	x9
03b8: brk	#0x1
03bc: ldr	x8, [x6, #0x20]
03c0: ldr	w9, [x3, #0xc]
03c4: add	x9, x8, x9, lsl #4
03c8: ldp	x4, x5, [x9]
03cc: stp	x0, x1, [x9]
03d0: mov	x8, x1
03d4: tbz	x5, #0x3f, 0xc5bc <_qjs_bc_exit_qjs_bc_cached_put_field_4__1163+0x44>
03d8: ldur	w9, [x4, #-0x4]
03dc: sub	w9, w9, #0x1
03e0: stur	w9, [x4, #-0x4]
03e4: cmp	w9, #0x0
03e8: b.le	0xc6f0 <_qjs_bc_exit_qjs_bc_cached_put_field_2__1170+0x8>
03ec: ldur	w9, [x6, #-0x4]
03f0: sub	w9, w9, #0x1
03f4: stur	w9, [x6, #-0x4]
03f8: cmp	w9, #0x0
03fc: b.le	0xc6fc <_qjs_bc_exit_qjs_bc_cached_put_field_5__1171+0x8>
0400: sub	x21, x21, #0x20
0404: ldrb	w9, [x20], #0x1
0408: ldr	x9, [x22, w9, uxtw #3]
040c: br	x9
0410: brk	#0x1
0414: cmp	w13, #0x1
0418: b.ne	0xc828 <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
041c: ldrb	w9, [x3, #0x12]
0420: cmp	w9, #0x7
0424: b.ne	0xc828 <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
0428: ldrb	w9, [x6, #0x10]
042c: mov	w10, #0xa               ; =10
0430: and	w9, w9, w10
0434: cmp	w9, #0x2
0438: b.ne	0xc828 <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
043c: ldr	x9, [x3, #0x18]
0440: cbz	x9, 0xc828 <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
0444: ldr	w9, [x9, #0x4]
0448: cmp	w9, #0x1
044c: b.ne	0xc828 <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
0450: stp	x0, x1, [x21, #-0x10]
0454: mov	x1, x6
0458: mov	x2, #-0x1               ; =-1
045c: b	0xc62c <_qjs_bc_exit_qjs_bc_cached_put_field_9__1165>
0460: brk	#0x1
0464: mov	w15, #0x8010            ; =32784
0468: ldrh	w15, [x12, x15]
046c: cmp	w11, w15
0470: b.ne	0xc718 <_qjs_bc_exit_qjs_bc_cached_put_field_6__1172+0x8>
0474: cmp	w11, #0x1
0478: mov	x1, x10
047c: b.ne	0xc828 <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
0480: mov	w9, #0x8012             ; =32786
0484: ldrb	w9, [x12, x9]
0488: cmp	w9, #0x7
048c: b.ne	0xc828 <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
0490: ldrb	w9, [x6, #0x10]
0494: mov	w10, #0xa               ; =10
0498: and	w9, w9, w10
049c: cmp	w9, #0x2
04a0: b.ne	0xc828 <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
04a4: mov	w9, #0x8018             ; =32792
04a8: ldr	x9, [x12, x9]
04ac: cbz	x9, 0xc828 <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
04b0: ldr	w9, [x9, #0x4]
04b4: cmp	w9, #0x1
04b8: b.ne	0xc828 <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
04bc: stp	x0, x1, [x21, #-0x10]
04c0: mov	x1, x6
04c4: mov	x2, #-0x1               ; =-1
04c8: b	0xc698 <_qjs_bc_exit_qjs_bc_cached_put_field_14__1166>
04cc: brk	#0x1
04d0: stp	x0, x10, [x21, #-0x10]
04d4: b	0xc6a4 <_qjs_bc_exit_qjs_bc_cached_put_field_10__1167>
04d8: brk	#0x1
04dc: stp	x0, x10, [x21, #-0x10]
04e0: mov	x0, #0x0                ; =0
04e4: mov	x1, #0x0                ; =0
04e8: mov	x4, x6
04ec: mov	x5, #-0x1               ; =-1
04f0: b	0xc6c0 <_qjs_bc_exit_qjs_bc_cached_put_field_11__1168>
04f4: brk	#0x1
04f8: stp	x0, x8, [x21, #-0x10]
04fc: b	0xc6cc <_qjs_bc_exit_qjs_bc_cached_put_field_1__1169>
0500: brk	#0x1
0504: stp	x0, x8, [x21, #-0x10]
0508: mov	x0, #0x0                ; =0
050c: mov	x1, #0x0                ; =0
0510: mov	x4, x6
0514: mov	x5, #-0x1               ; =-1
0518: b	0xc6e8 <_qjs_bc_exit_qjs_bc_cached_put_field_2__1170>
051c: brk	#0x1
0520: stp	x0, x8, [x21, #-0x10]
0524: b	0xc6f4 <_qjs_bc_exit_qjs_bc_cached_put_field_5__1171>
0528: brk	#0x1
052c: stp	x0, x8, [x21, #-0x10]
0530: mov	x0, #0x0                ; =0
0534: mov	x1, #0x0                ; =0
0538: mov	x4, x6
053c: mov	x5, #-0x1               ; =-1
0540: b	0xc710 <_qjs_bc_exit_qjs_bc_cached_put_field_6__1172>
0544: brk	#0x1
0548: lsl	w12, w8, #3
054c: eor	w12, w12, w14, lsr #10
0550: eor	w12, w12, w14
0554: ubfiz	w12, w12, #5, #9
0558: add	x12, x13, x12
055c: add	x3, x12, #0x14, lsl #12 ; =0x14000
0560: ldr	x13, [x3]
0564: cmp	x9, x13
0568: mov	x1, x10
056c: b.ne	0xc828 <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
0570: add	x9, x12, #0x14, lsl #12 ; =0x14000
0574: ldr	w9, [x9, #0x8]
0578: cmp	w9, w8
057c: b.ne	0xc828 <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
0580: orr	w9, w11, #0x10000
0584: add	x13, x12, #0x14, lsl #12 ; =0x14000
0588: ldr	w13, [x13, #0x14]
058c: cmp	w13, w9
0590: b.ne	0xc7bc <_qjs_bc_exit_qjs_bc_cached_put_field_18__1173+0x14>
0594: add	x8, x12, #0x14, lsl #12 ; =0x14000
0598: ldr	w8, [x8, #0xc]
059c: ldr	x9, [x6, #0x20]
05a0: add	x8, x9, x8, lsl #4
05a4: ldp	x4, x5, [x8]
05a8: stp	x0, x10, [x8]
05ac: tbz	x5, #0x3f, 0xc794 <_qjs_bc_exit_qjs_bc_cached_put_field_6__1172+0x84>
05b0: ldur	w8, [x4, #-0x4]
05b4: sub	w8, w8, #0x1
05b8: stur	w8, [x4, #-0x4]
05bc: cmp	w8, #0x0
05c0: b.le	0xc848 <_qjs_bc_exit_qjs_bc_cached_put_field_0__1175+0x8>
05c4: ldur	w8, [x6, #-0x4]
05c8: sub	w8, w8, #0x1
05cc: stur	w8, [x6, #-0x4]
05d0: cmp	w8, #0x0
05d4: b.le	0xc854 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1176+0x8>
05d8: sub	x21, x21, #0x20
05dc: ldrb	w9, [x20], #0x1
05e0: ldr	x9, [x22, w9, uxtw #3]
05e4: br	x9
05e8: brk	#0x1
05ec: add	x9, x12, #0x14, lsl #12 ; =0x14000
05f0: ldrh	w9, [x9, #0x10]
05f4: cmp	w11, w9
05f8: mov	x1, x10
05fc: b.ne	0xc828 <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
0600: cmp	w11, #0x1
0604: b.ne	0xc828 <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
0608: add	x9, x12, #0x14, lsl #12 ; =0x14000
060c: ldrb	w9, [x9, #0x12]
0610: cmp	w9, #0x7
0614: b.ne	0xc828 <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
0618: ldrb	w9, [x6, #0x10]
061c: mov	w10, #0xa               ; =10
0620: and	w9, w9, w10
0624: cmp	w9, #0x2
0628: b.ne	0xc828 <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
062c: add	x9, x12, #0x10, lsl #12 ; =0x10000
0630: ldr	x9, [x9, #0x4018]
0634: cbz	x9, 0xc828 <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
0638: ldr	w9, [x9, #0x4]
063c: cmp	w9, #0x1
0640: b.ne	0xc828 <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
0644: stp	x0, x1, [x21, #-0x10]
0648: mov	x1, x6
064c: mov	x2, #-0x1               ; =-1
0650: b	0xc820 <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174>
0654: brk	#0x1
0658: stp	x0, x1, [x21, #-0x10]
065c: mov	w3, w8
0660: mov	x5, x1
0664: mov	x1, x6
0668: mov	x4, x0
066c: mov	x7, x2
0670: b	0xc840 <_qjs_bc_exit_qjs_bc_cached_put_field_0__1175>
0674: brk	#0x1
0678: stp	x0, x10, [x21, #-0x10]
067c: b	0xc84c <_qjs_bc_exit_qjs_bc_cached_put_field_15__1176>
0680: brk	#0x1
0684: stp	x0, x10, [x21, #-0x10]
0688: mov	x0, #0x0                ; =0
068c: mov	x1, #0x0                ; =0
0690: mov	x4, x6
0694: mov	x5, #-0x1               ; =-1
0698: b	0xc868 <_qjs_bc_exit_qjs_bc_cached_put_field_16__1177>
069c: brk	#0x1
