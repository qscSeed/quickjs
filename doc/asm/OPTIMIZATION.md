# ARM64 optimization stages

Historical staged experiments: the later [cached-consumer optimization](CACHE_CONSUMERS.md)
supersedes the earlier cache opt-in/default recommendation and performance status.


Initial checkpoint: `722b69f`. All stages preserve the bytecode format and
use the same 21 offline Octane files and pristine Bellard C baseline.

## Stage 1: original property and dense-array fast paths

Assembly now performs shape-hash lookup and ordinary prototype traversal for
`get_field`, `get_field2` and `get_length`, and direct own-data-property stores
for `put_field`. Accessors, exotic objects and other misses use the existing
C runtime. Dense-array integer reads and existing-element stores are native,
as is in-capacity append with the original extensibility/prototype/length
guards. Reference-counted releases still enter C in this stage.

Private offsets have C static assertions; a startup constructor validates
bitfield encodings independently of NDEBUG (the successful checks fold away).

Validation: 57 new guard/ownership checks agree with pristine C; 10 upstream
suites, 161 raw checks and 34 interrupt/reentry checks pass. ASan/UBSan reports
no diagnostics, with leak detection disabled. The existing async-close
integration failure remains identical to the pristine C baseline. Object
auditing passes and the source still cross-assembles for AArch64 Linux ELF.

One complete paired Octane run passes: pristine C 7310, stage-1 ASM 6460
(ASM/C 0.884x). The initial five-round ratio was 0.847x. This single pair is
only a directional checkpoint, not a stable performance claim; final changes
will receive a multi-round comparison. Compact evidence is in
[benchmarks/optimization-stage1](benchmarks/optimization-stage1/comparison.md).

## Stage 2: native reference releases and closure slots

All assembly release sites now inline the tag check and reference-count
decrement, calling `js_asm_destroy_value` only after the count reaches zero.
That stub invokes `__JS_FreeValue` without decrementing a second time. Argument
ranges are released in a native left-to-right loop; cursor/count are saved only
when an actual destructor is called. Simple closure-slot lookups use checked
state/JSVarRef offsets and cover both attached and detached references. The
old free-value/free-range/closure-slot helper calls are absent from the object.

Added 169 C-level ownership checks: replacement is published before finalizing
the old value; alias assignment and getter results retain ownership; 48
argument destructors run once; attached/detached closures and TDZ work. C and
ASM agree. Finalizers only inspect C memory and never execute JavaScript.
The 57 guard checks, upstream/raw/interrupt suites and ASan/UBSan runs pass;
object audit and Linux cross-assembly pass. The known baseline async-close
failure is unchanged.

One complete paired bytecode run passes: C 7394, ASM 6555 (0.887x). This remains
a directional single-pair checkpoint. Removing C calls alone has not erased
the performance gap; the next stage addresses redundant memory traffic and
instruction selection. Evidence: [stage 2](benchmarks/optimization-stage2/comparison.md).

## Stage 3: addressing, synchronization and cold-only spills

Fixed local/argument slots use direct offsets; closure loads no longer copy a
helper-style return register. Releases publish PC/SP only before actual C
destruction. Property/iterator getter results remain in x0/x1 through ordinary
releases and spill only when destruction needs C. Dispatch uses absolute
handler pointers, matching the original C VM's load-opcode/load-target/branch
sequence; loader-relocated data resides in Mach-O DATA_CONST / ELF data.rel.ro.

The upstream/57 guard/161 raw/34 interrupt suites pass. Ownership checks were
extended to 174, including a dense-array getter whose temporary receiver is
destroyed while the returned object must remain live, and a missing-property
undefined result. The C control and ASM sanitizer builds agree. ASan/UBSan
reports no diagnostics; object auditing and Linux cross-assembly pass.

The final three-round comparison below measures this checkpoint against
pristine C and separately evaluates the opt-in one-value cache. Stage-1/2
single-pair results are not used to select cache behavior.

## Stage 4: opt-in one-value cache experiment

Commit `53cd878` adds `CONFIG_ASM_TOS_CACHE` (off by default), keeping one
owned top in x0/x1 and selecting a second table in x24. Constant/local/argument
loads, duplication and integer arithmetic can produce cached values. Selected
numeric arithmetic/comparisons, integer bit operations, primitive branches
and local/argument stores consume them. All other instructions materialize the
slot before their existing native handler. Guard failures preserve inputs.
C boundaries and suspension always have an ordinary materialized stack.
Trace builds disable caching.

The prototype passes all 10 upstream suites, 57 property guards, 161 raw and
34 interrupt/reentry checks. Ownership checks now total 178, including local
replacement of the last reference with a cached integer. The 1,738 numerical
and transition checks include a fixed signature from pristine C, so errors
shared by two assembly expressions are detected. Sanitizer builds pass the
same suites (handwritten assembly memory accesses are not instrumented).
The known baseline async-close failure is unchanged. Both Mach-O object audit
and Linux ELF cross-assembly pass.

The final experiment uses three serial rounds with rotated C/ASM/TOS order,
the same 21 bytecode files, and the pristine C binary reused from the original
five-round comparison. The non-cached ASM binary is the frozen `f77b498`
checkpoint; the TOS binary is the normal release build of `53cd878`.

## Final bytecode measurements

All nine runs passed all 18 score entries (17 component scores plus total),
with `bytecode_files_loaded=21 source_files_loaded=0`. Intrinsic Octane
`eval`/`new Function` remains enabled. Apple M5, Darwin arm64, Clang 21, `-O2`,
no trace/sanitizer/LTO, 8 MiB stack. The machine was on battery (45% to 40%);
`pmset` reported no thermal/performance warnings at either endpoint.

| Backend | Total score median | Three scores | CV | Relative to pristine C |
| --- | ---: | --- | ---: | ---: |
| Pristine C | 7382 | 7439, 7156, 7382 | 2.04% | 1.000x |
| Optimized ASM | 6738 | 6816, 6738, 6736 | 0.67% | 0.913x (-8.7%) |
| ASM with one-value cache | 7011 | 7011, 7091, 6708 | 2.91% | 0.950x (-5.0%) |

The initial five-round ASM/C ratio was 0.847x (-15.3%). The new result narrows
the gap, but these are separate sessions, not a controlled attribution of
speedup to each edit. Common property accesses, non-final releases and closure
slot loads no longer require C; remaining cost cannot all be attributed to
C calls without a new profile or controlled ablation.

The cache's median score is 4.1% above optimized ASM. Component medians show
zlib +20.6%, Gameboy +8.6%, PdfJS +6.6%, but SplayLatency -8.1% and RegExp
-0.4%. Its third total score is slightly below non-cached ASM, and its variation
is larger. Three rounds do not establish a reliable confidence interval or a
uniform gain. **Keep the cache experimental and off by default.** Investigate
spill frequency, branch/layout cost and latency variation before expanding it.
The numerical and ownership results support further experimentation, not a
claim of production readiness or complete opcode-path coverage.

Median wall times are C 63.50 s, ASM 68.04 s and cache 62.27 s. Octane's
geometric score weights components differently from process wall time, so the
cache's lower wall time does not imply a higher total score than C.

The final ordinary assembly build was restored. Its 24,856-byte text section
matches the pre-cache `f77b498` object byte-for-byte, confirming the optional
cache leaves the disabled assembly instruction stream unchanged. All directed
checks and the 10 upstream suites pass again.

Compact evidence: [comparison](benchmarks/optimized-final/comparison.md),
[all runs](benchmarks/optimized-final/runs.json),
[build/backend identities](benchmarks/optimized-final/baseline.json),
[validation](benchmarks/optimized-final/validation/checks.json).
Binaries and shared bytecode remain outside Git in
`../quickjs-ic-bench/arm64-optimized-bytecode-20261108`.

Reproduce from that artifact directory using a fresh copy without result files:

```sh
python3 tools/bench-octane-bytecode.py NEW_ARTIFACT_DIR --rounds 3 --tos
```

The directory must contain the frozen `bin/octane-c`, `bin/octane-asm`,
`bin/octane-tos`, `manifest.json`, shared `bytecode`, empty `runtime`, and `logs`.
Existing `runs.json` is never overwritten. Ordinary two-backend usage remains
compatible when `--tos` is omitted.

## Follow-up hotspot diagnosis

A later [Richards / Typescript investigation](RICHARDS_TYPESCRIPT.md) identifies
ordinary conditional-handler code generation as a major remaining regression.
A diagnostic-only direct-branch variant improves isolated throughput by about
15% in both workloads. This does not change the production engine or replace
the full-suite measurements above.

## Adopt direct conditional branches

The four ordinary conditional opcodes now use the validated direct-branch
implementation from the hotspot investigation. Both directions retain
interrupt polling and the original borrowed-value conversion/release path.
This removes redundant boolean normalization and makes a new profile baseline
with stack caching disabled. Native and sanitizer upstream/directed checks
pass; Mach-O auditing and Linux cross-assembly pass.

## Profile-guided comparison and binding fast paths

After adopting direct branches, new per-workload samples still show Richards'
loose equality and initialized binding metadata as hotspots. Object/null/
undefined equality now follows the original C fast cases, including HTMLDDA.
Boolean results remain in x11, preserving x10/x11 only across actual C
destruction. Initialized `get_var`/`get_var_undef` load cells directly; metadata
resolution remains for uninitialized cells. Object receivers bypass the
strict-this query in both modes, while primitive boxing/strict behavior stays.

The new equality matrix (3,153 checks) and binding/receiver checks (45) agree
with pristine C. Ownership checks now total 223, including finalizers that
legally clobber x10/x11, object comparisons that destroy both temporaries,
and HTMLDDA comparisons. Normal, cache-enabled and sanitizer checks pass.
Early three-round diagnostics show comparison changes +4.0% Richards / +0.6%
Typescript, then binding/receiver changes +1.2% / approximately unchanged.
These are fixed-work results; final profiles and complete-suite measurements
are recorded separately.

Final reprofiled results and all controlled measurements are in
[REPROFILE_OPTIMIZATION.md](REPROFILE_OPTIMIZATION.md). The complete bytecode
suite improves 10.2% over frozen pre-branch ASM in the same three-round
experiment, while a stable win over C is not established.
