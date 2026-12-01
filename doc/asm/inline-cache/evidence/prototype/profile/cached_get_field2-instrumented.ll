define hidden void @qjs_bc_cached_get_field2(i64 %entry_payload, i64 %entry_tag, i64 %entry_aux) local_unnamed_addr #3 !dbg !831 {
b0_entry:
  tail call void asm sideeffect ".cfi_def_cfa x29, 128\0A.cfi_offset 29, -128\0A.cfi_offset 30, -120\0A.cfi_offset 19, -112\0A.cfi_offset 20, -104\0A.cfi_offset 21, -96\0A.cfi_offset 22, -88\0A.cfi_offset 23, -80\0A.cfi_offset 24, -72\0A.cfi_offset 25, -64\0A.cfi_offset 26, -56\0A.cfi_offset 27, -48\0A.cfi_offset 28, -40", "~{memory}"() #6
  %lowered1 = tail call i64 @llvm.read_register.i64(metadata !591)
  %lowered2 = inttoptr i64 %lowered1 to ptr
  %sp_bits = tail call i64 @llvm.read_register.i64(metadata !7)
  %vmsp = inttoptr i64 %sp_bits to ptr
  %v0 = tail call i32 asm sideeffect "ldr ${0:w}, [x20], #4", "=r,~{memory}"() #6, !dbg !832
  %lowered4 = icmp eq i64 %entry_tag, -1, !dbg !833
  br i1 %lowered4, label %b1_ic_object, label %b3_ic_original_lookup, !dbg !833

b1_ic_object:                                     ; preds = %b0_entry
  %v2 = inttoptr i64 %entry_payload to ptr, !dbg !834
  %lowered6 = getelementptr i8, ptr %v2, i64 24, !dbg !835
  %v3 = load ptr, ptr %lowered6, align 1, !dbg !835
  %lowered7 = getelementptr i8, ptr %v3, i64 56, !dbg !835
  %v4 = load i64, ptr %lowered7, align 1, !dbg !835
  %v5.not = icmp eq i64 %v4, 0, !dbg !836
  br i1 %v5.not, label %b3_ic_original_lookup.sink.split, label %b5_guard_ok, !dbg !836

b3_ic_original_lookup.sink.split:                 ; preds = %b1_ic_object, %b9_ic_secondary, %b7_guard_ok, %b6_guard_ok, %b9_ic_secondary.b3_ic_original_lookup_crit_edge
  %.sink = phi ptr [ getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field2, i64 80), %b9_ic_secondary.b3_ic_original_lookup_crit_edge ], [ getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field2, i64 56), %b6_guard_ok ], [ getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field2, i64 64), %b7_guard_ok ], [ getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field2, i64 88), %b9_ic_secondary ], [ getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field2, i64 32), %b1_ic_object ]
  %pgocount9 = load i64, ptr %.sink, align 8, !dbg !837
  %0 = add i64 %pgocount9, 1, !dbg !837
  store i64 %0, ptr %.sink, align 8, !dbg !837
  br label %b3_ic_original_lookup, !dbg !838

b3_ic_original_lookup:                            ; preds = %b3_ic_original_lookup.sink.split, %b0_entry
  %pgocount5 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field2, i64 40), align 8, !dbg !838
  %1 = add i64 %pgocount5, 1, !dbg !838
  store i64 %1, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field2, i64 40), align 8, !dbg !838
  %lowered8 = zext i32 %v0 to i64, !dbg !838
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_cached_get_field2_0__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_cached_get_field2_0__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_cached_get_field2_0__${:uid}\0A_qjs_bc_exit_qjs_bc_cached_get_field2_0__${:uid}:\0Ab _qjs_bc_resume_extended_cached_get_field2", "{x2},{x0},{x1},~{memory}"(i64 %lowered8, i64 %entry_payload, i64 %entry_tag) #6, !dbg !838
  unreachable, !dbg !838

b4_ic_record_miss:                                ; preds = %b14_ic_polymorphic, %b16_ic_poly_loop.b16_ic_poly_loop.b4_ic_record_miss_crit_edge_crit_edge, %b9_ic_secondary, %b5_guard_ok
  %.sink53 = phi ptr [ getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field2, i64 48), %b5_guard_ok ], [ getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field2, i64 72), %b9_ic_secondary ], [ getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field2, i64 120), %b16_ic_poly_loop.b16_ic_poly_loop.b4_ic_record_miss_crit_edge_crit_edge ], [ getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field2, i64 120), %b14_ic_polymorphic ]
  %pgocount16 = load i64, ptr %.sink53, align 8, !dbg !837
  %2 = add i64 %pgocount16, 1, !dbg !837
  store i64 %2, ptr %.sink53, align 8, !dbg !837
  %lowered9 = zext i32 %v0 to i64, !dbg !839
  %lowered10 = getelementptr i8, ptr %vmsp, i64 -16, !dbg !839
  %lowered11 = getelementptr i8, ptr %vmsp, i64 -8, !dbg !839
  store i64 %entry_payload, ptr %lowered10, align 8, !dbg !839
  store i64 -1, ptr %lowered11, align 8, !dbg !839
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_cached_get_field2_1__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_cached_get_field2_1__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_cached_get_field2_1__${:uid}\0A_qjs_bc_exit_qjs_bc_cached_get_field2_1__${:uid}:\0Ab _qjs_bc_ic_miss_cached_get_field2", "{x1},{x2},~{memory}"(i64 %lowered9, i64 5) #6, !dbg !839
  unreachable, !dbg !839

b5_guard_ok:                                      ; preds = %b1_ic_object
  %lowered13 = getelementptr i8, ptr %lowered2, i64 56, !dbg !840
  %lowered12 = load ptr, ptr %lowered13, align 8, !dbg !840
  %lowered14 = getelementptr i8, ptr %lowered12, i64 96, !dbg !840
  %v6 = load ptr, ptr %lowered14, align 8, !dbg !840
  %v7.not = icmp eq ptr %v6, null, !dbg !841
  br i1 %v7.not, label %b4_ic_record_miss, label %b6_guard_ok, !dbg !841

b6_guard_ok:                                      ; preds = %b5_guard_ok
  %lowered15 = getelementptr i8, ptr %v6, i64 32, !dbg !842
  %v8 = load i64, ptr %lowered15, align 1, !dbg !842
  %v9.not = icmp eq i64 %v8, 0, !dbg !843
  br i1 %v9.not, label %b3_ic_original_lookup.sink.split, label %b7_guard_ok, !dbg !843

b7_guard_ok:                                      ; preds = %b6_guard_ok
  %v10 = tail call i64 asm sideeffect "mov $0, x20", "=r,~{memory}"() #6, !dbg !844
  %v11 = shl i64 %v10, 2, !dbg !845
  %v12 = add i64 %v11, %v8, !dbg !845
  %v13 = inttoptr i64 %v12 to ptr, !dbg !846
  %v14 = load i32, ptr %v13, align 1, !dbg !846
  %v15.not = icmp eq i32 %v14, 0, !dbg !847
  br i1 %v15.not, label %b3_ic_original_lookup.sink.split, label %b8_guard_ok, !dbg !847

b8_guard_ok:                                      ; preds = %b7_guard_ok
  %v16 = zext i32 %v14 to i64, !dbg !848
  %v17 = getelementptr i8, ptr %v6, i64 %v16, !dbg !848
  %v18 = getelementptr i8, ptr %v17, i64 16, !dbg !849
  %v19 = load i64, ptr %v18, align 1, !dbg !850
  %v20 = icmp eq i64 %v4, %v19, !dbg !850
  br i1 %v20, label %b10_guard_ok, label %b9_ic_secondary, !dbg !850

b9_ic_secondary:                                  ; preds = %b12_ic_other_handler, %b8_guard_ok
  %lowered18 = getelementptr i8, ptr %v17, i64 10, !dbg !851
  %v32 = load i8, ptr %lowered18, align 1, !dbg !851
  switch i8 %v32, label %b4_ic_record_miss [
    i8 2, label %b14_ic_polymorphic
    i8 4, label %b9_ic_secondary.b3_ic_original_lookup_crit_edge
    i8 3, label %b3_ic_original_lookup.sink.split
  ], !dbg !852

b9_ic_secondary.b3_ic_original_lookup_crit_edge:  ; preds = %b9_ic_secondary
  br label %b3_ic_original_lookup.sink.split, !dbg !852

b10_guard_ok:                                     ; preds = %b8_guard_ok
  %lowered19 = getelementptr i8, ptr %v2, i64 18, !dbg !853
  %v21 = load i16, ptr %lowered19, align 1, !dbg !853
  %v22 = zext i16 %v21 to i32, !dbg !854
  %lowered20 = getelementptr i8, ptr %v17, i64 36, !dbg !855
  %v24 = load i32, ptr %lowered20, align 1, !dbg !855
  %v25 = icmp eq i32 %v24, %v22, !dbg !855
  br i1 %v25, label %b11_ic_direct_slot, label %b12_ic_other_handler, !dbg !855

b11_ic_direct_slot:                               ; preds = %b10_guard_ok
  %lowered21 = getelementptr i8, ptr %v2, i64 32, !dbg !856
  %lowered22 = load ptr, ptr %lowered21, align 8, !dbg !856
  %lowered23 = getelementptr i8, ptr %v17, i64 28, !dbg !856
  %lowered24 = load i32, ptr %lowered23, align 4, !dbg !856
  %lowered25 = zext i32 %lowered24 to i64, !dbg !856
  %lowered26 = shl nuw nsw i64 %lowered25, 4, !dbg !856
  %v28 = getelementptr i8, ptr %lowered22, i64 %lowered26, !dbg !856
  %v29 = load i64, ptr %v28, align 1, !dbg !857
  %lowered27 = getelementptr i8, ptr %v28, i64 8, !dbg !857
  %v30 = load i64, ptr %lowered27, align 1, !dbg !857
  %lowered28 = icmp slt i64 %v30, 0, !dbg !857
  br i1 %lowered28, label %retain_ref_31, label %retain_done_31, !dbg !857

retain_ref_31:                                    ; preds = %b11_ic_direct_slot
  %pgocount12 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field2, i64 96), align 8, !dbg !857
  %3 = add i64 %pgocount12, 1, !dbg !857
  store i64 %3, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field2, i64 96), align 8, !dbg !857
  %lowered29 = inttoptr i64 %v29 to ptr, !dbg !857
  %lowered30 = getelementptr i8, ptr %lowered29, i64 -4, !dbg !857
  %lowered31 = load i32, ptr %lowered30, align 1, !dbg !857
  %lowered32 = add i32 %lowered31, 1, !dbg !857
  store i32 %lowered32, ptr %lowered30, align 1, !dbg !857
  br label %retain_done_31, !dbg !857

retain_done_31:                                   ; preds = %retain_ref_31, %b11_ic_direct_slot
  %pgocount13 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field2, i64 104), align 8, !dbg !857
  %4 = add i64 %pgocount13, 1, !dbg !857
  store i64 %4, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field2, i64 104), align 8, !dbg !857
  %lowered33 = getelementptr i8, ptr %vmsp, i64 -16, !dbg !857
  %lowered34 = getelementptr i8, ptr %vmsp, i64 -8, !dbg !857
  store i64 %entry_payload, ptr %lowered33, align 8, !dbg !857
  store i64 -1, ptr %lowered34, align 8, !dbg !857
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_cached_get_field2_2__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_cached_get_field2_2__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_cached_get_field2_2__${:uid}\0A_qjs_bc_exit_qjs_bc_cached_get_field2_2__${:uid}:\0Aadd x21, x21, #16\0Aldrb w9, [x20], #1\0Aldr x9, [x23, w9, uxtw #3]\0Abr x9", "{x0},{x1},~{memory}"(i64 %v29, i64 %v30) #6, !dbg !857
  unreachable, !dbg !857

b12_ic_other_handler:                             ; preds = %b10_guard_ok
  %pgocount14 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field2, i64 16), align 8, !dbg !858
  %5 = add i64 %pgocount14, 1, !dbg !858
  store i64 %5, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field2, i64 16), align 8, !dbg !858
  %lowered35 = getelementptr i8, ptr %v17, i64 32, !dbg !858
  %v26 = load i16, ptr %lowered35, align 1, !dbg !858
  %v27 = icmp eq i16 %v21, %v26, !dbg !858
  br i1 %v27, label %b13_guard_ok, label %b9_ic_secondary, !dbg !858

b13_guard_ok:                                     ; preds = %b12_ic_other_handler
  %pgocount15 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field2, i64 112), align 8, !dbg !859
  %6 = add i64 %pgocount15, 1, !dbg !859
  store i64 %6, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field2, i64 112), align 8, !dbg !859
  %lowered36 = ptrtoint ptr %v18 to i64, !dbg !859
  %lowered37 = zext i32 %v0 to i64, !dbg !859
  %lowered38 = getelementptr i8, ptr %vmsp, i64 -16, !dbg !859
  %lowered39 = getelementptr i8, ptr %vmsp, i64 -8, !dbg !859
  store i64 %entry_payload, ptr %lowered38, align 8, !dbg !859
  store i64 -1, ptr %lowered39, align 8, !dbg !859
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_cached_get_field2_3__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_cached_get_field2_3__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_cached_get_field2_3__${:uid}\0A_qjs_bc_exit_qjs_bc_cached_get_field2_3__${:uid}:\0Ab _qjs_bc_resume_native_property_ic_get_field2", "{x0},{x1},~{memory}"(i64 %lowered36, i64 %lowered37) #6, !dbg !859
  unreachable, !dbg !859

b14_ic_polymorphic:                               ; preds = %b9_ic_secondary
  %lowered40 = getelementptr i8, ptr %v17, i64 48, !dbg !860
  %v37 = load ptr, ptr %lowered40, align 1, !dbg !860
  %lowered41 = getelementptr i8, ptr %v17, i64 11, !dbg !861
  %v38 = load i8, ptr %lowered41, align 1, !dbg !861
  %v413 = icmp ugt i8 %v38, 1, !dbg !862
  br i1 %v413, label %b17_ic_poly_candidate.preheader, label %b4_ic_record_miss, !dbg !862

b17_ic_poly_candidate.preheader:                  ; preds = %b14_ic_polymorphic
  %v39 = zext i8 %v38 to i64, !dbg !861
  %lowered44 = getelementptr i8, ptr %v2, i64 18
  %7 = add nsw i64 %v39, -1, !dbg !850
  br label %b17_ic_poly_candidate, !dbg !850

b16_ic_poly_loop.b16_ic_poly_loop.b4_ic_record_miss_crit_edge_crit_edge: ; preds = %b18_ic_poly_next
  %pgocount.promoted24 = load i64, ptr @__profc_qjs_bc_cached_get_field2, align 8, !dbg !862
  %8 = add i64 %pgocount.promoted24, %7, !dbg !862
  store i64 %8, ptr @__profc_qjs_bc_cached_get_field2, align 8, !dbg !862
  %pgocount.promoted29 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field2, i64 8), align 8, !dbg !862
  %9 = add i64 %pgocount.promoted29, %pgocount2025, !dbg !862
  store i64 %9, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field2, i64 8), align 8, !dbg !862
  br label %b4_ic_record_miss, !dbg !862

b17_ic_poly_candidate:                            ; preds = %b17_ic_poly_candidate.preheader, %b18_ic_poly_next
  %pgocount2026 = phi i64 [ %pgocount2025, %b18_ic_poly_next ], [ 0, %b17_ic_poly_candidate.preheader ]
  %pgocount1722 = phi i64 [ %10, %b18_ic_poly_next ], [ 0, %b17_ic_poly_candidate.preheader ]
  %v404 = phi i64 [ %v56, %b18_ic_poly_next ], [ 1, %b17_ic_poly_candidate.preheader ]
  %lowered42 = shl nuw nsw i64 %v404, 5, !dbg !863
  %v42 = getelementptr i8, ptr %v37, i64 %lowered42, !dbg !863
  %v43 = load i64, ptr %v42, align 1, !dbg !850
  %v44 = icmp eq i64 %v4, %v43, !dbg !850
  br i1 %v44, label %b19_guard_ok, label %b18_ic_poly_next, !dbg !850

b18_ic_poly_next:                                 ; preds = %b21_ic_other_handler, %b17_ic_poly_candidate
  %pgocount2025 = phi i64 [ %15, %b21_ic_other_handler ], [ %pgocount2026, %b17_ic_poly_candidate ]
  %10 = add nuw nsw i64 %pgocount1722, 1, !dbg !864
  %v56 = add nuw nsw i64 %v404, 1, !dbg !864
  %exitcond.not = icmp eq i64 %10, %7, !dbg !862
  br i1 %exitcond.not, label %b16_ic_poly_loop.b16_ic_poly_loop.b4_ic_record_miss_crit_edge_crit_edge, label %b17_ic_poly_candidate, !dbg !862

b19_guard_ok:                                     ; preds = %b17_ic_poly_candidate
  %v45 = load i16, ptr %lowered44, align 1, !dbg !853
  %v46 = zext i16 %v45 to i32, !dbg !854
  %lowered45 = getelementptr i8, ptr %v42, i64 20, !dbg !855
  %v48 = load i32, ptr %lowered45, align 1, !dbg !855
  %v49 = icmp eq i32 %v48, %v46, !dbg !855
  br i1 %v49, label %b20_ic_direct_slot, label %b21_ic_other_handler, !dbg !855

b20_ic_direct_slot:                               ; preds = %b19_guard_ok
  %pgocount.promoted = load i64, ptr @__profc_qjs_bc_cached_get_field2, align 8, !dbg !856
  %11 = add i64 %pgocount.promoted, %pgocount1722, !dbg !856
  store i64 %11, ptr @__profc_qjs_bc_cached_get_field2, align 8, !dbg !856
  %pgocount.promoted27 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field2, i64 8), align 8, !dbg !856
  %12 = add i64 %pgocount.promoted27, %pgocount2026, !dbg !856
  store i64 %12, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field2, i64 8), align 8, !dbg !856
  %pgocount18 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field2, i64 128), align 8, !dbg !856
  %13 = add i64 %pgocount18, 1, !dbg !856
  store i64 %13, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field2, i64 128), align 8, !dbg !856
  %lowered46 = getelementptr i8, ptr %v2, i64 32, !dbg !856
  %lowered47 = load ptr, ptr %lowered46, align 8, !dbg !856
  %lowered48 = getelementptr i8, ptr %v42, i64 12, !dbg !856
  %lowered49 = load i32, ptr %lowered48, align 4, !dbg !856
  %lowered50 = zext i32 %lowered49 to i64, !dbg !856
  %lowered51 = shl nuw nsw i64 %lowered50, 4, !dbg !856
  %v52 = getelementptr i8, ptr %lowered47, i64 %lowered51, !dbg !856
  %v53 = load i64, ptr %v52, align 1, !dbg !857
  %lowered52 = getelementptr i8, ptr %v52, i64 8, !dbg !857
  %v54 = load i64, ptr %lowered52, align 1, !dbg !857
  %lowered53 = icmp slt i64 %v54, 0, !dbg !857
  br i1 %lowered53, label %retain_ref_55, label %retain_done_55, !dbg !857

retain_ref_55:                                    ; preds = %b20_ic_direct_slot
  %pgocount19 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field2, i64 24), align 8, !dbg !857
  %14 = add i64 %pgocount19, 1, !dbg !857
  store i64 %14, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field2, i64 24), align 8, !dbg !857
  %lowered54 = inttoptr i64 %v53 to ptr, !dbg !857
  %lowered55 = getelementptr i8, ptr %lowered54, i64 -4, !dbg !857
  %lowered56 = load i32, ptr %lowered55, align 1, !dbg !857
  %lowered57 = add i32 %lowered56, 1, !dbg !857
  store i32 %lowered57, ptr %lowered55, align 1, !dbg !857
  br label %retain_done_55, !dbg !857

retain_done_55:                                   ; preds = %retain_ref_55, %b20_ic_direct_slot
  %lowered58 = getelementptr i8, ptr %vmsp, i64 -16, !dbg !857
  %lowered59 = getelementptr i8, ptr %vmsp, i64 -8, !dbg !857
  store i64 %entry_payload, ptr %lowered58, align 8, !dbg !857
  store i64 -1, ptr %lowered59, align 8, !dbg !857
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_cached_get_field2_4__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_cached_get_field2_4__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_cached_get_field2_4__${:uid}\0A_qjs_bc_exit_qjs_bc_cached_get_field2_4__${:uid}:\0Aadd x21, x21, #16\0Aldrb w9, [x20], #1\0Aldr x9, [x23, w9, uxtw #3]\0Abr x9", "{x0},{x1},~{memory}"(i64 %v53, i64 %v54) #6, !dbg !857
  unreachable, !dbg !857

b21_ic_other_handler:                             ; preds = %b19_guard_ok
  %15 = add i64 %pgocount2026, 1, !dbg !858
  %lowered60 = getelementptr i8, ptr %v42, i64 16, !dbg !858
  %v50 = load i16, ptr %lowered60, align 1, !dbg !858
  %v51 = icmp eq i16 %v45, %v50, !dbg !858
  br i1 %v51, label %b22_guard_ok, label %b18_ic_poly_next, !dbg !858

b22_guard_ok:                                     ; preds = %b21_ic_other_handler
  %pgocount.promoted23 = load i64, ptr @__profc_qjs_bc_cached_get_field2, align 8, !dbg !859
  %16 = add i64 %pgocount.promoted23, %pgocount1722, !dbg !859
  store i64 %16, ptr @__profc_qjs_bc_cached_get_field2, align 8, !dbg !859
  %pgocount.promoted28 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field2, i64 8), align 8, !dbg !859
  %17 = add i64 %pgocount.promoted28, %15, !dbg !859
  store i64 %17, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field2, i64 8), align 8, !dbg !859
  %pgocount21 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field2, i64 136), align 8, !dbg !859
  %18 = add i64 %pgocount21, 1, !dbg !859
  store i64 %18, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field2, i64 136), align 8, !dbg !859
  %lowered61 = ptrtoint ptr %v42 to i64, !dbg !859
  %lowered62 = zext i32 %v0 to i64, !dbg !859
  %lowered63 = getelementptr i8, ptr %vmsp, i64 -16, !dbg !859
  %lowered64 = getelementptr i8, ptr %vmsp, i64 -8, !dbg !859
  store i64 %entry_payload, ptr %lowered63, align 8, !dbg !859
  store i64 -1, ptr %lowered64, align 8, !dbg !859
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_cached_get_field2_5__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_cached_get_field2_5__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_cached_get_field2_5__${:uid}\0A_qjs_bc_exit_qjs_bc_cached_get_field2_5__${:uid}:\0Ab _qjs_bc_resume_native_property_ic_get_field2", "{x0},{x1},~{memory}"(i64 %lowered61, i64 %lowered62) #6, !dbg !859
  unreachable, !dbg !859
}
