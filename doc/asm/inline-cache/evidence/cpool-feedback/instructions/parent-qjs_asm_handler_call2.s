
/Users/wangyimin/workspace/meituan/quickjs-llvm-ic/.obj-ic-transitions/tos/gen/handlers.o:	file format mach-o arm64

Disassembly of section __TEXT,__text:

000000000000f140 <_qjs_asm_handler_call2>:
    f140:      	ldp	x1, x2, [x21, #-0x30]
    f144:      	cmn	x2, #0x1
    f148:      	b.ne	0xf19c <_qjs_bc_exit_qjs_asm_handler_call2_2__1490+0x8>
    f14c:      	ldrh	w8, [x1, #0x12]
    f150:      	cmp	w8, #0xd
    f154:      	b.ne	0xf174 <_qjs_bc_exit_qjs_asm_handler_call2_0__1489+0x8>
    f158:      	sub	x6, x21, #0x20
    f15c:      	mov	x2, #-0x1               ; =-1
    f160:      	mov	x3, #0x0                ; =0
    f164:      	mov	w4, #0x3                ; =3
    f168:      	mov	w5, #0x2                ; =2
