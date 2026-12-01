
/Users/wangyimin/workspace/meituan/quickjs-llvm-ic/.obj-ic-prefix/tos/gen/handlers.o:	file format mach-o arm64

Disassembly of section __TEXT,__text:

0000000000015e2c <_qjs_bc_resume_native_frame_return_start>:
   15e2c:      	ldr	x8, [sp, #0x38]
   15e30:      	ldrh	w8, [x8, #0x40]
   15e34:      	cbnz	w8, 0x15ec8 <_qjs_bc_exit_qjs_bc_resume_native_frame_return_start_0__2442>
   15e38:      	add	x8, sp, #0x110
   15e3c:      	mov	x9, x21
   15e40:      	b	0x15e48 <_qjs_bc_resume_native_frame_return_start+0x1c>
   15e44:      	add	x8, x8, #0x10
   15e48:      	cmp	x8, x9
   15e4c:      	b.hs	0x15e7c <_qjs_bc_exit_qjs_bc_resume_native_frame_return_start_2__2440+0x8>
   15e50:      	ldr	x2, [x8, #0x8]
   15e54:      	tbz	x2, #0x3f, 0x15e44 <_qjs_bc_resume_native_frame_return_start+0x18>
   15e58:      	ldr	x1, [x8]
   15e5c:      	ldur	w10, [x1, #-0x4]
   15e60:      	subs	w10, w10, #0x1
   15e64:      	stur	w10, [x1, #-0x4]
   15e68:      	b.gt	0x15e44 <_qjs_bc_resume_native_frame_return_start+0x18>
   15e6c:      	add	x8, x8, #0x10
   15e70:      	str	x8, [sp, #0x90]
