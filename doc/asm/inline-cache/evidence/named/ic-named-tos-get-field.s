
.obj-ic-named/tos/gen/handlers.o:	file format mach-o arm64

Disassembly of section __TEXT,__text:

00000000000024bc <_qjs_bc_cached_get_field>:
    24bc:      	mov	x4, x0
    24c0:      	ldr	w8, [x20], #0x4
    24c4:      	cmn	x1, #0x1
    24c8:      	b.ne	0x2704 <_qjs_bc_exit_qjs_bc_cached_get_field_5__235+0x8>
    24cc:      	ldr	x9, [x4, #0x18]
    24d0:      	ldr	x9, [x9, #0x38]
    24d4:      	cbz	x9, 0x25d0 <_qjs_bc_exit_qjs_bc_cached_get_field_7__228+0x74>
    24d8:      	ldr	x10, [sp, #0x38]
    24dc:      	ldr	x10, [x10, #0x60]
    24e0:      	cbz	x10, 0x26ec <_qjs_bc_exit_qjs_bc_cached_get_field_3__234+0x8>
    24e4:      	ldr	x11, [x10, #0x18]
    24e8:      	cbz	x11, 0x25d0 <_qjs_bc_exit_qjs_bc_cached_get_field_7__228+0x74>
    24ec:      	mov	x12, x20
    24f0:      	ldr	x13, [x10, #0x10]
    24f4:      	sub	x12, x12, x13
    24f8:      	ldr	w11, [x11, x12, lsl #2]
    24fc:      	cbz	w11, 0x25d0 <_qjs_bc_exit_qjs_bc_cached_get_field_7__228+0x74>
    2500:      	add	x10, x10, x11
    2504:      	ldr	x11, [x10, #0x10]
    2508:      	cmp	x9, x11
    250c:      	b.ne	0x256c <_qjs_bc_exit_qjs_bc_cached_get_field_7__228+0x10>
    2510:      	ldrh	w11, [x4, #0x12]
    2514:      	ldrh	w12, [x10, #0x20]
    2518:      	cmp	w11, w12
    251c:      	b.ne	0x256c <_qjs_bc_exit_qjs_bc_cached_get_field_7__228+0x10>
    2520:      	ldrb	w9, [x10, #0x22]
    2524:      	cbnz	w9, 0x25d0 <_qjs_bc_exit_qjs_bc_cached_get_field_7__228+0x74>
    2528:      	ldr	x8, [x4, #0x20]
    252c:      	ldr	w9, [x10, #0x1c]
    2530:      	add	x8, x8, x9, lsl #4
    2534:      	ldp	x0, x1, [x8]
    2538:      	tbz	x1, #0x3f, 0x2548 <_qjs_bc_cached_get_field+0x8c>
    253c:      	ldur	w8, [x0, #-0x4]
    2540:      	add	w8, w8, #0x1
    2544:      	stur	w8, [x0, #-0x4]
    2548:      	ldur	w8, [x4, #-0x4]
    254c:      	sub	w8, w8, #0x1
    2550:      	stur	w8, [x4, #-0x4]
    2554:      	cmp	w8, #0x0
    2558:      	b.le	0x2714 <_qjs_bc_exit_qjs_bc_cached_get_field_0__236+0x8>
