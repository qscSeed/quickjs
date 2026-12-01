define hidden void @qjs_bc_resume_extended_cached_get_length(i64 %entry_payload, i64 %entry_tag, i64 %entry_aux) local_unnamed_addr #3 !dbg !1037 {
b0_entry:
  tail call void asm sideeffect ".cfi_def_cfa x29, 128\0A.cfi_offset 29, -128\0A.cfi_offset 30, -120\0A.cfi_offset 19, -112\0A.cfi_offset 20, -104\0A.cfi_offset 21, -96\0A.cfi_offset 22, -88\0A.cfi_offset 23, -80\0A.cfi_offset 24, -72\0A.cfi_offset 25, -64\0A.cfi_offset 26, -56\0A.cfi_offset 27, -48\0A.cfi_offset 28, -40", "~{memory}"() #6
  %sp_bits = tail call i64 @llvm.read_register.i64(metadata !7)
  %v0 = trunc i64 %entry_aux to i32, !dbg !1038
  %lowered2 = icmp eq i64 %entry_tag, -1, !dbg !1039
  br i1 %lowered2, label %b1_object_entry, label %b2_primitive, !dbg !1039

b1_object_entry:                                  ; preds = %b0_entry
  %v2 = inttoptr i64 %entry_payload to ptr, !dbg !1040
  br label %b4_prototype_loop, !dbg !1041

b2_primitive:                                     ; preds = %b0_entry
  %pgocount = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 112), align 8, !dbg !1042
  %0 = add i64 %pgocount, 1, !dbg !1042
  store i64 %0, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 112), align 8, !dbg !1042
  %1 = add i64 %entry_tag, 7, !dbg !1042
  %lowered7 = icmp ult i64 %1, 2, !dbg !1042
  %v61 = icmp eq i32 %v0, 50, !dbg !1043
  %v62 = and i1 %lowered7, %v61, !dbg !1044
  br i1 %v62, label %b13_string_length, label %b3_slow, !dbg !1044

b3_slow:                                          ; preds = %b23_typed_array_length_lookup.b3_slow_crit_edge, %b8_found, %b2_primitive
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_0__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_0__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_0__${:uid}\0A_qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_0__${:uid}:\0Ab _qjs_bc_slow_cached_get_length", "{x0},{x1},~{memory}"(i64 %entry_payload, i64 %entry_tag) #6, !dbg !1045
  unreachable, !dbg !1045

b4_prototype_loop:                                ; preds = %b11_prototype, %b1_object_entry
  %pgocount.promoted2536 = phi i64 [ 0, %b1_object_entry ], [ %pgocount.promoted2535, %b11_prototype ]
  %pgocount2231 = phi i64 [ 0, %b1_object_entry ], [ %pgocount2230, %b11_prototype ]
  %pgocount1026 = phi i64 [ 0, %b1_object_entry ], [ %13, %b11_prototype ]
  %v3 = phi ptr [ %v2, %b1_object_entry ], [ %v58, %b11_prototype ], !dbg !1046
  %lowered8 = getelementptr i8, ptr %v3, i64 24, !dbg !1047
  %v4 = load ptr, ptr %lowered8, align 1, !dbg !1047
  %lowered9 = getelementptr i8, ptr %v4, i64 24, !dbg !1048
  %v5 = load i32, ptr %lowered9, align 1, !dbg !1048
  %v6 = and i32 %v5, %v0, !dbg !1049
  %v7 = zext i32 %v6 to i64, !dbg !1049
  %v8 = getelementptr i8, ptr %v4, i64 72, !dbg !1050
  %lowered11 = shl nuw nsw i64 %v7, 2, !dbg !1051
  %v9 = getelementptr i8, ptr %v8, i64 %lowered11, !dbg !1051
  %v10 = load i32, ptr %v9, align 1, !dbg !1051
  %v11 = zext i32 %v5 to i64, !dbg !1052
  %v12 = shl nuw nsw i64 %v11, 2, !dbg !1053
  %2 = getelementptr i8, ptr %v8, i64 %v12, !dbg !1053
  %v13 = getelementptr i8, ptr %2, i64 4, !dbg !1053
  %v153 = icmp eq i32 %v10, 0, !dbg !1054
  br i1 %v153, label %b10_missing, label %b6_candidate, !dbg !1054

b6_candidate:                                     ; preds = %b4_prototype_loop, %b7_collision
  %pgocount524 = phi i64 [ %3, %b7_collision ], [ 0, %b4_prototype_loop ]
  %v144 = phi i32 [ %v22, %b7_collision ], [ %v10, %b4_prototype_loop ]
  %v16 = add i32 %v144, -1, !dbg !1055
  %v17 = zext i32 %v16 to i64, !dbg !1055
  %lowered13 = shl nuw nsw i64 %v17, 3, !dbg !1056
  %v18 = getelementptr i8, ptr %v13, i64 %lowered13, !dbg !1056
  %lowered14 = getelementptr i8, ptr %v18, i64 4, !dbg !1057
  %v19 = load i32, ptr %lowered14, align 1, !dbg !1057
  %v20 = load i32, ptr %v18, align 1, !dbg !1058
  %v21 = icmp eq i32 %v19, %v0, !dbg !1059
  br i1 %v21, label %b8_found, label %b7_collision, !dbg !1059

b7_collision:                                     ; preds = %b6_candidate
  %3 = add i64 %pgocount524, 1, !dbg !1060
  %v22 = and i32 %v20, 67108863, !dbg !1060
  %v15 = icmp eq i32 %v22, 0, !dbg !1054
  br i1 %v15, label %b5_hash_chain.b10_missing_crit_edge, label %b6_candidate, !dbg !1054

b8_found:                                         ; preds = %b6_candidate
  %pgocount.promoted27 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 8), align 8, !dbg !1061
  %4 = add i64 %pgocount.promoted27, %pgocount1026, !dbg !1061
  store i64 %4, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 8), align 8, !dbg !1061
  %pgocount.promoted32 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 16), align 8, !dbg !1061
  %5 = add i64 %pgocount.promoted32, %pgocount2231, !dbg !1061
  store i64 %5, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 16), align 8, !dbg !1061
  %pgocount.promoted37 = load i64, ptr @__profc_qjs_bc_resume_extended_cached_get_length, align 8, !dbg !1061
  %6 = add i64 %pgocount524, %pgocount.promoted2536, !dbg !1061
  %7 = add i64 %6, %pgocount.promoted37, !dbg !1061
  store i64 %7, ptr @__profc_qjs_bc_resume_extended_cached_get_length, align 8, !dbg !1061
  %pgocount6 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 120), align 8, !dbg !1061
  %8 = add i64 %pgocount6, 1, !dbg !1061
  store i64 %8, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 120), align 8, !dbg !1061
  %v23 = and i32 %v20, -1073741824, !dbg !1061
  switch i32 %v23, label %b3_slow [
    i32 0, label %b9_value
    i32 1073741824, label %b15_guard_ok
  ], !dbg !1062

b9_value:                                         ; preds = %b8_found
  %lowered16 = getelementptr i8, ptr %v3, i64 32, !dbg !1063
  %v46 = load ptr, ptr %lowered16, align 1, !dbg !1063
  %lowered17 = shl nuw nsw i64 %v17, 4, !dbg !1064
  %v47 = getelementptr i8, ptr %v46, i64 %lowered17, !dbg !1064
  %v48 = load i64, ptr %v47, align 1, !dbg !1065
  %lowered18 = getelementptr i8, ptr %v47, i64 8, !dbg !1065
  %v49 = load i64, ptr %lowered18, align 1, !dbg !1065
  %lowered19 = icmp slt i64 %v49, 0, !dbg !1066
  br i1 %lowered19, label %retain_ref_50, label %release_1, !dbg !1066

retain_ref_50:                                    ; preds = %b9_value
  %pgocount7 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 48), align 8, !dbg !1066
  %9 = add i64 %pgocount7, 1, !dbg !1066
  store i64 %9, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 48), align 8, !dbg !1066
  %lowered20 = inttoptr i64 %v48 to ptr, !dbg !1066
  %lowered21 = getelementptr i8, ptr %lowered20, i64 -4, !dbg !1066
  %lowered22 = load i32, ptr %lowered21, align 1, !dbg !1066
  %lowered23 = add i32 %lowered22, 1, !dbg !1066
  store i32 %lowered23, ptr %lowered21, align 1, !dbg !1066
  br label %release_1, !dbg !1066

release_1:                                        ; preds = %b9_value, %retain_ref_50
  %lowered28 = getelementptr i8, ptr %v2, i64 -4, !dbg !1066
  %lowered29 = load i32, ptr %lowered28, align 1, !dbg !1066
  %lowered30 = add i32 %lowered29, -1, !dbg !1066
  store i32 %lowered30, ptr %lowered28, align 1, !dbg !1066
  %lowered31 = icmp slt i32 %lowered30, 1, !dbg !1066
  br i1 %lowered31, label %destroy_1, label %commit_1, !dbg !1066

destroy_1:                                        ; preds = %release_1
  %pgocount8 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 56), align 8, !dbg !1066
  %10 = add i64 %pgocount8, 1, !dbg !1066
  store i64 %10, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 56), align 8, !dbg !1066
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_1__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_1__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_1__${:uid}\0A_qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_1__${:uid}:\0Ab _qjs_bc_destroy_cached_get_length", "{x0},{x1},{x4},{x5},~{memory}"(i64 %v48, i64 %v49, i64 %entry_payload, i64 -1) #6, !dbg !1066
  unreachable, !dbg !1066

commit_1:                                         ; preds = %release_1
  %pgocount9 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 32), align 8, !dbg !1066
  %11 = add i64 %pgocount9, 1, !dbg !1066
  store i64 %11, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 32), align 8, !dbg !1066
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_2__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_2__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_2__${:uid}\0A_qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_2__${:uid}:\0Aldrb w9, [x20], #1\0Aldr x9, [x23, w9, uxtw #3]\0Abr x9", "{x0},{x1},~{memory}"(i64 %v48, i64 %v49) #6, !dbg !1066
  unreachable, !dbg !1066

b5_hash_chain.b10_missing_crit_edge:              ; preds = %b7_collision
  %12 = add i64 %3, %pgocount.promoted2536, !dbg !1054
  br label %b10_missing, !dbg !1054

b10_missing:                                      ; preds = %b5_hash_chain.b10_missing_crit_edge, %b4_prototype_loop
  %pgocount.promoted2535 = phi i64 [ %12, %b5_hash_chain.b10_missing_crit_edge ], [ %pgocount.promoted2536, %b4_prototype_loop ]
  %13 = add i64 %pgocount1026, 1, !dbg !1067
  %lowered32 = getelementptr i8, ptr %v3, i64 16, !dbg !1067
  %v51 = load i8, ptr %lowered32, align 1, !dbg !1067
  %v52 = and i8 %v51, 8, !dbg !1068
  %v53.not = icmp eq i8 %v52, 0, !dbg !1069
  br i1 %v53.not, label %b11_prototype, label %b23_typed_array_length_lookup, !dbg !1069

b11_prototype:                                    ; preds = %b23_typed_array_length_lookup, %b10_missing
  %pgocount2230 = phi i64 [ %29, %b23_typed_array_length_lookup ], [ %pgocount2231, %b10_missing ]
  %lowered33 = getelementptr i8, ptr %v4, i64 48, !dbg !1070
  %v58 = load ptr, ptr %lowered33, align 1, !dbg !1070
  %v59 = icmp eq ptr %v58, null, !dbg !1071
  br i1 %v59, label %release_3, label %b4_prototype_loop, !dbg !1071

release_3:                                        ; preds = %b11_prototype
  %pgocount.promoted29 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 8), align 8, !dbg !1072
  %14 = add i64 %pgocount.promoted29, %13, !dbg !1072
  store i64 %14, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 8), align 8, !dbg !1072
  %pgocount.promoted34 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 16), align 8, !dbg !1072
  %15 = add i64 %pgocount.promoted34, %pgocount2230, !dbg !1072
  store i64 %15, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 16), align 8, !dbg !1072
  %pgocount.promoted39 = load i64, ptr @__profc_qjs_bc_resume_extended_cached_get_length, align 8, !dbg !1072
  %16 = add i64 %pgocount.promoted39, %pgocount.promoted2535, !dbg !1072
  store i64 %16, ptr @__profc_qjs_bc_resume_extended_cached_get_length, align 8, !dbg !1072
  %pgocount11 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 128), align 8, !dbg !1072
  %17 = add i64 %pgocount11, 1, !dbg !1072
  store i64 %17, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 128), align 8, !dbg !1072
  %lowered38 = getelementptr i8, ptr %v2, i64 -4, !dbg !1072
  %lowered39 = load i32, ptr %lowered38, align 1, !dbg !1072
  %lowered40 = add i32 %lowered39, -1, !dbg !1072
  store i32 %lowered40, ptr %lowered38, align 1, !dbg !1072
  %lowered41 = icmp slt i32 %lowered40, 1, !dbg !1072
  br i1 %lowered41, label %destroy_3, label %commit_3, !dbg !1072

destroy_3:                                        ; preds = %release_3
  %pgocount12 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 88), align 8, !dbg !1072
  %18 = add i64 %pgocount12, 1, !dbg !1072
  store i64 %18, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 88), align 8, !dbg !1072
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_3__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_3__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_3__${:uid}\0A_qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_3__${:uid}:\0Ab _qjs_bc_destroy_cached_get_length", "{x0},{x1},{x4},{x5},~{memory}"(i64 0, i64 3, i64 %entry_payload, i64 -1) #6, !dbg !1072
  unreachable, !dbg !1072

commit_3:                                         ; preds = %release_3
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_4__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_4__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_4__${:uid}\0A_qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_4__${:uid}:\0Aldrb w9, [x20], #1\0Aldr x9, [x23, w9, uxtw #3]\0Abr x9", "{x0},{x1},~{memory}"(i64 0, i64 3) #6, !dbg !1072
  unreachable, !dbg !1072

b13_string_length:                                ; preds = %b2_primitive
  %v63 = inttoptr i64 %entry_payload to ptr, !dbg !1073
  %v64 = load i32, ptr %v63, align 1, !dbg !1074
  %v65 = and i32 %v64, 2147483647, !dbg !1075
  %lowered48 = getelementptr i8, ptr %v63, i64 -4, !dbg !1075
  %lowered49 = load i32, ptr %lowered48, align 1, !dbg !1075
  %lowered50 = add i32 %lowered49, -1, !dbg !1075
  store i32 %lowered50, ptr %lowered48, align 1, !dbg !1075
  %lowered51 = icmp slt i32 %lowered50, 1, !dbg !1075
  %lowered52 = zext nneg i32 %v65 to i64, !dbg !1075
  br i1 %lowered51, label %destroy_5, label %commit_5, !dbg !1075

destroy_5:                                        ; preds = %b13_string_length
  %pgocount13 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 136), align 8, !dbg !1075
  %19 = add i64 %pgocount13, 1, !dbg !1075
  store i64 %19, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 136), align 8, !dbg !1075
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_5__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_5__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_5__${:uid}\0A_qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_5__${:uid}:\0Ab _qjs_bc_destroy_cached_get_length", "{x0},{x1},{x4},{x5},~{memory}"(i64 %lowered52, i64 0, i64 %entry_payload, i64 %entry_tag) #6, !dbg !1075
  unreachable, !dbg !1075

commit_5:                                         ; preds = %b13_string_length
  %pgocount14 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 144), align 8, !dbg !1075
  %20 = add i64 %pgocount14, 1, !dbg !1075
  store i64 %20, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 144), align 8, !dbg !1075
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_6__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_6__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_6__${:uid}\0A_qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_6__${:uid}:\0Aldrb w9, [x20], #1\0Aldr x9, [x23, w9, uxtw #3]\0Abr x9", "{x0},{x1},~{memory}"(i64 %lowered52, i64 0) #6, !dbg !1075
  unreachable, !dbg !1075

b15_guard_ok:                                     ; preds = %b8_found
  %lowered54 = getelementptr i8, ptr %v3, i64 32, !dbg !1076
  %v27 = load ptr, ptr %lowered54, align 1, !dbg !1076
  %lowered55 = shl nuw nsw i64 %v17, 4, !dbg !1077
  %v28 = getelementptr i8, ptr %v27, i64 %lowered55, !dbg !1077
  %lowered63 = getelementptr i8, ptr %v2, i64 18, !dbg !1078
  %v31 = load i16, ptr %lowered63, align 1, !dbg !1078
  %21 = add i16 %v31, -21, !dbg !1079
  %v34 = icmp ult i16 %21, 12, !dbg !1079
  br i1 %v34, label %b18_guard_ok, label %b16_generic_length_getter, !dbg !1079

b16_generic_length_getter:                        ; preds = %b21_guard_ok, %b20_guard_ok, %b19_guard_ok, %b18_guard_ok, %b15_guard_ok
  %pgocount15 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 24), align 8
  %22 = add i64 %pgocount15, 1
  store i64 %22, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 24), align 8
  %vmsp = inttoptr i64 %sp_bits to ptr
  %lowered58 = zext nneg i32 %v20 to i64, !dbg !1080
  %lowered59 = ptrtoint ptr %v28 to i64, !dbg !1080
  %lowered60 = getelementptr i8, ptr %vmsp, i64 -16, !dbg !1080
  %lowered61 = getelementptr i8, ptr %vmsp, i64 -8, !dbg !1080
  store i64 %entry_payload, ptr %lowered60, align 8, !dbg !1080
  store i64 -1, ptr %lowered61, align 8, !dbg !1080
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_7__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_7__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_7__${:uid}\0A_qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_7__${:uid}:\0Ab _qjs_bc_resume_native_property_accessor_get_length", "{x0},{x1},~{memory}"(i64 %lowered58, i64 %lowered59) #6, !dbg !1080
  unreachable, !dbg !1080

b18_guard_ok:                                     ; preds = %b15_guard_ok
  %pgocount16 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 40), align 8, !dbg !1081
  %23 = add i64 %pgocount16, 1, !dbg !1081
  store i64 %23, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 40), align 8, !dbg !1081
  %v36 = load ptr, ptr %v28, align 1, !dbg !1081
  %v37.not = icmp eq ptr %v36, null, !dbg !1082
  br i1 %v37.not, label %b16_generic_length_getter, label %b19_guard_ok, !dbg !1082

b19_guard_ok:                                     ; preds = %b18_guard_ok
  %pgocount17 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 64), align 8, !dbg !1083
  %24 = add i64 %pgocount17, 1, !dbg !1083
  store i64 %24, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 64), align 8, !dbg !1083
  %lowered64 = getelementptr i8, ptr %v36, i64 18, !dbg !1083
  %v38 = load i16, ptr %lowered64, align 1, !dbg !1083
  %v39 = icmp eq i16 %v38, 12, !dbg !1083
  br i1 %v39, label %b20_guard_ok, label %b16_generic_length_getter, !dbg !1083

b20_guard_ok:                                     ; preds = %b19_guard_ok
  %pgocount18 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 72), align 8, !dbg !1084
  %25 = add i64 %pgocount18, 1, !dbg !1084
  store i64 %25, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 72), align 8, !dbg !1084
  %lowered65 = getelementptr i8, ptr %v36, i64 57, !dbg !1084
  %v40 = load i8, ptr %lowered65, align 1, !dbg !1084
  %v41 = icmp eq i8 %v40, 9, !dbg !1084
  br i1 %v41, label %b21_guard_ok, label %b16_generic_length_getter, !dbg !1084

b21_guard_ok:                                     ; preds = %b20_guard_ok
  %pgocount19 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 80), align 8, !dbg !1085
  %26 = add i64 %pgocount19, 1, !dbg !1085
  store i64 %26, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 80), align 8, !dbg !1085
  %lowered66 = getelementptr i8, ptr %v36, i64 48, !dbg !1085
  %v42 = load i64, ptr %lowered66, align 1, !dbg !1085
  %lowered67 = load ptr, ptr @js_asm_typed_array_length_code, align 8, !dbg !1086
  %v43 = ptrtoint ptr %lowered67 to i64, !dbg !1086
  %v44 = icmp eq i64 %v42, %v43, !dbg !1086
  br i1 %v44, label %b22_guard_ok, label %b16_generic_length_getter, !dbg !1086

b22_guard_ok:                                     ; preds = %b21_guard_ok
  %lowered68 = getelementptr i8, ptr %v2, i64 56, !dbg !1087
  %v45 = load i32, ptr %lowered68, align 1, !dbg !1087
  %lowered73 = getelementptr i8, ptr %v2, i64 -4, !dbg !1087
  %lowered74 = load i32, ptr %lowered73, align 1, !dbg !1087
  %lowered75 = add i32 %lowered74, -1, !dbg !1087
  store i32 %lowered75, ptr %lowered73, align 1, !dbg !1087
  %lowered76 = icmp slt i32 %lowered75, 1, !dbg !1087
  %lowered77 = zext i32 %v45 to i64, !dbg !1087
  br i1 %lowered76, label %destroy_8, label %commit_8, !dbg !1087

destroy_8:                                        ; preds = %b22_guard_ok
  %pgocount20 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 104), align 8, !dbg !1087
  %27 = add i64 %pgocount20, 1, !dbg !1087
  store i64 %27, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 104), align 8, !dbg !1087
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_8__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_8__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_8__${:uid}\0A_qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_8__${:uid}:\0Ab _qjs_bc_destroy_cached_get_length", "{x0},{x1},{x4},{x5},~{memory}"(i64 %lowered77, i64 0, i64 %entry_payload, i64 -1) #6, !dbg !1087
  unreachable, !dbg !1087

commit_8:                                         ; preds = %b22_guard_ok
  %pgocount21 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 96), align 8, !dbg !1087
  %28 = add i64 %pgocount21, 1, !dbg !1087
  store i64 %28, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 96), align 8, !dbg !1087
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_9__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_9__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_9__${:uid}\0A_qjs_bc_exit_qjs_bc_resume_extended_cached_get_length_9__${:uid}:\0Aldrb w9, [x20], #1\0Aldr x9, [x23, w9, uxtw #3]\0Abr x9", "{x0},{x1},~{memory}"(i64 %lowered77, i64 0) #6, !dbg !1087
  unreachable, !dbg !1087

b23_typed_array_length_lookup:                    ; preds = %b10_missing
  %29 = add i64 %pgocount2231, 1, !dbg !1088
  %lowered79 = getelementptr i8, ptr %v3, i64 18, !dbg !1088
  %v54 = load i16, ptr %lowered79, align 1, !dbg !1088
  %30 = add i16 %v54, -21, !dbg !1089
  %v57 = icmp ult i16 %30, 12, !dbg !1089
  br i1 %v57, label %b11_prototype, label %b23_typed_array_length_lookup.b3_slow_crit_edge, !dbg !1089

b23_typed_array_length_lookup.b3_slow_crit_edge:  ; preds = %b23_typed_array_length_lookup
  %pgocount.promoted28 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 8), align 8, !dbg !1089
  %31 = add i64 %pgocount.promoted28, %13, !dbg !1089
  store i64 %31, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 8), align 8, !dbg !1089
  %pgocount.promoted33 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 16), align 8, !dbg !1089
  %32 = add i64 %pgocount.promoted33, %29, !dbg !1089
  store i64 %32, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 16), align 8, !dbg !1089
  %pgocount.promoted38 = load i64, ptr @__profc_qjs_bc_resume_extended_cached_get_length, align 8, !dbg !1089
  %33 = add i64 %pgocount.promoted38, %pgocount.promoted2535, !dbg !1089
  store i64 %33, ptr @__profc_qjs_bc_resume_extended_cached_get_length, align 8, !dbg !1089
  %pgocount23 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 152), align 8, !dbg !1089
  %34 = add i64 %pgocount23, 1, !dbg !1089
  store i64 %34, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_resume_extended_cached_get_length, i64 152), align 8, !dbg !1089
  br label %b3_slow, !dbg !1089
}
