declare i64 @llvm.read_register.i64(metadata)
define i64 @probe() "target-features"="+reserve-x21" {
 %base = call i64 @llvm.read_register.i64(metadata !0)
 %ptr = inttoptr i64 %base to ptr
 %field = getelementptr i8, ptr %ptr, i64 72
 %value = load i64, ptr %field, align 8
 ret i64 %value
}
!0 = !{!"x21"}
