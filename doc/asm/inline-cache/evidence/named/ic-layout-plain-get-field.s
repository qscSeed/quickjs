
.obj-ic-layout/plain/gen/handlers.o:	file format mach-o arm64

Disassembly of section __TEXT,__text:

0000000000001520 <_qjs_asm_handler_get_field>:
    1520:      	ldr	w8, [x20], #0x4
    1524:      	ldur	x9, [x21, #-0x8]
    1528:      	cmn	x9, #0x1
    152c:      	b.ne	0x1650 <_qjs_bc_exit_qjs_asm_handler_get_field_3__136+0x8>
    1530:      	ldur	x4, [x21, #-0x10]
    1534:      	mov	x9, x4
    1538:      	ldr	x10, [x9, #0x18]
    153c:      	ldr	w11, [x10, #0x18]
    1540:      	and	w12, w11, w8
    1544:      	add	x13, x10, #0x40
    1548:      	ldr	w12, [x13, w12, uxtw #2]
    154c:      	cbz	w12, 0x1574 <_qjs_asm_handler_get_field+0x54>
    1550:      	add	x11, x13, x11, lsl #2
    1554:      	add	x11, x11, #0x4
    1558:      	sub	w12, w12, #0x1
    155c:      	add	x13, x11, w12, uxtw #3
    1560:      	ldp	w0, w14, [x13]
    1564:      	cmp	w14, w8
    1568:      	b.eq	0x15b0 <_qjs_bc_exit_qjs_asm_handler_get_field_4__131+0x10>
    156c:      	ands	w12, w0, #0x3ffffff
    1570:      	b.ne	0x1558 <_qjs_asm_handler_get_field+0x38>
    1574:      	ldrb	w9, [x9, #0x10]
    1578:      	tbnz	w9, #0x3, 0x1630 <_qjs_bc_exit_qjs_asm_handler_get_field_2__134+0x10>
    157c:      	ldr	x9, [x10, #0x30]
    1580:      	cbnz	x9, 0x1538 <_qjs_asm_handler_get_field+0x18>
    1584:      	ldur	w8, [x4, #-0x4]
    1588:      	sub	w8, w8, #0x1
    158c:      	stur	w8, [x4, #-0x4]
    1590:      	cmp	w8, #0x0
    1594:      	b.le	0x163c <_qjs_bc_exit_qjs_asm_handler_get_field_6__135+0x8>
    1598:      	mov	w8, #0x3                ; =3
    159c:      	stp	xzr, x8, [x21, #-0x10]
