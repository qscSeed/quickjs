# Frequency-directed handler migration

Date: 2026-11-10. Initial checkpoint: `4a20082`. Census commit: `5603df9`.

The existing 21-file offline Octane bytecode corpus executes 58,409,380,265
instructions over 155 observed opcode names under the counter build. The first
28 generated descriptions cover 28.81% of those executions. The current 94
descriptions cover **84.49%**. This measures executed bytecodes, not CPU-time
share or speedup. Trace mode disables TOS caching and adds per-op counters;
adaptive benchmark iterations differ from release.

## First frequency-directed batch

The highest remaining operations initially were `get_loc8` (12.01%), `push_0`
(9.40%), `put_loc8` (4.94%), `get_array_el` (4.83%), `push_2` (3.26%), `push_1`
(3.13%) and `get_var_ref0` (2.71%). This stage migrates the common frame/value
families, including their width and fixed-index variants, rather than keeping
those closely related forms in different implementations. Array operations
remain a separate stage because they include dense-array and typed-array fast
paths, object lifetime and exceptional lookup behavior.

The **66 newly migrated descriptions** comprise:

- 34 producers: small/signed immediate constants, undefined/null/booleans,
  constant pool, local, argument and closure value reads.
- 32 stores: put/set of locals, arguments and closure values, with wide, short
  and fixed-index forms where the bytecode registry provides them.

Together with the earlier 25 numeric and three property reads, there are now
94 opcode descriptions, 94 native functions in plain mode and 188 in TOS mode.
156 runtime slots remain handwritten: 155 valid instructions and `invalid`.
Numeric/property slow services still use their explicit C bridges.

## Shared semantics and ownership

The typed IR adds bytecode decoding, declared frame banks, stable frame-borrow
roots and an explicit frame commit. A frame load borrows the selected slot and
retains it before returning a stack owner. A `put` transfers the input owner; a
`set` first retains a copy and preserves the stack owner. Both install the new
value **before** releasing the old slot, so a finalizer sees the new value.
The verifier checks decoder width/signedness, registry stack effects, live
ownership, bank permissions and leaked temporaries.

For example, the same semantic description implements all put/set selectors:

```python
pointer = g.frame_slot(spec.bank, index)
value = (g.retain(g.operand_value(g.inputs[0])) if spec.keep
         else g.move_operand(g.inputs[0]))
g.write_frame(pointer, value)
```

Storage-mode lowering preserves a previous cached value when pushing and
selects cached or normal dispatch after a store. A cached `put` consumes the
cache and dispatches through the normal table without overwriting the cache
table register. Only actual zero-count destruction crosses an assembly/C
bridge; its VM stack is materialized before C and cached results survive C
volatile-register clobbers. Dispatch, root/JS call frames and C boundaries
remain assembly.

The machine-code audit allows only declared frame/PC accesses and continues
to reject compiler stack frames, protected-register writes, ordinary calls and
returns. Release and instrumentation objects have zero normal handler calls.
No LLVM modifications, LTO or static branch weights are introduced.

## Validation

- 52 compiler/build tests pass, including malformed ownership/decoder/bank
  programs, mutation of actual machine instructions and linking all 250 slots.
- Plain, cached and ASan+UBSan builds pass 16,399 differential cases (checksum
  3225258874), **10,470 raw-bytecode checks**, 244 ownership checks, 210 JS-call
  checks and 34 interrupt checks. New raw checks cover all frame selectors,
  high indices, normal/cached predecessors, aliasing, exact reference counts,
  stack/PC state and finalizers that inspect the new slot and clobber scratch
  registers.
- Plain, cached and the already-built whole-program PGO build pass ten upstream
  suites. The refreshed profile has 188 generated function names (186 nonzero)
  and 4,971 C function names (1,460 nonzero). Final profile-use builds emit no
  mismatch diagnostics; the missing qjsc auxiliary training case was added
  before accepting that build.
- Mach-O plain/cached/training and ELF plain/cached/training native objects
  pass audits. ELF is compile-only; no ELF runtime or unwinder execution is
  claimed. Generated LLVM memory accesses are not sanitizer-instrumented.
- The complete integration target still exits at the known C-baseline
  `for await` close-order failure: expected `next,close-start,close-end,after`,
  got `next,close-start,after`. No full Test262 pass is claimed.

## Remaining frequency priority

| Remaining opcode | Measured execution share |
| --- | ---: |
| `get_array_el` | 4.83% |
| `if_false8` | 2.50% |
| `put_array_el` | 1.69% |
| `get_var` | 1.04% |
| `goto8` | 0.74% |
| `put_field` | 0.46% |

Continue with indexed reads and their existing fast paths, then conditionals,
indexed writes and binding access. Keep related width/representation variants
in the same stage. Reprofile after substantial coverage changes; execution
frequency alone does not estimate potential speedup.

[Raw evidence](benchmarks/frequency-migration-20261110/README.md) preserves the
census, source/binary/input provenance, native audits and test output.

## Benchmark scope adjustment

At the user's request, whole-program PGO measurements were stopped after their
first completed round. No further PGO performance runs are scheduled. The
training/profile-use correctness results completed before that request remain
available as build evidence; a single PGO round is not an accepted performance
conclusion.

The plain and cached comparisons continue using the same frozen binaries.
Their complete first round is retained, followed by two additional non-PGO
rounds in a separate run directory. An extra completed plain-after run in the
interrupted second round is preserved separately; only complete rounds form the
primary paired three-round comparison. All raw results remain available.

## Non-PGO performance results

All four frozen binaries run the same 21 offline bytecode files, at O2 with
no LTO and no artificial handler branch weights. The C VM native text hashes
are identical before and after, in both storage modes. Each group has three
complete-round measurements; every run passes corpus/backend validation.

| Group | Three scores | Median | CV |
| --- | --- | ---: | ---: |
| `before_plain` | 7760, 6745, 7647 | 7647 | 7.53% |
| `after_plain` | 7652, 6357, 7429 | 7429 | 9.69% |
| `before_tos` | 7938, 8019, 7601 | 7938 | 2.82% |
| `after_tos` | 8089, 7629, 7855 | 7855 | 2.93% |

The ratios of medians are plain **-2.85%**
and cached **-1.05%**. These are
observations, **not established speedups or regressions**. Scores drift
substantially across runs; system media analysis, window and browser workloads
were observed consuming CPU. There was no reported thermal warning, and power
was AC. CPU frequency/core placement were not pinned. The load observation
shows interference was plausible, rather than proving a specific cause for
each score. A controlled idle rerun is needed to judge small performance
changes. The implementation currently has verified correctness and zero added
per-bytecode call overhead; performance neutrality is not yet established.

Primary results use all complete non-PGO rounds. The extra completed plain
after score of 7494 from the interrupted next round is retained in
`excluded-from-primary.json`; it lacks a complete paired round. The two PGO
pilot runs are retained there as well and excluded from the non-PGO conclusion.
No further PGO performance runs occurred after the user's instruction.
