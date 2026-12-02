
.obj-cache-cause/assembly/baseline.o:	file format mach-o arm64

Disassembly of section __TEXT,__text:

000000000001a634 <_js_asm_rt_set_key>:
   1a634:      	ldr	x8, [x0]
   1a638:      	ldp	x10, x9, [x0, #0x38]
   1a63c:      	str	x8, [x9, #0x30]
   1a640:      	ldr	x0, [x10, #0x48]
   1a644:      	mov	w7, #0x8000             ; =32768
   1a648:      	b	0x1a648 <_js_asm_rt_set_key+0x14>
