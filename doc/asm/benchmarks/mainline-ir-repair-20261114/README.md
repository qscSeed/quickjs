# Repair the accumulated IR batch before advancing performance acceptance

Parent b103259. The preceding full non-PGO cohort and four-stage bisect are
in ../mainline-full-20261114/. Preserve those regressions; this directory is
the subsequent repair, not a replacement for slow valid measurements.

The shared numeric builder already emits native integer/mixed/double
arithmetic. Withdraw the redundant cached add/mul double-pair shortcut: it
changes block layout and makes common integer addition take a CBZ to its
body. Restore the original shared arithmetic graph and exact IEEE semantics.
No numeric operation goes back to C on a previously native case.

Named property lookup now has two IR regions built from the same description.
Ordinary object lookup stays in the main handler. Primitive or exotic misses
jump to a declared extended-lookup continuation carrying the decoded atom in
x2; cached receiver payload/tag remain in x0/x1. The continuation performs the
String/fast-array/prototype checks and keeps the original C fallback for
unsupported cases. It does not decode the bytecode again or change PC/SP at
entry. It repeats the original receiver's readonly chain lookup on an exotic
miss; no getter or other JS effect occurs during that repeated traversal.
Normal and cached modes share both descriptions.

The boundary is a B, not a BL/C call. No extra C call is introduced, and
ordinary own-property hits do not traverse it. This keeps LLVM's String
classification and array atom-index loop unswitching off the common object
path. The original object-only ownership fact remains local to that path,
while extended results retain both receiver and realm roots. Object mutation
tests continue to audit the readonly x28 prototype-table bank.

The initial repair withdrew the float shortcut and outlined only primitive
lookup. It partially restored Box2D but left an atom-index TBZ before normal
object lookup. The final extended region also contains the exotic fast-array
check; the main entry no longer has that extra branch. Actual entry machine
code is retained. No branch weights, PGO, LTO, new reserved register, GC policy
change or compact-call inlining is used. Handlers O3, C O2.

All 159 compiler/ownership/layout/ABI/object checks pass, including both ELF
and Mach-O with profile instrumentation and separate function sections. New
negative checks reject an undeclared field-atom ABI and replacement of the
original decoded atom. All 250 ordinary opcode symbols remain covered, with
the expected extra IR continuations and root CFI. Audits report zero normal
BL calls and zero ordinary returns.

Both frozen final modes pass: prototype oracle/receiver/realm/budget 61;
typed-store raw-byte/C-setter 40,376; raw bytecode 14,292; native calls 210
(zero ordinary/base constructor C fallbacks); differential 16,399/checksum
3225258874; ownership 421; interrupt 34; numeric 82; indexed 149; cached
properties 78; top-cache 1,738; protocols 64; compact-call semantics 3,808;
frame fallback 1,792; fast paths 57; language/closure/loop. The new extended
region also passes the prototype fixture with C-core ASan/UBSan in both modes
(leak checks disabled; generated machine code is not instrumented). Existing
integration failures are not claimed fixed.

## Focused repair measurements

Six alternating rounds per four variants, run serially after all compilation
and correctness checks. Each process loads the same 21 bytecodes and runs
only its named suite. The primitive-only and final cohorts have 48 valid
processes each; all source/binary/bytecode hash and clock checks pass. All
valid rows, including anomalously low controls, remain archived. These are
focused diagnostics, not new overall Octane scores.

Final cohort score medians (higher is better):

| Metric | Runtime only | b103259 before repair | Primitive-only repair | Final extended region | Final / before repair | Final / runtime |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Cached Crypto | 3498.5 | 3355 | 3459 | 3559 | +6.08% | +1.73% |
| Plain Box2D | 10261 | 9775.5 | 10125 | 10322 | +5.59% | +0.59% |

Final exceeds the before-repair score in every paired round for both metrics.
Do not claim the small final/runtime difference is a stable additional gain:
the purpose here is to resolve the preceding regressions. CVs runtime / before
repair / primitive-only / final are Crypto 0.94 / 2.54 / 1.87 / 1.68%; Box2D
3.30 / 3.05 / 1.27 / 0.18%. The earlier partial cohort has a runtime Crypto
CV of 18.15%; keep it rather than trimming it or treating its median ratio
as a production benefit. Full accumulated-suite acceptance remains pending
the captured-variable IR batch.

Scripts preserve the original local frozen artifact paths. To reproduce the
no-pair control, start from b103259 and remove only the three-line cached
numeric specialization in LLVMModule.add; build that control before the
subsequent lookup-region changes. The primitive-only control is an intermediate
rejected snapshot, not the final source. Hashes and compressed manifests pin
every timed binary; exact commands, checks, raw payloads and stdout remain.
