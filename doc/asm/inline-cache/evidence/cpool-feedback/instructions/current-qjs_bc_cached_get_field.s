
/Users/wangyimin/workspace/meituan/quickjs-llvm-ic/.obj-ic-prefix/tos/gen/handlers.o:	file format mach-o arm64

Disassembly of section __TEXT,__text:

0000000000002534 <_qjs_bc_cached_get_field>:
    2534:      	mov	x4, x0
    2538:      	ldr	w8, [x20], #0x4
    253c:      	ldr	w10, [x20], #0x4
    2540:      	cmn	x1, #0x1
    2544:      	b.ne	0x2778 <_qjs_bc_exit_qjs_bc_cached_get_field_2__236+0x10>
    2548:      	ldr	x9, [x4, #0x18]
    254c:      	ldr	x9, [x9, #0x38]
    2550:      	cbz	x9, 0x2778 <_qjs_bc_exit_qjs_bc_cached_get_field_2__236+0x10>
    2554:      	ldur	x11, [x27, #-0x8]
    2558:      	cbz	x11, 0x2864 <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
    255c:      	ldr	w12, [x11]
    2560:      	cmp	w10, w12
    2564:      	b.hs	0x2778 <_qjs_bc_exit_qjs_bc_cached_get_field_2__236+0x10>
    2568:      	mov	w10, w10
    256c:      	add	x10, x11, x10, lsl #6
    2570:      	mov	x0, x10
    2574:      	ldr	x11, [x0, #0x28]!
    2578:      	cmp	x9, x11
    257c:      	b.ne	0x259c <_qjs_bc_cached_get_field+0x68>
    2580:      	ldrh	w11, [x4, #0x12]
    2584:      	ldr	w12, [x10, #0x3c]
    2588:      	cmp	w12, w11
    258c:      	b.eq	0x2678 <_qjs_bc_exit_qjs_bc_cached_get_field_11__232+0x8>
    2590:      	ldrh	w12, [x10, #0x38]
    2594:      	cmp	w11, w12
    2598:      	b.eq	0x26bc <_qjs_bc_exit_qjs_bc_cached_get_field_3__233+0x10>
    259c:      	ldrb	w11, [x10, #0x22]
    25a0:      	cmp	w11, #0x2
    25a4:      	b.ne	0x26d0 <_qjs_bc_exit_qjs_bc_cached_get_field_4__234+0x8>
    25a8:      	ldrb	w11, [x10, #0x23]
    25ac:      	cmp	x11, #0x2
    25b0:      	b.lo	0x2864 <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
    25b4:      	ldr	x12, [x10, #0x48]
    25b8:      	sub	x10, x11, #0x1
    25bc:      	add	x0, x12, #0x20
    25c0:      	add	x11, x12, #0x34
    25c4:      	b	0x25d8 <_qjs_bc_cached_get_field+0xa4>
    25c8:      	add	x0, x0, #0x20
    25cc:      	add	x11, x11, #0x20
    25d0:      	subs	x10, x10, #0x1
    25d4:      	b.eq	0x2864 <_qjs_bc_exit_qjs_bc_cached_get_field_10__241+0x8>
    25d8:      	ldur	x12, [x11, #-0x14]
    25dc:      	cmp	x9, x12
    25e0:      	b.ne	0x25c8 <_qjs_bc_cached_get_field+0x94>
    25e4:      	ldrh	w12, [x4, #0x12]
    25e8:      	ldr	w13, [x11]
    25ec:      	cmp	w13, w12
    25f0:      	b.eq	0x2614 <_qjs_bc_exit_qjs_bc_cached_get_field_13__230+0x8>
    25f4:      	ldurh	w13, [x11, #-0x4]
    25f8:      	cmp	w12, w13
    25fc:      	b.ne	0x25c8 <_qjs_bc_cached_get_field+0x94>
    2600:      	mov	w1, w8
    2604:      	mov	x8, #-0x1               ; =-1
    2608:      	stp	x4, x8, [x21, #-0x10]
