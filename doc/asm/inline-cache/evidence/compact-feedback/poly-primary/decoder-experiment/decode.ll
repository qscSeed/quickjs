target triple = "arm64-apple-macosx27.2.0"
define i64 @old_decoder() {
 %v = call i32 asm sideeffect "ldr ${0:w}, [x20], #4", "=r,~{memory}"()
 %q = zext i32 %v to i64
 ret i64 %q
}
define i64 @range_decoder() {
 %v = call i64 asm sideeffect "ldr ${0:w}, [x20], #4", "=r,~{memory}"(), !range !0
 %n = trunc i64 %v to i32
 %q = zext i32 %n to i64
 ret i64 %q
}
!0 = !{i64 0, i64 4294967296}
