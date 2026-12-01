
.obj-ic-named-v4/tos/gen/handlers.o:	file format mach-o arm64

Disassembly of section __TEXT,__text:

00000000000023b0 <_qjs_bc_cached_get_field>:
    23b0:      	mov	x4, x0
    23b4:      	ldr	w8, [x20], #0x4
    23b8:      	cmn	x1, #0x1
    23bc:      	b.ne	0x252c <_qjs_bc_exit_qjs_bc_cached_get_field_3__224+0x1c>
    23c0:      	ldr	x9, [x4, #0x18]
    23c4:      	ldr	x9, [x9, #0x38]
    23c8:      	cbz	x9, 0x252c <_qjs_bc_exit_qjs_bc_cached_get_field_3__224+0x1c>
    23cc:      	ldr	x10, [sp, #0x38]
    23d0:      	ldr	x10, [x10, #0x60]
    23d4:      	cbz	x10, 0x253c <_qjs_bc_exit_qjs_bc_cached_get_field_0__225+0x8>
    23d8:      	ldr	x11, [x10, #0x20]
    23dc:      	cbz	x11, 0x252c <_qjs_bc_exit_qjs_bc_cached_get_field_3__224+0x1c>
    23e0:      	mov	x12, x20
    23e4:      	ldr	w11, [x11, x12, lsl #2]
    23e8:      	cbz	w11, 0x252c <_qjs_bc_exit_qjs_bc_cached_get_field_3__224+0x1c>
    23ec:      	add	x10, x10, x11
    23f0:      	ldr	x11, [x10, #0x10]
    23f4:      	cmp	x9, x11
    23f8:      	b.ne	0x2418 <_qjs_bc_cached_get_field+0x68>
    23fc:      	ldrh	w11, [x4, #0x12]
    2400:      	ldr	w12, [x10, #0x24]
    2404:      	cmp	w12, w11
    2408:      	b.eq	0x24dc <_qjs_bc_exit_qjs_bc_cached_get_field_4__223+0x8>
    240c:      	ldrh	w12, [x10, #0x20]
    2410:      	cmp	w11, w12
    2414:      	b.eq	0x252c <_qjs_bc_exit_qjs_bc_cached_get_field_3__224+0x1c>
    2418:      	ldrb	w11, [x10, #0xa]
    241c:      	cmp	w11, #0x2
    2420:      	b.ne	0x2520 <_qjs_bc_exit_qjs_bc_cached_get_field_3__224+0x10>
    2424:      	ldrb	w11, [x10, #0xb]
    2428:      	cmp	x11, #0x2
    242c:      	b.lo	0x253c <_qjs_bc_exit_qjs_bc_cached_get_field_0__225+0x8>
    2430:      	ldr	x10, [x10, #0x28]
    2434:      	sub	x11, x11, #0x1
    2438:      	add	x10, x10, #0x2c
    243c:      	b	0x244c <_qjs_bc_cached_get_field+0x9c>
    2440:      	add	x10, x10, #0x18
    2444:      	subs	x11, x11, #0x1
    2448:      	b.eq	0x253c <_qjs_bc_exit_qjs_bc_cached_get_field_0__225+0x8>
    244c:      	ldur	x12, [x10, #-0x14]
    2450:      	cmp	x9, x12
    2454:      	b.ne	0x2440 <_qjs_bc_cached_get_field+0x90>
    2458:      	ldrh	w12, [x4, #0x12]
    245c:      	ldr	w13, [x10]
    2460:      	cmp	w13, w12
    2464:      	b.eq	0x2478 <_qjs_bc_cached_get_field+0xc8>
    2468:      	ldurh	w13, [x10, #-0x4]
    246c:      	cmp	w12, w13
    2470:      	b.ne	0x2440 <_qjs_bc_cached_get_field+0x90>
    2474:      	b	0x252c <_qjs_bc_exit_qjs_bc_cached_get_field_3__224+0x1c>
    2478:      	ldr	x8, [x4, #0x20]
    247c:      	ldur	w9, [x10, #-0x8]
    2480:      	add	x8, x8, x9, lsl #4
    2484:      	ldp	x0, x1, [x8]
    2488:      	tbnz	x1, #0x3f, 0x24b0 <_qjs_bc_exit_qjs_bc_cached_get_field_5__222+0x10>
    248c:      	ldur	w8, [x4, #-0x4]
    2490:      	sub	w8, w8, #0x1
    2494:      	stur	w8, [x4, #-0x4]
    2498:      	cmp	w8, #0x0
    249c:      	b.le	0x24d0 <_qjs_bc_exit_qjs_bc_cached_get_field_5__222+0x30>
