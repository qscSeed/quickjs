define hidden void @qjs_bc_resume_extended_cached_get_field(i64 %entry_payload, i64 %entry_tag, i64 %entry_aux) local_unnamed_addr #3 !dbg !703 {
b0_entry:
  tail call void asm sideeffect ".cfi_def_cfa x29, 128\0A.cfi_offset 29, -128\0A.cfi_offset 30, -120\0A.cfi_offset 19, -112\0A.cfi_offset 20, -104\0A.cfi_offset 21, -96\0A.cfi_offset 22, -88\0A.cfi_offset 23, -80\0A.cfi_offset 24, -72\0A.cfi_offset 25, -64\0A.cfi_offset 26, -56\0A.cfi_offset 27, -48\0A.cfi_offset 28, -40", "~{memory}"() #6
  %lowered1 = tail call i64 @llvm.read_register.i64(metadata !626)
  %lowered2 = inttoptr i64 %lowered1 to ptr
  %sp_bits = tail call i64 @llvm.read_register.i64(metadata !7)
  %entry_aux.fr = freeze i64 %entry_aux, !dbg !704
  %v0 = trunc i64 %entry_aux.fr to i32, !dbg !704
  switch i64 %entry_tag, label %b3_slow [
    i64 -1, label %b4_prototype_loop.preheader
    i64 -6, label %b0_entry.b20_string_length_check_crit_edge
    i64 -7, label %b20_string_length_check
  ], !dbg !705

b0_entry.b20_string_length_check_crit_edge:       ; preds = %b0_entry
  %pgocount7 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 24), align 8, !dbg !705
  %0 = add i64 %pgocount7, 1, !dbg !705
  store i64 %0, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 24), align 8, !dbg !705
  br label %b20_string_length_check, !dbg !705

b3_slow:                                          ; preds = %b16_guard_ok, %b15_fast_array_nonindex_miss, %b0_entry, %b21_guard_ok, %b19_string_nonlength_property, %b16_guard_ok.us, %b15_fast_array_nonindex_miss.us
  %.sink = phi ptr [ getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 128), %b15_fast_array_nonindex_miss.us ], [ getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 136), %b16_guard_ok.us ], [ getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 144), %b19_string_nonlength_property ], [ getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 160), %b21_guard_ok ], [ getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 88), %b0_entry ], [ getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 128), %b15_fast_array_nonindex_miss ], [ getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 136), %b16_guard_ok ]
  %pgocount28 = load i64, ptr %.sink, align 8, !dbg !706
  %1 = add i64 %pgocount28, 1, !dbg !706
  store i64 %1, ptr %.sink, align 8, !dbg !706
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_resume_extended_cached_get_field_0__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_resume_extended_cached_get_field_0__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_resume_extended_cached_get_field_0__${:uid}\0A_qjs_bc_exit_qjs_bc_resume_extended_cached_get_field_0__${:uid}:\0Ab _qjs_bc_slow_cached_get_field", "{x0},{x1},~{memory}"(i64 %entry_payload, i64 %entry_tag) #6, !dbg !707
  unreachable, !dbg !707

b4_prototype_loop:                                ; preds = %b4_prototype_loop.preheader102, %b11_prototype
  %2 = phi i64 [ %14, %b11_prototype ], [ %.ph, %b4_prototype_loop.preheader102 ]
  %3 = phi i64 [ %15, %b11_prototype ], [ %.ph103, %b4_prototype_loop.preheader102 ]
  %4 = phi i64 [ %13, %b11_prototype ], [ %.ph104, %b4_prototype_loop.preheader102 ]
  %__profc_qjs_bc_resume_extended_cached_get_field.promoted36 = phi i64 [ %__profc_qjs_bc_resume_extended_cached_get_field.promoted35, %b11_prototype ], [ %__profc_qjs_bc_resume_extended_cached_get_field.promoted36.ph, %b4_prototype_loop.preheader102 ]
  %v3 = phi ptr [ %v41, %b11_prototype ], [ %v3.ph105, %b4_prototype_loop.preheader102 ], !dbg !708
  %lowered10 = getelementptr i8, ptr %v3, i64 24, !dbg !709
  %v4 = load ptr, ptr %lowered10, align 1, !dbg !709
  %lowered11 = getelementptr i8, ptr %v4, i64 24, !dbg !710
  %v5 = load i32, ptr %lowered11, align 1, !dbg !710
  %v6 = and i32 %v5, %v0, !dbg !711
  %v7 = zext nneg i32 %v6 to i64, !dbg !711
  %v8 = getelementptr i8, ptr %v4, i64 72, !dbg !712
  %lowered13 = shl nuw nsw i64 %v7, 2, !dbg !713
  %v9 = getelementptr i8, ptr %v8, i64 %lowered13, !dbg !713
  %v10 = load i32, ptr %v9, align 1, !dbg !713
  %v11 = zext i32 %v5 to i64, !dbg !714
  %v12 = shl nuw nsw i64 %v11, 2, !dbg !715
  %5 = getelementptr i8, ptr %v8, i64 %v12, !dbg !715
  %v13 = getelementptr i8, ptr %5, i64 4, !dbg !715
  %v155 = icmp eq i32 %v10, 0, !dbg !716
  br i1 %v155, label %b10_missing, label %b6_candidate, !dbg !716

b6_candidate:                                     ; preds = %b4_prototype_loop, %b7_collision
  %6 = phi i64 [ %7, %b7_collision ], [ %__profc_qjs_bc_resume_extended_cached_get_field.promoted36, %b4_prototype_loop ]
  %v146 = phi i32 [ %v22, %b7_collision ], [ %v10, %b4_prototype_loop ]
  %v16 = add i32 %v146, -1, !dbg !717
  %v17 = zext i32 %v16 to i64, !dbg !717
  %lowered15 = shl nuw nsw i64 %v17, 3, !dbg !718
  %v18 = getelementptr i8, ptr %v13, i64 %lowered15, !dbg !718
  %lowered16 = getelementptr i8, ptr %v18, i64 4, !dbg !719
  %v19 = load i32, ptr %lowered16, align 1, !dbg !719
  %v20 = load i32, ptr %v18, align 1, !dbg !720
  %v21 = icmp eq i32 %v19, %v0, !dbg !721
  br i1 %v21, label %b8_found, label %b7_collision, !dbg !721

b7_collision:                                     ; preds = %b6_candidate
  %7 = add i64 %6, 1, !dbg !722
  store i64 %7, ptr @__profc_qjs_bc_resume_extended_cached_get_field, align 8, !dbg !722
  %v22 = and i32 %v20, 67108863, !dbg !722
  %v15 = icmp eq i32 %v22, 0, !dbg !716
  br i1 %v15, label %b10_missing, label %b6_candidate, !dbg !716

b8_found:                                         ; preds = %b6_candidate.us, %b6_candidate
  %.us-phi = phi ptr [ %v3, %b6_candidate ], [ %v3.us, %b6_candidate.us ], !dbg !723
  %.us-phi39 = phi i64 [ %v17, %b6_candidate ], [ %v17.us, %b6_candidate.us ], !dbg !723
  %.us-phi40 = phi i32 [ %v20, %b6_candidate ], [ %v20.us, %b6_candidate.us ], !dbg !723
  %pgocount10 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 96), align 8, !dbg !723
  %8 = add i64 %pgocount10, 1, !dbg !723
  store i64 %8, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 96), align 8, !dbg !723
  %v24 = icmp ult i32 %.us-phi40, 1073741824, !dbg !723
  br i1 %v24, label %b9_value, label %b14_accessor, !dbg !724

b9_value:                                         ; preds = %b8_found
  %lowered18 = getelementptr i8, ptr %.us-phi, i64 32, !dbg !725
  %v27 = load ptr, ptr %lowered18, align 1, !dbg !725
  %lowered19 = shl nuw nsw i64 %.us-phi39, 4, !dbg !726
  %v28 = getelementptr i8, ptr %v27, i64 %lowered19, !dbg !726
  %v29 = load i64, ptr %v28, align 1, !dbg !727
  %lowered20 = getelementptr i8, ptr %v28, i64 8, !dbg !727
  %v30 = load i64, ptr %lowered20, align 1, !dbg !727
  %lowered21 = icmp slt i64 %v30, 0, !dbg !728
  br i1 %lowered21, label %retain_ref_31, label %retain_done_31, !dbg !728

retain_ref_31:                                    ; preds = %b9_value
  %pgocount11 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 48), align 8, !dbg !728
  %9 = add i64 %pgocount11, 1, !dbg !728
  store i64 %9, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 48), align 8, !dbg !728
  %lowered22 = inttoptr i64 %v29 to ptr, !dbg !728
  %lowered23 = getelementptr i8, ptr %lowered22, i64 -4, !dbg !728
  %lowered24 = load i32, ptr %lowered23, align 1, !dbg !728
  %lowered25 = add i32 %lowered24, 1, !dbg !728
  store i32 %lowered25, ptr %lowered23, align 1, !dbg !728
  br label %retain_done_31, !dbg !728

retain_done_31:                                   ; preds = %retain_ref_31, %b9_value
  %lowered28 = icmp slt i64 %entry_tag, 0, !dbg !728
  br i1 %lowered28, label %release_1, label %commit_1, !dbg !728

release_1:                                        ; preds = %retain_done_31
  %pgocount12 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 56), align 8, !dbg !728
  %10 = add i64 %pgocount12, 1, !dbg !728
  store i64 %10, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 56), align 8, !dbg !728
  %lowered29 = inttoptr i64 %entry_payload to ptr, !dbg !728
  %lowered30 = getelementptr i8, ptr %lowered29, i64 -4, !dbg !728
  %lowered31 = load i32, ptr %lowered30, align 1, !dbg !728
  %lowered32 = add i32 %lowered31, -1, !dbg !728
  store i32 %lowered32, ptr %lowered30, align 1, !dbg !728
  %lowered33 = icmp slt i32 %lowered32, 1, !dbg !728
  br i1 %lowered33, label %destroy_1, label %commit_1, !dbg !728

destroy_1:                                        ; preds = %release_1
  %pgocount13 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 64), align 8, !dbg !728
  %11 = add i64 %pgocount13, 1, !dbg !728
  store i64 %11, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 64), align 8, !dbg !728
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_resume_extended_cached_get_field_1__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_resume_extended_cached_get_field_1__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_resume_extended_cached_get_field_1__${:uid}\0A_qjs_bc_exit_qjs_bc_resume_extended_cached_get_field_1__${:uid}:\0Ab _qjs_bc_destroy_cached_get_field", "{x0},{x1},{x4},{x5},~{memory}"(i64 %v29, i64 %v30, i64 %entry_payload, i64 %entry_tag) #6, !dbg !728
  unreachable, !dbg !728

commit_1:                                         ; preds = %release_1, %retain_done_31
  %pgocount14 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 32), align 8, !dbg !728
  %12 = add i64 %pgocount14, 1, !dbg !728
  store i64 %12, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 32), align 8, !dbg !728
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_resume_extended_cached_get_field_2__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_resume_extended_cached_get_field_2__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_resume_extended_cached_get_field_2__${:uid}\0A_qjs_bc_exit_qjs_bc_resume_extended_cached_get_field_2__${:uid}:\0Aldrb w9, [x20], #1\0Aldr x9, [x23, w9, uxtw #3]\0Abr x9", "{x0},{x1},~{memory}"(i64 %v29, i64 %v30) #6, !dbg !728
  unreachable, !dbg !728

b10_missing:                                      ; preds = %b7_collision, %b4_prototype_loop
  %__profc_qjs_bc_resume_extended_cached_get_field.promoted35 = phi i64 [ %__profc_qjs_bc_resume_extended_cached_get_field.promoted36, %b4_prototype_loop ], [ %7, %b7_collision ]
  %13 = add i64 %4, 1, !dbg !729
  store i64 %13, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 8), align 8, !dbg !729
  %lowered34 = getelementptr i8, ptr %v3, i64 16, !dbg !729
  %v32 = load i8, ptr %lowered34, align 1, !dbg !729
  %v33 = and i8 %v32, 8, !dbg !730
  %v34.not = icmp eq i8 %v33, 0, !dbg !731
  br i1 %v34.not, label %b11_prototype, label %b15_fast_array_nonindex_miss, !dbg !731

b11_prototype:                                    ; preds = %b16_guard_ok, %b10_missing
  %14 = phi i64 [ %24, %b16_guard_ok ], [ %2, %b10_missing ]
  %15 = phi i64 [ %22, %b16_guard_ok ], [ %3, %b10_missing ]
  %lowered35 = getelementptr i8, ptr %v4, i64 48, !dbg !732
  %v41 = load ptr, ptr %lowered35, align 1, !dbg !732
  %v42 = icmp eq ptr %v41, null, !dbg !733
  br i1 %v42, label %b12_absent, label %b4_prototype_loop, !dbg !733

b12_absent:                                       ; preds = %b11_prototype.us, %b11_prototype
  %pgocount16 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 104), align 8, !dbg !734
  %16 = add i64 %pgocount16, 1, !dbg !734
  store i64 %16, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 104), align 8, !dbg !734
  %lowered38 = icmp slt i64 %entry_tag, 0, !dbg !734
  br i1 %lowered38, label %release_3, label %commit_3, !dbg !734

release_3:                                        ; preds = %b12_absent
  %pgocount17 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 72), align 8, !dbg !734
  %17 = add i64 %pgocount17, 1, !dbg !734
  store i64 %17, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 72), align 8, !dbg !734
  %lowered39 = inttoptr i64 %entry_payload to ptr, !dbg !734
  %lowered40 = getelementptr i8, ptr %lowered39, i64 -4, !dbg !734
  %lowered41 = load i32, ptr %lowered40, align 1, !dbg !734
  %lowered42 = add i32 %lowered41, -1, !dbg !734
  store i32 %lowered42, ptr %lowered40, align 1, !dbg !734
  %lowered43 = icmp slt i32 %lowered42, 1, !dbg !734
  br i1 %lowered43, label %destroy_3, label %commit_3, !dbg !734

destroy_3:                                        ; preds = %release_3
  %pgocount18 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 80), align 8, !dbg !734
  %18 = add i64 %pgocount18, 1, !dbg !734
  store i64 %18, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 80), align 8, !dbg !734
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_resume_extended_cached_get_field_3__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_resume_extended_cached_get_field_3__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_resume_extended_cached_get_field_3__${:uid}\0A_qjs_bc_exit_qjs_bc_resume_extended_cached_get_field_3__${:uid}:\0Ab _qjs_bc_destroy_cached_get_field", "{x0},{x1},{x4},{x5},~{memory}"(i64 0, i64 3, i64 %entry_payload, i64 %entry_tag) #6, !dbg !734
  unreachable, !dbg !734

commit_3:                                         ; preds = %release_3, %b12_absent
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_resume_extended_cached_get_field_4__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_resume_extended_cached_get_field_4__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_resume_extended_cached_get_field_4__${:uid}\0A_qjs_bc_exit_qjs_bc_resume_extended_cached_get_field_4__${:uid}:\0Aldrb w9, [x20], #1\0Aldr x9, [x23, w9, uxtw #3]\0Abr x9", "{x0},{x1},~{memory}"(i64 0, i64 3) #6, !dbg !734
  unreachable, !dbg !734

release_5:                                        ; preds = %b20_string_length_check
  %pgocount19 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 152), align 8, !dbg !735
  %19 = add i64 %pgocount19, 1, !dbg !735
  store i64 %19, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 152), align 8, !dbg !735
  %v53 = inttoptr i64 %entry_payload to ptr, !dbg !735
  %v54 = load i32, ptr %v53, align 1, !dbg !736
  %v55 = and i32 %v54, 2147483647, !dbg !737
  %pgocount20 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 112), align 8, !dbg !737
  %20 = add i64 %pgocount20, 1, !dbg !737
  store i64 %20, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 112), align 8, !dbg !737
  %lowered50 = getelementptr i8, ptr %v53, i64 -4, !dbg !737
  %lowered51 = load i32, ptr %lowered50, align 1, !dbg !737
  %lowered52 = add i32 %lowered51, -1, !dbg !737
  store i32 %lowered52, ptr %lowered50, align 1, !dbg !737
  %lowered53 = icmp slt i32 %lowered52, 1, !dbg !737
  br i1 %lowered53, label %destroy_5, label %commit_5, !dbg !737

destroy_5:                                        ; preds = %release_5
  %lowered54 = zext nneg i32 %v55 to i64, !dbg !737
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_resume_extended_cached_get_field_5__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_resume_extended_cached_get_field_5__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_resume_extended_cached_get_field_5__${:uid}\0A_qjs_bc_exit_qjs_bc_resume_extended_cached_get_field_5__${:uid}:\0Ab _qjs_bc_destroy_cached_get_field", "{x0},{x1},{x4},{x5},~{memory}"(i64 %lowered54, i64 0, i64 %entry_payload, i64 %entry_tag) #6, !dbg !737
  unreachable, !dbg !737

commit_5:                                         ; preds = %release_5
  %pgocount21 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 120), align 8, !dbg !737
  %21 = add i64 %pgocount21, 1, !dbg !737
  store i64 %21, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 120), align 8, !dbg !737
  %lowered55 = zext nneg i32 %v55 to i64, !dbg !737
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_resume_extended_cached_get_field_6__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_resume_extended_cached_get_field_6__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_resume_extended_cached_get_field_6__${:uid}\0A_qjs_bc_exit_qjs_bc_resume_extended_cached_get_field_6__${:uid}:\0Aldrb w9, [x20], #1\0Aldr x9, [x23, w9, uxtw #3]\0Abr x9", "{x0},{x1},~{memory}"(i64 %lowered55, i64 0) #6, !dbg !737
  unreachable, !dbg !737

b14_accessor:                                     ; preds = %b8_found
  %vmsp = inttoptr i64 %sp_bits to ptr
  %lowered56 = getelementptr i8, ptr %.us-phi, i64 32, !dbg !738
  %v25 = load ptr, ptr %lowered56, align 1, !dbg !738
  %lowered57 = shl nuw nsw i64 %.us-phi39, 4, !dbg !739
  %v26 = getelementptr i8, ptr %v25, i64 %lowered57, !dbg !739
  %lowered58 = zext i32 %.us-phi40 to i64, !dbg !740
  %lowered59 = ptrtoint ptr %v26 to i64, !dbg !740
  %lowered60 = getelementptr i8, ptr %vmsp, i64 -16, !dbg !740
  %lowered61 = getelementptr i8, ptr %vmsp, i64 -8, !dbg !740
  store i64 %entry_payload, ptr %lowered60, align 8, !dbg !740
  store i64 %entry_tag, ptr %lowered61, align 8, !dbg !740
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_resume_extended_cached_get_field_7__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_resume_extended_cached_get_field_7__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_resume_extended_cached_get_field_7__${:uid}\0A_qjs_bc_exit_qjs_bc_resume_extended_cached_get_field_7__${:uid}:\0Ab _qjs_bc_resume_native_property_accessor_get_field", "{x0},{x1},~{memory}"(i64 %lowered58, i64 %lowered59) #6, !dbg !740
  unreachable, !dbg !740

b15_fast_array_nonindex_miss:                     ; preds = %b10_missing
  %v35 = and i8 %v32, 16, !dbg !741
  %v36.not = icmp eq i8 %v35, 0, !dbg !741
  br i1 %v36.not, label %b3_slow, label %b16_guard_ok, !dbg !741

b16_guard_ok:                                     ; preds = %b15_fast_array_nonindex_miss
  %22 = add i64 %3, 1, !dbg !742
  store i64 %22, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 16), align 8, !dbg !742
  %lowered62 = getelementptr i8, ptr %v3, i64 18, !dbg !742
  %v37 = load i16, ptr %lowered62, align 1, !dbg !742
  %v38 = icmp eq i16 %v37, 2, !dbg !742
  %23 = zext i1 %v38 to i64, !dbg !742
  %24 = add i64 %2, %23, !dbg !742
  store i64 %24, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 168), align 8, !dbg !742
  br i1 %v38, label %b11_prototype, label %b3_slow, !dbg !742

b19_string_nonlength_property:                    ; preds = %b20_string_length_check
  %v46 = icmp sgt i32 %v0, -1, !dbg !743
  br i1 %v46, label %b21_guard_ok, label %b3_slow, !dbg !743

b20_string_length_check:                          ; preds = %b0_entry.b20_string_length_check_crit_edge, %b0_entry
  %v44 = icmp eq i32 %v0, 50, !dbg !744
  br i1 %v44, label %release_5, label %b19_string_nonlength_property, !dbg !745

b21_guard_ok:                                     ; preds = %b19_string_nonlength_property
  %lowered64 = getelementptr i8, ptr %lowered2, i64 88, !dbg !746
  %lowered63 = load ptr, ptr %lowered64, align 8, !dbg !746
  %v47 = getelementptr i8, ptr %lowered63, i64 80, !dbg !746
  %v48 = load i64, ptr %v47, align 1, !dbg !747
  %lowered65 = getelementptr i8, ptr %lowered63, i64 88, !dbg !747
  %v49 = load i64, ptr %lowered65, align 1, !dbg !747
  %v50 = icmp eq i64 %v49, -1, !dbg !748
  %v52 = icmp ne i64 %v48, 0
  %25 = zext i1 %v50 to i64, !dbg !748
  %pgocount27 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 176), align 8, !dbg !748
  %26 = add i64 %pgocount27, %25, !dbg !748
  store i64 %26, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 176), align 8, !dbg !748
  %or.cond1 = select i1 %v50, i1 %v52, i1 false, !dbg !748
  br i1 %or.cond1, label %b4_prototype_loop.preheader.thread, label %b3_slow, !dbg !748

b4_prototype_loop.preheader.thread:               ; preds = %b21_guard_ok
  %v3.ph65 = inttoptr i64 %v48 to ptr
  %__profc_qjs_bc_resume_extended_cached_get_field.promoted3466 = load i64, ptr @__profc_qjs_bc_resume_extended_cached_get_field, align 8
  %.promoted67 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 8), align 8
  %.promoted3768 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 16), align 8
  %.promoted3869 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 168), align 8
  br label %b4_prototype_loop.preheader102

b4_prototype_loop.preheader:                      ; preds = %b0_entry
  %pgocount8 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 40), align 8, !dbg !749
  %27 = add i64 %pgocount8, 1, !dbg !749
  store i64 %27, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 40), align 8, !dbg !749
  %v3.ph = inttoptr i64 %entry_payload to ptr
  %__profc_qjs_bc_resume_extended_cached_get_field.promoted34 = load i64, ptr @__profc_qjs_bc_resume_extended_cached_get_field, align 8
  %.promoted = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 8), align 8
  %.promoted37 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 16), align 8
  %.promoted38 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 168), align 8
  %v40 = icmp sgt i32 %v0, -1
  br i1 %v40, label %b4_prototype_loop.preheader102, label %b4_prototype_loop.us

b4_prototype_loop.preheader102:                   ; preds = %b4_prototype_loop.preheader.thread, %b4_prototype_loop.preheader
  %.ph = phi i64 [ %.promoted38, %b4_prototype_loop.preheader ], [ %.promoted3869, %b4_prototype_loop.preheader.thread ]
  %.ph103 = phi i64 [ %.promoted37, %b4_prototype_loop.preheader ], [ %.promoted3768, %b4_prototype_loop.preheader.thread ]
  %.ph104 = phi i64 [ %.promoted, %b4_prototype_loop.preheader ], [ %.promoted67, %b4_prototype_loop.preheader.thread ]
  %__profc_qjs_bc_resume_extended_cached_get_field.promoted36.ph = phi i64 [ %__profc_qjs_bc_resume_extended_cached_get_field.promoted34, %b4_prototype_loop.preheader ], [ %__profc_qjs_bc_resume_extended_cached_get_field.promoted3466, %b4_prototype_loop.preheader.thread ]
  %v3.ph105 = phi ptr [ %v3.ph, %b4_prototype_loop.preheader ], [ %v3.ph65, %b4_prototype_loop.preheader.thread ]
  br label %b4_prototype_loop, !dbg !716

b4_prototype_loop.us:                             ; preds = %b4_prototype_loop.preheader, %b11_prototype.us
  %28 = phi i64 [ %32, %b11_prototype.us ], [ %.promoted, %b4_prototype_loop.preheader ]
  %__profc_qjs_bc_resume_extended_cached_get_field.promoted36.us = phi i64 [ %__profc_qjs_bc_resume_extended_cached_get_field.promoted35.us, %b11_prototype.us ], [ %__profc_qjs_bc_resume_extended_cached_get_field.promoted34, %b4_prototype_loop.preheader ]
  %v3.us = phi ptr [ %v41.us, %b11_prototype.us ], [ %v3.ph, %b4_prototype_loop.preheader ], !dbg !708
  %lowered10.us = getelementptr i8, ptr %v3.us, i64 24, !dbg !709
  %v4.us = load ptr, ptr %lowered10.us, align 1, !dbg !709
  %lowered11.us = getelementptr i8, ptr %v4.us, i64 24, !dbg !710
  %v5.us = load i32, ptr %lowered11.us, align 1, !dbg !710
  %v6.us = and i32 %v5.us, %v0, !dbg !711
  %v7.us = zext i32 %v6.us to i64, !dbg !711
  %v8.us = getelementptr i8, ptr %v4.us, i64 72, !dbg !712
  %lowered13.us = shl nuw nsw i64 %v7.us, 2, !dbg !713
  %v9.us = getelementptr i8, ptr %v8.us, i64 %lowered13.us, !dbg !713
  %v10.us = load i32, ptr %v9.us, align 1, !dbg !713
  %v11.us = zext i32 %v5.us to i64, !dbg !714
  %v12.us = shl nuw nsw i64 %v11.us, 2, !dbg !715
  %29 = getelementptr i8, ptr %v8.us, i64 %v12.us, !dbg !715
  %v13.us = getelementptr i8, ptr %29, i64 4, !dbg !715
  %v155.us = icmp eq i32 %v10.us, 0, !dbg !716
  br i1 %v155.us, label %b10_missing.us, label %b6_candidate.us, !dbg !716

b6_candidate.us:                                  ; preds = %b4_prototype_loop.us, %b7_collision.us
  %30 = phi i64 [ %31, %b7_collision.us ], [ %__profc_qjs_bc_resume_extended_cached_get_field.promoted36.us, %b4_prototype_loop.us ]
  %v146.us = phi i32 [ %v22.us, %b7_collision.us ], [ %v10.us, %b4_prototype_loop.us ]
  %v16.us = add i32 %v146.us, -1, !dbg !717
  %v17.us = zext i32 %v16.us to i64, !dbg !717
  %lowered15.us = shl nuw nsw i64 %v17.us, 3, !dbg !718
  %v18.us = getelementptr i8, ptr %v13.us, i64 %lowered15.us, !dbg !718
  %lowered16.us = getelementptr i8, ptr %v18.us, i64 4, !dbg !719
  %v19.us = load i32, ptr %lowered16.us, align 1, !dbg !719
  %v20.us = load i32, ptr %v18.us, align 1, !dbg !720
  %v21.us = icmp eq i32 %v19.us, %v0, !dbg !721
  br i1 %v21.us, label %b8_found, label %b7_collision.us, !dbg !721

b7_collision.us:                                  ; preds = %b6_candidate.us
  %31 = add i64 %30, 1, !dbg !722
  store i64 %31, ptr @__profc_qjs_bc_resume_extended_cached_get_field, align 8, !dbg !722
  %v22.us = and i32 %v20.us, 67108863, !dbg !722
  %v15.us = icmp eq i32 %v22.us, 0, !dbg !716
  br i1 %v15.us, label %b10_missing.us, label %b6_candidate.us, !dbg !716

b10_missing.us:                                   ; preds = %b7_collision.us, %b4_prototype_loop.us
  %__profc_qjs_bc_resume_extended_cached_get_field.promoted35.us = phi i64 [ %__profc_qjs_bc_resume_extended_cached_get_field.promoted36.us, %b4_prototype_loop.us ], [ %31, %b7_collision.us ]
  %32 = add i64 %28, 1, !dbg !729
  store i64 %32, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 8), align 8, !dbg !729
  %lowered34.us = getelementptr i8, ptr %v3.us, i64 16, !dbg !729
  %v32.us = load i8, ptr %lowered34.us, align 1, !dbg !729
  %v33.us = and i8 %v32.us, 8, !dbg !730
  %v34.not.us = icmp eq i8 %v33.us, 0, !dbg !731
  br i1 %v34.not.us, label %b11_prototype.us, label %b15_fast_array_nonindex_miss.us, !dbg !731

b15_fast_array_nonindex_miss.us:                  ; preds = %b10_missing.us
  %v35.us = and i8 %v32.us, 16, !dbg !741
  %v36.not.us = icmp eq i8 %v35.us, 0, !dbg !741
  br i1 %v36.not.us, label %b3_slow, label %b16_guard_ok.us, !dbg !741

b16_guard_ok.us:                                  ; preds = %b15_fast_array_nonindex_miss.us
  %33 = add i64 %.promoted37, 1, !dbg !742
  store i64 %33, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 16), align 8, !dbg !742
  %lowered62.us = getelementptr i8, ptr %v3.us, i64 18, !dbg !742
  %v37.us = load i16, ptr %lowered62.us, align 1, !dbg !742
  %v38.us = icmp eq i16 %v37.us, 2, !dbg !742
  %34 = zext i1 %v38.us to i64, !dbg !742
  %35 = add i64 %.promoted38, %34, !dbg !742
  store i64 %35, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_field, i64 168), align 8, !dbg !742
  br label %b3_slow, !dbg !742

b11_prototype.us:                                 ; preds = %b10_missing.us
  %lowered35.us = getelementptr i8, ptr %v4.us, i64 48, !dbg !732
  %v41.us = load ptr, ptr %lowered35.us, align 1, !dbg !732
  %v42.us = icmp eq ptr %v41.us, null, !dbg !733
  br i1 %v42.us, label %b12_absent, label %b4_prototype_loop.us, !dbg !733
}
