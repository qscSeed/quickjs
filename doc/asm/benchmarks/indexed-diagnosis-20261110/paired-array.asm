     f84:      	ldp	x8, x9, [x21, #-0x10]
     f88:      	ldp	x4, x10, [x21, #-0x20]
     f8c:      	cmp	x9, #0x0
     f90:      	ccmn	x10, #0x1, #0x0, eq
     f94:      	b.eq	0xfa0 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__84+0x8>
     f98:      	b	0xf98 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__84>
     f9c:      	brk	#0x1
     fa0:      	ldrh	w9, [x4, #0x12]
     fa4:      	cmp	w9, #0x2
     fa8:      	b.ne	0x1004 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__85+0x14>
     fac:      	ldr	w9, [x4, #0x38]
     fb0:      	cmp	w9, w8
     fb4:      	b.ls	0xf98 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__84>
     fb8:      	ldr	x9, [x4, #0x30]
     fbc:      	ubfiz	x8, x8, #4, #32
     fc0:      	add	x8, x9, x8
     fc4:      	ldp	x0, x1, [x8]
     fc8:      	tbz	x1, #0x3f, 0xfd8 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__84+0x40>
     fcc:      	ldur	w8, [x0, #-0x4]
     fd0:      	add	w8, w8, #0x1
     fd4:      	stur	w8, [x0, #-0x4]
     fd8:      	ldur	w8, [x4, #-0x4]
     fdc:      	sub	w8, w8, #0x1
     fe0:      	stur	w8, [x4, #-0x4]
     fe4:      	cmp	w8, #0x0
     fe8:      	b.le	0x1054 <_qjs_bc_exit_qjs_asm_handler_get_array_el_2__85+0x64>
     fec:      	stp	x0, x1, [x21, #-0x20]
     ff0:      	sub	x21, x21, #0x10
     ff4:      	ldrb	w23, [x20], #0x1
     ff8:      	ldr	x9, [x22, w23, uxtw #3]
     ffc:      	br	x9
    1000:      	brk	#0x1
    1004:      	sub	w10, w9, #0x15
    1008:      	cmp	w10, #0xc
    100c:      	b.hs	0xf98 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__84>
    1010:      	ldr	w10, [x4, #0x38]
    1014:      	cmp	w10, w8
    1018:      	b.ls	0xf98 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__84>
    101c:      	cmp	w9, #0x18
    1020:      	b.le	0x1060 <_qjs_bc_exit_qjs_asm_handler_get_array_el_1__86+0x8>
    1024:      	cmp	w9, #0x1a
    1028:      	b.le	0x10b4 <_qjs_bc_exit_qjs_asm_handler_get_array_el_1__86+0x5c>
    102c:      	cmp	w9, #0x1b
    1030:      	b.eq	0x10e8 <_qjs_bc_exit_qjs_asm_handler_get_array_el_1__86+0x90>
    1034:      	cmp	w9, #0x1f
    1038:      	b.eq	0x1114 <_qjs_bc_exit_qjs_asm_handler_get_array_el_1__86+0xbc>
    103c:      	cmp	w9, #0x20
    1040:      	b.ne	0xf98 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__84>
    1044:      	ldr	x9, [x4, #0x30]
    1048:      	ubfiz	x8, x8, #3, #32
    104c:      	ldr	x0, [x9, x8]
    1050:      	b	0x1130 <_qjs_bc_exit_qjs_asm_handler_get_array_el_1__86+0xd8>
    1054:      	mov	x5, #-0x1               ; =-1
    1058:      	b	0x1058 <_qjs_bc_exit_qjs_asm_handler_get_array_el_1__86>
    105c:      	brk	#0x1
    1060:      	cmp	w9, #0x16
    1064:      	b.gt	0x108c <_qjs_bc_exit_qjs_asm_handler_get_array_el_1__86+0x34>
    1068:      	cmp	w9, #0x15
    106c:      	b.eq	0x10d8 <_qjs_bc_exit_qjs_asm_handler_get_array_el_1__86+0x80>
    1070:      	cmp	w9, #0x16
    1074:      	b.ne	0xf98 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__84>
    1078:      	mov	x1, #0x0                ; =0
    107c:      	ldr	x9, [x4, #0x30]
    1080:      	ldrsb	x8, [x9, w8, uxtw]
    1084:      	mov	w0, w8
    1088:      	b	0x1134 <_qjs_bc_exit_qjs_asm_handler_get_array_el_1__86+0xdc>
    108c:      	cmp	w9, #0x17
    1090:      	b.eq	0x10d8 <_qjs_bc_exit_qjs_asm_handler_get_array_el_1__86+0x80>
    1094:      	cmp	w9, #0x18
    1098:      	b.ne	0xf98 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__84>
    109c:      	mov	x1, #0x0                ; =0
    10a0:      	ldr	x9, [x4, #0x30]
    10a4:      	ubfiz	x8, x8, #1, #32
    10a8:      	ldrsh	x8, [x9, x8]
    10ac:      	mov	w0, w8
    10b0:      	b	0x1134 <_qjs_bc_exit_qjs_asm_handler_get_array_el_1__86+0xdc>
    10b4:      	cmp	w9, #0x19
    10b8:      	b.eq	0x1100 <_qjs_bc_exit_qjs_asm_handler_get_array_el_1__86+0xa8>
    10bc:      	cmp	w9, #0x1a
    10c0:      	b.ne	0xf98 <_qjs_bc_exit_qjs_asm_handler_get_array_el_0__84>
    10c4:      	mov	x1, #0x0                ; =0
    10c8:      	ldr	x9, [x4, #0x30]
    10cc:      	ubfiz	x8, x8, #2, #32
    10d0:      	ldr	w0, [x9, x8]
    10d4:      	b	0x1134 <_qjs_bc_exit_qjs_asm_handler_get_array_el_1__86+0xdc>
    10d8:      	mov	x1, #0x0                ; =0
    10dc:      	ldr	x9, [x4, #0x30]
    10e0:      	ldrb	w0, [x9, w8, uxtw]
    10e4:      	b	0x1134 <_qjs_bc_exit_qjs_asm_handler_get_array_el_1__86+0xdc>
    10e8:      	ldr	x9, [x4, #0x30]
    10ec:      	ubfiz	x8, x8, #2, #32
    10f0:      	ldr	w0, [x9, x8]
    10f4:      	tbnz	w0, #0x1f, 0x1128 <_qjs_bc_exit_qjs_asm_handler_get_array_el_1__86+0xd0>
    10f8:      	mov	x1, #0x0                ; =0
    10fc:      	b	0x1134 <_qjs_bc_exit_qjs_asm_handler_get_array_el_1__86+0xdc>
    1100:      	mov	x1, #0x0                ; =0
    1104:      	ldr	x9, [x4, #0x30]
    1108:      	ubfiz	x8, x8, #1, #32
    110c:      	ldrh	w0, [x9, x8]
    1110:      	b	0x1134 <_qjs_bc_exit_qjs_asm_handler_get_array_el_1__86+0xdc>
    1114:      	ldr	x9, [x4, #0x30]
    1118:      	ubfiz	x8, x8, #2, #32
    111c:      	ldr	s0, [x9, x8]
    1120:      	fcvt	d0, s0
    1124:      	b	0x112c <_qjs_bc_exit_qjs_asm_handler_get_array_el_1__86+0xd4>
    1128:      	ucvtf	d0, w0
    112c:      	fmov	x0, d0
    1130:      	mov	w1, #0x8                ; =8
    1134:      	ldur	w8, [x4, #-0x4]
    1138:      	sub	w8, w8, #0x1
    113c:      	stur	w8, [x4, #-0x4]
    1140:      	cmp	w8, #0x0
    1144:      	b.le	0x1160 <_qjs_bc_exit_qjs_asm_handler_get_array_el_4__87+0x14>
    1148:      	stp	x0, x1, [x21, #-0x20]
    114c:      	sub	x21, x21, #0x10
    1150:      	ldrb	w23, [x20], #0x1
    1154:      	ldr	x9, [x22, w23, uxtw #3]
    1158:      	br	x9
    115c:      	brk	#0x1
    1160:      	mov	x5, #-0x1               ; =-1
    1164:      	b	0x1164 <_qjs_bc_exit_qjs_asm_handler_get_array_el_3__88>
    1168:      	brk	#0x1
