
/Users/wangyimin/workspace/meituan/quickjs-llvm-ic/.obj-ic-transitions/tos/gen/handlers.o:	file format mach-o arm64

Disassembly of section __TEXT,__text:

000000000000beb8 <_qjs_bc_cached_put_field>:
    beb8:      	ldp	x6, x2, [x21, #-0x20]
    bebc:      	ldr	w8, [x20], #0x4
    bec0:      	ldr	w11, [x20], #0x4
    bec4:      	cmn	x2, #0x1
    bec8:      	b.ne	0xc468 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
    becc:      	ldr	x10, [x6, #0x18]
    bed0:      	ldr	x9, [x10, #0x38]
    bed4:      	cbz	x9, 0xc0b0 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143+0x10>
    bed8:      	ldr	x12, [sp, #0x38]
    bedc:      	ldr	x12, [x12, #0x60]
    bee0:      	cbz	x12, 0xc468 <_qjs_bc_exit_qjs_bc_cached_put_field_15__1158+0x8>
    bee4:      	ldr	w13, [x12]
    bee8:      	cmp	w11, w13
    beec:      	b.hs	0xc0b0 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143+0x10>
    bef0:      	mov	w11, w11
    bef4:      	add	x11, x12, x11, lsl #6
    bef8:      	mov	x3, x11
    befc:      	ldr	x12, [x3, #0x28]!
    bf00:      	cmp	x9, x12
    bf04:      	b.ne	0xbf28 <_qjs_bc_cached_put_field+0x70>
    bf08:      	ldrh	w12, [x6, #0x12]
    bf0c:      	orr	w13, w12, #0x10000
    bf10:      	ldr	w14, [x11, #0x3c]
    bf14:      	cmp	w14, w13
    bf18:      	b.eq	0xc1f8 <_qjs_bc_exit_qjs_bc_cached_put_field_16__1149+0x8>
    bf1c:      	ldrh	w13, [x11, #0x38]
    bf20:      	cmp	w12, w13
    bf24:      	b.eq	0xc250 <_qjs_bc_exit_qjs_bc_cached_put_field_4__1150+0x14>
    bf28:      	ldrb	w12, [x11, #0x22]
    bf2c:      	cmp	w12, #0x2
    bf30:      	b.eq	0xbff0 <_qjs_bc_exit_qjs_bc_cached_put_field_9__1142+0x14>
    bf34:      	cmp	w12, #0x3
    bf38:      	b.ne	0xc0a8 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143+0x8>
    bf3c:      	ldr	x13, [x24, #0x5a8]
    bf40:      	cbz	x13, 0xc0b0 <_qjs_bc_exit_qjs_bc_cached_put_field_20__1143+0x10>
    bf44:      	mov	x10, x1
    bf48:      	ldrh	w11, [x6, #0x12]
    bf4c:      	lsr	x12, x9, #32
    bf50:      	eor	w12, w12, w9
    bf54:      	eor	w12, w12, w11, lsl #5
    bf58:      	eor	w14, w12, w8
    bf5c:      	ubfiz	w12, w14, #5, #10
    bf60:      	add	x12, x13, x12
    bf64:      	add	x3, x12, #0x8, lsl #12  ; =0x8000
    bf68:      	ldr	x15, [x3]
    bf6c:      	cmp	x9, x15
    bf70:      	b.ne	0xc358 <_qjs_bc_exit_qjs_bc_cached_put_field_2__1156+0x8>
    bf74:      	mov	w15, #0x8008            ; =32776
    bf78:      	ldr	w15, [x12, x15]
    bf7c:      	cmp	w15, w8
    bf80:      	b.ne	0xc358 <_qjs_bc_exit_qjs_bc_cached_put_field_2__1156+0x8>
    bf84:      	orr	w15, w11, #0x10000
    bf88:      	mov	w16, #0x8014            ; =32788
    bf8c:      	ldr	w16, [x12, x16]
    bf90:      	cmp	w16, w15
    bf94:      	b.ne	0xc29c <_qjs_bc_exit_qjs_bc_cached_put_field_5__1151+0x8>
    bf98:      	mov	w8, #0x800c             ; =32780
    bf9c:      	ldr	w8, [x12, x8]
    bfa0:      	ldr	x9, [x6, #0x20]
    bfa4:      	add	x8, x9, x8, lsl #4
    bfa8:      	ldp	x4, x5, [x8]
    bfac:      	stp	x0, x10, [x8]
    bfb0:      	tbz	x5, #0x3f, 0xbfc8 <_qjs_bc_cached_put_field+0x110>
    bfb4:      	ldur	w8, [x4, #-0x4]
    bfb8:      	sub	w8, w8, #0x1
    bfbc:      	stur	w8, [x4, #-0x4]
    bfc0:      	cmp	w8, #0x0
    bfc4:      	b.le	0xc308 <_qjs_bc_exit_qjs_bc_cached_put_field_10__1152+0x8>
    bfc8:      	ldur	w8, [x6, #-0x4]
    bfcc:      	sub	w8, w8, #0x1
    bfd0:      	stur	w8, [x6, #-0x4]
    bfd4:      	cmp	w8, #0x0
    bfd8:      	b.le	0xc314 <_qjs_bc_exit_qjs_bc_cached_put_field_6__1153+0x8>
