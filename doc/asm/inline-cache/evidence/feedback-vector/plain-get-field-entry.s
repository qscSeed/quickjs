
.obj-ic-vector/plain/gen/handlers.o:	file format mach-o arm64

Disassembly of section __TEXT,__text:

0000000000001520 <_qjs_asm_handler_get_field>:
    1520: a97f26a4     	ldp	x4, x9, [x21, #-0x10]
    1524: b8404688     	ldr	w8, [x20], #0x4
    1528: b840468a     	ldr	w10, [x20], #0x4
    152c: b100053f     	cmn	x9, #0x1
    1530: 540011a1     	b.ne	0x1764 <_qjs_bc_exit_qjs_asm_handler_get_field_2__137+0x10>
    1534: f9400c89     	ldr	x9, [x4, #0x18]
    1538: f9401d29     	ldr	x9, [x9, #0x38]
    153c: b4001149     	cbz	x9, 0x1764 <_qjs_bc_exit_qjs_asm_handler_get_field_2__137+0x10>
    1540: f9401feb     	ldr	x11, [sp, #0x38]
    1544: f940316b     	ldr	x11, [x11, #0x60]
    1548: b40017cb     	cbz	x11, 0x1840 <_qjs_bc_exit_qjs_asm_handler_get_field_10__142+0x8>
    154c: b940016c     	ldr	w12, [x11]
    1550: 6b0c015f     	cmp	w10, w12
    1554: 54001082     	b.hs	0x1764 <_qjs_bc_exit_qjs_asm_handler_get_field_2__137+0x10>
    1558: 2a0a03ea     	mov	w10, w10
    155c: 8b0a196a     	add	x10, x11, x10, lsl #6
    1560: aa0a03e0     	mov	x0, x10
    1564: f8428c0b     	ldr	x11, [x0, #0x28]!
    1568: eb0b013f     	cmp	x9, x11
    156c: 54000101     	b.ne	0x158c <_qjs_asm_handler_get_field+0x6c>
    1570: 7940248b     	ldrh	w11, [x4, #0x12]
    1574: b9403d4c     	ldr	w12, [x10, #0x3c]
    1578: 6b0b019f     	cmp	w12, w11
    157c: 54000740     	b.eq	0x1664 <_qjs_bc_exit_qjs_asm_handler_get_field_11__133+0x8>
    1580: 7940714c     	ldrh	w12, [x10, #0x38]
    1584: 6b0c017f     	cmp	w11, w12
    1588: 54000920     	b.eq	0x16ac <_qjs_bc_exit_qjs_asm_handler_get_field_3__134+0x10>
    158c: 3940894b     	ldrb	w11, [x10, #0x22]
    1590: 7100097f     	cmp	w11, #0x2
    1594: 54000921     	b.ne	0x16b8 <_qjs_bc_exit_qjs_asm_handler_get_field_4__135+0x8>
    1598: 39408d4b     	ldrb	w11, [x10, #0x23]
    159c: f100097f     	cmp	x11, #0x2
    15a0: 54001503     	b.lo	0x1840 <_qjs_bc_exit_qjs_asm_handler_get_field_10__142+0x8>
    15a4: f940254c     	ldr	x12, [x10, #0x48]
    15a8: d100056a     	sub	x10, x11, #0x1
    15ac: 91008180     	add	x0, x12, #0x20
    15b0: 9100d18b     	add	x11, x12, #0x34
    15b4: 14000005     	b	0x15c8 <_qjs_asm_handler_get_field+0xa8>
    15b8: 91008000     	add	x0, x0, #0x20
    15bc: 9100816b     	add	x11, x11, #0x20
    15c0: f100054a     	subs	x10, x10, #0x1
    15c4: 540013e0     	b.eq	0x1840 <_qjs_bc_exit_qjs_asm_handler_get_field_10__142+0x8>
    15c8: f85ec16c     	ldur	x12, [x11, #-0x14]
    15cc: eb0c013f     	cmp	x9, x12
    15d0: 54ffff41     	b.ne	0x15b8 <_qjs_asm_handler_get_field+0x98>
    15d4: 7940248c     	ldrh	w12, [x4, #0x12]
    15d8: b940016d     	ldr	w13, [x11]
    15dc: 6b0c01bf     	cmp	w13, w12
    15e0: 540000e0     	b.eq	0x15fc <_qjs_bc_exit_qjs_asm_handler_get_field_13__131+0x8>
    15e4: 785fc16d     	ldurh	w13, [x11, #-0x4]
    15e8: 6b0d019f     	cmp	w12, w13
    15ec: 54fffe61     	b.ne	0x15b8 <_qjs_asm_handler_get_field+0x98>
    15f0: 2a0803e1     	mov	w1, w8
