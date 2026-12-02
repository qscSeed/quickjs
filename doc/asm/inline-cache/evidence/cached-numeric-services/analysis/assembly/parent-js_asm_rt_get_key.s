
.obj-cache-cause/assembly/parent.o:	file format mach-o arm64

Disassembly of section __TEXT,__text:

000000000001b824 <_js_asm_rt_get_key>:
   1b824:      	stp	x24, x23, [sp, #-0x40]!
   1b828:      	stp	x22, x21, [sp, #0x10]
   1b82c:      	stp	x20, x19, [sp, #0x20]
   1b830:      	stp	x29, x30, [sp, #0x30]
   1b834:      	add	x29, sp, #0x30
   1b838:      	ldp	x8, x9, [x0, #0x38]
   1b83c:      	ldr	x19, [x8, #0x48]
   1b840:      	ldr	x8, [x0]
   1b844:      	str	x8, [x9, #0x30]
   1b848:      	cmn	w2, #0x1
   1b84c:      	b.ne	0x1b948 <_js_asm_rt_get_key+0x124>
   1b850:      	mov	x21, x0
   1b854:      	cbnz	w4, 0x1b864 <_js_asm_rt_get_key+0x40>
   1b858:      	ldrh	w8, [x1, #0x12]
   1b85c:      	cmp	w8, #0x1
   1b860:      	b.ne	0x1b948 <_js_asm_rt_get_key+0x124>
   1b864:      	mov	x23, x1
   1b868:      	mov	x22, x2
   1b86c:      	mov	x0, x19
   1b870:      	mov	x1, x3
   1b874:      	mov	x2, x4
   1b878:      	mov	x20, x4
   1b87c:      	mov	x24, x3
   1b880:      	bl	0x1b880 <_js_asm_rt_get_key+0x5c>
   1b884:      	mov	x2, x20
   1b888:      	mov	x20, x0
   1b88c:      	cmn	w2, #0x9
   1b890:      	b.lo	0x1b8ac <_js_asm_rt_get_key+0x88>
   1b894:      	mov	x1, x24
   1b898:      	ldur	w8, [x24, #-0x4]
   1b89c:      	sub	w8, w8, #0x1
   1b8a0:      	stur	w8, [x24, #-0x4]
   1b8a4:      	cmp	w8, #0x0
   1b8a8:      	b.le	0x1b960 <_js_asm_rt_get_key+0x13c>
   1b8ac:      	cbz	w20, 0x1b96c <_js_asm_rt_get_key+0x148>
   1b8b0:      	ldr	x0, [x19, #0x10]
   1b8b4:      	ldr	x1, [x21, #0x38]
   1b8b8:      	ldr	w8, [x21]
   1b8bc:      	ldr	w9, [x1, #0x18]
   1b8c0:      	sub	w8, w8, w9
   1b8c4:      	sub	w2, w8, #0x5
   1b8c8:      	mov	x3, x23
   1b8cc:      	mov	x4, x22
   1b8d0:      	mov	x5, x20
   1b8d4:      	mov	w6, #0x0                ; =0
   1b8d8:      	mov	w7, #0x1                ; =1
   1b8dc:      	bl	0x1b8dc <_js_asm_rt_get_key+0xb8>
   1b8e0:      	mov	x0, x19
   1b8e4:      	mov	x1, x23
   1b8e8:      	mov	x2, x22
   1b8ec:      	mov	x3, x20
   1b8f0:      	mov	x4, x23
   1b8f4:      	mov	x5, x22
   1b8f8:      	mov	w6, #0x0                ; =0
   1b8fc:      	bl	0x1b8fc <_js_asm_rt_get_key+0xd8>
   1b900:      	cmp	w20, #0xfd
   1b904:      	b.lt	0x1b974 <_js_asm_rt_get_key+0x150>
   1b908:      	ldr	x8, [x19, #0x10]
   1b90c:      	ldr	x9, [x8, #0x448]
   1b910:      	ldr	x9, [x9, w20, uxtw #3]
   1b914:      	ldur	w10, [x9, #-0x4]
   1b918:      	sub	w10, w10, #0x1
   1b91c:      	stur	w10, [x9, #-0x4]
   1b920:      	cmp	w10, #0x0
   1b924:      	b.gt	0x1b974 <_js_asm_rt_get_key+0x150>
   1b928:      	mov	x19, x0
   1b92c:      	mov	x0, x8
   1b930:      	mov	x20, x1
   1b934:      	mov	x1, x9
   1b938:      	bl	0x1b938 <_js_asm_rt_get_key+0x114>
   1b93c:      	mov	x1, x20
   1b940:      	mov	x0, x19
   1b944:      	b	0x1b974 <_js_asm_rt_get_key+0x150>
   1b948:      	mov	x0, x19
   1b94c:      	ldp	x29, x30, [sp, #0x30]
   1b950:      	ldp	x20, x19, [sp, #0x20]
   1b954:      	ldp	x22, x21, [sp, #0x10]
   1b958:      	ldp	x24, x23, [sp], #0x40
   1b95c:      	b	0x1b95c <_js_asm_rt_get_key+0x138>
   1b960:      	ldr	x0, [x19, #0x10]
   1b964:      	bl	0x1b964 <_js_asm_rt_get_key+0x140>
   1b968:      	cbnz	w20, 0x1b8b0 <_js_asm_rt_get_key+0x8c>
   1b96c:      	mov	x0, #0x0                ; =0
   1b970:      	mov	w1, #0x6                ; =6
   1b974:      	ldp	x29, x30, [sp, #0x30]
   1b978:      	ldp	x20, x19, [sp, #0x20]
   1b97c:      	ldp	x22, x21, [sp, #0x10]
   1b980:      	ldp	x24, x23, [sp], #0x40
   1b984:      	ret
