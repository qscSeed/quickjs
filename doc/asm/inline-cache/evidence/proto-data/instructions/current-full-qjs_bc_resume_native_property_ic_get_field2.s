0000: mov	x8, x21
0004: ldrb	w9, [x0, #0x12]
0008: cmp	w9, #0x3
000c: b.ne	0x13e5c <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field2_2__2236+0x8>
0010: ldr	x8, [x0, #0x18]
0014: cbz	x8, 0x13ed4 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field2_0__2238+0x14>
0018: ldr	w9, [x8, #0x4]
001c: cmp	w9, #0x1
0020: b.ne	0x13ed4 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field2_0__2238+0x14>
0024: ldr	x8, [x8, #0x8]
0028: ldr	x8, [x8, #0x20]
002c: ldr	w9, [x0, #0xc]
0030: add	x8, x8, x9, lsl #4
0034: ldp	x0, x1, [x8]
0038: tbnz	x1, #0x3f, 0x13ee4 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field2_1__2239+0x8>
003c: b	0x13e54 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field2_2__2236>
0040: brk	#0x1
0044: sub	w11, w9, #0x4
0048: cmp	w11, #0x3
004c: b.hs	0x13ea4 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field2_4__2237+0x8>
0050: ldr	x10, [x0, #0x18]
0054: cbz	x10, 0x13ec8 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field2_0__2238+0x8>
0058: ldr	w11, [x10, #0x4]
005c: cmp	w11, #0x1
0060: b.ne	0x13ed4 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field2_0__2238+0x14>
0064: ldr	x10, [x10, #0x8]
0068: cmp	w9, #0x5
006c: b.eq	0x13f04 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field2_2__2240+0x14>
0070: cmp	w9, #0x6
0074: b.ne	0x13f14 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field2_3__2241+0x8>
0078: ldur	x8, [x8, #-0x10]
007c: ldrsw	x0, [x8, #0x38]
0080: mov	x1, #0x0                ; =0
0084: b	0x13e9c <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field2_4__2237>
0088: brk	#0x1
008c: cmp	w9, #0x2
0090: b.ne	0x13ebc <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field2_4__2237+0x20>
0094: ldr	x8, [x0, #0x18]
0098: cbz	x8, 0x13ebc <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field2_4__2237+0x20>
009c: ldr	w8, [x8, #0x4]
00a0: cbz	w8, 0x13ed4 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field2_0__2238+0x14>
00a4: mov	w2, w1
00a8: b	0x13ec0 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field2_0__2238>
00ac: brk	#0x1
00b0: and	w10, w11, #0xff
00b4: cmp	w10, #0x2
00b8: b.ne	0x13ef8 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field2_2__2240+0x8>
00bc: mov	w1, w1
00c0: mov	w2, #0x9                ; =9
00c4: b	0x13edc <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field2_1__2239>
00c8: brk	#0x1
00cc: ldur	w8, [x0, #-0x4]
00d0: add	w8, w8, #0x1
00d4: stur	w8, [x0, #-0x4]
00d8: b	0x13ef0 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field2_2__2240>
00dc: brk	#0x1
00e0: ldur	x10, [x8, #-0x10]
00e4: cmp	w9, #0x5
00e8: b.ne	0x13e88 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field2_2__2236+0x34>
00ec: mov	x0, #0x0                ; =0
00f0: mov	w1, #0x3                ; =3
00f4: b	0x13f0c <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field2_3__2241>
00f8: brk	#0x1
00fc: ldr	x8, [x10, #0x20]
0100: ldr	w9, [x0, #0xc]
0104: add	x1, x8, x9, lsl #4
0108: mov	w0, #0x40000000         ; =1073741824
010c: b	0x13f24 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field2_5__2242>
0110: brk	#0x1
