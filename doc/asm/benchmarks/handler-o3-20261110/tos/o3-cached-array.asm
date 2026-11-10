    2200:      	cbnz	x1, 0x2374 <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__199>
    2204:      	ldur	x8, [x21, #-0x18]
    2208:      	cmn	x8, #0x1
    220c:      	b.ne	0x2374 <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__199>
    2210:      	ldur	x4, [x21, #-0x20]
    2214:      	ldrh	w8, [x4, #0x12]
    2218:      	cmp	w8, #0x2
    221c:      	b.ne	0x2268 <_qjs_bc_exit_qjs_bc_cached_get_array_el_1__197+0x8>
    2220:      	ldr	w8, [x4, #0x38]
    2224:      	cmp	w8, w0
    2228:      	b.ls	0x2374 <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__199>
    222c:      	ldr	x8, [x4, #0x30]
    2230:      	ubfiz	x9, x0, #4, #32
    2234:      	add	x9, x8, x9
    2238:      	ldp	x8, x1, [x9]
    223c:      	tbnz	x1, #0x3f, 0x22b8 <_qjs_bc_exit_qjs_bc_cached_get_array_el_1__197+0x58>
    2240:      	mov	x5, #-0x1               ; =-1
    2244:      	ldur	w9, [x4, #-0x4]
    2248:      	sub	w9, w9, #0x1
    224c:      	stur	w9, [x4, #-0x4]
    2250:      	cmp	w9, #0x0
    2254:      	b.gt	0x22e4 <_qjs_bc_exit_qjs_bc_cached_get_array_el_1__197+0x84>
    2258:      	stp	x0, xzr, [x21, #-0x10]
    225c:      	mov	x0, x8
    2260:      	b	0x2260 <_qjs_bc_exit_qjs_bc_cached_get_array_el_1__197>
    2264:      	brk	#0x1
    2268:      	sub	w9, w8, #0x15
    226c:      	cmp	w9, #0xc
    2270:      	b.hs	0x2374 <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__199>
    2274:      	ldr	w9, [x4, #0x38]
    2278:      	cmp	w9, w0
    227c:      	b.ls	0x2374 <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__199>
    2280:      	cmp	w8, #0x18
    2284:      	b.le	0x22fc <_qjs_bc_exit_qjs_bc_cached_get_array_el_2__198+0x14>
    2288:      	cmp	w8, #0x1a
    228c:      	b.le	0x2350 <_qjs_bc_exit_qjs_bc_cached_get_array_el_2__198+0x68>
    2290:      	cmp	w8, #0x1b
    2294:      	b.eq	0x238c <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__199+0x18>
    2298:      	cmp	w8, #0x1f
    229c:      	b.eq	0x23b8 <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__199+0x44>
    22a0:      	cmp	w8, #0x20
    22a4:      	b.ne	0x2374 <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__199>
    22a8:      	ldr	x8, [x4, #0x30]
    22ac:      	ubfiz	x9, x0, #3, #32
    22b0:      	ldr	x8, [x8, x9]
    22b4:      	b	0x23d4 <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__199+0x60>
    22b8:      	ldur	w9, [x8, #-0x4]
    22bc:      	add	w9, w9, #0x1
    22c0:      	stur	w9, [x8, #-0x4]
    22c4:      	ldur	x5, [x21, #-0x18]
    22c8:      	tbz	x5, #0x3f, 0x22e4 <_qjs_bc_exit_qjs_bc_cached_get_array_el_1__197+0x84>
    22cc:      	ldur	x4, [x21, #-0x20]
    22d0:      	ldur	w9, [x4, #-0x4]
    22d4:      	sub	w9, w9, #0x1
    22d8:      	stur	w9, [x4, #-0x4]
    22dc:      	cmp	w9, #0x0
    22e0:      	b.le	0x2258 <_qjs_bc_cached_get_array_el+0x58>
    22e4:      	mov	x0, x8
    22e8:      	sub	x21, x21, #0x10
    22ec:      	ldrb	w9, [x20], #0x1
    22f0:      	ldr	x9, [x23, w9, uxtw #3]
    22f4:      	br	x9
    22f8:      	brk	#0x1
    22fc:      	cmp	w8, #0x16
    2300:      	b.gt	0x2328 <_qjs_bc_exit_qjs_bc_cached_get_array_el_2__198+0x40>
    2304:      	cmp	w8, #0x15
    2308:      	b.eq	0x237c <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__199+0x8>
    230c:      	cmp	w8, #0x16
    2310:      	b.ne	0x2374 <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__199>
    2314:      	mov	x1, #0x0                ; =0
    2318:      	ldr	x8, [x4, #0x30]
    231c:      	ldrsb	x8, [x8, w0, uxtw]
    2320:      	mov	w8, w8
    2324:      	b	0x23d8 <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__199+0x64>
    2328:      	cmp	w8, #0x17
    232c:      	b.eq	0x237c <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__199+0x8>
    2330:      	cmp	w8, #0x18
    2334:      	b.ne	0x2374 <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__199>
    2338:      	mov	x1, #0x0                ; =0
    233c:      	ldr	x8, [x4, #0x30]
    2340:      	ubfiz	x9, x0, #1, #32
    2344:      	ldrsh	x8, [x8, x9]
    2348:      	mov	w8, w8
    234c:      	b	0x23d8 <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__199+0x64>
    2350:      	cmp	w8, #0x19
    2354:      	b.eq	0x23a4 <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__199+0x30>
    2358:      	cmp	w8, #0x1a
    235c:      	b.ne	0x2374 <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__199>
    2360:      	mov	x1, #0x0                ; =0
    2364:      	ldr	x8, [x4, #0x30]
    2368:      	ubfiz	x9, x0, #2, #32
    236c:      	ldr	w8, [x8, x9]
    2370:      	b	0x23d8 <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__199+0x64>
    2374:      	b	0x2374 <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__199>
    2378:      	brk	#0x1
    237c:      	mov	x1, #0x0                ; =0
    2380:      	ldr	x8, [x4, #0x30]
    2384:      	ldrb	w8, [x8, w0, uxtw]
    2388:      	b	0x23d8 <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__199+0x64>
    238c:      	ldr	x8, [x4, #0x30]
    2390:      	ubfiz	x9, x0, #2, #32
    2394:      	ldr	w8, [x8, x9]
    2398:      	tbnz	w8, #0x1f, 0x23cc <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__199+0x58>
    239c:      	mov	x1, #0x0                ; =0
    23a0:      	b	0x23d8 <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__199+0x64>
    23a4:      	mov	x1, #0x0                ; =0
    23a8:      	ldr	x8, [x4, #0x30]
    23ac:      	ubfiz	x9, x0, #1, #32
    23b0:      	ldrh	w8, [x8, x9]
    23b4:      	b	0x23d8 <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__199+0x64>
    23b8:      	ldr	x8, [x4, #0x30]
    23bc:      	ubfiz	x9, x0, #2, #32
    23c0:      	ldr	s0, [x8, x9]
    23c4:      	fcvt	d0, s0
    23c8:      	b	0x23d0 <_qjs_bc_exit_qjs_bc_cached_get_array_el_0__199+0x5c>
    23cc:      	ucvtf	d0, w8
    23d0:      	fmov	x8, d0
    23d4:      	mov	w1, #0x8                ; =8
    23d8:      	ldur	w9, [x4, #-0x4]
    23dc:      	sub	w9, w9, #0x1
    23e0:      	stur	w9, [x4, #-0x4]
    23e4:      	cmp	w9, #0x0
    23e8:      	b.le	0x2404 <_qjs_bc_exit_qjs_bc_cached_get_array_el_4__200+0x14>
    23ec:      	mov	x0, x8
    23f0:      	sub	x21, x21, #0x10
    23f4:      	ldrb	w9, [x20], #0x1
    23f8:      	ldr	x9, [x23, w9, uxtw #3]
    23fc:      	br	x9
    2400:      	brk	#0x1
    2404:      	stp	x0, xzr, [x21, #-0x10]
    2408:      	mov	x0, x8
    240c:      	mov	x5, #-0x1               ; =-1
    2410:      	b	0x2410 <_qjs_bc_exit_qjs_bc_cached_get_array_el_3__201>
    2414:      	brk	#0x1
