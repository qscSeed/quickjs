    1124:      	ldur	x8, [x21, #-0x18]
    1128:      	ldur	x9, [x21, #-0x8]
    112c:      	cmn	x8, #0x1
    1130:      	ccmp	x9, #0x0, #0x0, eq
    1134:      	b.eq	0x1140 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__96+0x8>
    1138:      	b	0x1138 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__96>
    113c:      	brk	#0x1
    1140:      	ldur	x4, [x21, #-0x20]
    1144:      	ldur	w8, [x21, #-0x10]
    1148:      	ldrh	w9, [x4, #0x12]
    114c:      	cmp	w9, #0x2
    1150:      	b.ne	0x1190 <_qjs_bc_exit_qjs_asm_handler_get_array_el_1__97+0x8>
    1154:      	ldr	w9, [x4, #0x38]
    1158:      	cmp	w8, w9
    115c:      	b.hs	0x1138 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__96>
    1160:      	ldr	x9, [x4, #0x30]
    1164:      	add	x8, x9, x8, lsl #4
    1168:      	ldp	x0, x1, [x8]
    116c:      	tbnz	x1, #0x3f, 0x11dc <_qjs_bc_exit_qjs_asm_handler_get_array_el_1__97+0x54>
    1170:      	mov	x5, #-0x1               ; =-1
    1174:      	ldur	w8, [x4, #-0x4]
    1178:      	sub	w8, w8, #0x1
    117c:      	stur	w8, [x4, #-0x4]
    1180:      	cmp	w8, #0x0
    1184:      	b.gt	0x1208 <_qjs_bc_exit_qjs_asm_handler_get_array_el_1__97+0x80>
    1188:      	b	0x1188 <_qjs_bc_exit_qjs_asm_handler_get_array_el_1__97>
    118c:      	brk	#0x1
    1190:      	sub	w10, w9, #0x15
    1194:      	cmp	w10, #0xc
    1198:      	b.hs	0x1138 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__96>
    119c:      	ldr	w10, [x4, #0x38]
    11a0:      	cmp	w8, w10
    11a4:      	b.hs	0x1138 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__96>
    11a8:      	cmp	w9, #0x18
    11ac:      	b.le	0x1220 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__98+0x14>
    11b0:      	cmp	w9, #0x1a
    11b4:      	b.le	0x1270 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__98+0x64>
    11b8:      	cmp	w9, #0x1b
    11bc:      	b.eq	0x12a0 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__98+0x94>
    11c0:      	cmp	w9, #0x1f
    11c4:      	b.eq	0x12c4 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__98+0xb8>
    11c8:      	cmp	w9, #0x20
    11cc:      	b.ne	0x1138 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__96>
    11d0:      	ldr	x9, [x4, #0x30]
    11d4:      	ldr	x0, [x9, x8, lsl #3]
    11d8:      	b	0x12dc <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__98+0xd0>
    11dc:      	ldur	w8, [x0, #-0x4]
    11e0:      	add	w8, w8, #0x1
    11e4:      	stur	w8, [x0, #-0x4]
    11e8:      	ldur	x5, [x21, #-0x18]
    11ec:      	tbz	x5, #0x3f, 0x1208 <_qjs_bc_exit_qjs_asm_handler_get_array_el_1__97+0x80>
    11f0:      	ldur	x4, [x21, #-0x20]
    11f4:      	ldur	w8, [x4, #-0x4]
    11f8:      	sub	w8, w8, #0x1
    11fc:      	stur	w8, [x4, #-0x4]
    1200:      	cmp	w8, #0x0
    1204:      	b.le	0x1188 <_qjs_bc_exit_qjs_asm_handler_get_array_el_1__97>
    1208:      	stp	x0, x1, [x21, #-0x20]
    120c:      	sub	x21, x21, #0x10
    1210:      	ldrb	w23, [x20], #0x1
    1214:      	ldr	x9, [x22, w23, uxtw #3]
    1218:      	br	x9
    121c:      	brk	#0x1
    1220:      	cmp	w9, #0x16
    1224:      	b.gt	0x124c <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__98+0x40>
    1228:      	cmp	w9, #0x15
    122c:      	b.eq	0x1290 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__98+0x84>
    1230:      	cmp	w9, #0x16
    1234:      	b.ne	0x1138 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__96>
    1238:      	mov	x1, #0x0                ; =0
    123c:      	ldr	x9, [x4, #0x30]
    1240:      	ldrsb	x8, [x9, x8]
    1244:      	mov	w0, w8
    1248:      	b	0x12e0 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__98+0xd4>
    124c:      	cmp	w9, #0x17
    1250:      	b.eq	0x1290 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__98+0x84>
    1254:      	cmp	w9, #0x18
    1258:      	b.ne	0x1138 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__96>
    125c:      	mov	x1, #0x0                ; =0
    1260:      	ldr	x9, [x4, #0x30]
    1264:      	ldrsh	x8, [x9, x8, lsl #1]
    1268:      	mov	w0, w8
    126c:      	b	0x12e0 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__98+0xd4>
    1270:      	cmp	w9, #0x19
    1274:      	b.eq	0x12b4 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__98+0xa8>
    1278:      	cmp	w9, #0x1a
    127c:      	b.ne	0x1138 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__96>
    1280:      	mov	x1, #0x0                ; =0
    1284:      	ldr	x9, [x4, #0x30]
    1288:      	ldr	w0, [x9, x8, lsl #2]
    128c:      	b	0x12e0 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__98+0xd4>
    1290:      	mov	x1, #0x0                ; =0
    1294:      	ldr	x9, [x4, #0x30]
    1298:      	ldrb	w0, [x9, x8]
    129c:      	b	0x12e0 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__98+0xd4>
    12a0:      	ldr	x9, [x4, #0x30]
    12a4:      	ldr	w0, [x9, x8, lsl #2]
    12a8:      	tbnz	w0, #0x1f, 0x12d4 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__98+0xc8>
    12ac:      	mov	x1, #0x0                ; =0
    12b0:      	b	0x12e0 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__98+0xd4>
    12b4:      	mov	x1, #0x0                ; =0
    12b8:      	ldr	x9, [x4, #0x30]
    12bc:      	ldrh	w0, [x9, x8, lsl #1]
    12c0:      	b	0x12e0 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__98+0xd4>
    12c4:      	ldr	x9, [x4, #0x30]
    12c8:      	ldr	s0, [x9, x8, lsl #2]
    12cc:      	fcvt	d0, s0
    12d0:      	b	0x12d8 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__98+0xcc>
    12d4:      	ucvtf	d0, w0
    12d8:      	fmov	x0, d0
    12dc:      	mov	w1, #0x8                ; =8
    12e0:      	ldur	w8, [x4, #-0x4]
    12e4:      	sub	w8, w8, #0x1
    12e8:      	stur	w8, [x4, #-0x4]
    12ec:      	cmp	w8, #0x0
    12f0:      	b.le	0x130c <_qjs_bc_exit_qjs_asm_handler_get_array_el_4__99+0x14>
    12f4:      	stp	x0, x1, [x21, #-0x20]
    12f8:      	sub	x21, x21, #0x10
    12fc:      	ldrb	w23, [x20], #0x1
    1300:      	ldr	x9, [x22, w23, uxtw #3]
    1304:      	br	x9
    1308:      	brk	#0x1
    130c:      	mov	x5, #-0x1               ; =-1
    1310:      	b	0x1310 <_qjs_bc_exit_qjs_asm_handler_get_array_el_3__100>
    1314:      	brk	#0x1
