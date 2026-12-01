
.obj-ic-named-v4/plain/gen/handlers.o:	file format mach-o arm64

Disassembly of section __TEXT,__text:

0000000000005658 <_qjs_asm_handler_put_field>:
    5658:      	ldp	x4, x5, [x21, #-0x10]
    565c:      	ldp	x6, x2, [x21, #-0x20]
    5660:      	ldr	w8, [x20], #0x4
    5664:      	cmn	x2, #0x1
    5668:      	b.ne	0x57d8 <_qjs_bc_exit_qjs_asm_handler_put_field_12__564+0x14>
    566c:      	ldr	x9, [x6, #0x18]
    5670:      	ldr	x9, [x9, #0x38]
    5674:      	cbz	x9, 0x5734 <_qjs_asm_handler_put_field+0xdc>
    5678:      	ldr	x10, [sp, #0x38]
    567c:      	ldr	x10, [x10, #0x60]
    5680:      	cbz	x10, 0x57d8 <_qjs_bc_exit_qjs_asm_handler_put_field_12__564+0x14>
    5684:      	ldr	x11, [x10, #0x20]
    5688:      	cbz	x11, 0x5734 <_qjs_asm_handler_put_field+0xdc>
    568c:      	mov	x12, x20
    5690:      	ldr	w11, [x11, x12, lsl #2]
    5694:      	cbz	w11, 0x5734 <_qjs_asm_handler_put_field+0xdc>
    5698:      	add	x10, x10, x11
    569c:      	ldr	x11, [x10, #0x10]
    56a0:      	cmp	x9, x11
    56a4:      	b.ne	0x56c8 <_qjs_asm_handler_put_field+0x70>
    56a8:      	ldrh	w11, [x6, #0x12]
    56ac:      	orr	w12, w11, #0x10000
    56b0:      	ldr	w13, [x10, #0x24]
    56b4:      	cmp	w13, w12
    56b8:      	b.eq	0x5890 <_qjs_bc_exit_qjs_asm_handler_put_field_5__570+0x8>
    56bc:      	ldrh	w12, [x10, #0x20]
    56c0:      	cmp	w11, w12
    56c4:      	b.eq	0x5734 <_qjs_asm_handler_put_field+0xdc>
    56c8:      	ldrb	w11, [x10, #0xa]
    56cc:      	sub	w12, w11, #0x3
    56d0:      	cmp	w12, #0x2
    56d4:      	b.lo	0x5734 <_qjs_asm_handler_put_field+0xdc>
    56d8:      	cmp	w11, #0x2
    56dc:      	b.ne	0x57d8 <_qjs_bc_exit_qjs_asm_handler_put_field_12__564+0x14>
    56e0:      	ldrb	w11, [x10, #0xb]
    56e4:      	cmp	x11, #0x2
    56e8:      	b.lo	0x57d8 <_qjs_bc_exit_qjs_asm_handler_put_field_12__564+0x14>
    56ec:      	ldr	x10, [x10, #0x28]
    56f0:      	sub	x11, x11, #0x1
    56f4:      	add	x10, x10, #0x2c
    56f8:      	b	0x5708 <_qjs_asm_handler_put_field+0xb0>
    56fc:      	add	x10, x10, #0x18
    5700:      	subs	x11, x11, #0x1
    5704:      	b.eq	0x57d8 <_qjs_bc_exit_qjs_asm_handler_put_field_12__564+0x14>
    5708:      	ldur	x12, [x10, #-0x14]
    570c:      	cmp	x9, x12
    5710:      	b.ne	0x56fc <_qjs_asm_handler_put_field+0xa4>
    5714:      	ldrh	w12, [x6, #0x12]
    5718:      	orr	w13, w12, #0x10000
    571c:      	ldr	w14, [x10]
    5720:      	cmp	w14, w13
    5724:      	b.eq	0x5814 <_qjs_bc_exit_qjs_asm_handler_put_field_9__567+0x8>
    5728:      	ldurh	w13, [x10, #-0x4]
    572c:      	cmp	w12, w13
    5730:      	b.ne	0x56fc <_qjs_asm_handler_put_field+0xa4>
    5734:      	ldr	x10, [x6, #0x18]
    5738:      	ldr	w9, [x10, #0x18]
    573c:      	and	w12, w9, w8
    5740:      	add	x11, x10, #0x40
    5744:      	ldr	w10, [x11, w12, uxtw #2]
    5748:      	cbz	w10, 0x57d8 <_qjs_bc_exit_qjs_asm_handler_put_field_12__564+0x14>
    574c:      	add	x9, x11, x9, lsl #2
    5750:      	add	x9, x9, #0x4
    5754:      	sub	w10, w10, #0x1
    5758:      	add	x12, x9, w10, uxtw #3
    575c:      	ldp	w11, w12, [x12]
    5760:      	cmp	w12, w8
    5764:      	b.eq	0x5774 <_qjs_asm_handler_put_field+0x11c>
    5768:      	ands	w10, w11, #0x3ffffff
    576c:      	b.ne	0x5754 <_qjs_asm_handler_put_field+0xfc>
    5770:      	b	0x57d8 <_qjs_bc_exit_qjs_asm_handler_put_field_12__564+0x14>
    5774:      	mov	w9, #-0x18000000        ; =-402653184
    5778:      	and	w9, w11, w9
    577c:      	mov	w11, #0x8000000         ; =134217728
    5780:      	cmp	w9, w11
    5784:      	b.ne	0x57d8 <_qjs_bc_exit_qjs_asm_handler_put_field_12__564+0x14>
    5788:      	ldr	x8, [x6, #0x20]
    578c:      	add	x10, x8, x10, lsl #4
    5790:      	ldp	x8, x9, [x10]
    5794:      	stp	x4, x5, [x10]
    5798:      	tbz	x9, #0x3f, 0x57b0 <_qjs_asm_handler_put_field+0x158>
    579c:      	ldur	w10, [x8, #-0x4]
    57a0:      	sub	w10, w10, #0x1
    57a4:      	stur	w10, [x8, #-0x4]
    57a8:      	cmp	w10, #0x0
    57ac:      	b.le	0x5804 <_qjs_bc_exit_qjs_asm_handler_put_field_10__566+0x8>
    57b0:      	ldur	w8, [x6, #-0x4]
    57b4:      	sub	w8, w8, #0x1
    57b8:      	stur	w8, [x6, #-0x4]
    57bc:      	cmp	w8, #0x0
    57c0:      	b.le	0x57ec <_qjs_bc_exit_qjs_asm_handler_put_field_0__565+0x8>
