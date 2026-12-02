0000: mov	x8, x21
0004: ldrb	w9, [x0, #0x12]
0008: cmp	w9, #0x3
000c: b.ne	0x13c20 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_2__2217+0x8>
0010: ldr	x8, [x0, #0x18]
0014: cbz	x8, 0x13c98 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_0__2219+0x14>
0018: ldr	w9, [x8, #0x4]
001c: cmp	w9, #0x1
0020: b.ne	0x13c98 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_0__2219+0x14>
0024: ldr	x8, [x8, #0x8]
0028: ldr	x8, [x8, #0x20]
002c: ldr	w9, [x0, #0xc]
0030: add	x8, x8, x9, lsl #4
0034: ldp	x0, x1, [x8]
0038: tbnz	x1, #0x3f, 0x13ca8 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_1__2220+0x8>
003c: b	0x13c18 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_2__2217>
0040: brk	#0x1
0044: sub	w11, w9, #0x4
0048: cmp	w11, #0x3
004c: b.hs	0x13c68 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_4__2218+0x8>
0050: ldr	x10, [x0, #0x18]
0054: cbz	x10, 0x13c8c <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_0__2219+0x8>
0058: ldr	w11, [x10, #0x4]
005c: cmp	w11, #0x1
0060: b.ne	0x13c98 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_0__2219+0x14>
0064: ldr	x10, [x10, #0x8]
0068: cmp	w9, #0x5
006c: b.eq	0x13cc8 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_2__2221+0x14>
0070: cmp	w9, #0x6
0074: b.ne	0x13cd8 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_3__2222+0x8>
0078: ldur	x8, [x8, #-0x10]
007c: ldrsw	x0, [x8, #0x38]
0080: mov	x1, #0x0                ; =0
0084: b	0x13c60 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_4__2218>
0088: brk	#0x1
008c: cmp	w9, #0x2
0090: b.ne	0x13c80 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_4__2218+0x20>
0094: ldr	x8, [x0, #0x18]
0098: cbz	x8, 0x13c80 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_4__2218+0x20>
009c: ldr	w8, [x8, #0x4]
00a0: cbz	w8, 0x13c98 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_0__2219+0x14>
00a4: mov	w2, w1
00a8: b	0x13c84 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_0__2219>
00ac: brk	#0x1
00b0: and	w10, w11, #0xff
00b4: cmp	w10, #0x2
00b8: b.ne	0x13cbc <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_2__2221+0x8>
00bc: mov	w1, w1
00c0: mov	w2, #0x9                ; =9
00c4: b	0x13ca0 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_1__2220>
00c8: brk	#0x1
00cc: ldur	w8, [x0, #-0x4]
00d0: add	w8, w8, #0x1
00d4: stur	w8, [x0, #-0x4]
00d8: b	0x13cb4 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_2__2221>
00dc: brk	#0x1
00e0: ldur	x10, [x8, #-0x10]
00e4: cmp	w9, #0x5
00e8: b.ne	0x13c4c <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_2__2217+0x34>
00ec: mov	x0, #0x0                ; =0
00f0: mov	w1, #0x3                ; =3
00f4: b	0x13cd0 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_3__2222>
00f8: brk	#0x1
00fc: ldr	x8, [x10, #0x20]
0100: ldr	w9, [x0, #0xc]
0104: add	x1, x8, x9, lsl #4
0108: mov	w0, #0x40000000         ; =1073741824
010c: b	0x13ce8 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_5__2223>
0110: brk	#0x1
