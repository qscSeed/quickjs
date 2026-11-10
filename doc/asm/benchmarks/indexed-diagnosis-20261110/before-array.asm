    3184:      	ldp	x1, x2, [x21, #-0x20]
    3188:      	ldp	x3, x4, [x21, #-0x10]
    318c:      	cmn	x2, #0x1
    3190:      	b.ne	0x31d0 <handler_get_array_el+0x4c>
    3194:      	cbnz	x4, 0x31d0 <handler_get_array_el+0x4c>
    3198:      	ldrh	w9, [x1, #0x12]
    319c:      	cmp	w9, #0x2
    31a0:      	b.ne	0x322c <handler_get_array_el+0xa8>
    31a4:      	ldr	w9, [x1, #0x38]
    31a8:      	cmp	w3, w9
    31ac:      	b.hs	0x31d0 <handler_get_array_el+0x4c>
    31b0:      	ldr	x9, [x1, #0x30]
    31b4:      	add	x9, x9, w3, uxtw #4
    31b8:      	ldp	x0, x1, [x9]
    31bc:      	tbz	x1, #0x3f, 0x31cc <handler_get_array_el+0x48>
    31c0:      	ldur	w9, [x0, #-0x4]
    31c4:      	add	w9, w9, #0x1
    31c8:      	stur	w9, [x0, #-0x4]
    31cc:      	b	0x31e4 <handler_get_array_el+0x60>
    31d0:      	stp	x20, x21, [x19]
    31d4:      	mov	x0, x19
    31d8:      	bl	0x31d8 <handler_get_array_el+0x54>
    31dc:      	cmp	x1, #0x6
    31e0:      	b.eq	0x3238 <handler_get_array_el+0xb4>
    31e4:      	ldp	x5, x6, [x21, #-0x20]
    31e8:      	tbz	x6, #0x3f, 0x3218 <handler_get_array_el+0x94>
    31ec:      	ldur	w9, [x5, #-0x4]
    31f0:      	subs	w9, w9, #0x1
    31f4:      	stur	w9, [x5, #-0x4]
    31f8:      	b.gt	0x3218 <handler_get_array_el+0x94>
    31fc:      	stp	x0, x1, [sp, #-0x10]!
    3200:      	mov	x1, x5
    3204:      	mov	x2, x6
    3208:      	stp	x20, x21, [x19]
    320c:      	mov	x0, x19
    3210:      	bl	0x3210 <handler_get_array_el+0x8c>
    3214:      	ldp	x0, x1, [sp], #0x10
    3218:      	stp	x0, x1, [x21, #-0x20]
    321c:      	sub	x21, x21, #0x10
    3220:      	ldrb	w23, [x20], #0x1
    3224:      	ldr	x9, [x22, w23, uxtw #3]
    3228:      	br	x9
    322c:      	adr	x16, 0x31d0 <handler_get_array_el+0x4c>
    3230:      	adr	x17, 0x31e4 <handler_get_array_el+0x60>
    3234:      	b	0x32c8 <handler_get_array_el2+0x88>
    3238:      	sub	x21, x21, #0x10
    323c:      	b	0x5c <ltmp0+0x5c>
