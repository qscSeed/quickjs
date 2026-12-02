0000: mov	x9, x21
0004: ubfx	w8, w2, #16, #8
0008: sub	w10, w8, #0x3
000c: cmp	w10, #0x4
0010: b.hs	0xd8dc <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_3__1585+0x8>
0014: ldr	x10, [x0, #0x18]
0018: cbz	x10, 0xd900 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_0__1586+0x8>
001c: ldr	w11, [x10, #0x4]
0020: cmp	w11, #0x1
0024: b.ne	0xd928 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_2__1587+0x8>
0028: ldr	x10, [x10, #0x8]
002c: cmp	w8, #0x5
0030: b.eq	0xd918 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_0__1586+0x20>
0034: cmp	w8, #0x6
0038: b.ne	0xd938 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_1__1588+0x8>
003c: ldur	x8, [x9, #-0x10]
0040: ldrsw	x0, [x8, #0x38]
0044: mov	x1, #0x0                ; =0
0048: b	0xd8d4 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_3__1585>
004c: brk	#0x1
0050: cmp	w8, #0x2
0054: b.ne	0xd8f4 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_3__1585+0x20>
0058: ldr	x8, [x0, #0x18]
005c: cbz	x8, 0xd8f4 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_3__1585+0x20>
0060: ldr	w8, [x8, #0x4]
0064: cbz	w8, 0xd928 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_2__1587+0x8>
0068: mov	w2, w1
006c: b	0xd8f8 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_0__1586>
0070: brk	#0x1
0074: and	w10, w8, #0x6
0078: cmp	w10, #0x4
007c: b.ne	0xd928 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_2__1587+0x8>
0080: ldur	x10, [x9, #-0x10]
0084: cmp	w8, #0x5
0088: b.ne	0xd8c0 <_qjs_bc_resume_native_property_ic_get_field+0x34>
008c: mov	x0, #0x0                ; =0
0090: mov	w1, #0x3                ; =3
0094: b	0xd920 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_2__1587>
0098: brk	#0x1
009c: mov	w1, w1
00a0: mov	w2, #0x9                ; =9
00a4: b	0xd930 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_1__1588>
00a8: brk	#0x1
00ac: ldr	x9, [x10, #0x20]
00b0: ldr	w10, [x0, #0xc]
00b4: add	x1, x9, x10, lsl #4
00b8: cmp	w8, #0x4
00bc: b.ne	0xd958 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_4__1589+0x8>
00c0: mov	w0, #0x40000000         ; =1073741824
00c4: b	0xd950 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_4__1589>
00c8: brk	#0x1
00cc: ldp	x0, x1, [x1]
00d0: tbz	x1, #0x3f, 0xd96c <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_5__1590>
00d4: ldur	w8, [x0, #-0x4]
00d8: add	w8, w8, #0x1
00dc: stur	w8, [x0, #-0x4]
00e0: b	0xd96c <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_5__1590>
00e4: brk	#0x1
