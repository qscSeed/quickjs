# Known-width feedback-index decoding (retained stage)

Candidate after `27a80ce`; retained runtime is `db57c0d`, and accepted original
performance baseline remains `68a1166`. This stage preserves the 64-byte
feedback layout, C core, handlers' typed interfaces and all cache guards.
The decoder stage is retained after the full comparison below. The complete
IC correctness/performance objective remains open.

## Actual compiler change

The PC decoder executes `ldr Windex, [x20], #4`. The old LLVM asm result is
`i32`; widening that value for slot addressing makes the machine backend emit
`mov Windex, Windex` to establish the upper bits of Xindex. The instruction
itself already zeroes those bits.

Expose the complete register result and its true unsigned-word range, then
truncate to the existing typed operand:

```llvm
%wide = call i64 asm sideeffect "ldr ${0:w}, [x20], #4", "=r,~{memory}"(), !range !0
%index = trunc i64 %wide to i32
!0 = !{i64 0, i64 4294967296}
```

[LLVM's range metadata](https://llvm.org/docs/LangRef.html#range-metadata)
describes the returned integer's possible values. Here the architectural LDR-W
instruction justifies the entire unsigned 32-bit range. It is not a promise
that the index is less than the vector's slot count: nonzero shape, vector
liveness, runtime unsigned bounds, layout, class/kind, key and ownership guards
remain in place. PC still advances exactly four bytes; no wider memory read,
reserved register, layout change, branch-probability hint or C call is added.

The shared lowering helper retains GPR32 results for scalar atoms and uses the
complete-register result only for feedback indices that feed addresses. An
earlier unscored variant also widened atoms: it removed zero extensions but
caused LLVM to save the live receiver tag before the common path. That variant
is frozen in `.obj-ic-decoder-all`, with its source patch and directed results.
It is not included in any final score or claimed as a net fast-path win.

## Emitted work and validation

In the final variant each ordinary/cached get_field, get_field2, get_length and
put_field function has one fewer instruction. The removed move is after the
successful vector-bounds branch and before primary handler addressing. The
cached functions shrink 213/202/228/381 -> 212/201/227/380 instructions. LLVM
also reverses the equivalent unsigned compare operands/branch condition; no
bound is removed. In the cached build, the other 996 functions have identical
normalized instruction sequences/local targets. This comparison normalizes
external relocation addresses; independent object/ABI audits still validate
their declared targets and register/memory contracts.

All 200 generator tests pass. A new machine-code mutation test replaces the
actual feedback decoder with LDR X or LDRSW while preserving its four-byte PC
advance; both are rejected by the existing object audit. The dedicated engine
fixture passes 258 checks in each native ABI. It mutates an already-active
site's index to 1, 0x7fffffff, 0x80000000, 0xfffffffe and 0xffffffff, requiring
the original operation to complete through bounded fallback without recording
another miss. It restores every operand before teardown. Separate valid
integer-atom cases cover the high-bit encodings through 0xffffffff and verify
loads/stores and following-bytecode execution with feedback temporarily disabled.

Both native directed suites pass named/keyed/prototype/transition/weak/getter,
constant-pool, ownership, bytecode and raw-interpreter tests. Four ASan runs
exercise the decoder fixture in both ABIs with default/zero quarantine; native
generated loads themselves are not ASan-instrumented. Fresh standard handler
PGO generate/train/merge/use semantics pass in both native modes. The 258-check
boundary fixture also passes against both profile-use handler builds. Both sets of 21 regenerated suite
bytecodes are identical to the frozen inputs. Full pinned test262 has exact
upstream error bytes in ordinary, cached and C modes: 19/52644 errors, 47
excluded, 903 skipped. No expected failures or exclusions change.

The C core objects are copied byte-for-byte from frozen db57c0d rather than
recompiled. This separates the handler change from C function-layout and
runtime allocation changes.

## Calibrated dynamic coverage

Separate unscored diagnostic builds increment one explicit counter at the
typed block that computes each of the four named opcodes' feedback-site
address. Full native/frame/CFI/object audits pass with zero normal calls.
Sixteen external known-count cases cover cold/mono/poly/mega, method, length,
store and primitive paths. For example, 1002 alternating two-layout loads
produce 1001 site addresses (one initial null-vector miss), not 1000 successful
own hits; this distinguishes eligible extensions from final result paths.

One fresh process per ABI/suite loads the original 21 bytecodes and executes
setup plus exactly two original body iterations, without warmup. Both ABIs
observe the same eligible counts:

| Suite | Site addresses / eligible removed moves |
|---|---:|
| Richards | 521159 |
| DeltaBlue | 728414 |
| Splay | 1927043 |
| EarleyBoyer | 4742422 |
| Gameboy | 45047918 |
| Typescript | 161526752 |

These are measured block events, not inferred edge counts around asm
unreachable exits or counts of all bytecode dispatches. They establish the
frequency of the removed move on the inspected native path, not a speedup.
Gameboy/Typescript counts are roughly 0.7–0.8% of the prior comparable
whole-process instruction totals. CPU cycles, setup/GC work and complete-suite
scores still require independent measurement. The completed comparison and fixed-work OS counters follow. Every sample is
retained; the coverage counts are not used as a substitute for those results.


## Complete three-round comparison

All 18 scored processes finish serially on AC without system sleep/wake or
compilation/test/profile overlap. The original 21 bytecodes, checks and scoring
are unchanged. Source hashes match before/after timing, and patch replay against
27a80ce reproduces every changed source file. Positive changes mean higher
scores. Means below are geometric, not arithmetic averages of score deltas.

| Version | Ordinary samples | Mean | Cached samples | Mean |
|---|---|---:|---|---:|
| Original 68a1166 | 8241 / 8288 / 8349 | 8292.55 | 8925 / 9034 / 8929 | 8962.52 |
| Retained parent db57c0d | 8484 / 8514 / 8435 | 8477.60 | 8969 / 9007 / 8950 | 8975.30 |
| Decoder candidate, retained | 8529 / 8551 / 8485 | 8521.62 | 8935 / 9015 / 9004 | 8984.60 |

| Candidate versus parent | Ordinary | Cached |
|---|---:|---:|
| Official total | +0.519% | +0.104% |
| Throughput excluding latency | +0.269% | +0.062% |
| Richards | +0.517% | +0.498% |
| DeltaBlue | +0.511% | +0.579% |
| Crypto | +0.276% | -2.922% |
| RayTrace | -2.213% | +0.159% |
| EarleyBoyer | +1.528% | -0.331% |
| RegExp | -0.253% | -0.251% |
| Splay | +1.289% | -0.105% |
| SplayLatency | +4.404% | +0.673% |
| NavierStokes | +0.495% | +0.695% |
| PdfJS | +0.343% | +0.034% |
| Mandreel | +0.297% | -0.066% |
| MandreelLatency | +0.386% | +0.215% |
| Gameboy | -0.001% | +0.032% |
| CodeLoad | +0.574% | -0.332% |
| Box2D | +0.330% | +2.464% |
| zlib | +0.221% | -0.084% |
| Typescript | +0.176% | +0.644% |

Ordinary paired totals are +0.530/+0.435/+0.593%; paired throughput
+0.279/+0.054/+0.476%. Cached totals are -0.379/+0.089/+0.603%, throughput
-0.176/+0.426/-0.062%. Call cached aggregate throughput essentially flat.
Cached Typescript improves +0.653/+1.027/+0.253% in the three pairs; cached
Gameboy is -1.185/+1.767/-0.462%. The latter does not demonstrate a stable
score gain. These are small effects and are not a claim of broad 5–10% speedup.

| Median whole-process result | Parent ordinary | Candidate ordinary | Parent cached | Candidate cached |
|---|---:|---:|---:|---:|
| Elapsed seconds | 57.545 | 57.411 | 56.264 | 56.351 |
| Peak RSS MiB | 673.297 | 671.828 | 674.703 | 669.156 |

The unchanged allocator/layout and adaptive suite execution do not support
attributing peak RSS differences to a memory optimization.

## Fixed-work instruction/cycle verification

After scoring, uninstrumented drivers run setup plus exactly two original
Gameboy/Typescript body iterations, three rotating rounds per ABI/version.
They preserve all 21 bytecodes and checks. OS counters cover the entire process,
not just the hot handler and not individual cache misses.

| Suite | Ordinary instructions | Cached instructions | Ordinary cycles | Cached cycles |
|---|---:|---:|---:|---:|
| Gameboy | -0.780% | -0.777% | +0.067% | +0.026% |
| Typescript | -0.374% | -0.630% | +0.057% | -0.134% |

Gameboy instruction savings closely match the calibrated approximately
45-million eligible moves. Typescript's process totals also include variable
allocation/GC work; they are not an exact subtraction of the 161-million move
count. Cycle changes are much smaller: call Gameboy cycle cost essentially flat,
with a small cached Typescript improvement. Do not infer proportional time
savings or a proven move-elimination/stall mechanism from fewer retired moves.

Retain the small compiler optimization: it removes demonstrable emitted and
executed work, passes all semantic/ABI gates and shows no material new integrated
regression in this cohort. It does not resolve the complete IC objective.
Compared with the original, cached Gameboy/Typescript/Splay remain approximately
-4.58/-5.11/-5.03%; the original accepted baseline stays 68a1166. Further work
must investigate those deficits without removing guards or manually tuning
code addresses.

[Evidence](evidence/known-width-decoder/validation.json) includes the exact
candidate patch, all samples/environment records, both native PGO boundary
checks, unscored all-scalar trial, calibrated counts, C-core hashes, instruction
comparisons and byte-exact upstream errors. Only export-format trailing
whitespace is normalized; raw local .obj files remain unchanged.
