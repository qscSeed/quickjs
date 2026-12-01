
/Users/wangyimin/workspace/meituan/quickjs-llvm-ic/.obj-ic-prefix/tos/gen/handlers.o:	file format mach-o arm64

Disassembly of section __TEXT,__text:

000000000000f110 <_qjs_asm_handler_call2>:
    f110:      	ldp	x1, x2, [x21, #-0x30]
    f114:      	cmn	x2, #0x1
    f118:      	b.ne	0xf16c <_qjs_bc_exit_qjs_asm_handler_call2_2__1490+0x8>
    f11c:      	ldrh	w8, [x1, #0x12]
    f120:      	cmp	w8, #0xd
    f124:      	b.ne	0xf144 <_qjs_bc_exit_qjs_asm_handler_call2_0__1489+0x8>
    f128:      	sub	x6, x21, #0x20
    f12c:      	mov	x2, #-0x1               ; =-1
    f130:      	mov	x3, #0x0                ; =0
    f134:      	mov	w4, #0x3                ; =3
    f138:      	mov	w5, #0x2                ; =2
