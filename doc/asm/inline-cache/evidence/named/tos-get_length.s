
.obj-ic-named-v4/tos/gen/handlers.o:	file format mach-o arm64

Disassembly of section __TEXT,__text:

0000000000003194 <_qjs_bc_cached_get_length>:
    3194:      	mov	x5, x1
    3198:      	mov	x4, x0
    319c:      	cmn	x1, #0x1
    31a0:      	b.ne	0x32c0 <_qjs_bc_exit_qjs_bc_cached_get_length_4__277+0x8>
    31a4:      	ldr	x8, [x4, #0x18]
    31a8:      	ldr	x8, [x8, #0x38]
    31ac:      	cbz	x8, 0x3348 <_qjs_bc_exit_qjs_bc_cached_get_length_3__279+0x1c>
    31b0:      	ldr	x9, [sp, #0x38]
    31b4:      	ldr	x9, [x9, #0x60]
    31b8:      	cbz	x9, 0x335c <_qjs_bc_exit_qjs_bc_cached_get_length_0__280+0x8>
    31bc:      	ldr	x10, [x9, #0x20]
    31c0:      	cbz	x10, 0x3348 <_qjs_bc_exit_qjs_bc_cached_get_length_3__279+0x1c>
    31c4:      	mov	x11, x20
    31c8:      	ldr	w10, [x10, x11, lsl #2]
    31cc:      	cbz	w10, 0x3348 <_qjs_bc_exit_qjs_bc_cached_get_length_3__279+0x1c>
    31d0:      	add	x9, x9, x10
    31d4:      	ldr	x10, [x9, #0x10]
    31d8:      	cmp	x8, x10
    31dc:      	b.ne	0x31fc <_qjs_bc_cached_get_length+0x68>
    31e0:      	ldrh	w10, [x4, #0x12]
    31e4:      	ldr	w11, [x9, #0x24]
    31e8:      	cmp	w11, w10
    31ec:      	b.eq	0x32f8 <_qjs_bc_exit_qjs_bc_cached_get_length_7__278+0x10>
    31f0:      	ldrh	w11, [x9, #0x20]
    31f4:      	cmp	w10, w11
    31f8:      	b.eq	0x3348 <_qjs_bc_exit_qjs_bc_cached_get_length_3__279+0x1c>
    31fc:      	ldrb	w10, [x9, #0xa]
    3200:      	cmp	w10, #0x2
    3204:      	b.ne	0x333c <_qjs_bc_exit_qjs_bc_cached_get_length_3__279+0x10>
    3208:      	ldrb	w10, [x9, #0xb]
    320c:      	cmp	x10, #0x2
    3210:      	b.lo	0x335c <_qjs_bc_exit_qjs_bc_cached_get_length_0__280+0x8>
    3214:      	ldr	x9, [x9, #0x28]
    3218:      	sub	x10, x10, #0x1
    321c:      	add	x9, x9, #0x2c
    3220:      	b	0x3230 <_qjs_bc_cached_get_length+0x9c>
    3224:      	add	x9, x9, #0x18
    3228:      	subs	x10, x10, #0x1
    322c:      	b.eq	0x335c <_qjs_bc_exit_qjs_bc_cached_get_length_0__280+0x8>
    3230:      	ldur	x11, [x9, #-0x14]
    3234:      	cmp	x8, x11
    3238:      	b.ne	0x3224 <_qjs_bc_cached_get_length+0x90>
    323c:      	ldrh	w11, [x4, #0x12]
    3240:      	ldr	w12, [x9]
    3244:      	cmp	w12, w11
    3248:      	b.eq	0x325c <_qjs_bc_cached_get_length+0xc8>
    324c:      	ldurh	w12, [x9, #-0x4]
    3250:      	cmp	w11, w12
    3254:      	b.ne	0x3224 <_qjs_bc_cached_get_length+0x90>
    3258:      	b	0x3348 <_qjs_bc_exit_qjs_bc_cached_get_length_3__279+0x1c>
    325c:      	ldr	x8, [x4, #0x20]
    3260:      	ldur	w9, [x9, #-0x8]
    3264:      	add	x8, x8, x9, lsl #4
    3268:      	ldp	x0, x1, [x8]
    326c:      	tbnz	x1, #0x3f, 0x3294 <_qjs_bc_exit_qjs_bc_cached_get_length_5__276+0x10>
    3270:      	ldur	w8, [x4, #-0x4]
    3274:      	sub	w8, w8, #0x1
    3278:      	stur	w8, [x4, #-0x4]
    327c:      	cmp	w8, #0x0
    3280:      	b.le	0x32b4 <_qjs_bc_exit_qjs_bc_cached_get_length_5__276+0x30>
