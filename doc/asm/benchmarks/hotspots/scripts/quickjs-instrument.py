from pathlib import Path
root=Path('/Users/wangyimin/workspace/meituan/quickjs-ic-bench/arm64-hotspots-20261108/source')
p=root/'quickjs-asm-aarch64.S';s=p.read_text().replace('.macro CALL_C target\n    bl _\\target', '''.set diag_next, 0
.macro CALL_C target
    .ifndef DIAG_ID_\\target
    .set DIAG_ID_\\target, diag_next
    .set diag_next, diag_next+1
    .endif
    adrp x16, _js_diag_helpers@PAGE
    add x16, x16, _js_diag_helpers@PAGEOFF
    ldr x17, [x16, #(DIAG_ID_\\target * 8)]
    add x17, x17, #1
    str x17, [x16, #(DIAG_ID_\\target * 8)]
    bl _\\target''');p.write_text(s)
p=root/'quickjs-asm-bridge.inc';s=p.read_text().replace('static uint64_t js_asm_counts[256];', '''static uint64_t js_asm_counts[256];
uint64_t js_diag_helpers[512], js_diag_frames;
void qjs_diag_reset(void) {
    memset(js_asm_counts, 0, sizeof(js_asm_counts));
    memset(js_diag_helpers, 0, sizeof(js_diag_helpers));
    js_diag_frames = 0;
}''').replace('    fclose(f);\n}\n#endif', '''    fprintf(f, "diag_frames %" PRIu64 "\\n", js_diag_frames);
    for (i=0;i<512;i++) if (js_diag_helpers[i])
        fprintf(f, "diag_helper %u %" PRIu64 "\\n", i, js_diag_helpers[i]);
    fclose(f);
}
#endif''',1);p.write_text(s)
p=root/'quickjs.c';s=p.read_text().replace('        JSAsmState state = {', '        js_diag_frames++;\n        JSAsmState state = {');p.write_text(s)
p=root/'tools/octane-focus.c';s=p.read_text().replace('static double monotonic_seconds', '''extern void qjs_diag_reset(void) __attribute__((weak_import));
static double monotonic_seconds''').replace('    double start = monotonic_seconds();', '    if (qjs_diag_reset) qjs_diag_reset();\n    double start = monotonic_seconds();');p.write_text(s)
