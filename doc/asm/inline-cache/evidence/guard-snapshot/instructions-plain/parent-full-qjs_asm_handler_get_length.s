0000: ldp	x4, x5, [x21, #-0x10]
0004: ldr	w9, [x20], #0x4
0008: cmn	x5, #0x1
000c: b.ne	0x1fbc <_qjs_bc_exit_qjs_asm_handler_get_length_11__172+0x8>
0010: ldr	x8, [x4, #0x18]
0014: ldr	x8, [x8, #0x38]
0018: cbz	x8, 0x2108 <_qjs_bc_exit_qjs_asm_handler_get_length_2__178+0x10>
001c: ldur	x10, [x27, #-0x8]
0020: cbz	x10, 0x21d4 <_qjs_bc_exit_qjs_asm_handler_get_length_10__183+0x8>
0024: ldr	w11, [x10]
0028: cmp	w9, w11
002c: b.hs	0x2108 <_qjs_bc_exit_qjs_asm_handler_get_length_2__178+0x10>
0030: mov	w9, w9
0034: add	x9, x10, x9, lsl #6
0038: mov	x0, x9
003c: ldr	x10, [x0, #0x28]!
0040: cmp	x8, x10
0044: b.ne	0x1ee4 <_qjs_asm_handler_get_length+0x64>
0048: ldrh	w10, [x4, #0x12]
004c: ldr	w11, [x9, #0x3c]
0050: cmp	w11, w10
0054: b.eq	0x1ff8 <_qjs_bc_exit_qjs_asm_handler_get_length_15__173+0x10>
0058: ldrh	w11, [x9, #0x38]
005c: cmp	w10, w11
0060: b.eq	0x2040 <_qjs_bc_exit_qjs_asm_handler_get_length_3__174+0x10>
0064: ldrb	w10, [x9, #0x22]
0068: cmp	w10, #0x2
006c: b.ne	0x204c <_qjs_bc_exit_qjs_asm_handler_get_length_4__175+0x8>
0070: ldrb	w10, [x9, #0x23]
0074: cmp	x10, #0x2
0078: b.lo	0x21d4 <_qjs_bc_exit_qjs_asm_handler_get_length_10__183+0x8>
007c: ldr	x11, [x9, #0x48]
0080: sub	x9, x10, #0x1
0084: add	x0, x11, #0x20
0088: add	x10, x11, #0x34
008c: b	0x1f20 <_qjs_asm_handler_get_length+0xa0>
0090: add	x0, x0, #0x20
0094: add	x10, x10, #0x20
0098: subs	x9, x9, #0x1
009c: b.eq	0x21d4 <_qjs_bc_exit_qjs_asm_handler_get_length_10__183+0x8>
00a0: ldur	x11, [x10, #-0x14]
00a4: cmp	x8, x11
00a8: b.ne	0x1f10 <_qjs_asm_handler_get_length+0x90>
00ac: ldrh	w11, [x4, #0x12]
00b0: ldr	w12, [x10]
00b4: cmp	w12, w11
00b8: b.eq	0x1f54 <_qjs_bc_exit_qjs_asm_handler_get_length_13__170+0x8>
00bc: ldurh	w12, [x10, #-0x4]
00c0: cmp	w11, w12
00c4: b.ne	0x1f10 <_qjs_asm_handler_get_length+0x90>
00c8: mov	w1, #0x32               ; =50
00cc: b	0x1f4c <_qjs_bc_exit_qjs_asm_handler_get_length_13__170>
00d0: brk	#0x1
00d4: ldr	x8, [x4, #0x20]
00d8: ldur	w9, [x10, #-0x8]
00dc: add	x8, x8, x9, lsl #4
00e0: ldp	x0, x1, [x8]
00e4: tbnz	x1, #0x3f, 0x1f90 <_qjs_bc_exit_qjs_asm_handler_get_length_12__171+0x10>
00e8: ldur	w8, [x4, #-0x4]
00ec: sub	w8, w8, #0x1
00f0: stur	w8, [x4, #-0x4]
00f4: cmp	w8, #0x0
00f8: b.le	0x1fb0 <_qjs_bc_exit_qjs_asm_handler_get_length_12__171+0x30>
00fc: stp	x0, x1, [x21, #-0x10]
0100: ldrb	w23, [x20], #0x1
0104: ldr	x9, [x22, w23, uxtw #3]
0108: br	x9
010c: brk	#0x1
0110: ldur	w8, [x0, #-0x4]
0114: add	w8, w8, #0x1
0118: stur	w8, [x0, #-0x4]
011c: ldur	w8, [x4, #-0x4]
0120: sub	w8, w8, #0x1
0124: stur	w8, [x4, #-0x4]
0128: cmp	w8, #0x0
012c: b.gt	0x1f7c <_qjs_bc_exit_qjs_asm_handler_get_length_13__170+0x30>
0130: mov	x5, #-0x1               ; =-1
0134: b	0x1fb4 <_qjs_bc_exit_qjs_asm_handler_get_length_11__172>
0138: brk	#0x1
013c: add	x8, x5, #0x7
0140: cmp	x8, #0x2
0144: b.hs	0x2108 <_qjs_bc_exit_qjs_asm_handler_get_length_2__178+0x10>
0148: ldr	w8, [x4]
014c: and	x0, x8, #0x7fffffff
0150: ldur	w8, [x4, #-0x4]
0154: sub	w8, w8, #0x1
0158: stur	w8, [x4, #-0x4]
015c: cmp	w8, #0x0
0160: b.le	0x20e8 <_qjs_bc_exit_qjs_asm_handler_get_length_6__176+0x10>
0164: stp	x0, xzr, [x21, #-0x10]
0168: ldrb	w23, [x20], #0x1
016c: ldr	x9, [x22, w23, uxtw #3]
0170: br	x9
0174: brk	#0x1
0178: ldr	x8, [x4, #0x20]
017c: ldr	w9, [x9, #0x34]
0180: add	x8, x8, x9, lsl #4
0184: ldp	x0, x1, [x8]
0188: tbz	x1, #0x3f, 0x2018 <_qjs_bc_exit_qjs_asm_handler_get_length_15__173+0x30>
018c: ldur	w8, [x0, #-0x4]
0190: add	w8, w8, #0x1
0194: stur	w8, [x0, #-0x4]
0198: ldur	w8, [x4, #-0x4]
019c: sub	w8, w8, #0x1
01a0: stur	w8, [x4, #-0x4]
01a4: cmp	w8, #0x0
01a8: b.le	0x20f4 <_qjs_bc_exit_qjs_asm_handler_get_length_14__177+0x8>
01ac: stp	x0, x1, [x21, #-0x10]
01b0: ldrb	w23, [x20], #0x1
01b4: ldr	x9, [x22, w23, uxtw #3]
01b8: br	x9
01bc: brk	#0x1
01c0: mov	w1, #0x32               ; =50
01c4: b	0x2044 <_qjs_bc_exit_qjs_asm_handler_get_length_4__175>
01c8: brk	#0x1
01cc: cmp	w10, #0x3
01d0: b.ne	0x2100 <_qjs_bc_exit_qjs_asm_handler_get_length_2__178+0x8>
01d4: ldr	x10, [x24, #0x5a8]
01d8: cbz	x10, 0x2108 <_qjs_bc_exit_qjs_asm_handler_get_length_2__178+0x10>
01dc: ldrh	w9, [x4, #0x12]
01e0: lsr	x11, x8, #32
01e4: eor	w11, w11, w8
01e8: eor	w11, w11, w9, lsl #5
01ec: mov	w12, #0x32              ; =50
01f0: eor	w12, w11, w12
01f4: ubfiz	x13, x12, #5, #10
01f8: add	x0, x10, x13
01fc: ldr	x13, [x0]
0200: cmp	x8, x13
0204: b.ne	0x2138 <_qjs_bc_exit_qjs_asm_handler_get_length_5__181+0x8>
0208: ldr	w13, [x0, #0x8]
020c: cmp	w13, #0x32
0210: b.ne	0x2138 <_qjs_bc_exit_qjs_asm_handler_get_length_5__181+0x8>
0214: ldr	w13, [x0, #0x14]
0218: cmp	w13, w9
021c: b.ne	0x2114 <_qjs_bc_exit_qjs_asm_handler_get_length_0__179+0x8>
0220: ldr	x8, [x4, #0x20]
0224: ldr	w9, [x0, #0xc]
0228: add	x8, x8, x9, lsl #4
022c: ldp	x0, x1, [x8]
0230: tbz	x1, #0x3f, 0x20c0 <_qjs_bc_exit_qjs_asm_handler_get_length_4__175+0x7c>
0234: ldur	w8, [x0, #-0x4]
0238: add	w8, w8, #0x1
023c: stur	w8, [x0, #-0x4]
0240: ldur	w8, [x4, #-0x4]
0244: sub	w8, w8, #0x1
0248: stur	w8, [x4, #-0x4]
024c: cmp	w8, #0x0
0250: b.le	0x212c <_qjs_bc_exit_qjs_asm_handler_get_length_7__180+0x8>
0254: stp	x0, x1, [x21, #-0x10]
0258: ldrb	w23, [x20], #0x1
025c: ldr	x9, [x22, w23, uxtw #3]
0260: br	x9
0264: brk	#0x1
0268: mov	x1, #0x0                ; =0
026c: b	0x20ec <_qjs_bc_exit_qjs_asm_handler_get_length_14__177>
0270: brk	#0x1
0274: mov	x5, #-0x1               ; =-1
0278: b	0x20f8 <_qjs_bc_exit_qjs_asm_handler_get_length_2__178>
027c: brk	#0x1
0280: cmp	w10, #0x4
0284: b.ne	0x21d4 <_qjs_bc_exit_qjs_asm_handler_get_length_10__183+0x8>
0288: mov	w2, #0x32               ; =50
028c: b	0x210c <_qjs_bc_exit_qjs_asm_handler_get_length_0__179>
0290: brk	#0x1
0294: ldrh	w13, [x0, #0x10]
0298: cmp	w9, w13
029c: b.ne	0x2138 <_qjs_bc_exit_qjs_asm_handler_get_length_5__181+0x8>
02a0: mov	w1, #0x32               ; =50
02a4: b	0x2124 <_qjs_bc_exit_qjs_asm_handler_get_length_7__180>
02a8: brk	#0x1
02ac: mov	x5, #-0x1               ; =-1
02b0: b	0x2130 <_qjs_bc_exit_qjs_asm_handler_get_length_5__181>
02b4: brk	#0x1
02b8: eor	w11, w12, w11, lsr #10
02bc: ubfiz	w11, w11, #5, #9
02c0: mov	w12, #0x3200            ; =12800
02c4: movk	w12, #0x1, lsl #16
02c8: eor	x11, x11, x12
02cc: add	x0, x10, x11
02d0: ldr	x10, [x0]
02d4: cmp	x8, x10
02d8: b.ne	0x21d4 <_qjs_bc_exit_qjs_asm_handler_get_length_10__183+0x8>
02dc: ldr	w8, [x0, #0x8]
02e0: cmp	w8, #0x32
02e4: b.ne	0x21d4 <_qjs_bc_exit_qjs_asm_handler_get_length_10__183+0x8>
02e8: ldr	w8, [x0, #0x14]
02ec: cmp	w8, w9
02f0: b.ne	0x21bc <_qjs_bc_exit_qjs_asm_handler_get_length_9__182+0x10>
02f4: ldr	x8, [x4, #0x20]
02f8: ldr	w9, [x0, #0xc]
02fc: add	x8, x8, x9, lsl #4
0300: ldp	x0, x1, [x8]
0304: tbz	x1, #0x3f, 0x2194 <_qjs_bc_exit_qjs_asm_handler_get_length_5__181+0x64>
0308: ldur	w8, [x0, #-0x4]
030c: add	w8, w8, #0x1
0310: stur	w8, [x0, #-0x4]
0314: ldur	w8, [x4, #-0x4]
0318: sub	w8, w8, #0x1
031c: stur	w8, [x4, #-0x4]
0320: cmp	w8, #0x0
0324: b.le	0x21e4 <_qjs_bc_exit_qjs_asm_handler_get_length_1__184+0x8>
0328: stp	x0, x1, [x21, #-0x10]
032c: ldrb	w23, [x20], #0x1
0330: ldr	x9, [x22, w23, uxtw #3]
0334: br	x9
0338: brk	#0x1
033c: ldrh	w8, [x0, #0x10]
0340: cmp	w9, w8
0344: b.ne	0x21d4 <_qjs_bc_exit_qjs_asm_handler_get_length_10__183+0x8>
0348: mov	w1, #0x32               ; =50
034c: b	0x21cc <_qjs_bc_exit_qjs_asm_handler_get_length_10__183>
0350: brk	#0x1
0354: mov	w1, #0x32               ; =50
0358: mov	w2, #0x5                ; =5
035c: b	0x21dc <_qjs_bc_exit_qjs_asm_handler_get_length_1__184>
0360: brk	#0x1
0364: mov	x5, #-0x1               ; =-1
0368: b	0x21e8 <_qjs_bc_exit_qjs_asm_handler_get_length_8__185>
036c: brk	#0x1
