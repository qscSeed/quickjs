# Richards / Typescript regression diagnosis — 2026-11-08

This is the historical diagnostic checkpoint `ae577db`. The direct branches
and follow-up hot paths have since been adopted; current measurements are in
[REPROFILE_OPTIMIZATION.md](REPROFILE_OPTIMIZATION.md).

The strongest controlled result is a problem in the ordinary conditional
branch handlers. Rewriting only `if_true`, `if_false`, `if_true8`, and
`if_false8` to use direct conditional branches improves isolated Richards
throughput by **14.9%** and Typescript by **15.3%**, with stack caching disabled.
This explains a substantial part of both regressions. Extra C helpers exist,
but removing a few of them did not reproduce an improvement of this size.

The production engine is unchanged. All experimental assembly changes are
in isolated archives outside the checkout. The experiments are not a new
complete Octane score run.

## Five-round confirmation

Same unmodified serialized workload functions as the full-suite experiment;
pristine Bellard C, no IC; frozen optimized ASM archive from `f77b498`.
`tools/octane-focus.c` loads only `base.js` + `richards.js`, or `base.js` +
the three Typescript files, via `JS_ReadObject` / `JS_EvalFunction`. It calls
`runRichards` / `runTypescript` through `JS_Call`, never evaluates JS source,
and retains the workloads' original queue/count and compiler checksum checks.

Per fresh process: Richards 30 warmup + 1,000 measured invocations; Typescript
1 warmup + 2 measured invocations. Loading, warmup and context destruction are
outside the timer. Five rounds rotate C/ASM/branch order; no sampling, tracing,
sanitizers or other engine compilation during timing. `-O2`, Apple M5,
Darwin arm64, 8 MiB JS stack. This confirmation phase stayed on AC power
(25% to 26% charge), with no thermal/performance warnings at either endpoint.
Earlier exploratory phases ran at different power states; their absolute
timings are not compared across phases. Exactly 2 / 4 bytecode files are loaded, and
source-file loads are zero.

| Workload / backend | Median time per invocation | Throughput relative to C | CV |
| --- | ---: | ---: | ---: |
| Richards, pristine C | 1.636 ms | 1.000x | 0.71% |
| Richards, current ASM | 2.115 ms | 0.773x (-22.7%) | 1.42% |
| Richards, branch experiment | 1.842 ms | 0.888x (-11.2%) | 0.49% |
| Typescript, pristine C | 798.014 ms | 1.000x | 4.42% |
| Typescript, current ASM | 969.643 ms | 0.823x (-17.7%) | 0.46% |
| Typescript, branch experiment | 840.854 ms | 0.949x (-5.1%) | 0.48% |

The official full-suite score gaps were -22.8% / -18.3%; the independent fixed
work reproduces very similar throughput gaps. The table above is diagnostic
throughput, **not official Octane scores**. Typescript C has one slower sample
(877 ms versus roughly 794–799 ms), preserved in the raw data. No confidence
interval is inferred from five processes.

## Confirmed conditional-handler difference

The current primitive fast path first normalizes the condition to a boolean,
then compares that boolean again and uses `csel` to select a displacement:

```asm
cmp   w10, #0
cset  w10, eq                 // if_false
ldrsb x9, [x20]
mov   x11, #1
cmp   w10, #0
csel  x9, x9, x11, ne
add   x20, x20, x9
// poll interrupt, fetch opcode at x20, load target, indirect branch
```

The C compiler uses a conditional branch. The experimental ordinary handler
also uses a direct branch, retaining the original conversion/release path
for non-primitive values and polling on both taken and untaken branches:

```asm
ldrsb x9, [x20]
cbnz  w10, not_taken          // if_false
add   x20, x20, x9
b     done
not_taken:
add   x20, x20, #1
done:
// same interrupt poll and ordinary dispatch
```

In the current sequence, the next opcode address depends on condition
materialization, `cmp/cset/cmp/csel`, and the final add. A predicted conditional
branch allows the processor to speculate along the chosen path before the
condition finishes. The replacement also removes redundant normalization and
moves cold code out of the normal path. The controlled A/B establishes the
cost of **this handler implementation as a group**; hardware counters and
further ablations would be needed to separate dependency stalls, instruction
count, branch prediction and code layout. No branch-miss or cache-miss rates
were measured.

Dynamic counts per invocation after warmup:

| Count | Richards | Typescript |
| --- | ---: | ---: |
| Executed bytecodes | 960,602 | 305,648,993 |
| Four conditional opcodes | 71,172 (7.4%) | about 25.7 million (8.4%) |
| JS bytecode-frame entries | 40,487 | 10,775,512 |
| Average bytecodes per entered frame | 23.7 | 28.4 |

Thus this is a frequently repeated dispatch dependency, not a rare C slow path.

## Sampling and remaining costs

Separate 12-second, 1 ms sampling windows start after warmup and repeat just
one workload. They are intentionally terminated and excluded from timing.
The main-thread sample totals are Richards C/ASM 9,950/9,778 and Typescript
C/ASM 9,915/9,478. Self samples below are fractions of the ASM main-thread
samples, not fractions of the performance gap:

| ASM self-sample location | Richards | Typescript |
| --- | ---: | ---: |
| Native get_field + get_field2 | 28.3% | 19.4% |
| JS_CallInternal, excluding its callees | 19.7% | 11.1% |
| C lines initializing JSAsmState (subset of preceding row) | 3.7% | 2.4% |
| js_asm_run entry/cold continuation region | 2.9% | 2.1% |
| Shared ASM exit epilogue | 1.4% | 1.1% |
| js_eq_slow | 5.5% | 0.5% |
| js_asm_binding_info | 2.4% | below 1% |
| Method-call C stub | 1.2% | 1.3% |

The C VM executes its handlers inside `JS_CallInternal`; the ASM VM does not.
Its self share cannot be compared directly with the C function's 98.6% /
65.2% shares to assign an overhead percentage.

Collapsed ASM symbols are resolved through sampled PCs and binary symbols.
The shared exit after the last opcode is explicitly separated from
`using_check`; otherwise the report would falsely imply a using opcode in
Richards. The summary parser checks self-sample totals against the main
thread total and the sampler's own collapsed summary.

### Richards: extra comparisons and global metadata, but no generic getters

Per invocation, counters observe:

- 156,220 `get_field` and 45,651 `get_field2`, **zero** generic getter helper
  calls. Current ordinary property reads already stay in assembly.
- 41,315 `get_var` operations call `js_asm_binding_info`, even for initialized
  bindings. The earlier closure optimization covered `get_var_ref*`, not this
  global-binding metadata path.
- 40,486 `push_this` operations query strict mode through a four-instruction
  C helper. It is small, but its ABI boundary and state stores are unnecessary.
- 33,247 `eq`/`neq` helper calls; the original C handler directly handles
  object/null/undefined comparisons. Richards uses loose equality, not strict
  equality: **zero `strict_eq`, `strict_neq`, or division opcodes** execute.

The last fact corrects the earlier generic suggestion that strict equality
or integer division might explain Richards. They do not explain this workload.

Native property lookup remains a large hotspot. Disassembly confirms the C
compiler loads property flags and atom together with `ldp`, whereas current
assembly loads them separately and uses an extra address calculation. This
is a real code-generation difference, but its isolated experiment below
shows it is much smaller than the conditional-handler change.

### Typescript: same branch issue, plus more runtime services

The compiler workload makes about 10.8 million bytecode-frame entries per
invocation, averaging only 28 bytecodes per frame. Approximate helper counts:
8.77 million strict-this queries, 1.32 million binding metadata lookups,
1.75 million loose-equality slow paths, 0.51 million strict comparisons and
2.00 million truth conversions. There are also 4.51 million generic getter
and 3.20 million setter calls, covering complex/primitive cases after guards.
A generic call count by itself does not establish an unnecessary operation:
the original C VM also invokes runtime APIs on such cases.

GC scan/mark self shares are about 10.9% in C and 8.2% in ASM for these windows.
This does not support increased GC as the dominant explanation. Sampling
fractions are affected by the slower VM and which GC phases fall in a window;
they do not prove equal GC time per invocation.

There are no division opcodes in the counted Typescript invocation either.

## Smaller controlled experiments and an important counterexample

All following numbers are median throughput changes against contemporaneous
ASM controls. Small results are exploratory, overlap observed variation and
must not be added together or treated as guaranteed speedups:

| Isolated change | Richards | Typescript |
| --- | ---: | ---: |
| Initialized global-binding fast read + direct strict-this metadata | -3.0% | -0.1% |
| Object/null/undefined equality fast cases | +0.6% | -1.2% |
| Both preceding changes | +3.7% | +2.5% |
| Pair-load shape entry and reduce property-base addressing | +1.3% | +0.3% |
| Direct conditional handlers, five-round confirmation | **+14.9%** | **+15.3%** |

A synthetic bytecode-only control runs 10,000 loop iterations, either adding
literal 1 or calling a tiny function returning 1. This is explicitly not
Richards. The inlined loop takes C 38.0 microseconds versus ASM 89.8
microseconds per outer invocation. Adding the call costs about 7.4 ns per
inner iteration in C and 5.0 ns in ASM in this particular microbenchmark.
These differences include opcode mix, stack handling and the call, not a pure
ABI cost. They refute attributing the whole gap to frame entry alone.

The branch experiment reduces the ASM inlined loop from roughly 90.0 to
41.7 microseconds in a separate paired run, with no inner function calls or
C helpers involved. This reinforces the handler-level finding.

The previous one-value cache experiment also uses different conditional
consumer handlers, already with direct branches. Its +4.1% total-score
observation therefore cannot be attributed exclusively to fewer stack loads.

## Validation and next action

The branch diagnostic passes the 10 upstream suites, 57 property checks,
1,738 numeric/transition checks, 161 raw bytecode checks, 178 ownership checks
and 34 interrupt/reentry checks. Interrupt polling and C conversion paths
remain. These are directed checks, not exhaustive production validation;
the new variant has not received a complete Octane score or sanitizer run.

First port and validate the conditional-handler change in the main engine,
then rerun the full bytecode suite. After that, resample Richards' remaining
gap; prioritize function-boundary/state duplication, global-binding metadata,
comparison fast paths and property instruction selection according to the
new profile. The present evidence does not assign the residual 11.2% / 5.1%
to exact causes.

Compact evidence: [five-round results](benchmarks/hotspots/branch-confirm-summary.json),
[all confirmation runs](benchmarks/hotspots/branch-confirm-runs.json),
[PC-resolved sampling](benchmarks/hotspots/profiles/flat-summary.json),
[dynamic counts](benchmarks/hotspots/profiles/counts-summary.json), and
[the isolated branch patch](benchmarks/hotspots/branch/changes.patch).
Raw sampling reports, frozen archives/binaries and workload bytecode remain
in `../quickjs-ic-bench/arm64-hotspots-20261108/`; metadata records their hashes.
The `source` directory is a disposable diagnostic copy, not production source.

Diagnostic patches use zero context; apply to an isolated `34bcc59` tree with
`git apply --unidiff-zero PATCH`. Keep each variant separate. The instrumentation
patch additionally expects the committed `tools/octane-focus.c` diagnostic loader.
