define hidden void @qjs_bc_cached_get_field(i64 %entry_payload, i64 %entry_tag, i64 %entry_aux) local_unnamed_addr #3 !dbg !669 {
b0_entry:
  tail call void asm sideeffect ".cfi_def_cfa x29, 128\0A.cfi_offset 29, -128\0A.cfi_offset 30, -120\0A.cfi_offset 19, -112\0A.cfi_offset 20, -104\0A.cfi_offset 21, -96\0A.cfi_offset 22, -88\0A.cfi_offset 23, -80\0A.cfi_offset 24, -72\0A.cfi_offset 25, -64\0A.cfi_offset 26, -56\0A.cfi_offset 27, -48\0A.cfi_offset 28, -40", "~{memory}"() #6
  %lowered1 = tail call i64 @llvm.read_register.i64(metadata !591)
  %lowered2 = inttoptr i64 %lowered1 to ptr
  %sp_bits = tail call i64 @llvm.read_register.i64(metadata !7)
  %vmsp = inttoptr i64 %sp_bits to ptr
  %v0 = tail call i32 asm sideeffect "ldr ${0:w}, [x20], #4", "=r,~{memory}"() #6, !dbg !670
  %lowered4 = icmp eq i64 %entry_tag, -1, !dbg !671
  br i1 %lowered4, label %b1_ic_object, label %b3_ic_original_lookup, !dbg !671

b1_ic_object:                                     ; preds = %b0_entry
  %v2 = inttoptr i64 %entry_payload to ptr, !dbg !672
  %lowered6 = getelementptr i8, ptr %v2, i64 24, !dbg !673
  %v3 = load ptr, ptr %lowered6, align 1, !dbg !673
  %lowered7 = getelementptr i8, ptr %v3, i64 56, !dbg !673
  %v4 = load i64, ptr %lowered7, align 1, !dbg !673
  %v5.not = icmp eq i64 %v4, 0, !dbg !674
  br i1 %v5.not, label %b3_ic_original_lookup.sink.split, label %b5_guard_ok, !dbg !674

b3_ic_original_lookup.sink.split:                 ; preds = %b1_ic_object, %b9_ic_secondary, %b7_guard_ok, %b6_guard_ok, %b9_ic_secondary.b3_ic_original_lookup_crit_edge
  %.sink = phi ptr [ getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field, i64 88), %b9_ic_secondary.b3_ic_original_lookup_crit_edge ], [ getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field, i64 64), %b6_guard_ok ], [ getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field, i64 72), %b7_guard_ok ], [ getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field, i64 96), %b9_ic_secondary ], [ getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field, i64 40), %b1_ic_object ]
  %pgocount9 = load i64, ptr %.sink, align 8, !dbg !675
  %0 = add i64 %pgocount9, 1, !dbg !675
  store i64 %0, ptr %.sink, align 8, !dbg !675
  br label %b3_ic_original_lookup, !dbg !676

b3_ic_original_lookup:                            ; preds = %b3_ic_original_lookup.sink.split, %b0_entry
  %pgocount5 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field, i64 48), align 8, !dbg !676
  %1 = add i64 %pgocount5, 1, !dbg !676
  store i64 %1, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field, i64 48), align 8, !dbg !676
  %lowered8 = zext i32 %v0 to i64, !dbg !676
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_cached_get_field_0__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_cached_get_field_0__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_cached_get_field_0__${:uid}\0A_qjs_bc_exit_qjs_bc_cached_get_field_0__${:uid}:\0Ab _qjs_bc_resume_extended_cached_get_field", "{x2},{x0},{x1},~{memory}"(i64 %lowered8, i64 %entry_payload, i64 %entry_tag) #6, !dbg !676
  unreachable, !dbg !676

b4_ic_record_miss:                                ; preds = %b14_ic_polymorphic, %b16_ic_poly_loop.b16_ic_poly_loop.b4_ic_record_miss_crit_edge_crit_edge, %b9_ic_secondary, %b5_guard_ok
  %.sink55 = phi ptr [ getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field, i64 56), %b5_guard_ok ], [ getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field, i64 80), %b9_ic_secondary ], [ getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field, i64 136), %b16_ic_poly_loop.b16_ic_poly_loop.b4_ic_record_miss_crit_edge_crit_edge ], [ getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field, i64 136), %b14_ic_polymorphic ]
  %pgocount17 = load i64, ptr %.sink55, align 8, !dbg !675
  %2 = add i64 %pgocount17, 1, !dbg !675
  store i64 %2, ptr %.sink55, align 8, !dbg !675
  %lowered9 = zext i32 %v0 to i64, !dbg !677
  %lowered10 = getelementptr i8, ptr %vmsp, i64 -16, !dbg !677
  %lowered11 = getelementptr i8, ptr %vmsp, i64 -8, !dbg !677
  store i64 %entry_payload, ptr %lowered10, align 8, !dbg !677
  store i64 -1, ptr %lowered11, align 8, !dbg !677
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_cached_get_field_1__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_cached_get_field_1__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_cached_get_field_1__${:uid}\0A_qjs_bc_exit_qjs_bc_cached_get_field_1__${:uid}:\0Ab _qjs_bc_ic_miss_cached_get_field", "{x1},{x2},~{memory}"(i64 %lowered9, i64 5) #6, !dbg !677
  unreachable, !dbg !677

b5_guard_ok:                                      ; preds = %b1_ic_object
  %lowered13 = getelementptr i8, ptr %lowered2, i64 56, !dbg !678
  %lowered12 = load ptr, ptr %lowered13, align 8, !dbg !678
  %lowered14 = getelementptr i8, ptr %lowered12, i64 96, !dbg !678
  %v6 = load ptr, ptr %lowered14, align 8, !dbg !678
  %v7.not = icmp eq ptr %v6, null, !dbg !679
  br i1 %v7.not, label %b4_ic_record_miss, label %b6_guard_ok, !dbg !679

b6_guard_ok:                                      ; preds = %b5_guard_ok
  %lowered15 = getelementptr i8, ptr %v6, i64 32, !dbg !680
  %v8 = load i64, ptr %lowered15, align 1, !dbg !680
  %v9.not = icmp eq i64 %v8, 0, !dbg !681
  br i1 %v9.not, label %b3_ic_original_lookup.sink.split, label %b7_guard_ok, !dbg !681

b7_guard_ok:                                      ; preds = %b6_guard_ok
  %v10 = tail call i64 asm sideeffect "mov $0, x20", "=r,~{memory}"() #6, !dbg !682
  %v11 = shl i64 %v10, 2, !dbg !683
  %v12 = add i64 %v11, %v8, !dbg !683
  %v13 = inttoptr i64 %v12 to ptr, !dbg !684
  %v14 = load i32, ptr %v13, align 1, !dbg !684
  %v15.not = icmp eq i32 %v14, 0, !dbg !685
  br i1 %v15.not, label %b3_ic_original_lookup.sink.split, label %b8_guard_ok, !dbg !685

b8_guard_ok:                                      ; preds = %b7_guard_ok
  %v16 = zext i32 %v14 to i64, !dbg !686
  %v17 = getelementptr i8, ptr %v6, i64 %v16, !dbg !686
  %v18 = getelementptr i8, ptr %v17, i64 16, !dbg !687
  %v19 = load i64, ptr %v18, align 1, !dbg !688
  %v20 = icmp eq i64 %v4, %v19, !dbg !688
  br i1 %v20, label %b10_guard_ok, label %b9_ic_secondary, !dbg !688

b9_ic_secondary:                                  ; preds = %b12_ic_other_handler, %b8_guard_ok
  %lowered18 = getelementptr i8, ptr %v17, i64 10, !dbg !689
  %v32 = load i8, ptr %lowered18, align 1, !dbg !689
  switch i8 %v32, label %b4_ic_record_miss [
    i8 2, label %b14_ic_polymorphic
    i8 4, label %b9_ic_secondary.b3_ic_original_lookup_crit_edge
    i8 3, label %b3_ic_original_lookup.sink.split
  ], !dbg !690

b9_ic_secondary.b3_ic_original_lookup_crit_edge:  ; preds = %b9_ic_secondary
  br label %b3_ic_original_lookup.sink.split, !dbg !690

b10_guard_ok:                                     ; preds = %b8_guard_ok
  %lowered19 = getelementptr i8, ptr %v2, i64 18, !dbg !691
  %v21 = load i16, ptr %lowered19, align 1, !dbg !691
  %v22 = zext i16 %v21 to i32, !dbg !692
  %lowered20 = getelementptr i8, ptr %v17, i64 36, !dbg !693
  %v24 = load i32, ptr %lowered20, align 1, !dbg !693
  %v25 = icmp eq i32 %v24, %v22, !dbg !693
  br i1 %v25, label %b11_ic_direct_slot, label %b12_ic_other_handler, !dbg !693

b11_ic_direct_slot:                               ; preds = %b10_guard_ok
  %lowered21 = getelementptr i8, ptr %v2, i64 32, !dbg !694
  %lowered22 = load ptr, ptr %lowered21, align 8, !dbg !694
  %lowered23 = getelementptr i8, ptr %v17, i64 28, !dbg !694
  %lowered24 = load i32, ptr %lowered23, align 4, !dbg !694
  %lowered25 = zext i32 %lowered24 to i64, !dbg !694
  %lowered26 = shl nuw nsw i64 %lowered25, 4, !dbg !694
  %v28 = getelementptr i8, ptr %lowered22, i64 %lowered26, !dbg !694
  %v29 = load i64, ptr %v28, align 1, !dbg !695
  %lowered27 = getelementptr i8, ptr %v28, i64 8, !dbg !695
  %v30 = load i64, ptr %lowered27, align 1, !dbg !695
  %lowered28 = icmp slt i64 %v30, 0, !dbg !695
  br i1 %lowered28, label %retain_ref_31, label %release_2, !dbg !695

retain_ref_31:                                    ; preds = %b11_ic_direct_slot
  %pgocount12 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field, i64 104), align 8, !dbg !695
  %3 = add i64 %pgocount12, 1, !dbg !695
  store i64 %3, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field, i64 104), align 8, !dbg !695
  %lowered29 = inttoptr i64 %v29 to ptr, !dbg !695
  %lowered30 = getelementptr i8, ptr %lowered29, i64 -4, !dbg !695
  %lowered31 = load i32, ptr %lowered30, align 1, !dbg !695
  %lowered32 = add i32 %lowered31, 1, !dbg !695
  store i32 %lowered32, ptr %lowered30, align 1, !dbg !695
  br label %release_2, !dbg !695

release_2:                                        ; preds = %b11_ic_direct_slot, %retain_ref_31
  %lowered37 = getelementptr i8, ptr %v2, i64 -4, !dbg !695
  %lowered38 = load i32, ptr %lowered37, align 1, !dbg !695
  %lowered39 = add i32 %lowered38, -1, !dbg !695
  store i32 %lowered39, ptr %lowered37, align 1, !dbg !695
  %lowered40 = icmp slt i32 %lowered39, 1, !dbg !695
  br i1 %lowered40, label %destroy_2, label %commit_2, !dbg !695

destroy_2:                                        ; preds = %release_2
  %pgocount13 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field, i64 112), align 8, !dbg !695
  %4 = add i64 %pgocount13, 1, !dbg !695
  store i64 %4, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field, i64 112), align 8, !dbg !695
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_cached_get_field_2__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_cached_get_field_2__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_cached_get_field_2__${:uid}\0A_qjs_bc_exit_qjs_bc_cached_get_field_2__${:uid}:\0Ab _qjs_bc_destroy_cached_get_field", "{x0},{x1},{x4},{x5},~{memory}"(i64 %v29, i64 %v30, i64 %entry_payload, i64 -1) #6, !dbg !695
  unreachable, !dbg !695

commit_2:                                         ; preds = %release_2
  %pgocount14 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field, i64 120), align 8, !dbg !695
  %5 = add i64 %pgocount14, 1, !dbg !695
  store i64 %5, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field, i64 120), align 8, !dbg !695
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_cached_get_field_3__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_cached_get_field_3__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_cached_get_field_3__${:uid}\0A_qjs_bc_exit_qjs_bc_cached_get_field_3__${:uid}:\0Aldrb w9, [x20], #1\0Aldr x9, [x23, w9, uxtw #3]\0Abr x9", "{x0},{x1},~{memory}"(i64 %v29, i64 %v30) #6, !dbg !695
  unreachable, !dbg !695

b12_ic_other_handler:                             ; preds = %b10_guard_ok
  %pgocount15 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field, i64 16), align 8, !dbg !696
  %6 = add i64 %pgocount15, 1, !dbg !696
  store i64 %6, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field, i64 16), align 8, !dbg !696
  %lowered41 = getelementptr i8, ptr %v17, i64 32, !dbg !696
  %v26 = load i16, ptr %lowered41, align 1, !dbg !696
  %v27 = icmp eq i16 %v21, %v26, !dbg !696
  br i1 %v27, label %b13_guard_ok, label %b9_ic_secondary, !dbg !696

b13_guard_ok:                                     ; preds = %b12_ic_other_handler
  %pgocount16 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field, i64 128), align 8, !dbg !697
  %7 = add i64 %pgocount16, 1, !dbg !697
  store i64 %7, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field, i64 128), align 8, !dbg !697
  %lowered42 = ptrtoint ptr %v18 to i64, !dbg !697
  %lowered43 = zext i32 %v0 to i64, !dbg !697
  %lowered44 = getelementptr i8, ptr %vmsp, i64 -16, !dbg !697
  %lowered45 = getelementptr i8, ptr %vmsp, i64 -8, !dbg !697
  store i64 %entry_payload, ptr %lowered44, align 8, !dbg !697
  store i64 -1, ptr %lowered45, align 8, !dbg !697
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_cached_get_field_4__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_cached_get_field_4__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_cached_get_field_4__${:uid}\0A_qjs_bc_exit_qjs_bc_cached_get_field_4__${:uid}:\0Ab _qjs_bc_resume_native_property_ic_get_field", "{x0},{x1},~{memory}"(i64 %lowered42, i64 %lowered43) #6, !dbg !697
  unreachable, !dbg !697

b14_ic_polymorphic:                               ; preds = %b9_ic_secondary
  %lowered46 = getelementptr i8, ptr %v17, i64 48, !dbg !698
  %v37 = load ptr, ptr %lowered46, align 1, !dbg !698
  %lowered47 = getelementptr i8, ptr %v17, i64 11, !dbg !699
  %v38 = load i8, ptr %lowered47, align 1, !dbg !699
  %v413 = icmp ugt i8 %v38, 1, !dbg !700
  br i1 %v413, label %b17_ic_poly_candidate.preheader, label %b4_ic_record_miss, !dbg !700

b17_ic_poly_candidate.preheader:                  ; preds = %b14_ic_polymorphic
  %v39 = zext i8 %v38 to i64, !dbg !699
  %lowered50 = getelementptr i8, ptr %v2, i64 18
  %8 = add nsw i64 %v39, -1, !dbg !688
  br label %b17_ic_poly_candidate, !dbg !688

b16_ic_poly_loop.b16_ic_poly_loop.b4_ic_record_miss_crit_edge_crit_edge: ; preds = %b18_ic_poly_next
  %pgocount.promoted26 = load i64, ptr @__profc_qjs_bc_cached_get_field, align 8, !dbg !700
  %9 = add i64 %pgocount.promoted26, %8, !dbg !700
  store i64 %9, ptr @__profc_qjs_bc_cached_get_field, align 8, !dbg !700
  %pgocount.promoted31 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field, i64 8), align 8, !dbg !700
  %10 = add i64 %pgocount.promoted31, %pgocount2227, !dbg !700
  store i64 %10, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field, i64 8), align 8, !dbg !700
  br label %b4_ic_record_miss, !dbg !700

b17_ic_poly_candidate:                            ; preds = %b17_ic_poly_candidate.preheader, %b18_ic_poly_next
  %pgocount2228 = phi i64 [ %pgocount2227, %b18_ic_poly_next ], [ 0, %b17_ic_poly_candidate.preheader ]
  %pgocount1824 = phi i64 [ %11, %b18_ic_poly_next ], [ 0, %b17_ic_poly_candidate.preheader ]
  %v404 = phi i64 [ %v56, %b18_ic_poly_next ], [ 1, %b17_ic_poly_candidate.preheader ]
  %lowered48 = shl nuw nsw i64 %v404, 5, !dbg !701
  %v42 = getelementptr i8, ptr %v37, i64 %lowered48, !dbg !701
  %v43 = load i64, ptr %v42, align 1, !dbg !688
  %v44 = icmp eq i64 %v4, %v43, !dbg !688
  br i1 %v44, label %b19_guard_ok, label %b18_ic_poly_next, !dbg !688

b18_ic_poly_next:                                 ; preds = %b21_ic_other_handler, %b17_ic_poly_candidate
  %pgocount2227 = phi i64 [ %17, %b21_ic_other_handler ], [ %pgocount2228, %b17_ic_poly_candidate ]
  %11 = add nuw nsw i64 %pgocount1824, 1, !dbg !702
  %v56 = add nuw nsw i64 %v404, 1, !dbg !702
  %exitcond.not = icmp eq i64 %11, %8, !dbg !700
  br i1 %exitcond.not, label %b16_ic_poly_loop.b16_ic_poly_loop.b4_ic_record_miss_crit_edge_crit_edge, label %b17_ic_poly_candidate, !dbg !700

b19_guard_ok:                                     ; preds = %b17_ic_poly_candidate
  %v45 = load i16, ptr %lowered50, align 1, !dbg !691
  %v46 = zext i16 %v45 to i32, !dbg !692
  %lowered51 = getelementptr i8, ptr %v42, i64 20, !dbg !693
  %v48 = load i32, ptr %lowered51, align 1, !dbg !693
  %v49 = icmp eq i32 %v48, %v46, !dbg !693
  br i1 %v49, label %b20_ic_direct_slot, label %b21_ic_other_handler, !dbg !693

b20_ic_direct_slot:                               ; preds = %b19_guard_ok
  %pgocount.promoted = load i64, ptr @__profc_qjs_bc_cached_get_field, align 8, !dbg !694
  %12 = add i64 %pgocount.promoted, %pgocount1824, !dbg !694
  store i64 %12, ptr @__profc_qjs_bc_cached_get_field, align 8, !dbg !694
  %pgocount.promoted29 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field, i64 8), align 8, !dbg !694
  %13 = add i64 %pgocount.promoted29, %pgocount2228, !dbg !694
  store i64 %13, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field, i64 8), align 8, !dbg !694
  %pgocount19 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field, i64 144), align 8, !dbg !694
  %14 = add i64 %pgocount19, 1, !dbg !694
  store i64 %14, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field, i64 144), align 8, !dbg !694
  %lowered52 = getelementptr i8, ptr %v2, i64 32, !dbg !694
  %lowered53 = load ptr, ptr %lowered52, align 8, !dbg !694
  %lowered54 = getelementptr i8, ptr %v42, i64 12, !dbg !694
  %lowered55 = load i32, ptr %lowered54, align 4, !dbg !694
  %lowered56 = zext i32 %lowered55 to i64, !dbg !694
  %lowered57 = shl nuw nsw i64 %lowered56, 4, !dbg !694
  %v52 = getelementptr i8, ptr %lowered53, i64 %lowered57, !dbg !694
  %v53 = load i64, ptr %v52, align 1, !dbg !695
  %lowered58 = getelementptr i8, ptr %v52, i64 8, !dbg !695
  %v54 = load i64, ptr %lowered58, align 1, !dbg !695
  %lowered59 = icmp slt i64 %v54, 0, !dbg !695
  br i1 %lowered59, label %retain_ref_55, label %release_5, !dbg !695

retain_ref_55:                                    ; preds = %b20_ic_direct_slot
  %pgocount20 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field, i64 24), align 8, !dbg !695
  %15 = add i64 %pgocount20, 1, !dbg !695
  store i64 %15, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field, i64 24), align 8, !dbg !695
  %lowered60 = inttoptr i64 %v53 to ptr, !dbg !695
  %lowered61 = getelementptr i8, ptr %lowered60, i64 -4, !dbg !695
  %lowered62 = load i32, ptr %lowered61, align 1, !dbg !695
  %lowered63 = add i32 %lowered62, 1, !dbg !695
  store i32 %lowered63, ptr %lowered61, align 1, !dbg !695
  br label %release_5, !dbg !695

release_5:                                        ; preds = %b20_ic_direct_slot, %retain_ref_55
  %lowered68 = getelementptr i8, ptr %v2, i64 -4, !dbg !695
  %lowered69 = load i32, ptr %lowered68, align 1, !dbg !695
  %lowered70 = add i32 %lowered69, -1, !dbg !695
  store i32 %lowered70, ptr %lowered68, align 1, !dbg !695
  %lowered71 = icmp slt i32 %lowered70, 1, !dbg !695
  br i1 %lowered71, label %destroy_5, label %commit_5, !dbg !695

destroy_5:                                        ; preds = %release_5
  %pgocount21 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field, i64 32), align 8, !dbg !695
  %16 = add i64 %pgocount21, 1, !dbg !695
  store i64 %16, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field, i64 32), align 8, !dbg !695
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_cached_get_field_5__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_cached_get_field_5__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_cached_get_field_5__${:uid}\0A_qjs_bc_exit_qjs_bc_cached_get_field_5__${:uid}:\0Ab _qjs_bc_destroy_cached_get_field", "{x0},{x1},{x4},{x5},~{memory}"(i64 %v53, i64 %v54, i64 %entry_payload, i64 -1) #6, !dbg !695
  unreachable, !dbg !695

commit_5:                                         ; preds = %release_5
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_cached_get_field_6__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_cached_get_field_6__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_cached_get_field_6__${:uid}\0A_qjs_bc_exit_qjs_bc_cached_get_field_6__${:uid}:\0Aldrb w9, [x20], #1\0Aldr x9, [x23, w9, uxtw #3]\0Abr x9", "{x0},{x1},~{memory}"(i64 %v53, i64 %v54) #6, !dbg !695
  unreachable, !dbg !695

b21_ic_other_handler:                             ; preds = %b19_guard_ok
  %17 = add i64 %pgocount2228, 1, !dbg !696
  %lowered72 = getelementptr i8, ptr %v42, i64 16, !dbg !696
  %v50 = load i16, ptr %lowered72, align 1, !dbg !696
  %v51 = icmp eq i16 %v45, %v50, !dbg !696
  br i1 %v51, label %b22_guard_ok, label %b18_ic_poly_next, !dbg !696

b22_guard_ok:                                     ; preds = %b21_ic_other_handler
  %pgocount.promoted25 = load i64, ptr @__profc_qjs_bc_cached_get_field, align 8, !dbg !697
  %18 = add i64 %pgocount.promoted25, %pgocount1824, !dbg !697
  store i64 %18, ptr @__profc_qjs_bc_cached_get_field, align 8, !dbg !697
  %pgocount.promoted30 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field, i64 8), align 8, !dbg !697
  %19 = add i64 %pgocount.promoted30, %17, !dbg !697
  store i64 %19, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field, i64 8), align 8, !dbg !697
  %pgocount23 = load i64, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field, i64 152), align 8, !dbg !697
  %20 = add i64 %pgocount23, 1, !dbg !697
  store i64 %20, ptr getelementptr inbounds nuw (i8, ptr @__profc_qjs_bc_cached_get_field, i64 152), align 8, !dbg !697
  %lowered73 = ptrtoint ptr %v42 to i64, !dbg !697
  %lowered74 = zext i32 %v0 to i64, !dbg !697
  %lowered75 = getelementptr i8, ptr %vmsp, i64 -16, !dbg !697
  %lowered76 = getelementptr i8, ptr %vmsp, i64 -8, !dbg !697
  store i64 %entry_payload, ptr %lowered75, align 8, !dbg !697
  store i64 -1, ptr %lowered76, align 8, !dbg !697
  tail call void asm sideeffect ".globl _qjs_bc_exit_qjs_bc_cached_get_field_7__${:uid}\0A.private_extern _qjs_bc_exit_qjs_bc_cached_get_field_7__${:uid}\0A.alt_entry _qjs_bc_exit_qjs_bc_cached_get_field_7__${:uid}\0A_qjs_bc_exit_qjs_bc_cached_get_field_7__${:uid}:\0Ab _qjs_bc_resume_native_property_ic_get_field", "{x0},{x1},~{memory}"(i64 %lowered73, i64 %lowered74) #6, !dbg !697
  unreachable, !dbg !697
}
