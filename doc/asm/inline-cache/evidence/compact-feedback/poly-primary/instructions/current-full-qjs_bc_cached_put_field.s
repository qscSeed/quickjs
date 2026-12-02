0000: ldp	x6, x2, [x21, #-0x20]
0004: ldr	w8, [x20], #0x4
0008: ldr	w11, [x20], #0x4
000c: cmn	x2, #0x1
0010: b.ne	0xc7fc <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
0014: ldr	x10, [x6, #0x18]
0018: ldr	x9, [x10, #0x38]
001c: cbz	x9, 0xc3c0 <_qjs_bc_exit_qjs_bc_cached_put_field_24__1156+0x10>
0020: ldur	x12, [x27, #-0x8]
0024: cbz	x12, 0xc7fc <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
0028: ldr	w13, [x12]
002c: cmp	w11, w13
0030: b.hs	0xc3c0 <_qjs_bc_exit_qjs_bc_cached_put_field_24__1156+0x10>
0034: mov	w11, w11
0038: add	x11, x12, x11, lsl #5
003c: ldp	x13, x12, [x11, #0x18]
0040: cmp	x9, x13
0044: b.ne	0xc204 <_qjs_bc_cached_put_field+0x5c>
0048: ldrh	w13, [x6, #0x12]
004c: mov	w14, #0x20000           ; =131072
0050: orr	w13, w14, w13, lsl #1
0054: cmp	w13, w12
0058: b.eq	0xc508 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1162+0x8>
005c: tbz	w12, #0x0, 0xc238 <_qjs_bc_cached_put_field+0x90>
0060: ldr	x3, [x11, #0x28]
0064: ldr	x12, [x3]
0068: cmp	x9, x12
006c: b.ne	0xc238 <_qjs_bc_cached_put_field+0x90>
0070: ldrh	w12, [x6, #0x12]
0074: orr	w13, w12, #0x10000
0078: ldr	w14, [x3, #0x14]
007c: cmp	w14, w13
0080: b.eq	0xc560 <_qjs_bc_exit_qjs_bc_cached_put_field_4__1163+0x14>
0084: ldrh	w13, [x3, #0x10]
0088: cmp	w12, w13
008c: b.eq	0xc5b8 <_qjs_bc_exit_qjs_bc_cached_put_field_8__1164+0x14>
0090: ldrb	w12, [x11, #0x36]
0094: cmp	w12, #0x2
0098: b.eq	0xc300 <_qjs_bc_exit_qjs_bc_cached_put_field_13__1155+0x14>
009c: cmp	w12, #0x3
00a0: b.ne	0xc3b8 <_qjs_bc_exit_qjs_bc_cached_put_field_24__1156+0x8>
00a4: ldr	x13, [x24, #0x5a8]
00a8: cbz	x13, 0xc3c0 <_qjs_bc_exit_qjs_bc_cached_put_field_24__1156+0x10>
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
00d8: b.ne	0xc6ec <_qjs_bc_exit_qjs_bc_cached_put_field_6__1172+0x8>
00dc: mov	w15, #0x8008            ; =32776
00e0: ldr	w15, [x12, x15]
00e4: cmp	w15, w8
00e8: b.ne	0xc6ec <_qjs_bc_exit_qjs_bc_cached_put_field_6__1172+0x8>
00ec: orr	w15, w11, #0x10000
00f0: mov	w16, #0x8014            ; =32788
00f4: ldr	w16, [x12, x16]
00f8: cmp	w16, w15
00fc: b.ne	0xc608 <_qjs_bc_exit_qjs_bc_cached_put_field_9__1165+0x8>
0100: mov	w8, #0x800c             ; =32780
0104: ldr	w8, [x12, x8]
0108: ldr	x9, [x6, #0x20]
010c: add	x8, x9, x8, lsl #4
0110: ldp	x4, x5, [x8]
0114: stp	x0, x10, [x8]
0118: tbz	x5, #0x3f, 0xc2d8 <_qjs_bc_cached_put_field+0x130>
011c: ldur	w8, [x4, #-0x4]
0120: sub	w8, w8, #0x1
0124: stur	w8, [x4, #-0x4]
0128: cmp	w8, #0x0
012c: b.le	0xc674 <_qjs_bc_exit_qjs_bc_cached_put_field_14__1166+0x8>
0130: ldur	w8, [x6, #-0x4]
0134: sub	w8, w8, #0x1
0138: stur	w8, [x6, #-0x4]
013c: cmp	w8, #0x0
0140: b.le	0xc680 <_qjs_bc_exit_qjs_bc_cached_put_field_10__1167+0x8>
0144: sub	x21, x21, #0x20
0148: ldrb	w9, [x20], #0x1
014c: ldr	x9, [x22, w9, uxtw #3]
0150: br	x9
0154: brk	#0x1
0158: ldrb	w12, [x11, #0x37]
015c: cmp	x12, #0x2
0160: b.lo	0xc7fc <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
0164: mov	x10, #0x0               ; =0
0168: ldr	x11, [x11, #0x28]
016c: lsl	x12, x12, #5
0170: sub	x12, x12, #0x20
0174: b	0xc32c <_qjs_bc_exit_qjs_bc_cached_put_field_13__1155+0x40>
0178: add	x10, x10, #0x20
017c: cmp	x12, x10
0180: b.eq	0xc7fc <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
0184: add	x14, x11, x10
0188: ldr	x13, [x14, #0x20]
018c: cmp	x9, x13
0190: b.ne	0xc320 <_qjs_bc_exit_qjs_bc_cached_put_field_13__1155+0x34>
0194: ldrh	w13, [x6, #0x12]
0198: orr	w15, w13, #0x10000
019c: ldr	w14, [x14, #0x34]
01a0: cmp	w14, w15
01a4: b.eq	0xc488 <_qjs_bc_exit_qjs_bc_cached_put_field_25__1159+0x8>
01a8: add	x14, x11, x10
01ac: ldrh	w15, [x14, #0x30]
01b0: cmp	w13, w15
01b4: b.ne	0xc320 <_qjs_bc_exit_qjs_bc_cached_put_field_13__1155+0x34>
01b8: ldrb	w9, [x14, #0x32]
01bc: cmp	w13, #0x1
01c0: ccmp	w9, #0x7, #0x0, eq
01c4: b.ne	0xc7fc <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
01c8: ldrb	w9, [x6, #0x10]
01cc: mov	w12, #0xa               ; =10
01d0: and	w9, w9, w12
01d4: cmp	w9, #0x2
01d8: b.ne	0xc7fc <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
01dc: add	x9, x11, x10
01e0: ldr	x9, [x9, #0x38]
01e4: cbz	x9, 0xc7fc <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
01e8: ldr	w9, [x9, #0x4]
01ec: cmp	w9, #0x1
01f0: b.ne	0xc7fc <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
01f4: stp	x0, x1, [x21, #-0x10]
01f8: add	x8, x11, x10
01fc: add	x3, x8, #0x20
0200: mov	x1, x6
0204: mov	x2, #-0x1               ; =-1
0208: b	0xc3b0 <_qjs_bc_exit_qjs_bc_cached_put_field_24__1156>
020c: brk	#0x1
0210: cmp	w12, #0x4
0214: b.ne	0xc7fc <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
0218: ldr	w9, [x10, #0x18]
021c: and	w12, w9, w8
0220: add	x11, x10, #0x48
0224: ldr	w10, [x11, w12, uxtw #2]
0228: cbz	w10, 0xc7fc <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
022c: add	x9, x11, x9, lsl #2
0230: add	x9, x9, #0x4
0234: sub	w10, w10, #0x1
0238: add	x12, x9, w10, uxtw #3
023c: ldp	w11, w12, [x12]
0240: cmp	w12, w8
0244: b.eq	0xc3fc <_qjs_bc_exit_qjs_bc_cached_put_field_24__1156+0x4c>
0248: ands	w10, w11, #0x3ffffff
024c: b.ne	0xc3dc <_qjs_bc_exit_qjs_bc_cached_put_field_24__1156+0x2c>
0250: b	0xc7fc <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
0254: mov	w9, #-0x18000000        ; =-402653184
0258: and	w9, w11, w9
025c: mov	w11, #0x8000000         ; =134217728
0260: cmp	w9, w11
0264: b.ne	0xc7fc <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
0268: ldr	x8, [x6, #0x20]
026c: add	x8, x8, x10, lsl #4
0270: ldp	x4, x5, [x8]
0274: stp	x0, x1, [x8]
0278: tbz	x5, #0x3f, 0xc438 <_qjs_bc_exit_qjs_bc_cached_put_field_24__1156+0x88>
027c: ldur	w8, [x4, #-0x4]
0280: sub	w8, w8, #0x1
0284: stur	w8, [x4, #-0x4]
0288: cmp	w8, #0x0
028c: b.le	0xc47c <_qjs_bc_exit_qjs_bc_cached_put_field_26__1158+0x8>
0290: ldur	w8, [x6, #-0x4]
0294: sub	w8, w8, #0x1
0298: stur	w8, [x6, #-0x4]
029c: cmp	w8, #0x0
02a0: b.le	0xc460 <_qjs_bc_exit_qjs_bc_cached_put_field_28__1157+0x14>
02a4: sub	x21, x21, #0x20
02a8: ldrb	w9, [x20], #0x1
02ac: ldr	x9, [x22, w9, uxtw #3]
02b0: br	x9
02b4: brk	#0x1
02b8: stp	x0, x1, [x21, #-0x10]
02bc: mov	x0, #0x0                ; =0
02c0: mov	x1, #0x0                ; =0
02c4: mov	x4, x6
02c8: mov	x5, #-0x1               ; =-1
02cc: b	0xc474 <_qjs_bc_exit_qjs_bc_cached_put_field_26__1158>
02d0: brk	#0x1
02d4: stp	x0, x1, [x21, #-0x10]
02d8: b	0xc480 <_qjs_bc_exit_qjs_bc_cached_put_field_25__1159>
02dc: brk	#0x1
02e0: ldr	x8, [x6, #0x20]
02e4: add	x9, x11, x10
02e8: ldr	w9, [x9, #0x2c]
02ec: add	x8, x8, x9, lsl #4
02f0: ldp	x4, x5, [x8]
02f4: stp	x0, x1, [x8]
02f8: tbz	x5, #0x3f, 0xc4b8 <_qjs_bc_exit_qjs_bc_cached_put_field_25__1159+0x38>
02fc: ldur	w8, [x4, #-0x4]
0300: sub	w8, w8, #0x1
0304: stur	w8, [x4, #-0x4]
0308: cmp	w8, #0x0
030c: b.le	0xc4fc <_qjs_bc_exit_qjs_bc_cached_put_field_21__1161+0x8>
0310: ldur	w8, [x6, #-0x4]
0314: sub	w8, w8, #0x1
0318: stur	w8, [x6, #-0x4]
031c: cmp	w8, #0x0
0320: b.le	0xc4e0 <_qjs_bc_exit_qjs_bc_cached_put_field_23__1160+0x14>
0324: sub	x21, x21, #0x20
0328: ldrb	w9, [x20], #0x1
032c: ldr	x9, [x22, w9, uxtw #3]
0330: br	x9
0334: brk	#0x1
0338: stp	x0, x1, [x21, #-0x10]
033c: mov	x0, #0x0                ; =0
0340: mov	x1, #0x0                ; =0
0344: mov	x4, x6
0348: mov	x5, #-0x1               ; =-1
034c: b	0xc4f4 <_qjs_bc_exit_qjs_bc_cached_put_field_21__1161>
0350: brk	#0x1
0354: stp	x0, x1, [x21, #-0x10]
0358: b	0xc500 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1162>
035c: brk	#0x1
0360: ldr	x8, [x6, #0x20]
0364: lsr	x9, x12, #32
0368: add	x9, x8, x9, lsl #4
036c: ldp	x4, x5, [x9]
0370: stp	x0, x1, [x9]
0374: mov	x8, x1
0378: tbz	x5, #0x3f, 0xc538 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1162+0x38>
037c: ldur	w9, [x4, #-0x4]
0380: sub	w9, w9, #0x1
0384: stur	w9, [x4, #-0x4]
0388: cmp	w9, #0x0
038c: b.le	0xc69c <_qjs_bc_exit_qjs_bc_cached_put_field_11__1168+0x8>
0390: ldur	w9, [x6, #-0x4]
0394: sub	w9, w9, #0x1
0398: stur	w9, [x6, #-0x4]
039c: cmp	w9, #0x0
03a0: b.le	0xc6a8 <_qjs_bc_exit_qjs_bc_cached_put_field_1__1169+0x8>
03a4: sub	x21, x21, #0x20
03a8: ldrb	w9, [x20], #0x1
03ac: ldr	x9, [x22, w9, uxtw #3]
03b0: br	x9
03b4: brk	#0x1
03b8: ldr	x8, [x6, #0x20]
03bc: ldr	w9, [x3, #0xc]
03c0: add	x9, x8, x9, lsl #4
03c4: ldp	x4, x5, [x9]
03c8: stp	x0, x1, [x9]
03cc: mov	x8, x1
03d0: tbz	x5, #0x3f, 0xc590 <_qjs_bc_exit_qjs_bc_cached_put_field_4__1163+0x44>
03d4: ldur	w9, [x4, #-0x4]
03d8: sub	w9, w9, #0x1
03dc: stur	w9, [x4, #-0x4]
03e0: cmp	w9, #0x0
03e4: b.le	0xc6c4 <_qjs_bc_exit_qjs_bc_cached_put_field_2__1170+0x8>
03e8: ldur	w9, [x6, #-0x4]
03ec: sub	w9, w9, #0x1
03f0: stur	w9, [x6, #-0x4]
03f4: cmp	w9, #0x0
03f8: b.le	0xc6d0 <_qjs_bc_exit_qjs_bc_cached_put_field_5__1171+0x8>
03fc: sub	x21, x21, #0x20
0400: ldrb	w9, [x20], #0x1
0404: ldr	x9, [x22, w9, uxtw #3]
0408: br	x9
040c: brk	#0x1
0410: cmp	w12, #0x1
0414: b.ne	0xc7fc <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
0418: ldrb	w9, [x3, #0x12]
041c: cmp	w9, #0x7
0420: b.ne	0xc7fc <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
0424: ldrb	w9, [x6, #0x10]
0428: mov	w10, #0xa               ; =10
042c: and	w9, w9, w10
0430: cmp	w9, #0x2
0434: b.ne	0xc7fc <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
0438: ldr	x9, [x3, #0x18]
043c: cbz	x9, 0xc7fc <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
0440: ldr	w9, [x9, #0x4]
0444: cmp	w9, #0x1
0448: b.ne	0xc7fc <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
044c: stp	x0, x1, [x21, #-0x10]
0450: mov	x1, x6
0454: mov	x2, #-0x1               ; =-1
0458: b	0xc600 <_qjs_bc_exit_qjs_bc_cached_put_field_9__1165>
045c: brk	#0x1
0460: mov	w15, #0x8010            ; =32784
0464: ldrh	w15, [x12, x15]
0468: cmp	w11, w15
046c: b.ne	0xc6ec <_qjs_bc_exit_qjs_bc_cached_put_field_6__1172+0x8>
0470: cmp	w11, #0x1
0474: mov	x1, x10
0478: b.ne	0xc7fc <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
047c: mov	w9, #0x8012             ; =32786
0480: ldrb	w9, [x12, x9]
0484: cmp	w9, #0x7
0488: b.ne	0xc7fc <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
048c: ldrb	w9, [x6, #0x10]
0490: mov	w10, #0xa               ; =10
0494: and	w9, w9, w10
0498: cmp	w9, #0x2
049c: b.ne	0xc7fc <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
04a0: mov	w9, #0x8018             ; =32792
04a4: ldr	x9, [x12, x9]
04a8: cbz	x9, 0xc7fc <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
04ac: ldr	w9, [x9, #0x4]
04b0: cmp	w9, #0x1
04b4: b.ne	0xc7fc <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
04b8: stp	x0, x1, [x21, #-0x10]
04bc: mov	x1, x6
04c0: mov	x2, #-0x1               ; =-1
04c4: b	0xc66c <_qjs_bc_exit_qjs_bc_cached_put_field_14__1166>
04c8: brk	#0x1
04cc: stp	x0, x10, [x21, #-0x10]
04d0: b	0xc678 <_qjs_bc_exit_qjs_bc_cached_put_field_10__1167>
04d4: brk	#0x1
04d8: stp	x0, x10, [x21, #-0x10]
04dc: mov	x0, #0x0                ; =0
04e0: mov	x1, #0x0                ; =0
04e4: mov	x4, x6
04e8: mov	x5, #-0x1               ; =-1
04ec: b	0xc694 <_qjs_bc_exit_qjs_bc_cached_put_field_11__1168>
04f0: brk	#0x1
04f4: stp	x0, x8, [x21, #-0x10]
04f8: b	0xc6a0 <_qjs_bc_exit_qjs_bc_cached_put_field_1__1169>
04fc: brk	#0x1
0500: stp	x0, x8, [x21, #-0x10]
0504: mov	x0, #0x0                ; =0
0508: mov	x1, #0x0                ; =0
050c: mov	x4, x6
0510: mov	x5, #-0x1               ; =-1
0514: b	0xc6bc <_qjs_bc_exit_qjs_bc_cached_put_field_2__1170>
0518: brk	#0x1
051c: stp	x0, x8, [x21, #-0x10]
0520: b	0xc6c8 <_qjs_bc_exit_qjs_bc_cached_put_field_5__1171>
0524: brk	#0x1
0528: stp	x0, x8, [x21, #-0x10]
052c: mov	x0, #0x0                ; =0
0530: mov	x1, #0x0                ; =0
0534: mov	x4, x6
0538: mov	x5, #-0x1               ; =-1
053c: b	0xc6e4 <_qjs_bc_exit_qjs_bc_cached_put_field_6__1172>
0540: brk	#0x1
0544: lsl	w12, w8, #3
0548: eor	w12, w12, w14, lsr #10
054c: eor	w12, w12, w14
0550: ubfiz	w12, w12, #5, #9
0554: add	x12, x13, x12
0558: add	x3, x12, #0x14, lsl #12 ; =0x14000
055c: ldr	x13, [x3]
0560: cmp	x9, x13
0564: mov	x1, x10
0568: b.ne	0xc7fc <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
056c: add	x9, x12, #0x14, lsl #12 ; =0x14000
0570: ldr	w9, [x9, #0x8]
0574: cmp	w9, w8
0578: b.ne	0xc7fc <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
057c: orr	w9, w11, #0x10000
0580: add	x13, x12, #0x14, lsl #12 ; =0x14000
0584: ldr	w13, [x13, #0x14]
0588: cmp	w13, w9
058c: b.ne	0xc790 <_qjs_bc_exit_qjs_bc_cached_put_field_18__1173+0x14>
0590: add	x8, x12, #0x14, lsl #12 ; =0x14000
0594: ldr	w8, [x8, #0xc]
0598: ldr	x9, [x6, #0x20]
059c: add	x8, x9, x8, lsl #4
05a0: ldp	x4, x5, [x8]
05a4: stp	x0, x10, [x8]
05a8: tbz	x5, #0x3f, 0xc768 <_qjs_bc_exit_qjs_bc_cached_put_field_6__1172+0x84>
05ac: ldur	w8, [x4, #-0x4]
05b0: sub	w8, w8, #0x1
05b4: stur	w8, [x4, #-0x4]
05b8: cmp	w8, #0x0
05bc: b.le	0xc81c <_qjs_bc_exit_qjs_bc_cached_put_field_0__1175+0x8>
05c0: ldur	w8, [x6, #-0x4]
05c4: sub	w8, w8, #0x1
05c8: stur	w8, [x6, #-0x4]
05cc: cmp	w8, #0x0
05d0: b.le	0xc828 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1176+0x8>
05d4: sub	x21, x21, #0x20
05d8: ldrb	w9, [x20], #0x1
05dc: ldr	x9, [x22, w9, uxtw #3]
05e0: br	x9
05e4: brk	#0x1
05e8: add	x9, x12, #0x14, lsl #12 ; =0x14000
05ec: ldrh	w9, [x9, #0x10]
05f0: cmp	w11, w9
05f4: mov	x1, x10
05f8: b.ne	0xc7fc <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
05fc: cmp	w11, #0x1
0600: b.ne	0xc7fc <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
0604: add	x9, x12, #0x14, lsl #12 ; =0x14000
0608: ldrb	w9, [x9, #0x12]
060c: cmp	w9, #0x7
0610: b.ne	0xc7fc <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
0614: ldrb	w9, [x6, #0x10]
0618: mov	w10, #0xa               ; =10
061c: and	w9, w9, w10
0620: cmp	w9, #0x2
0624: b.ne	0xc7fc <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
0628: add	x9, x12, #0x10, lsl #12 ; =0x10000
062c: ldr	x9, [x9, #0x4018]
0630: cbz	x9, 0xc7fc <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
0634: ldr	w9, [x9, #0x4]
0638: cmp	w9, #0x1
063c: b.ne	0xc7fc <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174+0x8>
0640: stp	x0, x1, [x21, #-0x10]
0644: mov	x1, x6
0648: mov	x2, #-0x1               ; =-1
064c: b	0xc7f4 <_qjs_bc_exit_qjs_bc_cached_put_field_19__1174>
0650: brk	#0x1
0654: stp	x0, x1, [x21, #-0x10]
0658: mov	w3, w8
065c: mov	x5, x1
0660: mov	x1, x6
0664: mov	x4, x0
0668: mov	x7, x2
066c: b	0xc814 <_qjs_bc_exit_qjs_bc_cached_put_field_0__1175>
0670: brk	#0x1
0674: stp	x0, x10, [x21, #-0x10]
0678: b	0xc820 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1176>
067c: brk	#0x1
0680: stp	x0, x10, [x21, #-0x10]
0684: mov	x0, #0x0                ; =0
0688: mov	x1, #0x0                ; =0
068c: mov	x4, x6
0690: mov	x5, #-0x1               ; =-1
0694: b	0xc83c <_qjs_bc_exit_qjs_bc_cached_put_field_16__1177>
0698: brk	#0x1
