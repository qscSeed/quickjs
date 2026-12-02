0000: mov	x9, x21
0004: ldrb	w8, [x0, #0x12]
0008: sub	w10, w8, #0x3
000c: cmp	w10, #0x4
0010: b.hs	0x1444c <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_3__2271+0x8>
0014: ldr	x10, [x0, #0x18]
0018: cbz	x10, 0x14470 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_0__2272+0x8>
001c: ldr	w11, [x10, #0x4]
0020: cmp	w11, #0x1
0024: b.ne	0x14498 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_2__2273+0x8>
0028: ldr	x10, [x10, #0x8]
002c: cmp	w8, #0x5
0030: b.eq	0x14488 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_0__2272+0x20>
0034: cmp	w8, #0x6
0038: b.ne	0x144a8 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_1__2274+0x8>
003c: ldur	x8, [x9, #-0x10]
0040: ldrsw	x0, [x8, #0x38]
0044: mov	x1, #0x0                ; =0
0048: b	0x14444 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_3__2271>
004c: brk	#0x1
0050: cmp	w8, #0x2
0054: b.ne	0x14464 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_3__2271+0x20>
0058: ldr	x8, [x0, #0x18]
005c: cbz	x8, 0x14464 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_3__2271+0x20>
0060: ldr	w8, [x8, #0x4]
0064: cbz	w8, 0x14498 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_2__2273+0x8>
0068: mov	w2, w1
006c: b	0x14468 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_0__2272>
0070: brk	#0x1
0074: and	w10, w8, #0x6
0078: cmp	w10, #0x4
007c: b.ne	0x14498 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_2__2273+0x8>
0080: ldur	x10, [x9, #-0x10]
0084: cmp	w8, #0x5
0088: b.ne	0x14430 <_qjs_bc_resume_native_property_ic_get_length+0x34>
008c: mov	x0, #0x0                ; =0
0090: mov	w1, #0x3                ; =3
0094: b	0x14490 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_2__2273>
0098: brk	#0x1
009c: mov	w1, w1
00a0: mov	w2, #0x5                ; =5
00a4: b	0x144a0 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_1__2274>
00a8: brk	#0x1
00ac: ldr	x9, [x10, #0x20]
00b0: ldr	w10, [x0, #0xc]
00b4: add	x1, x9, x10, lsl #4
00b8: cmp	w8, #0x4
00bc: b.ne	0x144c8 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_4__2275+0x8>
00c0: mov	w0, #0x40000000         ; =1073741824
00c4: b	0x144c0 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_4__2275>
00c8: brk	#0x1
00cc: ldp	x0, x1, [x1]
00d0: tbz	x1, #0x3f, 0x144dc <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_5__2276>
00d4: ldur	w8, [x0, #-0x4]
00d8: add	w8, w8, #0x1
00dc: stur	w8, [x0, #-0x4]
00e0: b	0x144dc <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_5__2276>
00e4: brk	#0x1
