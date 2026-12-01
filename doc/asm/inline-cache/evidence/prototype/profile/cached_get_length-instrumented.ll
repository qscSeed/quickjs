define hidden void @qjs_bc_cached_get_length(i64 %entry_payload, i64 %entry_tag, i64 %entry_aux) local_unnamed_addr #3 !dbg !1002 {
b0_entry:
  tail call void asm sideeffect ".cfi_def_cfa x29, 128\0A.cfi_offset 29, -128\0A.cfi_offset 30, -120\0A.cfi_offset 19, -112\0A.cfi_offset 20, -104\0A.cfi_offset 21, -96\0A.cfi_offset 22, -88\0A.cfi_offset 23, -80\0A.cfi_offset 24, -72\0A.cfi_offset 25, -64\0A.cfi_offset 26, -56\0A.cfi_offset 27, -48\0A.cfi_offset 28, -40", "~{memory}"() #6
  %lowered1 = tail call i64 @llvm.read_register.i64(metadata !591)
  %lowered2 = inttoptr i64 %lowered1 to ptr
  %sp_bits = tail call i64 @llvm.read_register.i64(metadata !7)
  %vmsp = inttoptr i64 %sp_bits to ptr
  switch i64 %entry_tag, label %b3_ic_original_lookup [
    i64 -1, label %b1_ic_object
    i64 -6, label %b0_entry.b23_ic_string_length_crit_edge
    i64 -7, label %release_8
  ], !dbg !1003

b0_entry.b23_ic_string_length_crit_edge:          ; preds = %b0_entry
  %pgocount = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 40), align 8, !dbg !1003
  %0 = add i64 %pgocount, 1, !dbg !1003
  store i64 %0, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 40), align 8, !dbg !1003
  br label %release_8, !dbg !1003

b1_ic_object:                                     ; preds = %b0_entry
  %v2 = inttoptr i64 %entry_payload to ptr, !dbg !1004
  %lowered6 = getelementptr i8, ptr %v2, i64 24, !dbg !1005
  %v3 = load ptr, ptr %lowered6, align 1, !dbg !1005
  %lowered7 = getelementptr i8, ptr %v3, i64 56, !dbg !1005
  %v4 = load i64, ptr %lowered7, align 1, !dbg !1005
  %v5.not = icmp eq i64 %v4, 0, !dbg !1006
  br i1 %v5.not, label %b3_ic_original_lookup.sink.split, label %b5_guard_ok, !dbg !1006

b3_ic_original_lookup.sink.split:                 ; preds = %b1_ic_object, %b9_ic_secondary, %b7_guard_ok, %b6_guard_ok, %b9_ic_secondary.b3_ic_original_lookup_crit_edge
  %.sink = phi ptr [ getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 96), %b9_ic_secondary.b3_ic_original_lookup_crit_edge ], [ getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 72), %b6_guard_ok ], [ getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 80), %b7_guard_ok ], [ getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 104), %b9_ic_secondary ], [ getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 48), %b1_ic_object ]
  %pgocount10 = load i64, ptr %.sink, align 8, !dbg !1007
  %1 = add i64 %pgocount10, 1, !dbg !1007
  store i64 %1, ptr %.sink, align 8, !dbg !1007
  br label %b3_ic_original_lookup, !dbg !1008

b3_ic_original_lookup:                            ; preds = %b3_ic_original_lookup.sink.split, %b0_entry
  %pgocount6 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 56), align 8, !dbg !1008
  %2 = add i64 %pgocount6, 1, !dbg !1008
  store i64 %2, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 56), align 8, !dbg !1008
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_cached_get_length_0__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_cached_get_length_0__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_cached_get_length_0__${:uid}\0A_qjs_bc_exit_qjs_bc_cached_get_length_0__${:uid}:\0Ab _qjs_bc_resume_extended_cached_get_length", "{x2},{x0},{x1},~{memory}"(i64 50, i64 %entry_payload, i64 %entry_tag) #6, !dbg !1008
  unreachable, !dbg !1008

b4_ic_record_miss:                                ; preds = %b14_ic_polymorphic, %b16_ic_poly_loop.b16_ic_poly_loop.b4_ic_record_miss_crit_edge_crit_edge, %b9_ic_secondary, %b5_guard_ok
  %.sink59 = phi ptr [ getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 64), %b5_guard_ok ], [ getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 88), %b9_ic_secondary ], [ getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 144), %b16_ic_poly_loop.b16_ic_poly_loop.b4_ic_record_miss_crit_edge_crit_edge ], [ getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 144), %b14_ic_polymorphic ]
  %pgocount18 = load i64, ptr %.sink59, align 8, !dbg !1007
  %3 = add i64 %pgocount18, 1, !dbg !1007
  store i64 %3, ptr %.sink59, align 8, !dbg !1007
  %lowered14 = getelementptr i8, ptr %vmsp, i64 -16, !dbg !1009
  %lowered15 = getelementptr i8, ptr %vmsp, i64 -8, !dbg !1009
  store i64 %entry_payload, ptr %lowered14, align 8, !dbg !1009
  store i64 -1, ptr %lowered15, align 8, !dbg !1009
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_cached_get_length_1__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_cached_get_length_1__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_cached_get_length_1__${:uid}\0A_qjs_bc_exit_qjs_bc_cached_get_length_1__${:uid}:\0Ab _qjs_bc_ic_miss_cached_get_length", "{x1},{x2},~{memory}"(i64 50, i64 1) #6, !dbg !1009
  unreachable, !dbg !1009

b5_guard_ok:                                      ; preds = %b1_ic_object
  %lowered17 = getelementptr i8, ptr %lowered2, i64 56, !dbg !1010
  %lowered16 = load ptr, ptr %lowered17, align 8, !dbg !1010
  %lowered18 = getelementptr i8, ptr %lowered16, i64 96, !dbg !1010
  %v6 = load ptr, ptr %lowered18, align 8, !dbg !1010
  %v7.not = icmp eq ptr %v6, null, !dbg !1011
  br i1 %v7.not, label %b4_ic_record_miss, label %b6_guard_ok, !dbg !1011

b6_guard_ok:                                      ; preds = %b5_guard_ok
  %lowered19 = getelementptr i8, ptr %v6, i64 32, !dbg !1012
  %v8 = load i64, ptr %lowered19, align 1, !dbg !1012
  %v9.not = icmp eq i64 %v8, 0, !dbg !1013
  br i1 %v9.not, label %b3_ic_original_lookup.sink.split, label %b7_guard_ok, !dbg !1013

b7_guard_ok:                                      ; preds = %b6_guard_ok
  %v10 = tail call i64 asm sideeffect "mov $0, x20", "=r,~{memory}"() #6, !dbg !1014
  %v11 = shl i64 %v10, 2, !dbg !1015
  %v12 = add i64 %v11, %v8, !dbg !1015
  %v13 = inttoptr i64 %v12 to ptr, !dbg !1016
  %v14 = load i32, ptr %v13, align 1, !dbg !1016
  %v15.not = icmp eq i32 %v14, 0, !dbg !1017
  br i1 %v15.not, label %b3_ic_original_lookup.sink.split, label %b8_guard_ok, !dbg !1017

b8_guard_ok:                                      ; preds = %b7_guard_ok
  %v16 = zext i32 %v14 to i64, !dbg !1018
  %v17 = getelementptr i8, ptr %v6, i64 %v16, !dbg !1018
  %v18 = getelementptr i8, ptr %v17, i64 16, !dbg !1019
  %v19 = load i64, ptr %v18, align 1, !dbg !1020
  %v20 = icmp eq i64 %v4, %v19, !dbg !1020
  br i1 %v20, label %b10_guard_ok, label %b9_ic_secondary, !dbg !1020

b9_ic_secondary:                                  ; preds = %b12_ic_other_handler, %b8_guard_ok
  %lowered22 = getelementptr i8, ptr %v17, i64 10, !dbg !1021
  %v32 = load i8, ptr %lowered22, align 1, !dbg !1021
  switch i8 %v32, label %b4_ic_record_miss [
    i8 2, label %b14_ic_polymorphic
    i8 4, label %b9_ic_secondary.b3_ic_original_lookup_crit_edge
    i8 3, label %b3_ic_original_lookup.sink.split
  ], !dbg !1022

b9_ic_secondary.b3_ic_original_lookup_crit_edge:  ; preds = %b9_ic_secondary
  br label %b3_ic_original_lookup.sink.split, !dbg !1022

b10_guard_ok:                                     ; preds = %b8_guard_ok
  %lowered23 = getelementptr i8, ptr %v2, i64 18, !dbg !1023
  %v21 = load i16, ptr %lowered23, align 1, !dbg !1023
  %v22 = zext i16 %v21 to i32, !dbg !1024
  %lowered24 = getelementptr i8, ptr %v17, i64 36, !dbg !1025
  %v24 = load i32, ptr %lowered24, align 1, !dbg !1025
  %v25 = icmp eq i32 %v24, %v22, !dbg !1025
  br i1 %v25, label %b11_ic_direct_slot, label %b12_ic_other_handler, !dbg !1025

b11_ic_direct_slot:                               ; preds = %b10_guard_ok
  %lowered25 = getelementptr i8, ptr %v2, i64 32, !dbg !1026
  %lowered26 = load ptr, ptr %lowered25, align 8, !dbg !1026
  %lowered27 = getelementptr i8, ptr %v17, i64 28, !dbg !1026
  %lowered28 = load i32, ptr %lowered27, align 4, !dbg !1026
  %lowered29 = zext i32 %lowered28 to i64, !dbg !1026
  %lowered30 = shl nuw nsw i64 %lowered29, 4, !dbg !1026
  %v28 = getelementptr i8, ptr %lowered26, i64 %lowered30, !dbg !1026
  %v29 = load i64, ptr %v28, align 1, !dbg !1027
  %lowered31 = getelementptr i8, ptr %v28, i64 8, !dbg !1027
  %v30 = load i64, ptr %lowered31, align 1, !dbg !1027
  %lowered32 = icmp slt i64 %v30, 0, !dbg !1027
  br i1 %lowered32, label %retain_ref_31, label %release_2, !dbg !1027

retain_ref_31:                                    ; preds = %b11_ic_direct_slot
  %pgocount13 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 112), align 8, !dbg !1027
  %4 = add i64 %pgocount13, 1, !dbg !1027
  store i64 %4, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 112), align 8, !dbg !1027
  %lowered33 = inttoptr i64 %v29 to ptr, !dbg !1027
  %lowered34 = getelementptr i8, ptr %lowered33, i64 -4, !dbg !1027
  %lowered35 = load i32, ptr %lowered34, align 1, !dbg !1027
  %lowered36 = add i32 %lowered35, 1, !dbg !1027
  store i32 %lowered36, ptr %lowered34, align 1, !dbg !1027
  br label %release_2, !dbg !1027

release_2:                                        ; preds = %b11_ic_direct_slot, %retain_ref_31
  %lowered41 = getelementptr i8, ptr %v2, i64 -4, !dbg !1027
  %lowered42 = load i32, ptr %lowered41, align 1, !dbg !1027
  %lowered43 = add i32 %lowered42, -1, !dbg !1027
  store i32 %lowered43, ptr %lowered41, align 1, !dbg !1027
  %lowered44 = icmp slt i32 %lowered43, 1, !dbg !1027
  br i1 %lowered44, label %destroy_2, label %commit_2, !dbg !1027

destroy_2:                                        ; preds = %release_2
  %pgocount14 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 120), align 8, !dbg !1027
  %5 = add i64 %pgocount14, 1, !dbg !1027
  store i64 %5, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 120), align 8, !dbg !1027
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_cached_get_length_2__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_cached_get_length_2__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_cached_get_length_2__${:uid}\0A_qjs_bc_exit_qjs_bc_cached_get_length_2__${:uid}:\0Ab _qjs_bc_destroy_cached_get_length", "{x0},{x1},{x4},{x5},~{memory}"(i64 %v29, i64 %v30, i64 %entry_payload, i64 -1) #6, !dbg !1027
  unreachable, !dbg !1027

commit_2:                                         ; preds = %release_2
  %pgocount15 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 128), align 8, !dbg !1027
  %6 = add i64 %pgocount15, 1, !dbg !1027
  store i64 %6, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 128), align 8, !dbg !1027
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_cached_get_length_3__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_cached_get_length_3__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_cached_get_length_3__${:uid}\0A_qjs_bc_exit_qjs_bc_cached_get_length_3__${:uid}:\0Aldrb w9, [x20], #1\0Aldr x9, [x23, w9, uxtw #3]\0Abr x9", "{x0},{x1},~{memory}"(i64 %v29, i64 %v30) #6, !dbg !1027
  unreachable, !dbg !1027

b12_ic_other_handler:                             ; preds = %b10_guard_ok
  %pgocount16 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 16), align 8, !dbg !1028
  %7 = add i64 %pgocount16, 1, !dbg !1028
  store i64 %7, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 16), align 8, !dbg !1028
  %lowered45 = getelementptr i8, ptr %v17, i64 32, !dbg !1028
  %v26 = load i16, ptr %lowered45, align 1, !dbg !1028
  %v27 = icmp eq i16 %v21, %v26, !dbg !1028
  br i1 %v27, label %b13_guard_ok, label %b9_ic_secondary, !dbg !1028

b13_guard_ok:                                     ; preds = %b12_ic_other_handler
  %pgocount17 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 136), align 8, !dbg !1029
  %8 = add i64 %pgocount17, 1, !dbg !1029
  store i64 %8, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 136), align 8, !dbg !1029
  %lowered46 = ptrtoint ptr %v18 to i64, !dbg !1029
  %lowered48 = getelementptr i8, ptr %vmsp, i64 -16, !dbg !1029
  %lowered49 = getelementptr i8, ptr %vmsp, i64 -8, !dbg !1029
  store i64 %entry_payload, ptr %lowered48, align 8, !dbg !1029
  store i64 -1, ptr %lowered49, align 8, !dbg !1029
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_cached_get_length_4__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_cached_get_length_4__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_cached_get_length_4__${:uid}\0A_qjs_bc_exit_qjs_bc_cached_get_length_4__${:uid}:\0Ab _qjs_bc_resume_native_property_ic_get_length", "{x0},{x1},~{memory}"(i64 %lowered46, i64 50) #6, !dbg !1029
  unreachable, !dbg !1029

b14_ic_polymorphic:                               ; preds = %b9_ic_secondary
  %lowered50 = getelementptr i8, ptr %v17, i64 48, !dbg !1030
  %v37 = load ptr, ptr %lowered50, align 1, !dbg !1030
  %lowered51 = getelementptr i8, ptr %v17, i64 11, !dbg !1031
  %v38 = load i8, ptr %lowered51, align 1, !dbg !1031
  %v413 = icmp ugt i8 %v38, 1, !dbg !1032
  br i1 %v413, label %b17_ic_poly_candidate.preheader, label %b4_ic_record_miss, !dbg !1032

b17_ic_poly_candidate.preheader:                  ; preds = %b14_ic_polymorphic
  %v39 = zext i8 %v38 to i64, !dbg !1031
  %lowered54 = getelementptr i8, ptr %v2, i64 18
  %9 = add nsw i64 %v39, -1, !dbg !1020
  br label %b17_ic_poly_candidate, !dbg !1020

b16_ic_poly_loop.b16_ic_poly_loop.b4_ic_record_miss_crit_edge_crit_edge: ; preds = %b18_ic_poly_next
  %pgocount.promoted30 = load i64, ptr @__profc_qjs_bc_cached_get_length, align 8, !dbg !1032
  %10 = add i64 %pgocount.promoted30, %9, !dbg !1032
  store i64 %10, ptr @__profc_qjs_bc_cached_get_length, align 8, !dbg !1032
  %pgocount.promoted35 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 8), align 8, !dbg !1032
  %11 = add i64 %pgocount.promoted35, %pgocount2331, !dbg !1032
  store i64 %11, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 8), align 8, !dbg !1032
  br label %b4_ic_record_miss, !dbg !1032

b17_ic_poly_candidate:                            ; preds = %b17_ic_poly_candidate.preheader, %b18_ic_poly_next
  %pgocount2332 = phi i64 [ %pgocount2331, %b18_ic_poly_next ], [ 0, %b17_ic_poly_candidate.preheader ]
  %pgocount1928 = phi i64 [ %12, %b18_ic_poly_next ], [ 0, %b17_ic_poly_candidate.preheader ]
  %v404 = phi i64 [ %v56, %b18_ic_poly_next ], [ 1, %b17_ic_poly_candidate.preheader ]
  %lowered52 = shl nuw nsw i64 %v404, 5, !dbg !1033
  %v42 = getelementptr i8, ptr %v37, i64 %lowered52, !dbg !1033
  %v43 = load i64, ptr %v42, align 1, !dbg !1020
  %v44 = icmp eq i64 %v4, %v43, !dbg !1020
  br i1 %v44, label %b19_guard_ok, label %b18_ic_poly_next, !dbg !1020

b18_ic_poly_next:                                 ; preds = %b21_ic_other_handler, %b17_ic_poly_candidate
  %pgocount2331 = phi i64 [ %18, %b21_ic_other_handler ], [ %pgocount2332, %b17_ic_poly_candidate ]
  %12 = add nuw nsw i64 %pgocount1928, 1, !dbg !1034
  %v56 = add nuw nsw i64 %v404, 1, !dbg !1034
  %exitcond.not = icmp eq i64 %12, %9, !dbg !1032
  br i1 %exitcond.not, label %b16_ic_poly_loop.b16_ic_poly_loop.b4_ic_record_miss_crit_edge_crit_edge, label %b17_ic_poly_candidate, !dbg !1032

b19_guard_ok:                                     ; preds = %b17_ic_poly_candidate
  %v45 = load i16, ptr %lowered54, align 1, !dbg !1023
  %v46 = zext i16 %v45 to i32, !dbg !1024
  %lowered55 = getelementptr i8, ptr %v42, i64 20, !dbg !1025
  %v48 = load i32, ptr %lowered55, align 1, !dbg !1025
  %v49 = icmp eq i32 %v48, %v46, !dbg !1025
  br i1 %v49, label %b20_ic_direct_slot, label %b21_ic_other_handler, !dbg !1025

b20_ic_direct_slot:                               ; preds = %b19_guard_ok
  %pgocount.promoted = load i64, ptr @__profc_qjs_bc_cached_get_length, align 8, !dbg !1026
  %13 = add i64 %pgocount.promoted, %pgocount1928, !dbg !1026
  store i64 %13, ptr @__profc_qjs_bc_cached_get_length, align 8, !dbg !1026
  %pgocount.promoted33 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 8), align 8, !dbg !1026
  %14 = add i64 %pgocount.promoted33, %pgocount2332, !dbg !1026
  store i64 %14, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 8), align 8, !dbg !1026
  %pgocount20 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 152), align 8, !dbg !1026
  %15 = add i64 %pgocount20, 1, !dbg !1026
  store i64 %15, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 152), align 8, !dbg !1026
  %lowered56 = getelementptr i8, ptr %v2, i64 32, !dbg !1026
  %lowered57 = load ptr, ptr %lowered56, align 8, !dbg !1026
  %lowered58 = getelementptr i8, ptr %v42, i64 12, !dbg !1026
  %lowered59 = load i32, ptr %lowered58, align 4, !dbg !1026
  %lowered60 = zext i32 %lowered59 to i64, !dbg !1026
  %lowered61 = shl nuw nsw i64 %lowered60, 4, !dbg !1026
  %v52 = getelementptr i8, ptr %lowered57, i64 %lowered61, !dbg !1026
  %v53 = load i64, ptr %v52, align 1, !dbg !1027
  %lowered62 = getelementptr i8, ptr %v52, i64 8, !dbg !1027
  %v54 = load i64, ptr %lowered62, align 1, !dbg !1027
  %lowered63 = icmp slt i64 %v54, 0, !dbg !1027
  br i1 %lowered63, label %retain_ref_55, label %release_5, !dbg !1027

retain_ref_55:                                    ; preds = %b20_ic_direct_slot
  %pgocount21 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 24), align 8, !dbg !1027
  %16 = add i64 %pgocount21, 1, !dbg !1027
  store i64 %16, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 24), align 8, !dbg !1027
  %lowered64 = inttoptr i64 %v53 to ptr, !dbg !1027
  %lowered65 = getelementptr i8, ptr %lowered64, i64 -4, !dbg !1027
  %lowered66 = load i32, ptr %lowered65, align 1, !dbg !1027
  %lowered67 = add i32 %lowered66, 1, !dbg !1027
  store i32 %lowered67, ptr %lowered65, align 1, !dbg !1027
  br label %release_5, !dbg !1027

release_5:                                        ; preds = %b20_ic_direct_slot, %retain_ref_55
  %lowered72 = getelementptr i8, ptr %v2, i64 -4, !dbg !1027
  %lowered73 = load i32, ptr %lowered72, align 1, !dbg !1027
  %lowered74 = add i32 %lowered73, -1, !dbg !1027
  store i32 %lowered74, ptr %lowered72, align 1, !dbg !1027
  %lowered75 = icmp slt i32 %lowered74, 1, !dbg !1027
  br i1 %lowered75, label %destroy_5, label %commit_5, !dbg !1027

destroy_5:                                        ; preds = %release_5
  %pgocount22 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 32), align 8, !dbg !1027
  %17 = add i64 %pgocount22, 1, !dbg !1027
  store i64 %17, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 32), align 8, !dbg !1027
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_cached_get_length_5__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_cached_get_length_5__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_cached_get_length_5__${:uid}\0A_qjs_bc_exit_qjs_bc_cached_get_length_5__${:uid}:\0Ab _qjs_bc_destroy_cached_get_length", "{x0},{x1},{x4},{x5},~{memory}"(i64 %v53, i64 %v54, i64 %entry_payload, i64 -1) #6, !dbg !1027
  unreachable, !dbg !1027

commit_5:                                         ; preds = %release_5
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_cached_get_length_6__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_cached_get_length_6__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_cached_get_length_6__${:uid}\0A_qjs_bc_exit_qjs_bc_cached_get_length_6__${:uid}:\0Aldrb w9, [x20], #1\0Aldr x9, [x23, w9, uxtw #3]\0Abr x9", "{x0},{x1},~{memory}"(i64 %v53, i64 %v54) #6, !dbg !1027
  unreachable, !dbg !1027

b21_ic_other_handler:                             ; preds = %b19_guard_ok
  %18 = add i64 %pgocount2332, 1, !dbg !1028
  %lowered76 = getelementptr i8, ptr %v42, i64 16, !dbg !1028
  %v50 = load i16, ptr %lowered76, align 1, !dbg !1028
  %v51 = icmp eq i16 %v45, %v50, !dbg !1028
  br i1 %v51, label %b22_guard_ok, label %b18_ic_poly_next, !dbg !1028

b22_guard_ok:                                     ; preds = %b21_ic_other_handler
  %pgocount.promoted29 = load i64, ptr @__profc_qjs_bc_cached_get_length, align 8, !dbg !1029
  %19 = add i64 %pgocount.promoted29, %pgocount1928, !dbg !1029
  store i64 %19, ptr @__profc_qjs_bc_cached_get_length, align 8, !dbg !1029
  %pgocount.promoted34 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 8), align 8, !dbg !1029
  %20 = add i64 %pgocount.promoted34, %18, !dbg !1029
  store i64 %20, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 8), align 8, !dbg !1029
  %pgocount24 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 160), align 8, !dbg !1029
  %21 = add i64 %pgocount24, 1, !dbg !1029
  store i64 %21, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 160), align 8, !dbg !1029
  %lowered77 = ptrtoint ptr %v42 to i64, !dbg !1029
  %lowered79 = getelementptr i8, ptr %vmsp, i64 -16, !dbg !1029
  %lowered80 = getelementptr i8, ptr %vmsp, i64 -8, !dbg !1029
  store i64 %entry_payload, ptr %lowered79, align 8, !dbg !1029
  store i64 -1, ptr %lowered80, align 8, !dbg !1029
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_cached_get_length_7__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_cached_get_length_7__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_cached_get_length_7__${:uid}\0A_qjs_bc_exit_qjs_bc_cached_get_length_7__${:uid}:\0Ab _qjs_bc_resume_native_property_ic_get_length", "{x0},{x1},~{memory}"(i64 %lowered77, i64 50) #6, !dbg !1029
  unreachable, !dbg !1029

release_8:                                        ; preds = %b0_entry, %b0_entry.b23_ic_string_length_crit_edge
  %v58 = inttoptr i64 %entry_payload to ptr, !dbg !1035
  %v59 = load i32, ptr %v58, align 1, !dbg !1035
  %v60 = and i32 %v59, 2147483647, !dbg !1036
  %pgocount25 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 168), align 8, !dbg !1036
  %22 = add i64 %pgocount25, 1, !dbg !1036
  store i64 %22, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 168), align 8, !dbg !1036
  %lowered87 = getelementptr i8, ptr %v58, i64 -4, !dbg !1036
  %lowered88 = load i32, ptr %lowered87, align 1, !dbg !1036
  %lowered89 = add i32 %lowered88, -1, !dbg !1036
  store i32 %lowered89, ptr %lowered87, align 1, !dbg !1036
  %lowered90 = icmp slt i32 %lowered89, 1, !dbg !1036
  %lowered91 = zext nneg i32 %v60 to i64, !dbg !1036
  br i1 %lowered90, label %destroy_8, label %commit_8, !dbg !1036

destroy_8:                                        ; preds = %release_8
  %pgocount26 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 176), align 8, !dbg !1036
  %23 = add i64 %pgocount26, 1, !dbg !1036
  store i64 %23, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 176), align 8, !dbg !1036
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_cached_get_length_8__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_cached_get_length_8__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_cached_get_length_8__${:uid}\0A_qjs_bc_exit_qjs_bc_cached_get_length_8__${:uid}:\0Ab _qjs_bc_destroy_cached_get_length", "{x0},{x1},{x4},{x5},~{memory}"(i64 %lowered91, i64 0, i64 %entry_payload, i64 %entry_tag) #6, !dbg !1036
  unreachable, !dbg !1036

commit_8:                                         ; preds = %release_8
  %pgocount27 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 184), align 8, !dbg !1036
  %24 = add i64 %pgocount27, 1, !dbg !1036
  store i64 %24, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_length, i64 184), align 8, !dbg !1036
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_cached_get_length_9__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_cached_get_length_9__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_cached_get_length_9__${:uid}\0A_qjs_bc_exit_qjs_bc_cached_get_length_9__${:uid}:\0Aldrb w9, [x20], #1\0Aldr x9, [x23, w9, uxtw #3]\0Abr x9", "{x0},{x1},~{memory}"(i64 %lowered91, i64 0) #6, !dbg !1036
  unreachable, !dbg !1036
}
