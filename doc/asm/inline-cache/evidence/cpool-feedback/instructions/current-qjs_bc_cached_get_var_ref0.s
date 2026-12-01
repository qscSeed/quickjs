
/Users/wangyimin/workspace/meituan/quickjs-llvm-ic/.obj-ic-prefix/tos/gen/handlers.o:	file format mach-o arm64

Disassembly of section __TEXT,__text:

0000000000006afc <_qjs_bc_cached_get_var_ref0>:
    6afc:      	stp	x0, x1, [x21, #-0x10]
    6b00:      	ldr	x8, [sp, #0x48]
    6b04:      	ldr	x8, [x8]
    6b08:      	ldr	x8, [x8, #0x18]
    6b0c:      	ldp	x0, x1, [x8]
    6b10:      	tbnz	x1, #0x3f, 0x6b28 <_qjs_bc_exit_qjs_bc_cached_get_var_ref0_0__568+0x14>
