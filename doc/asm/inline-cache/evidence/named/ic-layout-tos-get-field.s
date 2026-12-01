
.obj-ic-layout/tos/gen/handlers.o:	file format mach-o arm64

Disassembly of section __TEXT,__text:

0000000000002344 <_qjs_bc_cached_get_field>:
    2344:      	mov	x4, x0
    2348:      	ldr	w8, [x20], #0x4
    234c:      	cmn	x1, #0x1
    2350:      	b.ne	0x2478 <_qjs_bc_exit_qjs_bc_cached_get_field_3__228+0x8>
    2354:      	mov	x9, x4
    2358:      	ldr	x10, [x9, #0x18]
    235c:      	ldr	w12, [x10, #0x18]
    2360:      	and	w11, w12, w8
    2364:      	add	x13, x10, #0x40
    2368:      	ldr	w11, [x13, w11, uxtw #2]
    236c:      	cbz	w11, 0x2394 <_qjs_bc_cached_get_field+0x50>
    2370:      	add	x12, x13, x12, lsl #2
    2374:      	add	x12, x12, #0x4
    2378:      	sub	w11, w11, #0x1
    237c:      	add	x13, x12, w11, uxtw #3
    2380:      	ldp	w0, w14, [x13]
    2384:      	cmp	w14, w8
    2388:      	b.eq	0x23d0 <_qjs_bc_exit_qjs_bc_cached_get_field_4__223+0x10>
    238c:      	ands	w11, w0, #0x3ffffff
    2390:      	b.ne	0x2378 <_qjs_bc_cached_get_field+0x34>
    2394:      	ldrb	w9, [x9, #0x10]
    2398:      	tbnz	w9, #0x3, 0x2450 <_qjs_bc_exit_qjs_bc_cached_get_field_1__226+0x8>
    239c:      	ldr	x9, [x10, #0x30]
    23a0:      	cbnz	x9, 0x2358 <_qjs_bc_cached_get_field+0x14>
    23a4:      	ldur	w8, [x4, #-0x4]
    23a8:      	sub	w8, w8, #0x1
    23ac:      	stur	w8, [x4, #-0x4]
    23b0:      	cmp	w8, #0x0
    23b4:      	b.le	0x2464 <_qjs_bc_exit_qjs_bc_cached_get_field_6__227+0x8>
    23b8:      	mov	x0, #0x0                ; =0
    23bc:      	mov	w1, #0x3                ; =3
