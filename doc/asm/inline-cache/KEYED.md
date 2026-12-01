# Keyed load/store execution checkpoint

Parent: `a3c31da` (runtime matches `09cf854`). The accepted original performance
baseline remains `68a1166`. This checkpoint implements keyed execution; shape
transition handlers and final whole-suite acceptance remain required.

## Operation and feedback

`get_array_el`, `get_array_el2`, `get_array_el3` and `put_array_el` now execute
keyed feedback. They reuse the explicit u32 feedback operands and version-6
bytecode format from [FEEDBACK-VECTOR.md](FEEDBACK-VECTOR.md). Nothing warmed is
serialized. Both stack ABIs use the same descriptions, handler guards, runtime
state transitions, prototype validity cells and shared megamorphic tables.
A keyed entry checks both layout/class and actual key, including primary and
polymorphic entries; sharing a layout does not prove a dynamic key matches.

The local V8 reference remains commit
`cb2460b3b87a93d51cdc81e55e1cc3945873f07e`.
`src/ic/accessor-assembler.cc:3987` implements KeyedLoadIC; its polymorphic-name
path around lines 4060–4095 distinguishes the recorded name, uses TryToName and
TryInternalizeString, then handles matching feedback. This port normalizes into
QuickJS atoms and uses its own shape/ownership representation. It does not copy
V8 heap classes or promise identical machine code.

Existing dense-array and TypedArray integer paths run first and retain their
operand snapshots, bounds/detachment checks and store publication rules. Named
ordinary-property descriptions are unchanged except for parameterizing shared
feedback and getter machinery. Other object keys can hit own writable slots,
prototype fields/getters, missing-result and existing intrinsic-length handlers.
Keys may move the site through mono/poly/mega using the same state machine.
Applicable allocating shape transitions are not implemented by this checkpoint.

## No-call normalization and ownership

`tools/asmgen/keyed_ir.py` describes four private tail continuations: hash,
initial atom candidate, string/symbol comparison, feedback probe. The original
operands remain owned on the materialized VM stack; x2 carries a scalar hash,
atom candidate or normalized atom. Splitting these stages limits live GPRs and
keeps the inherited fixed frame valid, including standard PGO instrumentation.
The phases use direct `b` jumps, no `bl` and no C calls. Normalization loads,
integer parsing, hashing and character comparisons are ordinary LLVM IR in
`keyed_backend.py`. Narrow/wide character comparisons use exact-width loads.
The hash implementation uses in-bounds masked i16 reads for narrow strings,
whose trailing NUL provides the final byte.

Nonnegative integer keys normalize to immediate atoms. Normal symbols use
their stored atom index; global symbols/canonical strings find their existing
runtime-owned atom. Flat noncanonical strings parse canonical integer keys or
hash and compare an existing string atom, including mixed 8/16-bit encodings.
Chains are runtime-owned and cannot mutate during these no-call phases. An
absent atom, ropes or coercible values delegate to the existing semantic path;
normalization neither allocates an atom nor invokes user conversion.

Cold get/set wrappers normalize an object key once, record keyed feedback, then
perform the actual operation with the resulting atom. Existing integer
array/TypedArray services are retained. The original compound-assignment slow
protocol still preserves its converted key, avoiding duplicate ToPropertyKey.

A direct load retains its result before releasing consumed key/receiver owners.
The receiver-preserving variants retain their established stack effects, and
`get_array_el3` preserves both original operands. Selected getters receive the
original receiver and use the existing JS/native getter continuation. Stores
publish the new value before releasing the previous value, key and receiver.
Reference-count-zero destruction crosses the established destruction bridge;
this is necessary cleanup, not an unconditional call on each keyed hit.

The verifier rejects missing exact-key/nonzero-normalization guards, unrelated
key/hash/candidate inputs, borrowed load results and invalid replaced-owner
completion. Runtime atom metadata and the PC-relative feedback-operand reload
have explicit readonly permissions. The object audit also verifies locally
resolved self tail jumps target the exact function entry. Mutation tests
redirect their machine-code target or change their jump instruction and require
rejection. Fixed-frame/CFI/register/call audits remain enabled.

## Correctness evidence

Reproduction and raw evidence are under `evidence/keyed/`:

- 193 generator tests pass, including ordinary/cached, Mach-O/ELF,
  release/standard PGO instrumentation and malformed IR/machine-code mutations.
  No counter-promotion workaround or compiler-flag change is retained.
- Both native modes pass 1,488 keyed checks; C passes 1,286 corresponding checks.
  Tests prove actual hits by removing the holder's property hash bucket after
  warming, while checking misses do not increase. They cover dynamic keys on
  one layout, mono/poly/mega, integer keys, symbols/global symbols, canonical,
  fresh, wide/NUL/unpaired-surrogate strings, numeric spelling boundaries,
  getters, method lookup, compound assignment, strict errors, intrinsic/dense
  controls and null-receiver conversion order.
- Forcing every atom into one bucket tests collision chains. Repeated cyclic
  prototype destruction/GC keeps the feedback site alive while weak holders die.
  Store finalizers assert the new value is already published and each prior
  value is finalized exactly once. Existing optional-OOM/exception, weak-layout,
  prototype and shared-cache tests also pass.
- Native ASan engine fixtures pass with default quarantine and with allocator
  quarantine disabled. Support-library objects and generated machine code are
  not themselves ASan-instrumented; this is not a claim of instrumented native
  IR loads. The fixed-frame object audit and directed boundary tests cover that
  code separately.
- Full C/plain/cached test262 runs each retain exactly 19/52,644 failures,
  47 excluded and 903 skipped. Error records are byte-identical to the pinned
  pristine upstream baseline; no new exclusions or expected errors are added.
- All 21 Octane bytecode files regenerate byte-identically in both native modes.
- A real standard PGO smoke trains the complete cached handler module, writes
  profraw, merges with llvm-profdata, compiles profile-use and executes the same
  semantic workload successfully. This is compatibility validation, not a
  full-C PGO performance measurement.

## Performance scope

Three-round microtests compare this batch with the frozen `09cf854` runtime.
Full original Octane compares against accepted `68a1166`, three serial rounds,
non-PGO/non-LTO, with unchanged checks and scoring. Compilation, profiling and
correctness work finish before timing. Keep all samples and separate targeted
wins from whole-suite acceptance. Results are appended after the batch finishes.

### Three-round original Octane (before any follow-up normalization tuning)

| Mode | Original scores | Keyed checkpoint scores | Total geometric mean change | Throughput change |
|---|---|---|---:|---:|
| plain | 8339 / 8205 / 8216 | 8193 / 8115 / 8134 | -1.28% | -1.17% |
| tos | 8949 / 8837 / 8828 | 8558 / 8622 / 8533 | -3.38% | -3.55% |

Total geometric means are 8253.11 → 8147.27 (plain) and 8871.16 → 8570.92
(cached). Median-score changes are −1.00% and −3.16%. All 12 runs load the
21 bytecode files, with no source fallback, and pass the original checks.
Neither mode reaches the accepted original baseline. This comparison includes
all prior IC work; it does not isolate the incremental effect of keyed execution.
The prior initial-layout full-suite comparison was a different timing batch and
is not pooled with this one. All current samples are retained.

| Component | Plain vs original | Cached vs original |
|---|---:|---:|
| PdfJS | -0.16% | -1.90% |
| Crypto | -3.53% | -2.69% |
| Typescript | -8.89% | -13.25% |
| Gameboy | -5.42% | -9.21% |
| RayTrace | -13.10% | -16.36% |
| CodeLoad | -3.23% | -3.90% |
| Splay | -6.57% | -9.01% |
| SplayLatency | -3.76% | -3.13% |

### Keyed microtests vs the frozen initial-layout parent

Each case performs 4,194,304 iterations, three rounds. Negative means less
elapsed time. These are fixed-work microtests, not Octane scores. Individual
control cases last roughly 30–60 ms, so small changes are not strong evidence.

| Workload | Plain elapsed change | Cached elapsed change |
|---|---:|---:|
| keyedOwn | -17.90% | -22.21% |
| keyedPrototype | -13.49% | -16.80% |
| keyedGetter | -37.06% | -31.87% |
| symbol | -8.47% | -14.48% |
| globalSymbol | -10.62% | -15.47% |
| integerObject | -13.31% | -19.03% |
| polyKey | -18.17% | -17.23% |
| megaKey | -17.67% | -21.33% |
| freshKey | +15.44% | +15.61% |
| keyedStore | -20.56% | -20.44% |
| denseControl | -0.59% | -0.75% |
| typedControl | -0.02% | +0.49% |
| namedControl | -0.39% | -0.66% |
| callsControl | +2.07% | -2.33% |

Freshly concatenated string keys consistently regress +15.44%/+15.61% in
all three pairs. This is a real remaining issue, not dismissed as scheduling
noise. The old C atom path uses `memcmp` for equal-width narrow strings
(`quickjs.c:4755`), while this checkpoint compares characters individually.
Test an in-bounds word comparison and narrow/wide hash specialization separately;
do not declare either the measured root cause without an isolated A/B. A fresh
key may also require the existing destruction C bridge, whereas the former
property service combined conversion, lookup and key destruction in one call.
Keep that ownership cost distinct from hashing/comparison.

Next measure per-frame feedback addressing (V8 InterpreterAssembler::
LoadFeedbackVector reads its feedback-vector frame register directly), and
implement applicable weak store transitions. Any frame change must include
JS-to-JS call controls, recursive/lazy feedback preparation and re-entry checks.
No hand code placement, register-ABI change, baseline promotion or declaration
of whole-goal completion is made by this checkpoint.
