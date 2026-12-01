
/Users/wangyimin/workspace/meituan/quickjs-llvm-ic/.obj-ic-prefix/tos/gen/handlers.o:	file format mach-o arm64

Disassembly of section __TEXT,__text:

000000000000be90 <_qjs_bc_cached_put_field>:
    be90:      	ldp	x6, x2, [x21, #-0x20]
    be94:      	ldr	w8, [x20], #0x4
    be98:      	ldr	w11, [x20], #0x4
    be9c:      	cmn	x2, #0x1
    bea0:      	b.ne	0xc43c <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
    bea4:      	ldr	x9, [x6, #0x18]
    bea8:      	ldr	x10, [x9, #0x38]
    beac:      	cbz	x10, 0xc084 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143+0x10>
    beb0:      	ldur	x12, [x27, #-0x8]
    beb4:      	cbz	x12, 0xc43c <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
    beb8:      	ldr	w13, [x12]
    bebc:      	cmp	w11, w13
    bec0:      	b.hs	0xc084 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143+0x10>
    bec4:      	mov	w11, w11
    bec8:      	add	x11, x12, x11, lsl #6
    becc:      	mov	x3, x11
    bed0:      	ldr	x12, [x3, #0x28]!
    bed4:      	cmp	x10, x12
    bed8:      	b.ne	0xbefc <_qjs_bc_cached_put_field+0x6c>
    bedc:      	ldrh	w12, [x6, #0x12]
    bee0:      	orr	w13, w12, #0x10000
    bee4:      	ldr	w14, [x11, #0x3c]
    bee8:      	cmp	w14, w13
    beec:      	b.eq	0xc1cc <_qjs_bc_exit_qjs_bc_cached_put_field_16__1149+0x8>
    bef0:      	ldrh	w13, [x11, #0x38]
    bef4:      	cmp	w12, w13
    bef8:      	b.eq	0xc224 <_qjs_bc_exit_qjs_bc_cached_put_field_4__1150+0x14>
    befc:      	ldrb	w12, [x11, #0x22]
    bf00:      	cmp	w12, #0x2
    bf04:      	b.eq	0xbfc4 <_qjs_bc_exit_qjs_bc_cached_put_field_9__1142+0x14>
    bf08:      	cmp	w12, #0x3
    bf0c:      	b.ne	0xc07c <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143+0x8>
    bf10:      	ldr	x13, [x24, #0x5a8]
    bf14:      	cbz	x13, 0xc084 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143+0x10>
    bf18:      	mov	x9, x1
    bf1c:      	ldrh	w11, [x6, #0x12]
    bf20:      	lsr	x12, x10, #32
    bf24:      	eor	w12, w12, w10
    bf28:      	eor	w12, w12, w11, lsl #5
    bf2c:      	eor	w14, w12, w8
    bf30:      	ubfiz	w12, w14, #5, #10
    bf34:      	add	x12, x13, x12
    bf38:      	add	x3, x12, #0x8, lsl #12  ; =0x8000
    bf3c:      	ldr	x15, [x3]
    bf40:      	cmp	x10, x15
    bf44:      	b.ne	0xc32c <_qjs_bc_exit_qjs_bc_cached_put_field_2__1156+0x8>
    bf48:      	mov	w15, #0x8008            ; =32776
    bf4c:      	ldr	w15, [x12, x15]
    bf50:      	cmp	w15, w8
    bf54:      	b.ne	0xc32c <_qjs_bc_exit_qjs_bc_cached_put_field_2__1156+0x8>
    bf58:      	orr	w15, w11, #0x10000
    bf5c:      	mov	w16, #0x8014            ; =32788
    bf60:      	ldr	w16, [x12, x16]
    bf64:      	cmp	w16, w15
    bf68:      	b.ne	0xc270 <_qjs_bc_exit_qjs_bc_cached_put_field_5__1151+0x8>
    bf6c:      	mov	w8, #0x800c             ; =32780
    bf70:      	ldr	w8, [x12, x8]
    bf74:      	ldr	x10, [x6, #0x20]
    bf78:      	add	x8, x10, x8, lsl #4
    bf7c:      	ldp	x4, x5, [x8]
    bf80:      	stp	x0, x9, [x8]
    bf84:      	tbz	x5, #0x3f, 0xbf9c <_qjs_bc_cached_put_field+0x10c>
    bf88:      	ldur	w8, [x4, #-0x4]
    bf8c:      	sub	w8, w8, #0x1
    bf90:      	stur	w8, [x4, #-0x4]
    bf94:      	cmp	w8, #0x0
    bf98:      	b.le	0xc2dc <_qjs_bc_exit_qjs_bc_cached_put_field_10__1152+0x8>
    bf9c:      	ldur	w8, [x6, #-0x4]
    bfa0:      	sub	w8, w8, #0x1
    bfa4:      	stur	w8, [x6, #-0x4]
    bfa8:      	cmp	w8, #0x0
    bfac:      	b.le	0xc2e8 <_qjs_bc_exit_qjs_bc_cached_put_field_6__1153+0x8>
