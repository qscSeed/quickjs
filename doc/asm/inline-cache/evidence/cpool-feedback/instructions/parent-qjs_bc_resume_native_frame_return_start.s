
/Users/wangyimin/workspace/meituan/quickjs-llvm-ic/.obj-ic-transitions/tos/gen/handlers.o:	file format mach-o arm64

Disassembly of section __TEXT,__text:

0000000000015e5c <_qjs_bc_resume_native_frame_return_start>:
   15e5c:      	ldr	x8, [sp, #0x38]
   15e60:      	ldrh	w8, [x8, #0x40]
   15e64:      	cbnz	w8, 0x15ef8 <_qjs_bc_exit_qjs_bc_resume_native_frame_return_start_0__2442>
   15e68:      	add	x8, sp, #0x110
   15e6c:      	mov	x9, x21
   15e70:      	b	0x15e78 <_qjs_bc_resume_native_frame_return_start+0x1c>
   15e74:      	add	x8, x8, #0x10
   15e78:      	cmp	x8, x9
   15e7c:      	b.hs	0x15eac <_qjs_bc_exit_qjs_bc_resume_native_frame_return_start_2__2440+0x8>
   15e80:      	ldr	x2, [x8, #0x8]
   15e84:      	tbz	x2, #0x3f, 0x15e74 <_qjs_bc_resume_native_frame_return_start+0x18>
   15e88:      	ldr	x1, [x8]
   15e8c:      	ldur	w10, [x1, #-0x4]
   15e90:      	subs	w10, w10, #0x1
   15e94:      	stur	w10, [x1, #-0x4]
   15e98:      	b.gt	0x15e74 <_qjs_bc_resume_native_frame_return_start+0x18>
   15e9c:      	add	x8, x8, #0x10
   15ea0:      	str	x8, [sp, #0x90]
