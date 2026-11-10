    1ee8:      	cbnz	x1, 0x204c <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__174>
    1eec:      	ldur	x8, [x21, #-0x18]
    1ef0:      	cmn	x8, #0x1
    1ef4:      	b.ne	0x204c <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__174>
    1ef8:      	ldur	x4, [x21, #-0x20]
    1efc:      	ldrh	w8, [x4, #0x12]
    1f00:      	cmp	w8, #0x2
    1f04:      	b.ne	0x1f50 <_qjs_bc_exit_qjs_bc_cached_get_array_el_1__172+0x8>
    1f08:      	ldr	w8, [x4, #0x38]
    1f0c:      	cmp	w8, w0
    1f10:      	b.ls	0x204c <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__174>
    1f14:      	ldr	x8, [x4, #0x30]
    1f18:      	ubfiz	x9, x0, #4, #32
    1f1c:      	add	x9, x8, x9
    1f20:      	ldp	x8, x1, [x9]
    1f24:      	tbnz	x1, #0x3f, 0x1fa0 <_qjs_bc_exit_qjs_bc_cached_get_array_el_1__172+0x58>
    1f28:      	mov	x5, #-0x1               ; =-1
    1f2c:      	ldur	w9, [x4, #-0x4]
    1f30:      	sub	w9, w9, #0x1
    1f34:      	stur	w9, [x4, #-0x4]
    1f38:      	cmp	w9, #0x0
    1f3c:      	b.gt	0x1fb4 <_qjs_bc_exit_qjs_bc_cached_get_array_el_1__172+0x6c>
    1f40:      	stp	x0, xzr, [x21, #-0x10]
    1f44:      	mov	x0, x8
    1f48:      	b	0x1f48 <_qjs_bc_exit_qjs_bc_cached_get_array_el_1__172>
    1f4c:      	brk	#0x1
    1f50:      	sub	w9, w8, #0x15
    1f54:      	cmp	w9, #0xc
    1f58:      	b.hs	0x204c <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__174>
    1f5c:      	ldr	w9, [x4, #0x38]
    1f60:      	cmp	w9, w0
    1f64:      	b.ls	0x204c <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__174>
    1f68:      	cmp	w8, #0x18
    1f6c:      	b.le	0x1fcc <_qjs_bc_exit_qjs_bc_cached_get_array_el_2__173+0x14>
    1f70:      	cmp	w8, #0x1a
    1f74:      	b.le	0x2028 <_qjs_bc_exit_qjs_bc_cached_get_array_el_2__173+0x70>
    1f78:      	cmp	w8, #0x1b
    1f7c:      	b.eq	0x2064 <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__174+0x18>
    1f80:      	cmp	w8, #0x1f
    1f84:      	b.eq	0x2090 <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__174+0x44>
    1f88:      	cmp	w8, #0x20
    1f8c:      	b.ne	0x204c <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__174>
    1f90:      	ldr	x8, [x4, #0x30]
    1f94:      	ubfiz	x9, x0, #3, #32
    1f98:      	ldr	x8, [x8, x9]
    1f9c:      	b	0x20ac <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__174+0x60>
    1fa0:      	ldur	w9, [x8, #-0x4]
    1fa4:      	add	w9, w9, #0x1
    1fa8:      	stur	w9, [x8, #-0x4]
    1fac:      	ldur	x5, [x21, #-0x18]
    1fb0:      	tbnz	x5, #0x3f, 0x1ff8 <_qjs_bc_exit_qjs_bc_cached_get_array_el_2__173+0x40>
    1fb4:      	mov	x0, x8
    1fb8:      	sub	x21, x21, #0x10
    1fbc:      	ldrb	w9, [x20], #0x1
    1fc0:      	ldr	x9, [x23, w9, uxtw #3]
    1fc4:      	br	x9
    1fc8:      	brk	#0x1
    1fcc:      	cmp	w8, #0x16
    1fd0:      	b.gt	0x2000 <_qjs_bc_exit_qjs_bc_cached_get_array_el_2__173+0x48>
    1fd4:      	cmp	w8, #0x15
    1fd8:      	b.eq	0x2054 <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__174+0x8>
    1fdc:      	cmp	w8, #0x16
    1fe0:      	b.ne	0x204c <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__174>
    1fe4:      	mov	x1, #0x0                ; =0
    1fe8:      	ldr	x8, [x4, #0x30]
    1fec:      	ldrsb	x8, [x8, w0, uxtw]
    1ff0:      	mov	w8, w8
    1ff4:      	b	0x20b0 <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__174+0x64>
    1ff8:      	ldur	x4, [x21, #-0x20]
    1ffc:      	b	0x1f2c <_qjs_bc_cached_get_array_el+0x44>
    2000:      	cmp	w8, #0x17
    2004:      	b.eq	0x2054 <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__174+0x8>
    2008:      	cmp	w8, #0x18
    200c:      	b.ne	0x204c <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__174>
    2010:      	mov	x1, #0x0                ; =0
    2014:      	ldr	x8, [x4, #0x30]
    2018:      	ubfiz	x9, x0, #1, #32
    201c:      	ldrsh	x8, [x8, x9]
    2020:      	mov	w8, w8
    2024:      	b	0x20b0 <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__174+0x64>
    2028:      	cmp	w8, #0x19
    202c:      	b.eq	0x207c <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__174+0x30>
    2030:      	cmp	w8, #0x1a
    2034:      	b.ne	0x204c <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__174>
    2038:      	mov	x1, #0x0                ; =0
    203c:      	ldr	x8, [x4, #0x30]
    2040:      	ubfiz	x9, x0, #2, #32
    2044:      	ldr	w8, [x8, x9]
    2048:      	b	0x20b0 <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__174+0x64>
    204c:      	b	0x204c <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__174>
    2050:      	brk	#0x1
    2054:      	mov	x1, #0x0                ; =0
    2058:      	ldr	x8, [x4, #0x30]
    205c:      	ldrb	w8, [x8, w0, uxtw]
    2060:      	b	0x20b0 <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__174+0x64>
    2064:      	ldr	x8, [x4, #0x30]
    2068:      	ubfiz	x9, x0, #2, #32
    206c:      	ldr	w8, [x8, x9]
    2070:      	tbnz	w8, #0x1f, 0x20a4 <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__174+0x58>
    2074:      	mov	x1, #0x0                ; =0
    2078:      	b	0x20b0 <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__174+0x64>
    207c:      	mov	x1, #0x0                ; =0
    2080:      	ldr	x8, [x4, #0x30]
    2084:      	ubfiz	x9, x0, #1, #32
    2088:      	ldrh	w8, [x8, x9]
    208c:      	b	0x20b0 <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__174+0x64>
    2090:      	ldr	x8, [x4, #0x30]
    2094:      	ubfiz	x9, x0, #2, #32
    2098:      	ldr	s0, [x8, x9]
    209c:      	fcvt	d0, s0
    20a0:      	b	0x20a8 <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__174+0x5c>
    20a4:      	ucvtf	d0, w8
    20a8:      	fmov	x8, d0
    20ac:      	mov	w1, #0x8                ; =8
    20b0:      	ldur	w9, [x4, #-0x4]
    20b4:      	sub	w9, w9, #0x1
    20b8:      	stur	w9, [x4, #-0x4]
    20bc:      	cmp	w9, #0x0
    20c0:      	b.le	0x20dc <_qjs_bc_exit_qjs_bc_cached_get_array_el_4__175+0x14>
    20c4:      	mov	x0, x8
    20c8:      	sub	x21, x21, #0x10
    20cc:      	ldrb	w9, [x20], #0x1
    20d0:      	ldr	x9, [x23, w9, uxtw #3]
    20d4:      	br	x9
    20d8:      	brk	#0x1
    20dc:      	stp	x0, xzr, [x21, #-0x10]
    20e0:      	mov	x0, x8
    20e4:      	mov	x5, #-0x1               ; =-1
    20e8:      	b	0x20e8 <_qjs_bc_exit_qjs_bc_cached_get_array_el_3__176>
    20ec:      	brk	#0x1
