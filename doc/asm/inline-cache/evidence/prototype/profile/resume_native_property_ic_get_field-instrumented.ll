define hidden void @qjs_bc_resume_native_property_ic_get_field(i64 %native0, i64 %native1, i64 %native2, i64 %native3, i64 %native4, i64 %native5, i64 %native6, i64 %native7) local_unnamed_addr #3 !dbg !4234 {
b0_entry:
  tail call void asm sideeffect ".cfi_def_cfa x29, 128\0A.cfi_offset 29, -128\0A.cfi_offset 30, -120\0A.cfi_offset 19, -112\0A.cfi_offset 20, -104\0A.cfi_offset 21, -96\0A.cfi_offset 22, -88\0A.cfi_offset 23, -80\0A.cfi_offset 24, -72\0A.cfi_offset 25, -64\0A.cfi_offset 26, -56\0A.cfi_offset 27, -48\0A.cfi_offset 28, -40", "~{memory}"() #6
  %lowered1 = tail call i64 asm "mov $0, x21", "=r"() #6
  %v0 = inttoptr i64 %native0 to ptr, !dbg !4235
  %v2 = getelementptr i8, ptr %v0, i64 18, !dbg !4236
  %v3 = load i8, ptr %v2, align 1, !dbg !4237
  %0 = add i8 %v3, -3, !dbg !4238
  %v6 = icmp ult i8 %0, 4, !dbg !4238
  br i1 %v6, label %b3_guard_ok, label %b1_original_lookup, !dbg !4239

b1_original_lookup:                               ; preds = %b0_entry
  %pgocount = load i64, ptr @__profc_qjs_bc_resume_native_property_ic_get_field, align 8, !dbg !4240
  %1 = add i64 %pgocount, 1, !dbg !4240
  store i64 %1, ptr @__profc_qjs_bc_resume_native_property_ic_get_field, align 8, !dbg !4240
  %lowered3 = and i64 %native1, 4294967295, !dbg !4240
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_0__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_0__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_0__${:uid}\0A_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_0__${:uid}:\0Ab _qjs_bc_resume_extended_plain_get_field", "{x2},~{memory}"(i64 %lowered3) #6, !dbg !4240
  unreachable, !dbg !4240

b2_invalidated_record:                            ; preds = %b5_own_descriptor, %b4_weak_cell
  %pgocount1 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_native_property_ic_get_field, i64 8), align 8, !dbg !4241
  %2 = add i64 %pgocount1, 1, !dbg !4241
  store i64 %2, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_native_property_ic_get_field, i64 8), align 8, !dbg !4241
  %lowered4 = and i64 %native1, 4294967295, !dbg !4241
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_1__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_1__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_1__${:uid}\0A_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_1__${:uid}:\0Ab _qjs_bc_ic_miss_plain_get_field", "{x1},{x2},~{memory}"(i64 %lowered4, i64 5) #6, !dbg !4241
  unreachable, !dbg !4241

b3_guard_ok:                                      ; preds = %b0_entry
  %v7 = getelementptr i8, ptr %v0, i64 24, !dbg !4236
  %v8 = load ptr, ptr %v7, align 1, !dbg !4237
  %v9.not = icmp eq ptr %v8, null, !dbg !4242
  br i1 %v9.not, label %b5_own_descriptor, label %b4_weak_cell, !dbg !4242

b4_weak_cell:                                     ; preds = %b3_guard_ok
  %v10 = getelementptr i8, ptr %v8, i64 4, !dbg !4236
  %v11 = load i32, ptr %v10, align 1, !dbg !4237
  %v12 = icmp eq i32 %v11, 1, !dbg !4243
  br i1 %v12, label %b7_guard_ok, label %b2_invalidated_record, !dbg !4243

b5_own_descriptor:                                ; preds = %b3_guard_ok
  %pgocount2 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_native_property_ic_get_field, i64 16), align 8, !dbg !4244
  %3 = add i64 %pgocount2, 1, !dbg !4244
  store i64 %3, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_native_property_ic_get_field, i64 16), align 8, !dbg !4244
  %4 = and i8 %v3, 6, !dbg !4244
  %switch = icmp eq i8 %4, 4, !dbg !4244
  br i1 %switch, label %b8_guard_ok, label %b2_invalidated_record, !dbg !4244

b6_special_kind:                                  ; preds = %b8_guard_ok, %b7_guard_ok
  %v21 = phi ptr [ %v13, %b7_guard_ok ], [ %v20, %b8_guard_ok ], !dbg !4245
  switch i8 %v3, label %b12_live_descriptor [
    i8 5, label %b9_missing
    i8 6, label %b11_typed_length
  ], !dbg !4246

b7_guard_ok:                                      ; preds = %b4_weak_cell
  %lowered7 = getelementptr i8, ptr %v8, i64 8, !dbg !4247
  %v13 = load ptr, ptr %lowered7, align 8, !dbg !4247
  br label %b6_special_kind, !dbg !4248

b8_guard_ok:                                      ; preds = %b5_own_descriptor
  %pgocount3 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_native_property_ic_get_field, i64 24), align 8, !dbg !4249
  %5 = add i64 %pgocount3, 1, !dbg !4249
  store i64 %5, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_native_property_ic_get_field, i64 24), align 8, !dbg !4249
  %v17 = inttoptr i64 %lowered1 to ptr, !dbg !4249
  %v18 = getelementptr i8, ptr %v17, i64 -16, !dbg !4236
  %v19 = load i64, ptr %v18, align 1, !dbg !4237
  %v20 = inttoptr i64 %v19 to ptr, !dbg !4250
  br label %b6_special_kind, !dbg !4251

b9_missing:                                       ; preds = %b6_special_kind
  %pgocount4 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_native_property_ic_get_field, i64 40), align 8, !dbg !4252
  %6 = add i64 %pgocount4, 1, !dbg !4252
  store i64 %6, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_native_property_ic_get_field, i64 40), align 8, !dbg !4252
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_2__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_2__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_2__${:uid}\0A_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_2__${:uid}:\0Ab _qjs_bc_resume_native_property_result_get_field", "{x0},{x1},~{memory}"(i64 0, i64 3) #6, !dbg !4252
  unreachable, !dbg !4252

b11_typed_length:                                 ; preds = %b6_special_kind
  %pgocount5 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_native_property_ic_get_field, i64 32), align 8, !dbg !4249
  %7 = add i64 %pgocount5, 1, !dbg !4249
  store i64 %7, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_native_property_ic_get_field, i64 32), align 8, !dbg !4249
  %v24 = inttoptr i64 %lowered1 to ptr, !dbg !4249
  %v25 = getelementptr i8, ptr %v24, i64 -16, !dbg !4236
  %v26 = load i64, ptr %v25, align 1, !dbg !4237
  %v27 = inttoptr i64 %v26 to ptr, !dbg !4253
  %v28 = getelementptr i8, ptr %v27, i64 56, !dbg !4236
  %v29 = load i32, ptr %v28, align 1, !dbg !4237
  %v30 = sext i32 %v29 to i64, !dbg !4254
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_3__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_3__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_3__${:uid}\0A_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_3__${:uid}:\0Ab _qjs_bc_resume_native_property_result_get_field", "{x0},{x1},~{memory}"(i64 %v30, i64 0) #6, !dbg !4252
  unreachable, !dbg !4252

b12_live_descriptor:                              ; preds = %b6_special_kind
  %v31 = getelementptr i8, ptr %v21, i64 32, !dbg !4236
  %v32 = load ptr, ptr %v31, align 1, !dbg !4237
  %v33 = getelementptr i8, ptr %v0, i64 12, !dbg !4236
  %v34 = load i32, ptr %v33, align 1, !dbg !4237
  %v35 = zext i32 %v34 to i64, !dbg !4255
  %lowered13 = shl nuw nsw i64 %v35, 4, !dbg !4236
  %v36 = getelementptr i8, ptr %v32, i64 %lowered13, !dbg !4236
  %v37 = icmp eq i8 %v3, 4, !dbg !4256
  br i1 %v37, label %b13_getter, label %b14_prototype_field, !dbg !4256

b13_getter:                                       ; preds = %b12_live_descriptor
  %pgocount6 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_native_property_ic_get_field, i64 48), align 8, !dbg !4252
  %8 = add i64 %pgocount6, 1, !dbg !4252
  store i64 %8, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_native_property_ic_get_field, i64 48), align 8, !dbg !4252
  %lowered15 = ptrtoint ptr %v36 to i64, !dbg !4252
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_4__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_4__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_4__${:uid}\0A_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_4__${:uid}:\0Ab _qjs_bc_resume_native_property_accessor_get_field", "{x0},{x1},~{memory}"(i64 1073741824, i64 %lowered15) #6, !dbg !4252
  unreachable, !dbg !4252

b14_prototype_field:                              ; preds = %b12_live_descriptor
  %v39 = load i64, ptr %v36, align 1, !dbg !4237
  %v40 = getelementptr i8, ptr %v36, i64 8, !dbg !4236
  %v41 = load i64, ptr %v40, align 1, !dbg !4237
  %lowered17 = icmp slt i64 %v41, 0, !dbg !4257
  br i1 %lowered17, label %native_ref_42, label %native_rc_done_42, !dbg !4257

native_ref_42:                                    ; preds = %b14_prototype_field
  %pgocount7 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_native_property_ic_get_field, i64 64), align 8, !dbg !4257
  %9 = add i64 %pgocount7, 1, !dbg !4257
  store i64 %9, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_native_property_ic_get_field, i64 64), align 8, !dbg !4257
  %lowered18 = inttoptr i64 %v39 to ptr, !dbg !4257
  %lowered19 = getelementptr i8, ptr %lowered18, i64 -4, !dbg !4257
  %lowered20 = load i32, ptr %lowered19, align 1, !dbg !4257
  %lowered21 = add i32 %lowered20, 1, !dbg !4257
  store i32 %lowered21, ptr %lowered19, align 1, !dbg !4257
  br label %native_rc_done_42, !dbg !4257

native_rc_done_42:                                ; preds = %native_ref_42, %b14_prototype_field
  %pgocount8 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_native_property_ic_get_field, i64 56), align 8, !dbg !4252
  %10 = add i64 %pgocount8, 1, !dbg !4252
  store i64 %10, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_native_property_ic_get_field, i64 56), align 8, !dbg !4252
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_5__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_5__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_5__${:uid}\0A_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_field_5__${:uid}:\0Ab _qjs_bc_resume_native_property_result_get_field", "{x0},{x1},~{memory}"(i64 %v39, i64 %v41) #6, !dbg !4252
  unreachable, !dbg !4252
}
