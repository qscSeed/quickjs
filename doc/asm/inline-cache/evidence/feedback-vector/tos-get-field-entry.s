
.obj-ic-vector/tos/gen/handlers.o:	file format mach-o arm64

Disassembly of section __TEXT,__text:

0000000000002028 <_qjs_asm_handler_get_field>:
    2028: a97f26a4     	ldp	x4, x9, [x21, #-0x10]
    202c: b8404688     	ldr	w8, [x20], #0x4
    2030: b840468a     	ldr	w10, [x20], #0x4
    2034: b100053f     	cmn	x9, #0x1
    2038: 54001141     	b.ne	0x2260 <_qjs_bc_exit_qjs_asm_handler_get_field_2__214+0x10>
    203c: f9400c89     	ldr	x9, [x4, #0x18]
    2040: f9401d29     	ldr	x9, [x9, #0x38]
    2044: b40010e9     	cbz	x9, 0x2260 <_qjs_bc_exit_qjs_asm_handler_get_field_2__214+0x10>
    2048: f9401feb     	ldr	x11, [sp, #0x38]
    204c: f940316b     	ldr	x11, [x11, #0x60]
    2050: b400174b     	cbz	x11, 0x2338 <_qjs_bc_exit_qjs_asm_handler_get_field_10__219+0x8>
    2054: b940016c     	ldr	w12, [x11]
    2058: 6b0c015f     	cmp	w10, w12
    205c: 54001022     	b.hs	0x2260 <_qjs_bc_exit_qjs_asm_handler_get_field_2__214+0x10>
    2060: 2a0a03ea     	mov	w10, w10
    2064: 8b0a196a     	add	x10, x11, x10, lsl #6
    2068: aa0a03e0     	mov	x0, x10
    206c: f8428c0b     	ldr	x11, [x0, #0x28]!
    2070: eb0b013f     	cmp	x9, x11
    2074: 54000101     	b.ne	0x2094 <_qjs_asm_handler_get_field+0x6c>
    2078: 7940248b     	ldrh	w11, [x4, #0x12]
    207c: b9403d4c     	ldr	w12, [x10, #0x3c]
    2080: 6b0b019f     	cmp	w12, w11
    2084: 54000720     	b.eq	0x2168 <_qjs_bc_exit_qjs_asm_handler_get_field_11__210+0x8>
    2088: 7940714c     	ldrh	w12, [x10, #0x38]
    208c: 6b0c017f     	cmp	w11, w12
    2090: 540008e0     	b.eq	0x21ac <_qjs_bc_exit_qjs_asm_handler_get_field_3__211+0x10>
    2094: 3940894b     	ldrb	w11, [x10, #0x22]
    2098: 7100097f     	cmp	w11, #0x2
    209c: 540008e1     	b.ne	0x21b8 <_qjs_bc_exit_qjs_asm_handler_get_field_4__212+0x8>
    20a0: 39408d4b     	ldrb	w11, [x10, #0x23]
    20a4: f100097f     	cmp	x11, #0x2
    20a8: 54001483     	b.lo	0x2338 <_qjs_bc_exit_qjs_asm_handler_get_field_10__219+0x8>
    20ac: f940254c     	ldr	x12, [x10, #0x48]
    20b0: d100056a     	sub	x10, x11, #0x1
    20b4: 91008180     	add	x0, x12, #0x20
    20b8: 9100d18b     	add	x11, x12, #0x34
    20bc: 14000005     	b	0x20d0 <_qjs_asm_handler_get_field+0xa8>
    20c0: 91008000     	add	x0, x0, #0x20
    20c4: 9100816b     	add	x11, x11, #0x20
    20c8: f100054a     	subs	x10, x10, #0x1
    20cc: 54001360     	b.eq	0x2338 <_qjs_bc_exit_qjs_asm_handler_get_field_10__219+0x8>
    20d0: f85ec16c     	ldur	x12, [x11, #-0x14]
    20d4: eb0c013f     	cmp	x9, x12
    20d8: 54ffff41     	b.ne	0x20c0 <_qjs_asm_handler_get_field+0x98>
    20dc: 7940248c     	ldrh	w12, [x4, #0x12]
    20e0: b940016d     	ldr	w13, [x11]
    20e4: 6b0c01bf     	cmp	w13, w12
    20e8: 540000e0     	b.eq	0x2104 <_qjs_bc_exit_qjs_asm_handler_get_field_13__208+0x8>
    20ec: 785fc16d     	ldurh	w13, [x11, #-0x4]
    20f0: 6b0d019f     	cmp	w12, w13
    20f4: 54fffe61     	b.ne	0x20c0 <_qjs_asm_handler_get_field+0x98>
    20f8: 2a0803e1     	mov	w1, w8
