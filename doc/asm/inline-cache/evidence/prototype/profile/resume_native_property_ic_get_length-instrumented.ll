define hidden void @qjs_bc_resume_native_property_ic_get_length(i64 %native0, i64 %native1, i64 %native2, i64 %native3, i64 %native4, i64 %native5, i64 %native6, i64 %native7) local_unnamed_addr #3 !dbg !4375 {
b0_entry:
  tail call void asm sideeffect ".cfi_def_cfa x29, 128\0A.cfi_offset 29, -128\0A.cfi_offset 30, -120\0A.cfi_offset 19, -112\0A.cfi_offset 20, -104\0A.cfi_offset 21, -96\0A.cfi_offset 22, -88\0A.cfi_offset 23, -80\0A.cfi_offset 24, -72\0A.cfi_offset 25, -64\0A.cfi_offset 26, -56\0A.cfi_offset 27, -48\0A.cfi_offset 28, -40", "~{memory}"() #6
  %lowered1 = tail call i64 asm "mov $0, x21", "=r"() #6
  %v0 = inttoptr i64 %native0 to ptr, !dbg !4376
  %v2 = getelementptr i8, ptr %v0, i64 18, !dbg !4377
  %v3 = load i8, ptr %v2, align 1, !dbg !4378
  %0 = add i8 %v3, -3, !dbg !4379
  %v6 = icmp ult i8 %0, 4, !dbg !4379
  br i1 %v6, label %b3_guard_ok, label %b1_original_lookup, !dbg !4380

b1_original_lookup:                               ; preds = %b0_entry
  %pgocount = load i64, ptr @__profc_qjs_bc_resume_native_property_ic_get_length, align 8, !dbg !4381
  %1 = add i64 %pgocount, 1, !dbg !4381
  store i64 %1, ptr @__profc_qjs_bc_resume_native_property_ic_get_length, align 8, !dbg !4381
  %lowered3 = and i64 %native1, 4294967295, !dbg !4381
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_0__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_0__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_0__${:uid}\0A_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_0__${:uid}:\0Ab _qjs_bc_resume_extended_plain_get_length", "{x2},~{memory}"(i64 %lowered3) #6, !dbg !4381
  unreachable, !dbg !4381

b2_invalidated_record:                            ; preds = %b5_own_descriptor, %b4_weak_cell
  %pgocount1 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_native_property_ic_get_length, i64 8), align 8, !dbg !4382
  %2 = add i64 %pgocount1, 1, !dbg !4382
  store i64 %2, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_native_property_ic_get_length, i64 8), align 8, !dbg !4382
  %lowered4 = and i64 %native1, 4294967295, !dbg !4382
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_1__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_1__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_1__${:uid}\0A_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_1__${:uid}:\0Ab _qjs_bc_ic_miss_plain_get_length", "{x1},{x2},~{memory}"(i64 %lowered4, i64 1) #6, !dbg !4382
  unreachable, !dbg !4382

b3_guard_ok:                                      ; preds = %b0_entry
  %v7 = getelementptr i8, ptr %v0, i64 24, !dbg !4377
  %v8 = load ptr, ptr %v7, align 1, !dbg !4378
  %v9.not = icmp eq ptr %v8, null, !dbg !4383
  br i1 %v9.not, label %b5_own_descriptor, label %b4_weak_cell, !dbg !4383

b4_weak_cell:                                     ; preds = %b3_guard_ok
  %v10 = getelementptr i8, ptr %v8, i64 4, !dbg !4377
  %v11 = load i32, ptr %v10, align 1, !dbg !4378
  %v12 = icmp eq i32 %v11, 1, !dbg !4384
  br i1 %v12, label %b7_guard_ok, label %b2_invalidated_record, !dbg !4384

b5_own_descriptor:                                ; preds = %b3_guard_ok
  %pgocount2 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_native_property_ic_get_length, i64 16), align 8, !dbg !4385
  %3 = add i64 %pgocount2, 1, !dbg !4385
  store i64 %3, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_native_property_ic_get_length, i64 16), align 8, !dbg !4385
  %4 = and i8 %v3, 6, !dbg !4385
  %switch = icmp eq i8 %4, 4, !dbg !4385
  br i1 %switch, label %b8_guard_ok, label %b2_invalidated_record, !dbg !4385

b6_special_kind:                                  ; preds = %b8_guard_ok, %b7_guard_ok
  %v21 = phi ptr [ %v13, %b7_guard_ok ], [ %v20, %b8_guard_ok ], !dbg !4386
  switch i8 %v3, label %b12_live_descriptor [
    i8 5, label %b9_missing
    i8 6, label %b11_typed_length
  ], !dbg !4387

b7_guard_ok:                                      ; preds = %b4_weak_cell
  %lowered7 = getelementptr i8, ptr %v8, i64 8, !dbg !4388
  %v13 = load ptr, ptr %lowered7, align 8, !dbg !4388
  br label %b6_special_kind, !dbg !4389

b8_guard_ok:                                      ; preds = %b5_own_descriptor
  %pgocount3 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_native_property_ic_get_length, i64 24), align 8, !dbg !4390
  %5 = add i64 %pgocount3, 1, !dbg !4390
  store i64 %5, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_native_property_ic_get_length, i64 24), align 8, !dbg !4390
  %v17 = inttoptr i64 %lowered1 to ptr, !dbg !4390
  %v18 = getelementptr i8, ptr %v17, i64 -16, !dbg !4377
  %v19 = load i64, ptr %v18, align 1, !dbg !4378
  %v20 = inttoptr i64 %v19 to ptr, !dbg !4391
  br label %b6_special_kind, !dbg !4392

b9_missing:                                       ; preds = %b6_special_kind
  %pgocount4 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_native_property_ic_get_length, i64 40), align 8, !dbg !4393
  %6 = add i64 %pgocount4, 1, !dbg !4393
  store i64 %6, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_native_property_ic_get_length, i64 40), align 8, !dbg !4393
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_2__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_2__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_2__${:uid}\0A_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_2__${:uid}:\0Ab _qjs_bc_resume_native_property_result_get_length", "{x0},{x1},~{memory}"(i64 0, i64 3) #6, !dbg !4393
  unreachable, !dbg !4393

b11_typed_length:                                 ; preds = %b6_special_kind
  %pgocount5 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_native_property_ic_get_length, i64 32), align 8, !dbg !4390
  %7 = add i64 %pgocount5, 1, !dbg !4390
  store i64 %7, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_native_property_ic_get_length, i64 32), align 8, !dbg !4390
  %v24 = inttoptr i64 %lowered1 to ptr, !dbg !4390
  %v25 = getelementptr i8, ptr %v24, i64 -16, !dbg !4377
  %v26 = load i64, ptr %v25, align 1, !dbg !4378
  %v27 = inttoptr i64 %v26 to ptr, !dbg !4394
  %v28 = getelementptr i8, ptr %v27, i64 56, !dbg !4377
  %v29 = load i32, ptr %v28, align 1, !dbg !4378
  %v30 = sext i32 %v29 to i64, !dbg !4395
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_3__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_3__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_3__${:uid}\0A_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_3__${:uid}:\0Ab _qjs_bc_resume_native_property_result_get_length", "{x0},{x1},~{memory}"(i64 %v30, i64 0) #6, !dbg !4393
  unreachable, !dbg !4393

b12_live_descriptor:                              ; preds = %b6_special_kind
  %v31 = getelementptr i8, ptr %v21, i64 32, !dbg !4377
  %v32 = load ptr, ptr %v31, align 1, !dbg !4378
  %v33 = getelementptr i8, ptr %v0, i64 12, !dbg !4377
  %v34 = load i32, ptr %v33, align 1, !dbg !4378
  %v35 = zext i32 %v34 to i64, !dbg !4396
  %lowered13 = shl nuw nsw i64 %v35, 4, !dbg !4377
  %v36 = getelementptr i8, ptr %v32, i64 %lowered13, !dbg !4377
  %v37 = icmp eq i8 %v3, 4, !dbg !4397
  br i1 %v37, label %b13_getter, label %b14_prototype_field, !dbg !4397

b13_getter:                                       ; preds = %b12_live_descriptor
  %pgocount6 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_native_property_ic_get_length, i64 48), align 8, !dbg !4393
  %8 = add i64 %pgocount6, 1, !dbg !4393
  store i64 %8, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_native_property_ic_get_length, i64 48), align 8, !dbg !4393
  %lowered15 = ptrtoint ptr %v36 to i64, !dbg !4393
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_4__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_4__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_4__${:uid}\0A_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_4__${:uid}:\0Ab _qjs_bc_resume_native_property_accessor_get_length", "{x0},{x1},~{memory}"(i64 1073741824, i64 %lowered15) #6, !dbg !4393
  unreachable, !dbg !4393

b14_prototype_field:                              ; preds = %b12_live_descriptor
  %v39 = load i64, ptr %v36, align 1, !dbg !4378
  %v40 = getelementptr i8, ptr %v36, i64 8, !dbg !4377
  %v41 = load i64, ptr %v40, align 1, !dbg !4378
  %lowered17 = icmp slt i64 %v41, 0, !dbg !4398
  br i1 %lowered17, label %native_ref_42, label %native_rc_done_42, !dbg !4398

native_ref_42:                                    ; preds = %b14_prototype_field
  %pgocount7 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_native_property_ic_get_length, i64 64), align 8, !dbg !4398
  %9 = add i64 %pgocount7, 1, !dbg !4398
  store i64 %9, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_native_property_ic_get_length, i64 64), align 8, !dbg !4398
  %lowered18 = inttoptr i64 %v39 to ptr, !dbg !4398
  %lowered19 = getelementptr i8, ptr %lowered18, i64 -4, !dbg !4398
  %lowered20 = load i32, ptr %lowered19, align 1, !dbg !4398
  %lowered21 = add i32 %lowered20, 1, !dbg !4398
  store i32 %lowered21, ptr %lowered19, align 1, !dbg !4398
  br label %native_rc_done_42, !dbg !4398

native_rc_done_42:                                ; preds = %native_ref_42, %b14_prototype_field
  %pgocount8 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_native_property_ic_get_length, i64 56), align 8, !dbg !4393
  %10 = add i64 %pgocount8, 1, !dbg !4393
  store i64 %10, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_native_property_ic_get_length, i64 56), align 8, !dbg !4393
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_5__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_5__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_5__${:uid}\0A_qjs_bc_exit_qjs_bc_resume_native_property_ic_get_length_5__${:uid}:\0Ab _qjs_bc_resume_native_property_result_get_length", "{x0},{x1},~{memory}"(i64 %v39, i64 %v41) #6, !dbg !4393
  unreachable, !dbg !4393
}
