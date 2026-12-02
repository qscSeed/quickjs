0000: ldp	x4, x5, [x21, #-0x10]
0004: ldr	w9, [x20], #0x4
0008: cmn	x5, #0x1
000c: b.ne	0x1f8c <_qjs_bc_exit_qjs_asm_handler_get_length_11__172+0x8>
0010: ldr	x8, [x4, #0x18]
0014: ldr	x8, [x8, #0x38]
0018: cbz	x8, 0x20d8 <_qjs_bc_exit_qjs_asm_handler_get_length_2__178+0x10>
001c: ldur	x10, [x27, #-0x8]
0020: cbz	x10, 0x219c <_qjs_bc_exit_qjs_asm_handler_get_length_10__183+0x8>
0024: ldr	w11, [x10]
0028: cmp	w9, w11
002c: b.hs	0x20d8 <_qjs_bc_exit_qjs_asm_handler_get_length_2__178+0x10>
0030: mov	w9, w9
0034: add	x9, x10, x9, lsl #6
0038: mov	x0, x9
003c: ldr	x10, [x0, #0x28]!
0040: cmp	x8, x10
0044: b.ne	0x1eb8 <_qjs_asm_handler_get_length+0x60>
0048: ldrh	w10, [x4, #0x12]
004c: ldr	w2, [x9, #0x3c]
0050: cmp	w2, w10
0054: b.eq	0x1fc8 <_qjs_bc_exit_qjs_asm_handler_get_length_15__173+0x10>
0058: cmp	w10, w2, uxth
005c: b.eq	0x2010 <_qjs_bc_exit_qjs_asm_handler_get_length_3__174+0x10>
0060: ldrb	w10, [x9, #0x22]
0064: cmp	w10, #0x2
0068: b.ne	0x201c <_qjs_bc_exit_qjs_asm_handler_get_length_4__175+0x8>
006c: ldrb	w10, [x9, #0x23]
0070: cmp	x10, #0x2
0074: b.lo	0x219c <_qjs_bc_exit_qjs_asm_handler_get_length_10__183+0x8>
0078: ldr	x11, [x9, #0x48]
007c: sub	x9, x10, #0x1
0080: add	x0, x11, #0x20
0084: add	x10, x11, #0x34
0088: b	0x1ef4 <_qjs_asm_handler_get_length+0x9c>
008c: add	x0, x0, #0x20
0090: add	x10, x10, #0x20
0094: subs	x9, x9, #0x1
0098: b.eq	0x219c <_qjs_bc_exit_qjs_asm_handler_get_length_10__183+0x8>
009c: ldur	x11, [x10, #-0x14]
00a0: cmp	x8, x11
00a4: b.ne	0x1ee4 <_qjs_asm_handler_get_length+0x8c>
00a8: ldrh	w11, [x4, #0x12]
00ac: ldr	w2, [x10]
00b0: cmp	w2, w11
00b4: b.eq	0x1f24 <_qjs_bc_exit_qjs_asm_handler_get_length_13__170+0x8>
00b8: cmp	w11, w2, uxth
00bc: b.ne	0x1ee4 <_qjs_asm_handler_get_length+0x8c>
00c0: mov	w1, #0x32               ; =50
00c4: b	0x1f1c <_qjs_bc_exit_qjs_asm_handler_get_length_13__170>
00c8: brk	#0x1
00cc: ldr	x8, [x4, #0x20]
00d0: ldur	w9, [x10, #-0x8]
00d4: add	x8, x8, x9, lsl #4
00d8: ldp	x0, x1, [x8]
00dc: tbnz	x1, #0x3f, 0x1f60 <_qjs_bc_exit_qjs_asm_handler_get_length_12__171+0x10>
00e0: ldur	w8, [x4, #-0x4]
00e4: sub	w8, w8, #0x1
00e8: stur	w8, [x4, #-0x4]
00ec: cmp	w8, #0x0
00f0: b.le	0x1f80 <_qjs_bc_exit_qjs_asm_handler_get_length_12__171+0x30>
00f4: stp	x0, x1, [x21, #-0x10]
00f8: ldrb	w23, [x20], #0x1
00fc: ldr	x9, [x22, w23, uxtw #3]
0100: br	x9
0104: brk	#0x1
0108: ldur	w8, [x0, #-0x4]
010c: add	w8, w8, #0x1
0110: stur	w8, [x0, #-0x4]
0114: ldur	w8, [x4, #-0x4]
0118: sub	w8, w8, #0x1
011c: stur	w8, [x4, #-0x4]
0120: cmp	w8, #0x0
0124: b.gt	0x1f4c <_qjs_bc_exit_qjs_asm_handler_get_length_13__170+0x30>
0128: mov	x5, #-0x1               ; =-1
012c: b	0x1f84 <_qjs_bc_exit_qjs_asm_handler_get_length_11__172>
0130: brk	#0x1
0134: add	x8, x5, #0x7
0138: cmp	x8, #0x2
013c: b.hs	0x20d8 <_qjs_bc_exit_qjs_asm_handler_get_length_2__178+0x10>
0140: ldr	w8, [x4]
0144: and	x0, x8, #0x7fffffff
0148: ldur	w8, [x4, #-0x4]
014c: sub	w8, w8, #0x1
0150: stur	w8, [x4, #-0x4]
0154: cmp	w8, #0x0
0158: b.le	0x20b8 <_qjs_bc_exit_qjs_asm_handler_get_length_6__176+0x10>
015c: stp	x0, xzr, [x21, #-0x10]
0160: ldrb	w23, [x20], #0x1
0164: ldr	x9, [x22, w23, uxtw #3]
0168: br	x9
016c: brk	#0x1
0170: ldr	x8, [x4, #0x20]
0174: ldr	w9, [x9, #0x34]
0178: add	x8, x8, x9, lsl #4
017c: ldp	x0, x1, [x8]
0180: tbz	x1, #0x3f, 0x1fe8 <_qjs_bc_exit_qjs_asm_handler_get_length_15__173+0x30>
0184: ldur	w8, [x0, #-0x4]
0188: add	w8, w8, #0x1
018c: stur	w8, [x0, #-0x4]
0190: ldur	w8, [x4, #-0x4]
0194: sub	w8, w8, #0x1
0198: stur	w8, [x4, #-0x4]
019c: cmp	w8, #0x0
01a0: b.le	0x20c4 <_qjs_bc_exit_qjs_asm_handler_get_length_14__177+0x8>
01a4: stp	x0, x1, [x21, #-0x10]
01a8: ldrb	w23, [x20], #0x1
01ac: ldr	x9, [x22, w23, uxtw #3]
01b0: br	x9
01b4: brk	#0x1
01b8: mov	w1, #0x32               ; =50
01bc: b	0x2014 <_qjs_bc_exit_qjs_asm_handler_get_length_4__175>
01c0: brk	#0x1
01c4: cmp	w10, #0x3
01c8: b.ne	0x20d0 <_qjs_bc_exit_qjs_asm_handler_get_length_2__178+0x8>
01cc: ldr	x10, [x24, #0x5a8]
01d0: cbz	x10, 0x20d8 <_qjs_bc_exit_qjs_asm_handler_get_length_2__178+0x10>
01d4: ldrh	w9, [x4, #0x12]
01d8: lsr	x11, x8, #32
01dc: eor	w11, w11, w8
01e0: eor	w11, w11, w9, lsl #5
01e4: mov	w12, #0x32              ; =50
01e8: eor	w12, w11, w12
01ec: ubfiz	x13, x12, #5, #10
01f0: add	x0, x10, x13
01f4: ldr	x13, [x0]
01f8: cmp	x8, x13
01fc: b.ne	0x2104 <_qjs_bc_exit_qjs_asm_handler_get_length_5__181+0x8>
0200: ldr	w13, [x0, #0x8]
0204: cmp	w13, #0x32
0208: b.ne	0x2104 <_qjs_bc_exit_qjs_asm_handler_get_length_5__181+0x8>
020c: ldr	w2, [x0, #0x14]
0210: cmp	w2, w9
0214: b.ne	0x20e4 <_qjs_bc_exit_qjs_asm_handler_get_length_0__179+0x8>
0218: ldr	x8, [x4, #0x20]
021c: ldr	w9, [x0, #0xc]
0220: add	x8, x8, x9, lsl #4
0224: ldp	x0, x1, [x8]
0228: tbz	x1, #0x3f, 0x2090 <_qjs_bc_exit_qjs_asm_handler_get_length_4__175+0x7c>
022c: ldur	w8, [x0, #-0x4]
0230: add	w8, w8, #0x1
0234: stur	w8, [x0, #-0x4]
0238: ldur	w8, [x4, #-0x4]
023c: sub	w8, w8, #0x1
0240: stur	w8, [x4, #-0x4]
0244: cmp	w8, #0x0
0248: b.le	0x20f8 <_qjs_bc_exit_qjs_asm_handler_get_length_7__180+0x8>
024c: stp	x0, x1, [x21, #-0x10]
0250: ldrb	w23, [x20], #0x1
0254: ldr	x9, [x22, w23, uxtw #3]
0258: br	x9
025c: brk	#0x1
0260: mov	x1, #0x0                ; =0
0264: b	0x20bc <_qjs_bc_exit_qjs_asm_handler_get_length_14__177>
0268: brk	#0x1
026c: mov	x5, #-0x1               ; =-1
0270: b	0x20c8 <_qjs_bc_exit_qjs_asm_handler_get_length_2__178>
0274: brk	#0x1
0278: cmp	w10, #0x4
027c: b.ne	0x219c <_qjs_bc_exit_qjs_asm_handler_get_length_10__183+0x8>
0280: mov	w2, #0x32               ; =50
0284: b	0x20dc <_qjs_bc_exit_qjs_asm_handler_get_length_0__179>
0288: brk	#0x1
028c: cmp	w9, w2, uxth
0290: b.ne	0x2104 <_qjs_bc_exit_qjs_asm_handler_get_length_5__181+0x8>
0294: mov	w1, #0x32               ; =50
0298: b	0x20f0 <_qjs_bc_exit_qjs_asm_handler_get_length_7__180>
029c: brk	#0x1
02a0: mov	x5, #-0x1               ; =-1
02a4: b	0x20fc <_qjs_bc_exit_qjs_asm_handler_get_length_5__181>
02a8: brk	#0x1
02ac: eor	w11, w12, w11, lsr #10
02b0: ubfiz	w11, w11, #5, #9
02b4: mov	w12, #0x3200            ; =12800
02b8: movk	w12, #0x1, lsl #16
02bc: eor	x11, x11, x12
02c0: add	x0, x10, x11
02c4: ldr	x10, [x0]
02c8: cmp	x8, x10
02cc: b.ne	0x219c <_qjs_bc_exit_qjs_asm_handler_get_length_10__183+0x8>
02d0: ldr	w8, [x0, #0x8]
02d4: cmp	w8, #0x32
02d8: b.ne	0x219c <_qjs_bc_exit_qjs_asm_handler_get_length_10__183+0x8>
02dc: ldr	w2, [x0, #0x14]
02e0: cmp	w2, w9
02e4: b.ne	0x2188 <_qjs_bc_exit_qjs_asm_handler_get_length_9__182+0x10>
02e8: ldr	x8, [x4, #0x20]
02ec: ldr	w9, [x0, #0xc]
02f0: add	x8, x8, x9, lsl #4
02f4: ldp	x0, x1, [x8]
02f8: tbz	x1, #0x3f, 0x2160 <_qjs_bc_exit_qjs_asm_handler_get_length_5__181+0x64>
02fc: ldur	w8, [x0, #-0x4]
0300: add	w8, w8, #0x1
0304: stur	w8, [x0, #-0x4]
0308: ldur	w8, [x4, #-0x4]
030c: sub	w8, w8, #0x1
0310: stur	w8, [x4, #-0x4]
0314: cmp	w8, #0x0
0318: b.le	0x21ac <_qjs_bc_exit_qjs_asm_handler_get_length_1__184+0x8>
031c: stp	x0, x1, [x21, #-0x10]
0320: ldrb	w23, [x20], #0x1
0324: ldr	x9, [x22, w23, uxtw #3]
0328: br	x9
032c: brk	#0x1
0330: cmp	w9, w2, uxth
0334: b.ne	0x219c <_qjs_bc_exit_qjs_asm_handler_get_length_10__183+0x8>
0338: mov	w1, #0x32               ; =50
033c: b	0x2194 <_qjs_bc_exit_qjs_asm_handler_get_length_10__183>
0340: brk	#0x1
0344: mov	w1, #0x32               ; =50
0348: mov	w2, #0x5                ; =5
034c: b	0x21a4 <_qjs_bc_exit_qjs_asm_handler_get_length_1__184>
0350: brk	#0x1
0354: mov	x5, #-0x1               ; =-1
0358: b	0x21b0 <_qjs_bc_exit_qjs_asm_handler_get_length_8__185>
035c: brk	#0x1
