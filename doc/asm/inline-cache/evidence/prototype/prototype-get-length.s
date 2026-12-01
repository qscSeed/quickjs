
.obj-ic-proto-v2/plain/gen/handlers.o:	file format mach-o arm64

Disassembly of section __TEXT,__text:

000000000000bb20 <_qjs_bc_resume_native_property_ic_get_length>:
    bb20:      	mov	x9, x21
    bb24:      	ldrb	w8, [x0, #0x12]
    bb28:      	sub	w10, w8, #0x3
    bb2c:      	cmp	w10, #0x4
    bb30:      	b.hs	0xbb70 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_3__1496+0x8>
    bb34:      	ldr	x10, [x0, #0x18]
    bb38:      	cbz	x10, 0xbb7c <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_0__1497+0x8>
    bb3c:      	ldr	w11, [x10, #0x4]
    bb40:      	cmp	w11, #0x1
    bb44:      	b.ne	0xbba4 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_2__1498+0x8>
    bb48:      	ldr	x10, [x10, #0x8]
    bb4c:      	cmp	w8, #0x5
    bb50:      	b.eq	0xbb94 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_0__1497+0x20>
    bb54:      	cmp	w8, #0x6
    bb58:      	b.ne	0xbbb4 <_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_1__1499+0x8>
    bb5c:      	ldur	x8, [x9, #-0x10]
    bb60:      	ldrsw	x0, [x8, #0x38]
    bb64:      	mov	x1, #0x0                ; =0
