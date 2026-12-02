
/Users/wangyimin/workspace/meituan/quickjs-llvm-ic-keyed-bridge/.obj-keyed-bridge/plain/quickjs.o:	file format mach-o arm64

Disassembly of section __TEXT,__text:

000000000001b824 <_js_asm_rt_get_key>:
   1b824:      	ldp	x8, x9, [x0, #0x38]
   1b828:      	ldr	x5, [x8, #0x48]
   1b82c:      	ldr	x8, [x0]
   1b830:      	str	x8, [x9, #0x30]
   1b834:      	cmn	w2, #0x1
   1b838:      	b.ne	0x1b850 <_js_asm_rt_get_key+0x2c>
   1b83c:      	cbnz	w4, 0x1b84c <_js_asm_rt_get_key+0x28>
   1b840:      	ldrh	w8, [x1, #0x12]
   1b844:      	cmp	w8, #0x1
   1b848:      	b.ne	0x1b850 <_js_asm_rt_get_key+0x2c>
   1b84c:      	b	0x1b84c <_js_asm_rt_get_key+0x28>
   1b850:      	mov	x0, x5
   1b854:      	b	0x1b854 <_js_asm_rt_get_key+0x30>
