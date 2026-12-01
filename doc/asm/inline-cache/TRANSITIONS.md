# Allocating named/keyed store transitions

This stage extends `74b98d3` with applicable ordinary-object additions. The
accepted original performance baseline remains `68a1166`; implementation and
correctness completion do not by themselves establish performance acceptance.

## Reference and representation

The pinned local V8 reference is
`/Users/wangyimin/workspace/chromium/src/v8`,
`cb2460b3b87a93d51cdc81e55e1cc3945873f07e`.
`src/ic/ic.cc:2471` selects `StoreHandler::StoreTransition` after a cacheable
lookup transition; `src/ic/accessor-assembler.cc:1554` distinguishes field,
prototype, transition and generic stores. The port keeps that separation and
prototype validity, using QuickJS's existing property allocator and ownership.

QuickJS does not retain every intermediate shape through V8 map back pointers.
A cached weak destination pointer alone would stop hitting when consecutive
constructor stores mutate/free each intermediate shape. Instead handler kind 7
records a source layout ID, class, key, destination slot index and a refcounted
validity cell. The cell's existing eight-byte holder field is a union: transition
handlers use a scalar logical destination ID. Cached bookkeeping owns atoms and
weak prototype dependencies, never receiver/prototype/shape/value objects.
Handler, slot, cell header, bytecode and frame sizes are unchanged.

A cold observation checks own absence, extensibility, ordinary behavior and
compatible ordinary prototype descriptors. It temporarily preserves the source
layout: retain a hashed shape, or snapshot private descriptors without changing
the private source's reference count. The snapshot shares the normal clone-data
initializer, uses the nonthrowing runtime allocator and is destroyed after the
observation. The actual successful semantic store must produce exactly the old
ordered descriptors plus one default configurable/writable/enumerable data
property, with the same prototype and deleted-slot count. Only then is a
transition published. Optional allocation failure preserves a pending exception.

On a hit, a newly private physical destination can take the recipe's logical
ID, after dependency invalidation. A preexisting shared destination keeps its
live ID, which the recipe adopts. This avoids rewriting another object's shared
identity. An exhausted-ID zero is never made cacheable again. Every later real
layout change still invalidates dependencies and changes its identity. Weak
prototype destruction invalidates recipes before address reuse.

## Generated execution and ownership

Both storage ABIs share `tools/asmgen/transition_ir.py`. Existing own-field
stores and dense/typed integer paths remain ahead of transition handling.
There is no new C call on those hits.

A transition hit proves nonzero matching source layout/class/key, kind 7,
extensible/nonexotic ordinary receiver and a live prototype validity cell.
`js_asm_store_transition` borrows the original VM inputs and calls the existing
`add_property` allocation primitive, avoiding generic own/prototype lookup and
key conversion. Before allocation it copies necessary scalars and retains the
key/cell; it keeps no borrowed cache-entry pointer across that boundary.

The allocator returns zero for an exception, one for decline before mutation,
or a receiver-owned slot initialized to `undefined`. Generated IR distinguishes
those statuses, moves the original value into the slot, then uses the existing
replaced-value/key/receiver release continuations. Cached named input zero is
materialized before C. Failure leaves all input owners on the original stack
for exception cleanup; a decline transfers them unchanged to the original
semantic service. Named decline reloads only its already consumed atom at
PC minus eight, through an exact readonly audit capability, without advancing
PC or replaying key conversion.

The verifier rejects removed kind/class/extensibility/validity guards, a cell
read before its nonnull true edge, fabricated allocation pointers, removed
error/decline result guards and an unauthorized fallback PC read. Allocated
slots are accepted by the heap-store verifier only in this declared result ABI
with their original receiver. General pointer/owner permissions are unchanged.

Prototype setters, readonly ancestors, unsupported exotics/Proxies and strict
failures take the existing semantic path. Key objects still convert exactly
once before classification. No GC thresholds or language configuration change.

## Correctness evidence

Final transition fixtures pass 1,186 checks in each native mode and 982 in C.
The native fixtures record 12 named/8 keyed recipes, 719 actual allocation hits,
four declined guards and four real allocation errors. In each ABI, separate
named/keyed three-property constructors perform 96 iterations with every prior
instance and intermediate layout destroyed and GC run between instances:
all 288 subsequent stores hit and generic store miss counts stay fixed.

Other checks cover shared-destination identity adoption, private snapshots,
prototype setters/readonly/mutations, preventExtensions/seal/freeze, dynamic
strings/symbols/integer keys, single/throwing key conversion, Proxy behavior,
dense/typed controls, exact value reference counts and weak prototype death.
Forced OOM exercises direct allocation and real named/keyed generated continuations:
the pending exception remains present and the original VM value is released
exactly once. Under fully exhausted ASan allocations the engine can throw a
null exception value; the fixture correctly tests `JS_HasException`, rather
than requiring an allocated error object.

Existing native checks also pass: 2,966 keyed, 132 feedback, 577 shared-cache,
582 prototype, 235 getter and 421 ownership checks per ABI. All 196 generator
checks pass, including Mach-O/ELF, cached/ordinary and real standard-profile
instrumentation. Native engine ASan fixtures pass with default and disabled
quarantine; generated handler code itself is not ASan-instrumented. Real standard
profile generation/merge/use additionally executes fresh named/keyed additions
and object-value publication successfully.

All three full pinned test262 runs keep exactly the upstream error bytes:
19/52,644 errors, 47 exclusions, 903 skips. No new exclusion. All 21 regenerated
Octane bytecode files in each ABI are byte-identical to the preceding V6 inputs.

## Performance

Three serial non-PGO/non-LTO micro rounds compare against `74b98d3`, with fresh
runtimes and 100,000 warmup iterations before 1,500,000 measured iterations.
One construction/iteration includes three additions and the returned field read.
The control updates three existing properties and reads the last one. These
are complete workload elapsed changes, not a claimed single-store latency.

| Workload | Ordinary elapsed | Cached elapsed |
|---|---:|---:|
| Fresh object, named additions | -15.83% | -13.54% |
| Fresh object, keyed additions | -22.60% | -24.48% |
| Existing-property control | -0.32% | -0.79% |

The sub-one-percent control changes are not credited as an optimization gain.
Full integrated Octane ran three serial rounds per image, in alternating and
reversed order, with no build/profile/correctness process overlapping timing.
Inputs are the original 21 workloads: matching frozen old bytecode for 68a1166
and byte-identical V6 bytecode for parent/current. All runs loaded 21 bytecode
files and zero source files, retaining original checks and official scoring.

| ABI / image | Three official scores | Score geometric mean |
|---|---|---:|
| Ordinary, original 68a1166 | 8252 / 8276 / 8317 | 8281.62 |
| Ordinary, parent 74b98d3 | 8168 / 8199 / 8188 | 8184.99 |
| Ordinary, transitions | 8324 / 8281 / 8358 | 8320.94 |
| Cached, original 68a1166 | 8993 / 8988 / 8868 | 8949.48 |
| Cached, parent 74b98d3 | 8520 / 8618 / 8622 | 8586.54 |
| Cached, transitions | 8804 / 8874 / 8847 | 8841.62 |

| Contrast | Ordinary total | Cached total | Ordinary throughput | Cached throughput |
|---|---:|---:|---:|---:|
| Parent to transitions | +1.66% | +2.97% | +2.06% | +2.76% |
| Original to transitions | +0.47% | -1.21% | +1.26% | -1.49% |

Throughput is the geometric mean over original component scores excluding the
two latency components; total is the official score's geometric mean across
all three runs. No sample is dropped. Score CVs for original/parent/current are
0.40/0.19/0.46% ordinary and 0.79/0.67/0.40% cached. Median maximum RSS bytes are
693682176/707330048/705478656 ordinary and
692600832/708280320/701661184 cached, respectively.

| Component | Ordinary vs parent | Cached vs parent | Ordinary vs original | Cached vs original |
|---|---:|---:|---:|---:|
| RayTrace | +14.59% | +16.79% | +0.52% | -5.63% |
| Typescript | +5.92% | +12.80% | -3.46% | -6.81% |
| Gameboy | +0.00% | +2.13% | -4.79% | -7.40% |
| CodeLoad | -0.18% | -0.76% | -4.08% | -4.50% |
| PdfJS | -1.28% | -0.54% | -1.59% | -2.32% |
| Crypto | -0.03% | +0.97% | -3.00% | -1.81% |
| RegExp | -1.85% | -3.05% | +1.85% | -1.08% |
| zlib | -0.54% | -3.39% | -0.62% | -2.92% |

The first cached Typescript parent/current pair improves 25.91%; subsequent
pairs improve 6.94/6.59%. All remain included; neither that large first pair nor
GC-sensitive latency is used as standalone proof of the aggregate gain.
Cached RegExp and zlib decline in all three parent comparisons, and several
original-relative deficits remain. These are unresolved, not declared noise
or explained away by code addresses. The main cached named-store assembly
still has no object-flags/validity loads before its primary own-field branch;
new guards stay on the transition path. Static instruction evidence alone does
not locate those integrated regressions.

This is a useful transition implementation checkpoint, **not final performance
acceptance**. Keep 68a1166 accepted and continue repairing the cached throughput
and material component deficits. Raw samples, sources, commands, hashes,
correctness results and emitted store instructions are retained in
[evidence/transitions](evidence/transitions).
