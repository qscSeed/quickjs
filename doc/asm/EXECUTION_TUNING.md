# Execution-only tuning, 2026-11-09

Historical checkpoint `c064083`: exceed pristine C, and at minimum exceed the earlier ASM.
The subsequent cached-consumer work is recorded in [CACHE_CONSUMERS.md](CACHE_CONSUMERS.md).
This checkpoint improves the current call implementation but does not yet
prove the full requested outcome. No GC policy, heap threshold, benchmark
source, bytecode format, warmup or stack-limit tuning is included.

The code change is limited to `quickjs-asm-calls.S.inc`:

- A C-style tag-first local cleanup loop avoids loading nonreference payloads
  and avoids the old release macro's extra taken jump on each iteration.
  Reference decrements, zero-count destruction and left-to-right ownership
  order are unchanged.
- Pair adjacent parent-SP/LR, caller-context/bytecode, argc/argv, frame/var_refs
  and argument-count/mode stores. Pair the realm/constant-pool load.
- Keep the child frame pointer in x15 across initialization rather than
  recomputing and storing it again. No C call occurs across that live range.
- Keep fixed instruction slots and a 192-byte cleanup region for the controls;
  packing and cleanup controls have identical following handler addresses.

Six initial candidates test cleanup, redundant kind checking, RET register,
combinations and layout-only padding. Four directed suites pass in each case.
RET x30 has no convincing screening advantage and is not selected. The
kind guard is retained pending stronger evidence. A second five-round cohort
compares entry packing and cleanup independently and together.

| Fixed-work median | Pristine C | Earlier ASM | Current before tuning | Cleanup + packing |
| --- | ---: | ---: | ---: | ---: |
| Richards | 1.662455 ms | 1.748324 ms | 1.822407 ms | 1.757465 ms |
| Typescript | 814.909500 ms | 842.796000 ms | 863.879500 ms | 838.139500 ms |

These screening points reduce current-version times by 3.56% / 2.98%. They
place Richards 0.52% slower and Typescript 0.55% faster than earlier ASM;
they do not establish a stable overall win. All runs use the same serialized
bytecode in fresh processes with serial rotated order, -O2, no IC or TOS cache.

Production instruction bytes match the measured combined candidate. Release
and ASan+UBSan C-core validation pass the ten upstream suites, four directed JS
suites, raw (161), ownership (223), interrupt (34) and ordinary-call (57) checks.
Ordinary JS C-helper fallbacks remain zero. TOS call checks pass; the ELF
assembly compiles and the 250-handler object check passes. The known original
for-await close-order failure remains recorded separately. Assembly memory
accesses are not sanitizer-instrumented; leak detection is off.

## Five-round complete Octane comparison

The unchanged full suite loads all 21 serialized `.qbc` inputs and zero source
scripts. Intrinsic eval/new Function remains unchanged. Each backend uses the
same 8 MiB stack limit and original warmup settings. All 15 fresh-process runs
pass correctness checks. A real-time/monotonic monitor detects wall-clock
steps over 100 ms and rejects those runs; no such run was excluded here.

| Median official total score, higher is better | C | Earlier ASM | Candidate |
| --- | ---: | ---: | ---: |
| Score (version 9) | 7100 | 7228 | 7180 |

Candidate/C is +1.13%, winning all five paired rounds. The exploratory
whole-round bootstrap ratio interval is 1.0113–1.0418. Candidate/earlier ASM
is -0.66%, winning only one pair; its interval is 0.9608–1.0175. This does not
satisfy the minimum earlier-ASM target and is not marked complete.

Compared with earlier ASM, the complete-suite screening identifies RayTrace
(-6.09%), RegExp (-4.84%), Splay (-4.30%) and SplayLatency (-12.13%) as remaining
losses. Typescript's suite median is -0.20% and Richards -1.67%. Those are score
changes, not elapsed-time changes; they must not be mixed with the fixed-work
table. Allocation-heavy workloads will be addressed through execution paths,
not by changing GC settings.

Next candidates to isolate after this cohort:

- Use the existing return-entry NOP to prepare the local-area pointer, allowing
  zero-capture frames to branch directly to the cleanup test and skip duplicate
  pointer setup/backward jump. This can be a two-word layout-matched control.
- Remove redundant bytecode loads in the C-to-ASM root prologue and pair realm
  and constant-pool reads; constructors/native callbacks enter through it.
- Reduce native-call and value-based helper FFI: the new call handler classifies
  native callees before sending them through generic JS_CallInternal again.
  Context-only helpers also reload context through state/bytecode despite x28
  already holding it. Any shortcuts must preserve polling, realm, frame and
  exception semantics. These are hypotheses, not measured contributions yet.

[Raw evidence](benchmarks/execution-tuning/) records screening and complete
runs, binary hashes, bytecode identity and validation. Large immutable binaries
remain in `quickjs-ic-bench/arm64-execution-tuning-20261109/`. Build/control
scripts start from source checkpoint `547e8f5`; candidate source is archived.
The baseline C archive is pristine and the earlier ASM is frozen from before
internal JS calls. Default C interpreter source remains unchanged.
