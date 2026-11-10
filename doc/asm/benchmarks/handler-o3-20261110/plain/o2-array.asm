     f84:      	ldur	x8, [x21, #-0x18]
     f88:      	ldur	x9, [x21, #-0x8]
     f8c:      	cmn	x8, #0x1
     f90:      	ccmp	x9, #0x0, #0x0, eq
     f94:      	b.eq	0xfa0 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__84+0x8>
     f98:      	b	0xf98 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__84>
     f9c:      	brk	#0x1
     fa0:      	ldur	x4, [x21, #-0x20]
     fa4:      	ldur	w8, [x21, #-0x10]
     fa8:      	ldrh	w9, [x4, #0x12]
     fac:      	cmp	w9, #0x2
     fb0:      	b.ne	0xff0 <_qjs_bc_exit_qjs_asm_handler_get_array_el_1__85+0x8>
     fb4:      	ldr	w9, [x4, #0x38]
     fb8:      	cmp	w8, w9
     fbc:      	b.hs	0xf98 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__84>
     fc0:      	ldr	x9, [x4, #0x30]
     fc4:      	add	x8, x9, x8, lsl #4
     fc8:      	ldp	x0, x1, [x8]
     fcc:      	tbnz	x1, #0x3f, 0x103c <_qjs_bc_exit_qjs_asm_handler_get_array_el_1__85+0x54>
     fd0:      	mov	x5, #-0x1               ; =-1
     fd4:      	ldur	w8, [x4, #-0x4]
     fd8:      	sub	w8, w8, #0x1
     fdc:      	stur	w8, [x4, #-0x4]
     fe0:      	cmp	w8, #0x0
     fe4:      	b.gt	0x1050 <_qjs_bc_exit_qjs_asm_handler_get_array_el_1__85+0x68>
     fe8:      	b	0xfe8 <_qjs_bc_exit_qjs_asm_handler_get_array_el_1__85>
     fec:      	brk	#0x1
     ff0:      	sub	w10, w9, #0x15
     ff4:      	cmp	w10, #0xc
     ff8:      	b.hs	0xf98 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__84>
     ffc:      	ldr	w10, [x4, #0x38]
    1000:      	cmp	w8, w10
    1004:      	b.hs	0xf98 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__84>
    1008:      	cmp	w9, #0x18
    100c:      	b.le	0x1068 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__86+0x14>
    1010:      	cmp	w9, #0x1a
    1014:      	b.le	0x10c0 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__86+0x6c>
    1018:      	cmp	w9, #0x1b
    101c:      	b.eq	0x10f0 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__86+0x9c>
    1020:      	cmp	w9, #0x1f
    1024:      	b.eq	0x1114 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__86+0xc0>
    1028:      	cmp	w9, #0x20
    102c:      	b.ne	0xf98 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__84>
    1030:      	ldr	x9, [x4, #0x30]
    1034:      	ldr	x0, [x9, x8, lsl #3]
    1038:      	b	0x112c <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__86+0xd8>
    103c:      	ldur	w8, [x0, #-0x4]
    1040:      	add	w8, w8, #0x1
    1044:      	stur	w8, [x0, #-0x4]
    1048:      	ldur	x5, [x21, #-0x18]
    104c:      	tbnz	x5, #0x3f, 0x1094 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__86+0x40>
    1050:      	stp	x0, x1, [x21, #-0x20]
    1054:      	sub	x21, x21, #0x10
    1058:      	ldrb	w23, [x20], #0x1
    105c:      	ldr	x9, [x22, w23, uxtw #3]
    1060:      	br	x9
    1064:      	brk	#0x1
    1068:      	cmp	w9, #0x16
    106c:      	b.gt	0x109c <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__86+0x48>
    1070:      	cmp	w9, #0x15
    1074:      	b.eq	0x10e0 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__86+0x8c>
    1078:      	cmp	w9, #0x16
    107c:      	b.ne	0xf98 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__84>
    1080:      	mov	x1, #0x0                ; =0
    1084:      	ldr	x9, [x4, #0x30]
    1088:      	ldrsb	x8, [x9, x8]
    108c:      	mov	w0, w8
    1090:      	b	0x1130 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__86+0xdc>
    1094:      	ldur	x4, [x21, #-0x20]
    1098:      	b	0xfd4 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__84+0x3c>
    109c:      	cmp	w9, #0x17
    10a0:      	b.eq	0x10e0 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__86+0x8c>
    10a4:      	cmp	w9, #0x18
    10a8:      	b.ne	0xf98 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__84>
    10ac:      	mov	x1, #0x0                ; =0
    10b0:      	ldr	x9, [x4, #0x30]
    10b4:      	ldrsh	x8, [x9, x8, lsl #1]
    10b8:      	mov	w0, w8
    10bc:      	b	0x1130 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__86+0xdc>
    10c0:      	cmp	w9, #0x19
    10c4:      	b.eq	0x1104 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__86+0xb0>
    10c8:      	cmp	w9, #0x1a
    10cc:      	b.ne	0xf98 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__84>
    10d0:      	mov	x1, #0x0                ; =0
    10d4:      	ldr	x9, [x4, #0x30]
    10d8:      	ldr	w0, [x9, x8, lsl #2]
    10dc:      	b	0x1130 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__86+0xdc>
    10e0:      	mov	x1, #0x0                ; =0
    10e4:      	ldr	x9, [x4, #0x30]
    10e8:      	ldrb	w0, [x9, x8]
    10ec:      	b	0x1130 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__86+0xdc>
    10f0:      	ldr	x9, [x4, #0x30]
    10f4:      	ldr	w0, [x9, x8, lsl #2]
    10f8:      	tbnz	w0, #0x1f, 0x1124 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__86+0xd0>
    10fc:      	mov	x1, #0x0                ; =0
    1100:      	b	0x1130 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__86+0xdc>
    1104:      	mov	x1, #0x0                ; =0
    1108:      	ldr	x9, [x4, #0x30]
    110c:      	ldrh	w0, [x9, x8, lsl #1]
    1110:      	b	0x1130 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__86+0xdc>
    1114:      	ldr	x9, [x4, #0x30]
    1118:      	ldr	s0, [x9, x8, lsl #2]
    111c:      	fcvt	d0, s0
    1120:      	b	0x1128 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__86+0xd4>
    1124:      	ucvtf	d0, w0
    1128:      	fmov	x0, d0
    112c:      	mov	w1, #0x8                ; =8
    1130:      	ldur	w8, [x4, #-0x4]
    1134:      	sub	w8, w8, #0x1
    1138:      	stur	w8, [x4, #-0x4]
    113c:      	cmp	w8, #0x0
    1140:      	b.le	0x115c <_qjs_bc_exit_qjs_asm_handler_get_array_el_4__87+0x14>
    1144:      	stp	x0, x1, [x21, #-0x20]
    1148:      	sub	x21, x21, #0x10
    114c:      	ldrb	w23, [x20], #0x1
    1150:      	ldr	x9, [x22, w23, uxtw #3]
    1154:      	br	x9
    1158:      	brk	#0x1
    115c:      	mov	x5, #-0x1               ; =-1
    1160:      	b	0x1160 <_qjs_bc_exit_qjs_asm_handler_get_array_el_3__88>
    1164:      	brk	#0x1
