# Splay: slot learning, polymorphic hits and actual misses

The retained source at `67dd1e8` already learns one handler, then up to four
layouts for the same property name, then promotes to the shared megamorphic
cache. A new layout does not overwrite an unrelated monomorphic handler.
This diagnostic does not change production runtime/compiler code.

## Result

Splay does **not** repeatedly overwrite the same slot and miss indefinitely
in the measured workload. Both native ABIs have identical learning counts:

| Observation | Ordinary | Cached |
|---|---:|---:|
| Slots learned | 206 | 206 |
| Normal classification/record calls | 278 | 278 |
| Transition handler publications after a store | 22 | 22 |
| Total feedback publications | 300 | 300 |
| Most publications at one slot | 6 | 6 |
| Most distinct shape identities at one slot | 4 | 4 |
| Final monomorphic slots | 150 | 150 |
| Final polymorphic slots | 56 | 56 |
| Same-guard publications with an invalid old cell | 0 | 0 |
| Megamorphic/generic publications | 0 | 0 |

All 22 same-guard publications replace a temporary FALLBACK with a
STORE_TRANSITION handler following successful property creation. They are
progress in handler specialization, not a repeating eviction loop. One
four-layout `right` store slot, for example, records:

```
shape A: FALLBACK -> STORE_TRANSITION
shape B: STORE_FIELD
shape C: FALLBACK -> STORE_TRANSITION
shape D: STORE_FIELD
```

It retains four entries; six publications do not mean six distinct layouts.
Increasing the original Splay body from 2 to 20 executions leaves **every
slot's publication counts, kind counts and state transitions identical**.
The property values and original workload checks are preserved.

Independent explicit counters in the accepted LLVM handlers distinguish
falling through the primary check from leaving the IC to record a miss.
Counters reset at the RunSuites wrapper, after all 21 original bytecodes load.
The two-body diagnostic gives these identical results in both native ABIs:

| Named read path | Count |
|---|---:|
| Entries: get_field/get_field2/get_length | 1424064 |
| Own field via primary entry | 559056 |
| Own field via polymorphic array | 785631 |
| Actual read miss recording exits | 223 |
| Special-handler dispatches, including prototype methods | 79151 |

This table does not partition all entries: primitive receivers and special
handler completion use other paths. Approximately 55.17% of named reads
complete as polymorphic own-field hits; actual read recording exits are
0.01566% of named read entries. The former must not be reported as IC misses.
Stores have their own service/transition paths; a zero `ic_record_miss` block
count in put_field does not mean zero store learning.

## What differs from V8

Local V8 source, revision and file hashes are recorded in
[evidence provenance](evidence/splay-slot-learning/provenance.json).
`src/ic/ic.cc:1007` SetCache learns monomorphic feedback initially and calls
UpdatePolymorphicIC on subsequent maps. `:732` UpdatePolymorphicIC retains
multiple map/handler pairs, recomputes handlers for appropriate invalidations
and can promote when no progress is made. It also handles deprecated maps and
transition relations: the state machines are not a complete one-to-one port.

Our `quickjs-ic-runtime.inc:285` keeps existing distinct guards and appends new
ones until the four-entry limit. Re-recording the same guard replaces its
handler. Generated `feedback_ir.py` checks entry zero first, then entries
1..count-1 in the polymorphic table. The primary mirror stays entry zero;
it does not automatically become the most frequently used layout. Thus many
primary-check failures can still be successful cache lookups. The Splay node
constructor initially sets key/value; left/right defaults are inherited and
later become own fields, so encountering multiple node layouts is expected.

The measured next question is the cost of primary rejection plus polymorphic
probing, not repeated slot refilling. This evidence alone does not establish
that those probes account for the measured throughput regression, and no
performance win or proposed probe-order change is claimed here.

## Diagnostic validation and limits

Instrumentation is confined to cloned C source and separate handler objects.
C tracking uses fixed global storage, retains no JS objects/atoms/cells and
adds no counter call on IC hits. Slot destruction retires diagnostic identity
before an address can be reused. Handler counters are explicit block counts,
not counts inferred from PGO branch weights; both generated object audits pass.
Ten known-count tests, across both ABIs, validate mono, two-way and four-way
polymorphism, six-layout megamorphism, and same-receiver-layout prototype
invalidation. The last test verifies detection of an invalid old cell while
still returning updated getter results. All original Splay checks pass.

This is an **unscored**, fresh-process inventory with no warmup. The measured
window includes the selected suite's setup, fixed body executions and teardown,
plus the suite wrapper. It is not the standard timed region or a shared-runtime
full-Octane score. The 2-vs-20 comparison establishes stability over those
windows, not a proof for every possible execution. Source hashes confirm that
production files remain unchanged. Complete scripts, logs, slot traces, block
counter exports and checksums are in
[evidence/splay-slot-learning](evidence/splay-slot-learning/summary.json).
Rebuild scripts expect the original ignored frozen `.obj-ic-decoder` libraries,
original bytecodes and `.obj-ic-suite-inventory` diagnostic templates.
