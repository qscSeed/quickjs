
.obj-ic-named-v4/plain/gen/handlers.o:	file format mach-o arm64

Disassembly of section __TEXT,__text:

0000000000001520 <_qjs_asm_handler_get_field>:
    1520:      	ldp	x4, x9, [x21, #-0x10]
    1524:      	ldr	w8, [x20], #0x4
    1528:      	cmn	x9, #0x1
    152c:      	b.ne	0x16a4 <_qjs_bc_exit_qjs_asm_handler_get_field_3__133+0x1c>
    1530:      	ldr	x9, [x4, #0x18]
    1534:      	ldr	x9, [x9, #0x38]
    1538:      	cbz	x9, 0x16a4 <_qjs_bc_exit_qjs_asm_handler_get_field_3__133+0x1c>
    153c:      	ldr	x10, [sp, #0x38]
    1540:      	ldr	x10, [x10, #0x60]
    1544:      	cbz	x10, 0x16b0 <_qjs_bc_exit_qjs_asm_handler_get_field_0__134+0x8>
    1548:      	ldr	x11, [x10, #0x20]
    154c:      	cbz	x11, 0x16a4 <_qjs_bc_exit_qjs_asm_handler_get_field_3__133+0x1c>
    1550:      	mov	x12, x20
    1554:      	ldr	w11, [x11, x12, lsl #2]
    1558:      	cbz	w11, 0x16a4 <_qjs_bc_exit_qjs_asm_handler_get_field_3__133+0x1c>
    155c:      	add	x10, x10, x11
    1560:      	ldr	x11, [x10, #0x10]
    1564:      	cmp	x9, x11
    1568:      	b.ne	0x1588 <_qjs_asm_handler_get_field+0x68>
    156c:      	ldrh	w11, [x4, #0x12]
    1570:      	ldr	w12, [x10, #0x24]
    1574:      	cmp	w12, w11
    1578:      	b.eq	0x1650 <_qjs_bc_exit_qjs_asm_handler_get_field_4__132+0x8>
    157c:      	ldrh	w12, [x10, #0x20]
    1580:      	cmp	w11, w12
    1584:      	b.eq	0x16a4 <_qjs_bc_exit_qjs_asm_handler_get_field_3__133+0x1c>
    1588:      	ldrb	w11, [x10, #0xa]
    158c:      	cmp	w11, #0x2
    1590:      	b.ne	0x1698 <_qjs_bc_exit_qjs_asm_handler_get_field_3__133+0x10>
    1594:      	ldrb	w11, [x10, #0xb]
    1598:      	cmp	x11, #0x2
    159c:      	b.lo	0x16b0 <_qjs_bc_exit_qjs_asm_handler_get_field_0__134+0x8>
    15a0:      	ldr	x10, [x10, #0x28]
    15a4:      	sub	x11, x11, #0x1
    15a8:      	add	x10, x10, #0x2c
    15ac:      	b	0x15bc <_qjs_asm_handler_get_field+0x9c>
    15b0:      	add	x10, x10, #0x18
    15b4:      	subs	x11, x11, #0x1
    15b8:      	b.eq	0x16b0 <_qjs_bc_exit_qjs_asm_handler_get_field_0__134+0x8>
    15bc:      	ldur	x12, [x10, #-0x14]
    15c0:      	cmp	x9, x12
    15c4:      	b.ne	0x15b0 <_qjs_asm_handler_get_field+0x90>
    15c8:      	ldrh	w12, [x4, #0x12]
    15cc:      	ldr	w13, [x10]
    15d0:      	cmp	w13, w12
    15d4:      	b.eq	0x15e8 <_qjs_asm_handler_get_field+0xc8>
    15d8:      	ldurh	w13, [x10, #-0x4]
    15dc:      	cmp	w12, w13
    15e0:      	b.ne	0x15b0 <_qjs_asm_handler_get_field+0x90>
    15e4:      	b	0x16a4 <_qjs_bc_exit_qjs_asm_handler_get_field_3__133+0x1c>
    15e8:      	ldr	x8, [x4, #0x20]
    15ec:      	ldur	w9, [x10, #-0x8]
    15f0:      	add	x8, x8, x9, lsl #4
    15f4:      	ldp	x0, x1, [x8]
    15f8:      	tbnz	x1, #0x3f, 0x1624 <_qjs_bc_exit_qjs_asm_handler_get_field_5__131+0x10>
    15fc:      	ldur	w8, [x4, #-0x4]
    1600:      	sub	w8, w8, #0x1
    1604:      	stur	w8, [x4, #-0x4]
    1608:      	cmp	w8, #0x0
    160c:      	b.le	0x1644 <_qjs_bc_exit_qjs_asm_handler_get_field_5__131+0x30>
    1610:      	stp	x0, x1, [x21, #-0x10]
