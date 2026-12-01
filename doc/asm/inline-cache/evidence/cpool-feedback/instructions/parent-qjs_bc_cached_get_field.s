
/Users/wangyimin/workspace/meituan/quickjs-llvm-ic/.obj-ic-transitions/tos/gen/handlers.o:	file format mach-o arm64

Disassembly of section __TEXT,__text:

0000000000002538 <_qjs_bc_cached_get_field>:
    2538:      	mov	x4, x0
    253c:      	ldr	w8, [x20], #0x4
    2540:      	ldr	w10, [x20], #0x4
    2544:      	cmn	x1, #0x1
    2548:      	b.ne	0x2780 <_qjs_bc_exit_qjs_bc_cached_get_field_2__236+0x10>
    254c:      	ldr	x9, [x4, #0x18]
    2550:      	ldr	x9, [x9, #0x38]
    2554:      	cbz	x9, 0x2780 <_qjs_bc_exit_qjs_bc_cached_get_field_2__236+0x10>
    2558:      	ldr	x11, [sp, #0x38]
    255c:      	ldr	x11, [x11, #0x60]
    2560:      	cbz	x11, 0x286c <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
    2564:      	ldr	w12, [x11]
    2568:      	cmp	w10, w12
    256c:      	b.hs	0x2780 <_qjs_bc_exit_qjs_bc_cached_get_field_2__236+0x10>
    2570:      	mov	w10, w10
    2574:      	add	x10, x11, x10, lsl #6
    2578:      	mov	x0, x10
    257c:      	ldr	x11, [x0, #0x28]!
    2580:      	cmp	x9, x11
    2584:      	b.ne	0x25a4 <_qjs_bc_cached_get_field+0x6c>
    2588:      	ldrh	w11, [x4, #0x12]
    258c:      	ldr	w12, [x10, #0x3c]
    2590:      	cmp	w12, w11
    2594:      	b.eq	0x2680 <_qjs_bc_exit_qjs_bc_cached_get_field_11__232+0x8>
    2598:      	ldrh	w12, [x10, #0x38]
    259c:      	cmp	w11, w12
    25a0:      	b.eq	0x26c4 <_qjs_bc_exit_qjs_bc_cached_get_field_3__233+0x10>
    25a4:      	ldrb	w11, [x10, #0x22]
    25a8:      	cmp	w11, #0x2
    25ac:      	b.ne	0x26d8 <_qjs_bc_exit_qjs_bc_cached_get_field_4__234+0x8>
    25b0:      	ldrb	w11, [x10, #0x23]
    25b4:      	cmp	x11, #0x2
    25b8:      	b.lo	0x286c <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
    25bc:      	ldr	x12, [x10, #0x48]
    25c0:      	sub	x10, x11, #0x1
    25c4:      	add	x0, x12, #0x20
    25c8:      	add	x11, x12, #0x34
    25cc:      	b	0x25e0 <_qjs_bc_cached_get_field+0xa8>
    25d0:      	add	x0, x0, #0x20
    25d4:      	add	x11, x11, #0x20
    25d8:      	subs	x10, x10, #0x1
    25dc:      	b.eq	0x286c <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
    25e0:      	ldur	x12, [x11, #-0x14]
    25e4:      	cmp	x9, x12
    25e8:      	b.ne	0x25d0 <_qjs_bc_cached_get_field+0x98>
    25ec:      	ldrh	w12, [x4, #0x12]
    25f0:      	ldr	w13, [x11]
    25f4:      	cmp	w13, w12
    25f8:      	b.eq	0x261c <_qjs_bc_exit_qjs_bc_cached_get_field_13__230+0x8>
    25fc:      	ldurh	w13, [x11, #-0x4]
    2600:      	cmp	w12, w13
    2604:      	b.ne	0x25d0 <_qjs_bc_cached_get_field+0x98>
    2608:      	mov	w1, w8
    260c:      	mov	x8, #-0x1               ; =-1
    2610:      	stp	x4, x8, [x21, #-0x10]
