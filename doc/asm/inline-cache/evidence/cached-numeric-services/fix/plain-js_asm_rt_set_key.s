
/Users/wangyimin/workspace/meituan/quickjs-llvm-ic-keyed-bridge/.obj-keyed-bridge/plain/quickjs.o:	file format mach-o arm64

Disassembly of section __TEXT,__text:

000000000001b988 <_js_asm_rt_set_key>:
   1b988:      	ldp	x8, x9, [x0, #0x38]
   1b98c:      	ldr	x7, [x8, #0x48]
   1b990:      	ldr	x8, [x0]
   1b994:      	str	x8, [x9, #0x30]
   1b998:      	cmn	w2, #0x1
   1b99c:      	b.ne	0x1b9b4 <_js_asm_rt_set_key+0x2c>
   1b9a0:      	cbnz	w4, 0x1b9b0 <_js_asm_rt_set_key+0x28>
   1b9a4:      	ldrh	w8, [x1, #0x12]
   1b9a8:      	cmp	w8, #0x1
   1b9ac:      	b.ne	0x1b9b4 <_js_asm_rt_set_key+0x2c>
   1b9b0:      	b	0x1b9b0 <_js_asm_rt_set_key+0x28>
   1b9b4:      	mov	x0, x7
   1b9b8:      	mov	w7, #0x8000             ; =32768
   1b9bc:      	b	0x1b9bc <_js_asm_rt_set_key+0x34>
