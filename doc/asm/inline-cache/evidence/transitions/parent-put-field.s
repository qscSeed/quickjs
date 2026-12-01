
.obj-ic-normalize/names/tos/gen/handlers.o:	file format mach-o arm64

Disassembly of section __TEXT,__text:

000000000000bcb4 <_qjs_bc_cached_put_field>:
    bcb4:      	mov	x8, x1
    bcb8:      	ldp	x6, x2, [x21, #-0x20]
    bcbc:      	ldr	w9, [x20], #0x4
    bcc0:      	ldr	w12, [x20], #0x4
    bcc4:      	cmn	x2, #0x1
    bcc8:      	b.ne	0xbefc <_qjs_bc_exit_qjs_bc_cached_put_field_20__1132+0x14>
    bccc:      	ldr	x10, [x6, #0x18]
    bcd0:      	ldr	x11, [x10, #0x38]
    bcd4:      	cbz	x11, 0xbe5c <_qjs_bc_cached_put_field+0x1a8>
    bcd8:      	ldr	x13, [sp, #0x38]
    bcdc:      	ldr	x13, [x13, #0x60]
    bce0:      	cbz	x13, 0xbefc <_qjs_bc_exit_qjs_bc_cached_put_field_20__1132+0x14>
    bce4:      	ldr	w14, [x13]
    bce8:      	cmp	w12, w14
    bcec:      	b.hs	0xbe5c <_qjs_bc_cached_put_field+0x1a8>
    bcf0:      	mov	w12, w12
    bcf4:      	add	x12, x13, x12, lsl #6
    bcf8:      	ldr	x13, [x12, #0x28]
    bcfc:      	cmp	x11, x13
    bd00:      	b.ne	0xbd24 <_qjs_bc_cached_put_field+0x70>
    bd04:      	ldrh	w13, [x6, #0x12]
    bd08:      	orr	w14, w13, #0x10000
    bd0c:      	ldr	w15, [x12, #0x3c]
    bd10:      	cmp	w15, w14
    bd14:      	b.eq	0xbfc0 <_qjs_bc_exit_qjs_bc_cached_put_field_13__1138+0x8>
    bd18:      	ldrh	w14, [x12, #0x38]
    bd1c:      	cmp	w13, w14
    bd20:      	b.eq	0xbe5c <_qjs_bc_cached_put_field+0x1a8>
    bd24:      	ldrb	w13, [x12, #0x22]
    bd28:      	cmp	w13, #0x2
    bd2c:      	b.eq	0xbdfc <_qjs_bc_cached_put_field+0x148>
    bd30:      	cmp	w13, #0x3
    bd34:      	b.ne	0xbe54 <_qjs_bc_cached_put_field+0x1a0>
    bd38:      	ldr	x13, [x24, #0x5a8]
    bd3c:      	cbz	x13, 0xbe5c <_qjs_bc_cached_put_field+0x1a8>
    bd40:      	ldrh	w12, [x6, #0x12]
    bd44:      	lsr	x14, x11, #32
    bd48:      	eor	w14, w14, w11
    bd4c:      	eor	w14, w14, w12, lsl #5
    bd50:      	eor	w14, w14, w9
    bd54:      	ubfiz	w15, w14, #5, #10
    bd58:      	add	x15, x13, x15
    bd5c:      	mov	w16, #0x8000            ; =32768
    bd60:      	ldr	x16, [x15, x16]
    bd64:      	cmp	x11, x16
    bd68:      	b.ne	0xbda0 <_qjs_bc_cached_put_field+0xec>
    bd6c:      	mov	w16, #0x8008            ; =32776
    bd70:      	ldr	w16, [x15, x16]
    bd74:      	cmp	w16, w9
    bd78:      	b.ne	0xbda0 <_qjs_bc_cached_put_field+0xec>
    bd7c:      	orr	w16, w12, #0x10000
    bd80:      	mov	w17, #0x8014            ; =32788
    bd84:      	ldr	w17, [x15, x17]
    bd88:      	cmp	w17, w16
    bd8c:      	b.eq	0xc014 <_qjs_bc_exit_qjs_bc_cached_put_field_4__1139+0x14>
    bd90:      	mov	w16, #0x8010            ; =32784
    bd94:      	ldrh	w15, [x15, x16]
    bd98:      	cmp	w12, w15
    bd9c:      	b.eq	0xbe5c <_qjs_bc_cached_put_field+0x1a8>
    bda0:      	lsl	w15, w9, #3
    bda4:      	eor	w15, w15, w14, lsr #10
    bda8:      	eor	w14, w15, w14
    bdac:      	ubfiz	w14, w14, #5, #9
    bdb0:      	add	x13, x13, x14
    bdb4:      	add	x14, x13, #0x14, lsl #12 ; =0x14000
    bdb8:      	ldr	x14, [x14]
    bdbc:      	cmp	x11, x14
    bdc0:      	b.ne	0xbefc <_qjs_bc_exit_qjs_bc_cached_put_field_20__1132+0x14>
    bdc4:      	add	x11, x13, #0x14, lsl #12 ; =0x14000
    bdc8:      	ldr	w11, [x11, #0x8]
    bdcc:      	cmp	w11, w9
    bdd0:      	b.ne	0xbefc <_qjs_bc_exit_qjs_bc_cached_put_field_20__1132+0x14>
    bdd4:      	orr	w11, w12, #0x10000
    bdd8:      	add	x14, x13, #0x14, lsl #12 ; =0x14000
    bddc:      	ldr	w14, [x14, #0x14]
    bde0:      	cmp	w14, w11
    bde4:      	b.eq	0xc06c <_qjs_bc_exit_qjs_bc_cached_put_field_8__1140+0x14>
    bde8:      	add	x11, x13, #0x14, lsl #12 ; =0x14000
    bdec:      	ldrh	w11, [x11, #0x10]
    bdf0:      	cmp	w12, w11
    bdf4:      	b.eq	0xbe5c <_qjs_bc_cached_put_field+0x1a8>
    bdf8:      	b	0xbefc <_qjs_bc_exit_qjs_bc_cached_put_field_20__1132+0x14>
    bdfc:      	ldrb	w13, [x12, #0x23]
    be00:      	cmp	x13, #0x2
    be04:      	b.lo	0xbefc <_qjs_bc_exit_qjs_bc_cached_put_field_20__1132+0x14>
    be08:      	ldr	x12, [x12, #0x48]
    be0c:      	sub	x13, x13, #0x1
    be10:      	add	x12, x12, #0x34
    be14:      	b	0xbe24 <_qjs_bc_cached_put_field+0x170>
    be18:      	add	x12, x12, #0x20
    be1c:      	subs	x13, x13, #0x1
    be20:      	b.eq	0xbefc <_qjs_bc_exit_qjs_bc_cached_put_field_20__1132+0x14>
    be24:      	ldur	x14, [x12, #-0x14]
    be28:      	cmp	x11, x14
    be2c:      	b.ne	0xbe18 <_qjs_bc_cached_put_field+0x164>
    be30:      	ldrh	w14, [x6, #0x12]
    be34:      	orr	w15, w14, #0x10000
    be38:      	ldr	w16, [x12]
    be3c:      	cmp	w16, w15
    be40:      	b.eq	0xbf44 <_qjs_bc_exit_qjs_bc_cached_put_field_17__1135+0x8>
    be44:      	ldurh	w15, [x12, #-0x4]
    be48:      	cmp	w14, w15
    be4c:      	b.ne	0xbe18 <_qjs_bc_cached_put_field+0x164>
    be50:      	b	0xbe5c <_qjs_bc_cached_put_field+0x1a8>
    be54:      	cmp	w13, #0x4
    be58:      	b.ne	0xbefc <_qjs_bc_exit_qjs_bc_cached_put_field_20__1132+0x14>
    be5c:      	ldr	w12, [x10, #0x18]
    be60:      	and	w11, w12, w9
    be64:      	add	x10, x10, #0x48
    be68:      	ldr	w11, [x10, w11, uxtw #2]
    be6c:      	cbz	w11, 0xbefc <_qjs_bc_exit_qjs_bc_cached_put_field_20__1132+0x14>
    be70:      	add	x10, x10, x12, lsl #2
    be74:      	add	x10, x10, #0x4
    be78:      	sub	w11, w11, #0x1
    be7c:      	add	x13, x10, w11, uxtw #3
    be80:      	ldp	w12, w13, [x13]
    be84:      	cmp	w13, w9
    be88:      	b.eq	0xbe98 <_qjs_bc_cached_put_field+0x1e4>
    be8c:      	ands	w11, w12, #0x3ffffff
    be90:      	b.ne	0xbe78 <_qjs_bc_cached_put_field+0x1c4>
    be94:      	b	0xbefc <_qjs_bc_exit_qjs_bc_cached_put_field_20__1132+0x14>
    be98:      	mov	w10, #-0x18000000       ; =-402653184
    be9c:      	and	w10, w12, w10
    bea0:      	mov	w12, #0x8000000         ; =134217728
    bea4:      	cmp	w10, w12
    bea8:      	b.ne	0xbefc <_qjs_bc_exit_qjs_bc_cached_put_field_20__1132+0x14>
    beac:      	ldr	x9, [x6, #0x20]
    beb0:      	add	x9, x9, x11, lsl #4
    beb4:      	ldp	x4, x5, [x9]
    beb8:      	stp	x0, x8, [x9]
    bebc:      	tbz	x5, #0x3f, 0xbed4 <_qjs_bc_cached_put_field+0x220>
    bec0:      	ldur	w9, [x4, #-0x4]
    bec4:      	sub	w9, w9, #0x1
    bec8:      	stur	w9, [x4, #-0x4]
    becc:      	cmp	w9, #0x0
    bed0:      	b.le	0xbf38 <_qjs_bc_exit_qjs_bc_cached_put_field_18__1134+0x8>
    bed4:      	ldur	w9, [x6, #-0x4]
    bed8:      	sub	w9, w9, #0x1
    bedc:      	stur	w9, [x6, #-0x4]
    bee0:      	cmp	w9, #0x0
    bee4:      	b.le	0xbf1c <_qjs_bc_exit_qjs_bc_cached_put_field_0__1133+0x8>
