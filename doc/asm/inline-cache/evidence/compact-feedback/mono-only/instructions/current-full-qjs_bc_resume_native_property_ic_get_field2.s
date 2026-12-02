0000: mov	x9, x21
0004: ldrb	w8, [x0, #0x12]
0008: sub	w10, w8, #0x3
000c: cmp	w10, #0x4
0010: b.hs	0x14234 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field2_3__2251+0x8>
0014: ldr	x10, [x0, #0x18]
0018: cbz	x10, 0x14258 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field2_0__2252+0x8>
001c: ldr	w11, [x10, #0x4]
0020: cmp	w11, #0x1
0024: b.ne	0x14280 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field2_2__2253+0x8>
0028: ldr	x10, [x10, #0x8]
002c: cmp	w8, #0x5
0030: b.eq	0x14270 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field2_0__2252+0x20>
0034: cmp	w8, #0x6
0038: b.ne	0x14290 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field2_1__2254+0x8>
003c: ldur	x8, [x9, #-0x10]
0040: ldrsw	x0, [x8, #0x38]
0044: mov	x1, #0x0                ; =0
0048: b	0x1422c <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field2_3__2251>
004c: brk	#0x1
0050: cmp	w8, #0x2
0054: b.ne	0x1424c <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field2_3__2251+0x20>
0058: ldr	x8, [x0, #0x18]
005c: cbz	x8, 0x1424c <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field2_3__2251+0x20>
0060: ldr	w8, [x8, #0x4]
0064: cbz	w8, 0x14280 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field2_2__2253+0x8>
0068: mov	w2, w1
006c: b	0x14250 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field2_0__2252>
0070: brk	#0x1
0074: and	w10, w8, #0x6
0078: cmp	w10, #0x4
007c: b.ne	0x14280 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field2_2__2253+0x8>
0080: ldur	x10, [x9, #-0x10]
0084: cmp	w8, #0x5
0088: b.ne	0x14218 <_qjs_bc_resume_native_property_ic_get_field2+0x34>
008c: mov	x0, #0x0                ; =0
0090: mov	w1, #0x3                ; =3
0094: b	0x14278 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field2_2__2253>
0098: brk	#0x1
009c: mov	w1, w1
00a0: mov	w2, #0x9                ; =9
00a4: b	0x14288 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field2_1__2254>
00a8: brk	#0x1
00ac: ldr	x9, [x10, #0x20]
00b0: ldr	w10, [x0, #0xc]
00b4: add	x1, x9, x10, lsl #4
00b8: cmp	w8, #0x4
00bc: b.ne	0x142b0 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field2_4__2255+0x8>
00c0: mov	w0, #0x40000000         ; =1073741824
00c4: b	0x142a8 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field2_4__2255>
00c8: brk	#0x1
00cc: ldp	x0, x1, [x1]
00d0: tbz	x1, #0x3f, 0x142c4 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field2_5__2256>
00d4: ldur	w8, [x0, #-0x4]
00d8: add	w8, w8, #0x1
00dc: stur	w8, [x0, #-0x4]
00e0: b	0x142c4 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field2_5__2256>
00e4: brk	#0x1
