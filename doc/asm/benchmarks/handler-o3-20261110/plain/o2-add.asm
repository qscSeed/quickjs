       0:      	ldur	x9, [x21, #-0x18]
       4:      	ldur	x8, [x21, #-0x8]
       8:      	orr	x10, x8, x9
       c:      	cbnz	x10, 0x20 <ltmp0+0x20>
      10:      	ldur	w10, [x21, #-0x20]
      14:      	ldur	w11, [x21, #-0x10]
      18:      	adds	w10, w10, w11
      1c:      	b.vc	0x90 <_qjs_bc_exit_qjs_asm_handler_add_2__1+0x14>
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
      70:      	stur	d0, [x21, #-0x20]
      74:      	mov	w8, #0x8                ; =8
      78:      	stur	x8, [x21, #-0x18]
      7c:      	sub	x21, x21, #0x10
      80:      	ldrb	w23, [x20], #0x1
      84:      	ldr	x9, [x22, w23, uxtw #3]
      88:      	br	x9
      8c:      	brk	#0x1
      90:      	stp	x10, xzr, [x21, #-0x20]
      94:      	sub	x21, x21, #0x10
      98:      	ldrb	w23, [x20], #0x1
      9c:      	ldr	x9, [x22, w23, uxtw #3]
      a0:      	br	x9
      a4:      	brk	#0x1
