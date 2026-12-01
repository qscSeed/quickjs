# Canonical feedback at the constant-pool prefix

This stage extends `8d29660`. The accepted original performance baseline remains
`68a1166`; a shorter access sequence does not establish performance acceptance.

## Addressing and lifetime

The pinned V8 reference (`cb2460b3b87a93d51cdc81e55e1cc3945873f07e`) reads
`Register::feedback_vector()` in interpreter-assembler.cc:822. The corresponding
QuickJS activation already keeps its bytecode constant-pool base in x27. This
stage puts the canonical lazy feedback word immediately before that pool:

```text
function bytecode header | feedback pointer (8 bytes) | constants | variable/closure descriptors | executable bytes
                                                       ^ x27
                            ^ x27 - 8
```

This is bytecode-owned heap metadata, shared by closures using the same bytecode.
There is no copied per-activation pointer to synchronize after lazy allocation,
recursive calls or C re-entry. Native frame sizes, registers and call-entry
instructions are unchanged. No new C call is added to a hit.

The old feedback word is removed from the fixed bytecode header. Its replacement
is `JSFunctionCpoolHeader`, allocated even when the constant count is zero.
Compiler and reader always initialize `b->cpool`; the prefix is zeroed by the
existing allocation. All C users read/write the canonical word through
`js_ic_feedback` / `js_ic_feedback_set`.

| LP64 header form | Old fixed header | New fixed header | Prefix | Constant-pool offset from b |
|---|---:|---:|---:|---:|
| Debug | 136 | 128 | 8 | 136, unchanged |
| Stripped | 104 | 96 | 8 | 104, unchanged |

Total allocation and every prior nonempty constant-pool address are preserved.
The memory reporter accounts for the prefix as part of the original function
allocation, without inventing an additional allocation. The serialized layout
and version remain V6; neither live feedback nor process pointers are written.
ROM instruction bytes remain readonly, while their prefix is allocated in the
normal writable function metadata. A deserialized function starts cold.

## Generated code and permissions

The typed `frame_feedback` operation remains independent of physical layout.
Only its backend addressing changes. A register snapshot plus ordinary LLVM
GEP/load lowers to `ldur x11, [x27, #-8]` in the cached named-load handler. The
parent first loads state.b, then b.feedback. The current emitted named-load and
named-store functions each contain one fewer instruction (213 vs 214 and
381 vs 382 in the inspected cached images).

The auditor grants property probes exactly one readonly eight-byte word before
x27. It does not grant general negative constant-pool access. Mutation tests
change real machine instructions to an adjacent read, a narrow read, a store
and a base writeback; each is rejected. Forged offset, width and writable manifest
permissions are rejected too. Existing slot-index bounds, layout/class/kind/key,
weak validity and owner verification remain in force.

Selected full call2/return/frame-return/argument/closure-load functions have the
same normalized instruction sequences and local branch targets in parent and
current images. External relocation identities are independently audited.
This shows no instructions were added to those kernels; it does not identify
all data, frontend or branch-prediction effects on end-to-end micro timings.
No padding, function order file or manual code-address tuning is used.

## Correctness

The new fixture passes 1,531 checks in each of ordinary, cached and C modes:

- Empty/nonempty pools, debug/stripped compiler output and readers, fixed prior
  allocation offsets and memory-accounting expectations.
- Byte-for-byte cold/warm serialization equality and fresh vectors after read.
- Actual `mprotect(PROT_READ)` ROM input in all four header/constant combinations.
  Predefined parameter/property/filename atoms deliberately prevent atom
  relocation from silently turning the ROM check into an ordinary copying read.
- Every truncated prefix of each serialized fixture is rejected, including
  cleanup after partial bytecode/constant allocation, with unchanged live
  bytecode-function counts and memory usage after GC.
- Lazy and disabled vectors, shared closures surviving another closure's death,
  JS-to-JS returns and C-to-JS re-entry. The latter alternates reads of x/y on
  the same object layout, so a stale x27 could otherwise return the wrong slot.

Both native ASan fixtures pass with default and disabled quarantine. Generated
handler code itself is not ASan-instrumented; protected ROM pages and instruction
mutation/audits provide separate checks. All 198 generator tests pass, including
Mach-O/ELF and standard-profile instrumentation. Real profile generation, merge
and use executes the fresh named/keyed/property-owner workload successfully.

Both native modes also pass 27,092 raw-bytecode checks. That older fixture used
pre-V6 property operands; its synthetic programs now include feedback indexes
and a real constant-pool prefix. Only referenced constants are borrowed into
its local backing area, and temporary feedback is freed before that area dies.
Existing result, PC, stack, getter, refcount and finalization assertions remain.

Other native checks pass: 2,966 keyed, 132 feedback, 53,488 encoding/reader,
1,186 transitions, 577 shared-cache, 582 prototype, 235 getter and 421 ownership
checks, plus existing initial/named fixtures. All three full pinned test262 runs
keep exactly the upstream 19/52,644 failures, 47 exclusions and 903 skips. All
21 regenerated Octane bytecode files per ABI are byte-identical to preceding V6
inputs. No exclusion, GC threshold or JavaScript language configuration changes.

## Measurements

Three serial non-PGO/non-LTO micro rounds compare this addressing change against
`8d29660`. Each fresh runtime performs 100,000 warmup and 8,000,000 measured
iterations per workload; functions have distinct bytecode to keep mono/poly/mega
feedback states independent. Full iteration time includes calling and consuming
the result, not just one memory instruction. Positive elapsed changes regress.

| Workload | Ordinary elapsed | Cached elapsed |
|---|---:|---:|
| Monomorphic named | +4.36% | +5.17% |
| Four-layout named | +0.62% | +1.49% |
| Sixteen-layout named | -1.50% | +4.83% |
| Keyed atom | -4.87% | +0.10% |
| Prototype named | -0.57% | +4.68% |
| Empty-call control | +0.33% | +3.73% |
| Constant-return control | +0.27% | +6.68% |

These mixed changes are not discarded or claimed to be a universal micro gain.
Selected unchanged kernels and the shorter feedback sequence are evidence about
emitted work, not proof of the timing root cause. Integrated Octane ran three serial non-PGO/non-LTO rounds for original 68a1166,
parent 8d29660 and current, alternating/reversing order. No builds, profiles or
correctness jobs overlap timing. All 18 runs are valid, load 21 bytecodes and
zero source files, and keep the original checks/scoring. No sample is removed.

| ABI / image | Three official scores | Geometric mean |
|---|---|---:|
| Ordinary, original | 8242 / 8277 / 8258 | 8258.99 |
| Ordinary, parent | 8356 / 8286 / 8308 | 8316.62 |
| Ordinary, prefix | 8497 / 8444 / 8227 | 8388.52 |
| Cached, original | 9025 / 8819 / 8999 | 8947.20 |
| Cached, parent | 8820 / 8757 / 8801 | 8792.63 |
| Cached, prefix | 8852 / 8900 / 8894 | 8881.97 |

| Contrast | Ordinary total | Cached total | Ordinary throughput | Cached throughput |
|---|---:|---:|---:|---:|
| Parent to prefix | +0.86% | +1.02% | -0.002% | +1.68% |
| Original to prefix | +1.57% | -0.73% | +1.41% | -0.25% |

Throughput excludes the original two latency components; total uses the official
scores. Score CVs for original/parent/current are 0.21/0.43/1.71% ordinary and
1.25/0.37/0.29% cached. Median RSS bytes are 695910400/711196672/700776448 ordinary
and 692420608/703168512/704528384 cached.

| Component | Ordinary vs parent | Cached vs parent | Ordinary vs original | Cached vs original |
|---|---:|---:|---:|---:|
| Gameboy | +2.96% | +2.78% | -1.40% | -4.83% |
| RayTrace | +1.26% | +2.25% | +3.12% | -2.82% |
| Typescript | +1.51% | +1.54% | -2.28% | -5.77% |
| CodeLoad | -1.50% | +0.03% | -4.37% | -4.61% |
| RegExp | +0.49% | +2.45% | -0.87% | -0.39% |
| zlib | -0.93% | +0.16% | -0.01% | -2.27% |
| PdfJS | +1.04% | +0.97% | +0.06% | -1.81% |
| Crypto | -0.20% | +0.29% | -2.31% | -3.10% |

Ordinary current's third score is lower mainly because Richards is
2503/2489/1411; other major component scores remain near the first two runs.
The 1411 sample is retained. It substantially affects the all-sample ordinary
throughput comparison; neither removing it nor using the first two runs is an
acceptance metric. Ordinary CodeLoad regresses against the parent in all three
rounds. Cached original-relative Gameboy, Typescript and CodeLoad deficits are
still material. None is declared noise or fixed by this shorter load sequence.

A separate **unscored** diagnostic runs exactly 32 Richards iterations without
warmup, loading the same 21 bytecodes. Four fresh processes per parent/current
and ordinary/cached combination record existing C miss/transition counters plus
initial-layout registry counts. Across its 16 processes, named-load misses are
exactly 5571; named-store misses range 4349–4352, transition hits 8264–8267,
and shape counters 60825–60827. No large cold-miss explosion is observed in this
controlled diagnostic. It does not reproduce or retroactively explain the
scored outlier, and says nothing conclusive about hot probe distribution or CPU
scheduling. Its modified framework settings and instrumented binaries are kept
separate and never contribute scores to the release comparison.

The addressing change is retained as an intermediate implementation checkpoint,
**not final performance acceptance**. Keep 68a1166 accepted. Further own-hit
probe work and CodeLoad investigation remain. Raw evidence is in
[evidence/cpool-feedback](evidence/cpool-feedback).
