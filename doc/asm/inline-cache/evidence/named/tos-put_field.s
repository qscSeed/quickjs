
.obj-ic-named-v4/tos/gen/handlers.o:	file format mach-o arm64

Disassembly of section __TEXT,__text:

0000000000009ef0 <_qjs_bc_cached_put_field>:
    9ef0:      	mov	x8, x1
    9ef4:      	ldp	x6, x2, [x21, #-0x20]
    9ef8:      	ldr	w9, [x20], #0x4
    9efc:      	cmn	x2, #0x1
    9f00:      	b.ne	0xa070 <_qjs_bc_exit_qjs_bc_cached_put_field_12__1010+0x14>
    9f04:      	ldr	x10, [x6, #0x18]
    9f08:      	ldr	x10, [x10, #0x38]
    9f0c:      	cbz	x10, 0x9fcc <_qjs_bc_cached_put_field+0xdc>
    9f10:      	ldr	x11, [sp, #0x38]
    9f14:      	ldr	x11, [x11, #0x60]
    9f18:      	cbz	x11, 0xa070 <_qjs_bc_exit_qjs_bc_cached_put_field_12__1010+0x14>
    9f1c:      	ldr	x12, [x11, #0x20]
    9f20:      	cbz	x12, 0x9fcc <_qjs_bc_cached_put_field+0xdc>
    9f24:      	mov	x13, x20
    9f28:      	ldr	w12, [x12, x13, lsl #2]
    9f2c:      	cbz	w12, 0x9fcc <_qjs_bc_cached_put_field+0xdc>
    9f30:      	add	x11, x11, x12
    9f34:      	ldr	x12, [x11, #0x10]
    9f38:      	cmp	x10, x12
    9f3c:      	b.ne	0x9f60 <_qjs_bc_cached_put_field+0x70>
    9f40:      	ldrh	w12, [x6, #0x12]
    9f44:      	orr	w13, w12, #0x10000
    9f48:      	ldr	w14, [x11, #0x24]
    9f4c:      	cmp	w14, w13
    9f50:      	b.eq	0xa134 <_qjs_bc_exit_qjs_bc_cached_put_field_5__1016+0x8>
    9f54:      	ldrh	w13, [x11, #0x20]
    9f58:      	cmp	w12, w13
    9f5c:      	b.eq	0x9fcc <_qjs_bc_cached_put_field+0xdc>
    9f60:      	ldrb	w12, [x11, #0xa]
    9f64:      	sub	w13, w12, #0x3
    9f68:      	cmp	w13, #0x2
    9f6c:      	b.lo	0x9fcc <_qjs_bc_cached_put_field+0xdc>
    9f70:      	cmp	w12, #0x2
    9f74:      	b.ne	0xa070 <_qjs_bc_exit_qjs_bc_cached_put_field_12__1010+0x14>
    9f78:      	ldrb	w12, [x11, #0xb]
    9f7c:      	cmp	x12, #0x2
    9f80:      	b.lo	0xa070 <_qjs_bc_exit_qjs_bc_cached_put_field_12__1010+0x14>
    9f84:      	ldr	x11, [x11, #0x28]
    9f88:      	sub	x12, x12, #0x1
    9f8c:      	add	x11, x11, #0x2c
    9f90:      	b	0x9fa0 <_qjs_bc_cached_put_field+0xb0>
    9f94:      	add	x11, x11, #0x18
    9f98:      	subs	x12, x12, #0x1
    9f9c:      	b.eq	0xa070 <_qjs_bc_exit_qjs_bc_cached_put_field_12__1010+0x14>
    9fa0:      	ldur	x13, [x11, #-0x14]
    9fa4:      	cmp	x10, x13
    9fa8:      	b.ne	0x9f94 <_qjs_bc_cached_put_field+0xa4>
    9fac:      	ldrh	w13, [x6, #0x12]
    9fb0:      	orr	w14, w13, #0x10000
    9fb4:      	ldr	w15, [x11]
    9fb8:      	cmp	w15, w14
    9fbc:      	b.eq	0xa0b8 <_qjs_bc_exit_qjs_bc_cached_put_field_9__1013+0x8>
    9fc0:      	ldurh	w14, [x11, #-0x4]
    9fc4:      	cmp	w13, w14
    9fc8:      	b.ne	0x9f94 <_qjs_bc_cached_put_field+0xa4>
    9fcc:      	ldr	x11, [x6, #0x18]
    9fd0:      	ldr	w10, [x11, #0x18]
    9fd4:      	and	w13, w10, w9
    9fd8:      	add	x12, x11, #0x40
    9fdc:      	ldr	w11, [x12, w13, uxtw #2]
    9fe0:      	cbz	w11, 0xa070 <_qjs_bc_exit_qjs_bc_cached_put_field_12__1010+0x14>
    9fe4:      	add	x10, x12, x10, lsl #2
    9fe8:      	add	x10, x10, #0x4
    9fec:      	sub	w11, w11, #0x1
    9ff0:      	add	x13, x10, w11, uxtw #3
    9ff4:      	ldp	w12, w13, [x13]
    9ff8:      	cmp	w13, w9
    9ffc:      	b.eq	0xa00c <_qjs_bc_cached_put_field+0x11c>
    a000:      	ands	w11, w12, #0x3ffffff
    a004:      	b.ne	0x9fec <_qjs_bc_cached_put_field+0xfc>
    a008:      	b	0xa070 <_qjs_bc_exit_qjs_bc_cached_put_field_12__1010+0x14>
    a00c:      	mov	w10, #-0x18000000       ; =-402653184
    a010:      	and	w10, w12, w10
    a014:      	mov	w12, #0x8000000         ; =134217728
    a018:      	cmp	w10, w12
    a01c:      	b.ne	0xa070 <_qjs_bc_exit_qjs_bc_cached_put_field_12__1010+0x14>
    a020:      	ldr	x9, [x6, #0x20]
    a024:      	add	x9, x9, x11, lsl #4
    a028:      	ldp	x4, x5, [x9]
    a02c:      	stp	x0, x8, [x9]
    a030:      	tbz	x5, #0x3f, 0xa048 <_qjs_bc_cached_put_field+0x158>
    a034:      	ldur	w9, [x4, #-0x4]
    a038:      	sub	w9, w9, #0x1
    a03c:      	stur	w9, [x4, #-0x4]
    a040:      	cmp	w9, #0x0
    a044:      	b.le	0xa0ac <_qjs_bc_exit_qjs_bc_cached_put_field_10__1012+0x8>
    a048:      	ldur	w9, [x6, #-0x4]
    a04c:      	sub	w9, w9, #0x1
    a050:      	stur	w9, [x6, #-0x4]
    a054:      	cmp	w9, #0x0
    a058:      	b.le	0xa090 <_qjs_bc_exit_qjs_bc_cached_put_field_0__1011+0x8>
