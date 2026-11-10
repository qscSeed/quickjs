       0:      	ldur	x9, [x21, #-0x18]
       4:      	ldur	x8, [x21, #-0x8]
       8:      	orr	x10, x8, x9
       c:      	cbnz	x10, 0x20 <ltmp0+0x20>
      10:      	ldur	w10, [x21, #-0x20]
      14:      	ldur	w11, [x21, #-0x10]
      18:      	adds	w0, w10, w11
      1c:      	b.vc	0xa8 <_qjs_bc_exit_qjs_asm_handler_add_2__2+0x14>
      20:      	cbz	x9, 0x70 <_qjs_bc_exit_qjs_asm_handler_add_0__1+0x8>
      24:      	cmp	x9, #0x8
      28:      	b.ne	0x68 <_qjs_bc_exit_qjs_asm_handler_add_0__1>
      2c:      	ldur	d0, [x21, #-0x20]
      30:      	cmp	x8, #0x8
      34:      	b.eq	0x84 <_qjs_bc_exit_qjs_asm_handler_add_0__1+0x1c>
      38:      	cbnz	x8, 0x68 <_qjs_bc_exit_qjs_asm_handler_add_0__1>
      3c:      	ldur	s1, [x21, #-0x10]
      40:      	sshll.2d	v1, v1, #0x0
      44:      	scvtf	d1, d1
      48:      	fadd	d0, d0, d1
      4c:      	fmov	x0, d0
      50:      	mov	w1, #0x8                ; =8
      54:      	sub	x21, x21, #0x10
      58:      	ldrb	w9, [x20], #0x1
      5c:      	ldr	x9, [x23, w9, uxtw #3]
      60:      	br	x9
      64:      	brk	#0x1
      68:      	b	0x68 <_qjs_bc_exit_qjs_asm_handler_add_0__1>
      6c:      	brk	#0x1
      70:      	ldur	s0, [x21, #-0x20]
      74:      	sshll.2d	v0, v0, #0x0
      78:      	scvtf	d0, d0
      7c:      	cmp	x8, #0x8
      80:      	b.ne	0x38 <ltmp0+0x38>
      84:      	ldur	d1, [x21, #-0x10]
      88:      	fadd	d0, d0, d1
      8c:      	fmov	x0, d0
      90:      	mov	w1, #0x8                ; =8
      94:      	sub	x21, x21, #0x10
      98:      	ldrb	w9, [x20], #0x1
      9c:      	ldr	x9, [x23, w9, uxtw #3]
      a0:      	br	x9
      a4:      	brk	#0x1
      a8:      	mov	x1, #0x0                ; =0
      ac:      	sub	x21, x21, #0x10
      b0:      	ldrb	w9, [x20], #0x1
      b4:      	ldr	x9, [x23, w9, uxtw #3]
      b8:      	br	x9
      bc:      	brk	#0x1
