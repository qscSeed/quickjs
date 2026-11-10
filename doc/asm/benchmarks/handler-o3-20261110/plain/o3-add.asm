       0:      	ldur	x9, [x21, #-0x18]
       4:      	ldur	x8, [x21, #-0x8]
       8:      	orr	x10, x8, x9
       c:      	cbnz	x10, 0x20 <ltmp0+0x20>
      10:      	ldur	w10, [x21, #-0x20]
      14:      	ldur	w11, [x21, #-0x10]
      18:      	adds	w10, w10, w11
      1c:      	b.vc	0xb0 <_qjs_bc_exit_qjs_asm_handler_add_2__2+0x14>
      20:      	cbz	x9, 0x74 <_qjs_bc_exit_qjs_asm_handler_add_0__1+0x8>
      24:      	cmp	x9, #0x8
      28:      	b.ne	0x6c <_qjs_bc_exit_qjs_asm_handler_add_0__1>
      2c:      	ldur	d0, [x21, #-0x20]
      30:      	cmp	x8, #0x8
      34:      	b.eq	0x88 <_qjs_bc_exit_qjs_asm_handler_add_0__1+0x1c>
      38:      	cbnz	x8, 0x6c <_qjs_bc_exit_qjs_asm_handler_add_0__1>
      3c:      	ldur	s1, [x21, #-0x10]
      40:      	sshll.2d	v1, v1, #0x0
      44:      	scvtf	d1, d1
      48:      	fadd	d0, d0, d1
      4c:      	stur	d0, [x21, #-0x20]
      50:      	mov	w8, #0x8                ; =8
      54:      	stur	x8, [x21, #-0x18]
      58:      	sub	x21, x21, #0x10
      5c:      	ldrb	w23, [x20], #0x1
      60:      	ldr	x9, [x22, w23, uxtw #3]
      64:      	br	x9
      68:      	brk	#0x1
      6c:      	b	0x6c <_qjs_bc_exit_qjs_asm_handler_add_0__1>
      70:      	brk	#0x1
      74:      	ldur	s0, [x21, #-0x20]
      78:      	sshll.2d	v0, v0, #0x0
      7c:      	scvtf	d0, d0
      80:      	cmp	x8, #0x8
      84:      	b.ne	0x38 <ltmp0+0x38>
      88:      	ldur	d1, [x21, #-0x10]
      8c:      	fadd	d0, d0, d1
      90:      	stur	d0, [x21, #-0x20]
      94:      	mov	w8, #0x8                ; =8
      98:      	stur	x8, [x21, #-0x18]
      9c:      	sub	x21, x21, #0x10
      a0:      	ldrb	w23, [x20], #0x1
      a4:      	ldr	x9, [x22, w23, uxtw #3]
      a8:      	br	x9
      ac:      	brk	#0x1
      b0:      	stp	x10, xzr, [x21, #-0x20]
      b4:      	sub	x21, x21, #0x10
      b8:      	ldrb	w23, [x20], #0x1
      bc:      	ldr	x9, [x22, w23, uxtw #3]
      c0:      	br	x9
      c4:      	brk	#0x1
