
.obj-cache-cause/assembly/parent.o:	file format mach-o arm64

Disassembly of section __TEXT,__text:

000000000001b988 <_js_asm_rt_set_key>:
   1b988:      	sub	sp, sp, #0x80
   1b98c:      	stp	x26, x25, [sp, #0x30]
   1b990:      	stp	x24, x23, [sp, #0x40]
   1b994:      	stp	x22, x21, [sp, #0x50]
   1b998:      	stp	x20, x19, [sp, #0x60]
   1b99c:      	stp	x29, x30, [sp, #0x70]
   1b9a0:      	add	x29, sp, #0x70
   1b9a4:      	ldp	x8, x9, [x0, #0x38]
   1b9a8:      	ldr	x19, [x8, #0x48]
   1b9ac:      	ldr	x8, [x0]
   1b9b0:      	str	x8, [x9, #0x30]
   1b9b4:      	cmn	w2, #0x1
   1b9b8:      	b.ne	0x1bb04 <_js_asm_rt_set_key+0x17c>
   1b9bc:      	mov	x20, x0
   1b9c0:      	cbnz	w4, 0x1b9d0 <_js_asm_rt_set_key+0x48>
   1b9c4:      	ldrh	w8, [x1, #0x12]
   1b9c8:      	cmp	w8, #0x1
   1b9cc:      	b.ne	0x1bb04 <_js_asm_rt_set_key+0x17c>
   1b9d0:      	mov	x24, x1
   1b9d4:      	mov	x25, x2
   1b9d8:      	mov	x22, x5
   1b9dc:      	mov	x23, x6
   1b9e0:      	mov	x0, x19
   1b9e4:      	mov	x1, x3
   1b9e8:      	mov	x2, x4
   1b9ec:      	mov	x21, x4
   1b9f0:      	mov	x26, x3
   1b9f4:      	bl	0x1b9f4 <_js_asm_rt_set_key+0x6c>
   1b9f8:      	mov	x2, x21
   1b9fc:      	mov	x21, x0
   1ba00:      	cmn	w2, #0x9
   1ba04:      	b.lo	0x1ba20 <_js_asm_rt_set_key+0x98>
   1ba08:      	mov	x1, x26
   1ba0c:      	ldur	w8, [x26, #-0x4]
   1ba10:      	sub	w8, w8, #0x1
   1ba14:      	stur	w8, [x26, #-0x4]
   1ba18:      	cmp	w8, #0x0
   1ba1c:      	b.le	0x1bb28 <_js_asm_rt_set_key+0x1a0>
   1ba20:      	cbz	w21, 0x1bb34 <_js_asm_rt_set_key+0x1ac>
   1ba24:      	ldr	x0, [x19, #0x10]
   1ba28:      	ldr	x1, [x20, #0x38]
   1ba2c:      	ldr	w8, [x20]
   1ba30:      	ldr	w9, [x1, #0x18]
   1ba34:      	sub	w8, w8, w9
   1ba38:      	sub	w2, w8, #0x5
   1ba3c:      	mov	x3, x24
   1ba40:      	mov	x4, x25
   1ba44:      	mov	x5, x21
   1ba48:      	mov	w6, #0x1                ; =1
   1ba4c:      	mov	w7, #0x1                ; =1
   1ba50:      	bl	0x1ba50 <_js_asm_rt_set_key+0xc8>
   1ba54:      	ldr	w8, [x20]
   1ba58:      	ldr	x9, [x20, #0x38]
   1ba5c:      	ldr	w9, [x9, #0x18]
   1ba60:      	sub	w8, w8, w9
   1ba64:      	sub	w1, w8, #0x5
   1ba68:      	add	x8, sp, #0x10
   1ba6c:      	mov	x0, x19
   1ba70:      	mov	x2, x24
   1ba74:      	mov	x3, x25
   1ba78:      	mov	x4, x21
   1ba7c:      	mov	w5, #0x1                ; =1
   1ba80:      	bl	0x1ba80 <_js_asm_rt_set_key+0xf8>
   1ba84:      	mov	w8, #0x8000             ; =32768
   1ba88:      	str	w8, [sp]
   1ba8c:      	mov	x0, x19
   1ba90:      	mov	x1, x24
   1ba94:      	mov	x2, x25
   1ba98:      	mov	x3, x21
   1ba9c:      	mov	x4, x22
   1baa0:      	mov	x5, x23
   1baa4:      	mov	x6, x24
   1baa8:      	mov	x7, x25
   1baac:      	bl	0x1baac <_js_asm_rt_set_key+0x124>
   1bab0:      	mov	x22, x0
   1bab4:      	ldr	x1, [x20, #0x38]
   1bab8:      	add	x2, sp, #0x10
   1babc:      	mov	x0, x19
   1bac0:      	mov	x3, x24
   1bac4:      	mov	x4, x25
   1bac8:      	mov	x5, x21
   1bacc:      	mov	x6, x22
   1bad0:      	bl	0x1bad0 <_js_asm_rt_set_key+0x148>
   1bad4:      	cmp	w21, #0xfd
   1bad8:      	b.lt	0x1bb64 <_js_asm_rt_set_key+0x1dc>
   1badc:      	ldr	x0, [x19, #0x10]
   1bae0:      	ldr	x8, [x0, #0x448]
   1bae4:      	ldr	x1, [x8, w21, uxtw #3]
   1bae8:      	ldur	w8, [x1, #-0x4]
   1baec:      	sub	w8, w8, #0x1
   1baf0:      	stur	w8, [x1, #-0x4]
   1baf4:      	cmp	w8, #0x0
   1baf8:      	b.gt	0x1bb64 <_js_asm_rt_set_key+0x1dc>
   1bafc:      	bl	0x1bafc <_js_asm_rt_set_key+0x174>
   1bb00:      	b	0x1bb64 <_js_asm_rt_set_key+0x1dc>
   1bb04:      	mov	x0, x19
   1bb08:      	mov	w7, #0x8000             ; =32768
   1bb0c:      	ldp	x29, x30, [sp, #0x70]
   1bb10:      	ldp	x20, x19, [sp, #0x60]
   1bb14:      	ldp	x22, x21, [sp, #0x50]
   1bb18:      	ldp	x24, x23, [sp, #0x40]
   1bb1c:      	ldp	x26, x25, [sp, #0x30]
   1bb20:      	add	sp, sp, #0x80
   1bb24:      	b	0x1bb24 <_js_asm_rt_set_key+0x19c>
   1bb28:      	ldr	x0, [x19, #0x10]
   1bb2c:      	bl	0x1bb2c <_js_asm_rt_set_key+0x1a4>
   1bb30:      	cbnz	w21, 0x1ba24 <_js_asm_rt_set_key+0x9c>
   1bb34:      	cmn	w23, #0x9
   1bb38:      	b.lo	0x1bb60 <_js_asm_rt_set_key+0x1d8>
   1bb3c:      	ldur	w8, [x22, #-0x4]
   1bb40:      	sub	w8, w8, #0x1
   1bb44:      	stur	w8, [x22, #-0x4]
   1bb48:      	cmp	w8, #0x0
   1bb4c:      	b.gt	0x1bb60 <_js_asm_rt_set_key+0x1d8>
   1bb50:      	ldr	x0, [x19, #0x10]
   1bb54:      	mov	x1, x22
   1bb58:      	mov	x2, x23
   1bb5c:      	bl	0x1bb5c <_js_asm_rt_set_key+0x1d4>
   1bb60:      	mov	w22, #-0x1              ; =-1
   1bb64:      	mov	x0, x22
   1bb68:      	ldp	x29, x30, [sp, #0x70]
   1bb6c:      	ldp	x20, x19, [sp, #0x60]
   1bb70:      	ldp	x22, x21, [sp, #0x50]
   1bb74:      	ldp	x24, x23, [sp, #0x40]
   1bb78:      	ldp	x26, x25, [sp, #0x30]
   1bb7c:      	add	sp, sp, #0x80
   1bb80:      	ret
