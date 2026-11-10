    1d0c:      	ldur	x8, [x21, #-0x18]
    1d10:      	ldur	x9, [x21, #-0x8]
    1d14:      	cmn	x8, #0x1
    1d18:      	ccmp	x9, #0x0, #0x0, eq
    1d1c:      	b.eq	0x1d28 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__167+0x8>
    1d20:      	b	0x1d20 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__167>
    1d24:      	brk	#0x1
    1d28:      	ldur	x4, [x21, #-0x20]
    1d2c:      	ldur	w8, [x21, #-0x10]
    1d30:      	ldrh	w9, [x4, #0x12]
    1d34:      	cmp	w9, #0x2
    1d38:      	b.ne	0x1d78 <_qjs_bc_exit_qjs_asm_handler_get_array_el_1__168+0x8>
    1d3c:      	ldr	w9, [x4, #0x38]
    1d40:      	cmp	w8, w9
    1d44:      	b.hs	0x1d20 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__167>
    1d48:      	ldr	x9, [x4, #0x30]
    1d4c:      	add	x8, x9, x8, lsl #4
    1d50:      	ldp	x0, x1, [x8]
    1d54:      	tbnz	x1, #0x3f, 0x1dc4 <_qjs_bc_exit_qjs_asm_handler_get_array_el_1__168+0x54>
    1d58:      	mov	x5, #-0x1               ; =-1
    1d5c:      	ldur	w8, [x4, #-0x4]
    1d60:      	sub	w8, w8, #0x1
    1d64:      	stur	w8, [x4, #-0x4]
    1d68:      	cmp	w8, #0x0
    1d6c:      	b.gt	0x1dd8 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__169>
    1d70:      	b	0x1d70 <_qjs_bc_exit_qjs_asm_handler_get_array_el_1__168>
    1d74:      	brk	#0x1
    1d78:      	sub	w10, w9, #0x15
    1d7c:      	cmp	w10, #0xc
    1d80:      	b.hs	0x1d20 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__167>
    1d84:      	ldr	w10, [x4, #0x38]
    1d88:      	cmp	w8, w10
    1d8c:      	b.hs	0x1d20 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__167>
    1d90:      	cmp	w9, #0x18
    1d94:      	b.le	0x1dec <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__169+0x14>
    1d98:      	cmp	w9, #0x1a
    1d9c:      	b.le	0x1e44 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__169+0x6c>
    1da0:      	cmp	w9, #0x1b
    1da4:      	b.eq	0x1e74 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__169+0x9c>
    1da8:      	cmp	w9, #0x1f
    1dac:      	b.eq	0x1e98 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__169+0xc0>
    1db0:      	cmp	w9, #0x20
    1db4:      	b.ne	0x1d20 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__167>
    1db8:      	ldr	x9, [x4, #0x30]
    1dbc:      	ldr	x0, [x9, x8, lsl #3]
    1dc0:      	b	0x1eb0 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__169+0xd8>
    1dc4:      	ldur	w8, [x0, #-0x4]
    1dc8:      	add	w8, w8, #0x1
    1dcc:      	stur	w8, [x0, #-0x4]
    1dd0:      	ldur	x5, [x21, #-0x18]
    1dd4:      	tbnz	x5, #0x3f, 0x1e18 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__169+0x40>
    1dd8:      	sub	x21, x21, #0x10
    1ddc:      	ldrb	w9, [x20], #0x1
    1de0:      	ldr	x9, [x23, w9, uxtw #3]
    1de4:      	br	x9
    1de8:      	brk	#0x1
    1dec:      	cmp	w9, #0x16
    1df0:      	b.gt	0x1e20 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__169+0x48>
    1df4:      	cmp	w9, #0x15
    1df8:      	b.eq	0x1e64 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__169+0x8c>
    1dfc:      	cmp	w9, #0x16
    1e00:      	b.ne	0x1d20 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__167>
    1e04:      	mov	x1, #0x0                ; =0
    1e08:      	ldr	x9, [x4, #0x30]
    1e0c:      	ldrsb	x8, [x9, x8]
    1e10:      	mov	w0, w8
    1e14:      	b	0x1eb4 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__169+0xdc>
    1e18:      	ldur	x4, [x21, #-0x20]
    1e1c:      	b	0x1d5c <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__167+0x3c>
    1e20:      	cmp	w9, #0x17
    1e24:      	b.eq	0x1e64 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__169+0x8c>
    1e28:      	cmp	w9, #0x18
    1e2c:      	b.ne	0x1d20 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__167>
    1e30:      	mov	x1, #0x0                ; =0
    1e34:      	ldr	x9, [x4, #0x30]
    1e38:      	ldrsh	x8, [x9, x8, lsl #1]
    1e3c:      	mov	w0, w8
    1e40:      	b	0x1eb4 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__169+0xdc>
    1e44:      	cmp	w9, #0x19
    1e48:      	b.eq	0x1e88 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__169+0xb0>
    1e4c:      	cmp	w9, #0x1a
    1e50:      	b.ne	0x1d20 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__167>
    1e54:      	mov	x1, #0x0                ; =0
    1e58:      	ldr	x9, [x4, #0x30]
    1e5c:      	ldr	w0, [x9, x8, lsl #2]
    1e60:      	b	0x1eb4 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__169+0xdc>
    1e64:      	mov	x1, #0x0                ; =0
    1e68:      	ldr	x9, [x4, #0x30]
    1e6c:      	ldrb	w0, [x9, x8]
    1e70:      	b	0x1eb4 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__169+0xdc>
    1e74:      	ldr	x9, [x4, #0x30]
    1e78:      	ldr	w0, [x9, x8, lsl #2]
    1e7c:      	tbnz	w0, #0x1f, 0x1ea8 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__169+0xd0>
    1e80:      	mov	x1, #0x0                ; =0
    1e84:      	b	0x1eb4 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__169+0xdc>
    1e88:      	mov	x1, #0x0                ; =0
    1e8c:      	ldr	x9, [x4, #0x30]
    1e90:      	ldrh	w0, [x9, x8, lsl #1]
    1e94:      	b	0x1eb4 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__169+0xdc>
    1e98:      	ldr	x9, [x4, #0x30]
    1e9c:      	ldr	s0, [x9, x8, lsl #2]
    1ea0:      	fcvt	d0, s0
    1ea4:      	b	0x1eac <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__169+0xd4>
    1ea8:      	ucvtf	d0, w0
    1eac:      	fmov	x0, d0
    1eb0:      	mov	w1, #0x8                ; =8
    1eb4:      	ldur	w8, [x4, #-0x4]
    1eb8:      	sub	w8, w8, #0x1
    1ebc:      	stur	w8, [x4, #-0x4]
    1ec0:      	cmp	w8, #0x0
    1ec4:      	b.le	0x1edc <_qjs_bc_exit_qjs_asm_handler_get_array_el_4__170+0x14>
    1ec8:      	sub	x21, x21, #0x10
    1ecc:      	ldrb	w9, [x20], #0x1
    1ed0:      	ldr	x9, [x23, w9, uxtw #3]
    1ed4:      	br	x9
    1ed8:      	brk	#0x1
    1edc:      	mov	x5, #-0x1               ; =-1
    1ee0:      	b	0x1ee0 <_qjs_bc_exit_qjs_asm_handler_get_array_el_3__171>
    1ee4:      	brk	#0x1
