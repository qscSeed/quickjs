       0:      	ldur	x9, [x21, #-0x18]
       4:      	ldur	x8, [x21, #-0x8]
       8:      	orr	x10, x8, x9
       c:      	cbnz	x10, 0x20 <ltmp0+0x20>
      10:      	ldur	w10, [x21, #-0x20]
      14:      	ldur	w11, [x21, #-0x10]
      18:      	adds	w0, w10, w11
      1c:      	b.vc	0x8c <_qjs_bc_exit_qjs_asm_handler_add_2__1+0x14>
      20:      	cbz	x9, 0x54 <_qjs_bc_exit_qjs_asm_handler_add_0__0+0x8>
      24:      	cmp	x9, #0x8
      28:      	b.ne	0x4c <_qjs_bc_exit_qjs_asm_handler_add_0__0>
      2c:      	ldur	d0, [x21, #-0x20]
      30:      	cmp	x8, #0x8
      34:      	b.eq	0x68 <_qjs_bc_exit_qjs_asm_handler_add_0__0+0x1c>
      38:      	cbnz	x8, 0x4c <_qjs_bc_exit_qjs_asm_handler_add_0__0>
      3c:      	ldur	s1, [x21, #-0x10]
      40:      	sshll.2d	v1, v1, #0x0
      44:      	scvtf	d1, d1
      48:      	b	0x6c <_qjs_bc_exit_qjs_asm_handler_add_0__0+0x20>
      4c:      	b	0x4c <_qjs_bc_exit_qjs_asm_handler_add_0__0>
      50:      	brk	#0x1
      54:      	ldur	s0, [x21, #-0x20]
      58:      	sshll.2d	v0, v0, #0x0
      5c:      	scvtf	d0, d0
      60:      	cmp	x8, #0x8
      64:      	b.ne	0x38 <ltmp0+0x38>
      68:      	ldur	d1, [x21, #-0x10]
      6c:      	fadd	d0, d0, d1
      70:      	fmov	x0, d0
      74:      	mov	w1, #0x8                ; =8
      78:      	sub	x21, x21, #0x10
      7c:      	ldrb	w9, [x20], #0x1
      80:      	ldr	x9, [x23, w9, uxtw #3]
      84:      	br	x9
      88:      	brk	#0x1
      8c:      	mov	x1, #0x0                ; =0
      90:      	sub	x21, x21, #0x10
      94:      	ldrb	w9, [x20], #0x1
      98:      	ldr	x9, [x23, w9, uxtw #3]
      9c:      	br	x9
      a0:      	brk	#0x1
