
.obj-ic-named/plain/gen/handlers.o:	file format mach-o arm64

Disassembly of section __TEXT,__text:

0000000000001520 <_qjs_asm_handler_get_field>:
    1520:      	ldr	w8, [x20], #0x4
    1524:      	ldur	x9, [x21, #-0x8]
    1528:      	cmn	x9, #0x1
    152c:      	b.ne	0x176c <_qjs_bc_exit_qjs_asm_handler_get_field_5__138+0x8>
    1530:      	ldur	x9, [x21, #-0x10]
    1534:      	ldr	x10, [x9, #0x18]
    1538:      	ldr	x10, [x10, #0x38]
    153c:      	cbz	x10, 0x1648 <_qjs_bc_exit_qjs_asm_handler_get_field_7__131+0x74>
    1540:      	ldr	x11, [sp, #0x38]
    1544:      	ldr	x11, [x11, #0x60]
    1548:      	cbz	x11, 0x175c <_qjs_bc_exit_qjs_asm_handler_get_field_3__137+0x8>
    154c:      	ldr	x12, [x11, #0x18]
    1550:      	cbz	x12, 0x1648 <_qjs_bc_exit_qjs_asm_handler_get_field_7__131+0x74>
    1554:      	mov	x13, x20
    1558:      	ldr	x14, [x11, #0x10]
    155c:      	sub	x13, x13, x14
    1560:      	ldr	w12, [x12, x13, lsl #2]
    1564:      	cbz	w12, 0x1648 <_qjs_bc_exit_qjs_asm_handler_get_field_7__131+0x74>
    1568:      	add	x11, x11, x12
    156c:      	ldr	x12, [x11, #0x10]
    1570:      	cmp	x10, x12
    1574:      	b.ne	0x15e4 <_qjs_bc_exit_qjs_asm_handler_get_field_7__131+0x10>
    1578:      	ldrh	w12, [x9, #0x12]
    157c:      	ldrh	w13, [x11, #0x20]
    1580:      	cmp	w12, w13
    1584:      	b.ne	0x15e4 <_qjs_bc_exit_qjs_asm_handler_get_field_7__131+0x10>
    1588:      	ldrb	w10, [x11, #0x22]
    158c:      	cbnz	w10, 0x1648 <_qjs_bc_exit_qjs_asm_handler_get_field_7__131+0x74>
    1590:      	ldr	x8, [x9, #0x20]
    1594:      	ldr	w9, [x11, #0x1c]
    1598:      	add	x8, x8, x9, lsl #4
    159c:      	ldp	x0, x1, [x8]
    15a0:      	tbz	x1, #0x3f, 0x15b0 <_qjs_asm_handler_get_field+0x90>
    15a4:      	ldur	w8, [x0, #-0x4]
    15a8:      	add	w8, w8, #0x1
    15ac:      	stur	w8, [x0, #-0x4]
    15b0:      	ldur	x5, [x21, #-0x8]
    15b4:      	tbz	x5, #0x3f, 0x15d0 <_qjs_asm_handler_get_field+0xb0>
    15b8:      	ldur	x4, [x21, #-0x10]
    15bc:      	ldur	w8, [x4, #-0x4]
    15c0:      	sub	w8, w8, #0x1
    15c4:      	stur	w8, [x4, #-0x4]
    15c8:      	cmp	w8, #0x0
    15cc:      	b.le	0x1778 <_qjs_bc_exit_qjs_asm_handler_get_field_6__140>
    15d0:      	stp	x0, x1, [x21, #-0x10]
