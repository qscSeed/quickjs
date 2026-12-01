
/Users/wangyimin/workspace/meituan/quickjs-llvm-ic/.obj-ic-transitions/tos/gen/handlers.o:	file format mach-o arm64

Disassembly of section __TEXT,__text:

0000000000006b20 <_qjs_bc_cached_get_var_ref0>:
    6b20:      	stp	x0, x1, [x21, #-0x10]
    6b24:      	ldr	x8, [sp, #0x48]
    6b28:      	ldr	x8, [x8]
    6b2c:      	ldr	x8, [x8, #0x18]
    6b30:      	ldp	x0, x1, [x8]
    6b34:      	tbnz	x1, #0x3f, 0x6b4c <_qjs_bc_exit_qjs_bc_cached_get_var_ref0_0__568+0x14>
