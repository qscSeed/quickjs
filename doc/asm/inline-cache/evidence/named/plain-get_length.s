
.obj-ic-named-v4/plain/gen/handlers.o:	file format mach-o arm64

Disassembly of section __TEXT,__text:

0000000000001ba8 <_qjs_asm_handler_get_length>:
    1ba8:      	ldp	x4, x5, [x21, #-0x10]
    1bac:      	cmn	x5, #0x1
    1bb0:      	b.ne	0x1cd4 <_qjs_bc_exit_qjs_asm_handler_get_length_4__157+0x8>
    1bb4:      	ldr	x8, [x4, #0x18]
    1bb8:      	ldr	x8, [x8, #0x38]
    1bbc:      	cbz	x8, 0x1d64 <_qjs_bc_exit_qjs_asm_handler_get_length_3__159+0x1c>
    1bc0:      	ldr	x9, [sp, #0x38]
    1bc4:      	ldr	x9, [x9, #0x60]
    1bc8:      	cbz	x9, 0x1d70 <_qjs_bc_exit_qjs_asm_handler_get_length_0__160+0x8>
    1bcc:      	ldr	x10, [x9, #0x20]
    1bd0:      	cbz	x10, 0x1d64 <_qjs_bc_exit_qjs_asm_handler_get_length_3__159+0x1c>
    1bd4:      	mov	x11, x20
    1bd8:      	ldr	w10, [x10, x11, lsl #2]
    1bdc:      	cbz	w10, 0x1d64 <_qjs_bc_exit_qjs_asm_handler_get_length_3__159+0x1c>
    1be0:      	add	x9, x9, x10
    1be4:      	ldr	x10, [x9, #0x10]
    1be8:      	cmp	x8, x10
    1bec:      	b.ne	0x1c0c <_qjs_asm_handler_get_length+0x64>
    1bf0:      	ldrh	w10, [x4, #0x12]
    1bf4:      	ldr	w11, [x9, #0x24]
    1bf8:      	cmp	w11, w10
    1bfc:      	b.eq	0x1d10 <_qjs_bc_exit_qjs_asm_handler_get_length_7__158+0x10>
    1c00:      	ldrh	w11, [x9, #0x20]
    1c04:      	cmp	w10, w11
    1c08:      	b.eq	0x1d64 <_qjs_bc_exit_qjs_asm_handler_get_length_3__159+0x1c>
    1c0c:      	ldrb	w10, [x9, #0xa]
    1c10:      	cmp	w10, #0x2
    1c14:      	b.ne	0x1d58 <_qjs_bc_exit_qjs_asm_handler_get_length_3__159+0x10>
    1c18:      	ldrb	w10, [x9, #0xb]
    1c1c:      	cmp	x10, #0x2
    1c20:      	b.lo	0x1d70 <_qjs_bc_exit_qjs_asm_handler_get_length_0__160+0x8>
    1c24:      	ldr	x9, [x9, #0x28]
    1c28:      	sub	x10, x10, #0x1
    1c2c:      	add	x9, x9, #0x2c
    1c30:      	b	0x1c40 <_qjs_asm_handler_get_length+0x98>
    1c34:      	add	x9, x9, #0x18
    1c38:      	subs	x10, x10, #0x1
    1c3c:      	b.eq	0x1d70 <_qjs_bc_exit_qjs_asm_handler_get_length_0__160+0x8>
    1c40:      	ldur	x11, [x9, #-0x14]
    1c44:      	cmp	x8, x11
    1c48:      	b.ne	0x1c34 <_qjs_asm_handler_get_length+0x8c>
    1c4c:      	ldrh	w11, [x4, #0x12]
    1c50:      	ldr	w12, [x9]
    1c54:      	cmp	w12, w11
    1c58:      	b.eq	0x1c6c <_qjs_asm_handler_get_length+0xc4>
    1c5c:      	ldurh	w12, [x9, #-0x4]
    1c60:      	cmp	w11, w12
    1c64:      	b.ne	0x1c34 <_qjs_asm_handler_get_length+0x8c>
    1c68:      	b	0x1d64 <_qjs_bc_exit_qjs_asm_handler_get_length_3__159+0x1c>
    1c6c:      	ldr	x8, [x4, #0x20]
    1c70:      	ldur	w9, [x9, #-0x8]
    1c74:      	add	x8, x8, x9, lsl #4
    1c78:      	ldp	x0, x1, [x8]
    1c7c:      	tbnz	x1, #0x3f, 0x1ca8 <_qjs_bc_exit_qjs_asm_handler_get_length_5__156+0x10>
    1c80:      	ldur	w8, [x4, #-0x4]
    1c84:      	sub	w8, w8, #0x1
    1c88:      	stur	w8, [x4, #-0x4]
    1c8c:      	cmp	w8, #0x0
    1c90:      	b.le	0x1cc8 <_qjs_bc_exit_qjs_asm_handler_get_length_5__156+0x30>
    1c94:      	stp	x0, x1, [x21, #-0x10]
