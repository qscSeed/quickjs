    2014:      	ldur	x8, [x21, #-0x18]
    2018:      	ldur	x9, [x21, #-0x8]
    201c:      	cmn	x8, #0x1
    2020:      	ccmp	x9, #0x0, #0x0, eq
    2024:      	b.eq	0x2030 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__192+0x8>
    2028:      	b	0x2028 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__192>
    202c:      	brk	#0x1
    2030:      	ldur	x4, [x21, #-0x20]
    2034:      	ldur	w8, [x21, #-0x10]
    2038:      	ldrh	w9, [x4, #0x12]
    203c:      	cmp	w9, #0x2
    2040:      	b.ne	0x2080 <_qjs_bc_exit_qjs_asm_handler_get_array_el_1__193+0x8>
    2044:      	ldr	w9, [x4, #0x38]
    2048:      	cmp	w8, w9
    204c:      	b.hs	0x2028 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__192>
    2050:      	ldr	x9, [x4, #0x30]
    2054:      	add	x8, x9, x8, lsl #4
    2058:      	ldp	x0, x1, [x8]
    205c:      	tbnz	x1, #0x3f, 0x20cc <_qjs_bc_exit_qjs_asm_handler_get_array_el_1__193+0x54>
    2060:      	mov	x5, #-0x1               ; =-1
    2064:      	ldur	w8, [x4, #-0x4]
    2068:      	sub	w8, w8, #0x1
    206c:      	stur	w8, [x4, #-0x4]
    2070:      	cmp	w8, #0x0
    2074:      	b.gt	0x20f8 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__194>
    2078:      	b	0x2078 <_qjs_bc_exit_qjs_asm_handler_get_array_el_1__193>
    207c:      	brk	#0x1
    2080:      	sub	w10, w9, #0x15
    2084:      	cmp	w10, #0xc
    2088:      	b.hs	0x2028 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__192>
    208c:      	ldr	w10, [x4, #0x38]
    2090:      	cmp	w8, w10
    2094:      	b.hs	0x2028 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__192>
    2098:      	cmp	w9, #0x18
    209c:      	b.le	0x210c <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__194+0x14>
    20a0:      	cmp	w9, #0x1a
    20a4:      	b.le	0x215c <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__194+0x64>
    20a8:      	cmp	w9, #0x1b
    20ac:      	b.eq	0x218c <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__194+0x94>
    20b0:      	cmp	w9, #0x1f
    20b4:      	b.eq	0x21b0 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__194+0xb8>
    20b8:      	cmp	w9, #0x20
    20bc:      	b.ne	0x2028 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__192>
    20c0:      	ldr	x9, [x4, #0x30]
    20c4:      	ldr	x0, [x9, x8, lsl #3]
    20c8:      	b	0x21c8 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__194+0xd0>
    20cc:      	ldur	w8, [x0, #-0x4]
    20d0:      	add	w8, w8, #0x1
    20d4:      	stur	w8, [x0, #-0x4]
    20d8:      	ldur	x5, [x21, #-0x18]
    20dc:      	tbz	x5, #0x3f, 0x20f8 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__194>
    20e0:      	ldur	x4, [x21, #-0x20]
    20e4:      	ldur	w8, [x4, #-0x4]
    20e8:      	sub	w8, w8, #0x1
    20ec:      	stur	w8, [x4, #-0x4]
    20f0:      	cmp	w8, #0x0
    20f4:      	b.le	0x2078 <_qjs_bc_exit_qjs_asm_handler_get_array_el_1__193>
    20f8:      	sub	x21, x21, #0x10
    20fc:      	ldrb	w9, [x20], #0x1
    2100:      	ldr	x9, [x23, w9, uxtw #3]
    2104:      	br	x9
    2108:      	brk	#0x1
    210c:      	cmp	w9, #0x16
    2110:      	b.gt	0x2138 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__194+0x40>
    2114:      	cmp	w9, #0x15
    2118:      	b.eq	0x217c <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__194+0x84>
    211c:      	cmp	w9, #0x16
    2120:      	b.ne	0x2028 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__192>
    2124:      	mov	x1, #0x0                ; =0
    2128:      	ldr	x9, [x4, #0x30]
    212c:      	ldrsb	x8, [x9, x8]
    2130:      	mov	w0, w8
    2134:      	b	0x21cc <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__194+0xd4>
    2138:      	cmp	w9, #0x17
    213c:      	b.eq	0x217c <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__194+0x84>
    2140:      	cmp	w9, #0x18
    2144:      	b.ne	0x2028 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__192>
    2148:      	mov	x1, #0x0                ; =0
    214c:      	ldr	x9, [x4, #0x30]
    2150:      	ldrsh	x8, [x9, x8, lsl #1]
    2154:      	mov	w0, w8
    2158:      	b	0x21cc <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__194+0xd4>
    215c:      	cmp	w9, #0x19
    2160:      	b.eq	0x21a0 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__194+0xa8>
    2164:      	cmp	w9, #0x1a
    2168:      	b.ne	0x2028 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__192>
    216c:      	mov	x1, #0x0                ; =0
    2170:      	ldr	x9, [x4, #0x30]
    2174:      	ldr	w0, [x9, x8, lsl #2]
    2178:      	b	0x21cc <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__194+0xd4>
    217c:      	mov	x1, #0x0                ; =0
    2180:      	ldr	x9, [x4, #0x30]
    2184:      	ldrb	w0, [x9, x8]
    2188:      	b	0x21cc <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__194+0xd4>
    218c:      	ldr	x9, [x4, #0x30]
    2190:      	ldr	w0, [x9, x8, lsl #2]
    2194:      	tbnz	w0, #0x1f, 0x21c0 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__194+0xc8>
    2198:      	mov	x1, #0x0                ; =0
    219c:      	b	0x21cc <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__194+0xd4>
    21a0:      	mov	x1, #0x0                ; =0
    21a4:      	ldr	x9, [x4, #0x30]
    21a8:      	ldrh	w0, [x9, x8, lsl #1]
    21ac:      	b	0x21cc <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__194+0xd4>
    21b0:      	ldr	x9, [x4, #0x30]
    21b4:      	ldr	s0, [x9, x8, lsl #2]
    21b8:      	fcvt	d0, s0
    21bc:      	b	0x21c4 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__194+0xcc>
    21c0:      	ucvtf	d0, w0
    21c4:      	fmov	x0, d0
    21c8:      	mov	w1, #0x8                ; =8
    21cc:      	ldur	w8, [x4, #-0x4]
    21d0:      	sub	w8, w8, #0x1
    21d4:      	stur	w8, [x4, #-0x4]
    21d8:      	cmp	w8, #0x0
    21dc:      	b.le	0x21f4 <_qjs_bc_exit_qjs_asm_handler_get_array_el_4__195+0x14>
    21e0:      	sub	x21, x21, #0x10
    21e4:      	ldrb	w9, [x20], #0x1
    21e8:      	ldr	x9, [x23, w9, uxtw #3]
    21ec:      	br	x9
    21f0:      	brk	#0x1
    21f4:      	mov	x5, #-0x1               ; =-1
    21f8:      	b	0x21f8 <_qjs_bc_exit_qjs_asm_handler_get_array_el_3__196>
    21fc:      	brk	#0x1
