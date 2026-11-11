# Complete handler migration

The requested end state is generated IR for all bytecode handlers while
retaining explicit dispatch, JS-frame, exception-unwind and C ABI boundaries.
Opcode coverage is counted separately from auxiliary native continuations.
No wrapping an existing assembly handler and calling it “migrated” is accepted.

The accepted repair sequence is tracked separately in
[LAYERED_MIGRATION_BASELINES.md](LAYERED_MIGRATION_BASELINES.md). Historical
candidate coverage and correctness below do not establish performance acceptance.

## Batch 1: stack transformations and short BigInt constants

This batch moves 21 descriptions from handwritten assembly into the shared
typed IR: all 20 stack transformations (including nop/drop) and
`push_bigint_i32`. Coverage increases from 96 to 117 descriptions, leaving
132 valid opcodes and `invalid` (133 slots) for the subsequent batches.

Stack operations are authored as bottom-to-top owner maps using logical input
slots. Lowering handles plain and cached storage. A surviving input owner moves
exactly once; duplicate outputs require separate retain tokens; removed inputs
are released before their original stack layout changes. Verification rejects
substituted input owners, unretained duplicates and leaked retained copies.
Short BigInt constants sign-extend the encoded i32 payload to i64 explicitly.

Only zero-count destruction crosses the existing C boundary. A generated
bridge materializes any cached owner, calls the existing destructor once and
tail-jumps to a common IR continuation for drop/nip/nip1. These three functions
read only surviving materialized owners and never release the consumed owner
again. Native auditing distinguishes them from opcode entries and rejects
access to consumed cells or to the stale cached-top cell. Normal fast paths
add no calls, compiler stack frames or implicit callee-save manipulation.

Both storage modes pass 12,557 raw-bytecode checks, including all stack layouts
with reference inputs, exact retain counts, last-owner finalizer observations
and poisoned cached cells. Both also pass 16,399 differential cases (checksum
3225258874), 210 JS-call, 244 ownership and 34 interrupt checks, all 11 directed
JS suites and ten upstream suites. All 65 compiler/build checks pass, including
Mach-O/ELF object checks. Comprehensive integration still reaches the same
known `for await` close-order failure; it is not reported as passing.

The plain module contains 120 audited functions and the cached module 237:
the opcode entries plus the three common continuations. Both audits find zero
normal calls/returns. A tighter operand-read audit produces identical native
text to the validated cached executable. This batch uses O3 handlers, ordinary
C flags, no PGO/LTO, and default LLVM tail duplication. No performance gain is
claimed before the combined migration benchmark.

[Batch 1 evidence](benchmarks/all-handler-migration-20261110/stage1/validation.json).

## Batch 2: branches, truthiness and predicates

Thirteen more descriptions are generated: all seven if/goto widths, logical
not, null/undefined predicates and the two optimized typeof predicates.
Coverage is now 130 descriptions, leaving 119 valid opcodes and `invalid`.
The old separate plain/cache truthiness assembly is removed.

Branch displacement decoding, ToBoolean decisions and object HTMLDDA handling
are shared typed IR. Float truthiness uses an ordered nonzero comparison so
NaN and both zero signs remain false. Unconditional cached branches preserve
the register-owned top; a poll materializes it before entering C. Conditional
branches consume their condition before destruction/polling, as before.

Only complex truthiness and object-callability classification use their
existing borrowed C services. Their integer results enter explicit IR
continuations as formal ABI arguments. Verification rejects reading a runtime
result at an ordinary entry and rejects object classification without a
dominating object guard. The post-call condition release remains generated IR.
Polling and fixed VM-register updates remain audited dispatch-boundary code.

The compiler explicitly disables internal selector jump tables. A new PGO
instrumentation check exposed LLVM synthesizing one in a truthiness CFG;
the existing no-unverified-indirect-branch audit rejected it. The function
attribute preserves that audit contract instead of permitting arbitrary
indirect branches. Default tail duplication remains enabled.

Both modes pass 13,478 raw checks, 16,399 differential cases (the same checksum),
210 call, 244 ownership and 34 interrupt checks, all 11 directed JS suites and
ten upstream suites. The identical expanded raw tests also pass against both
frozen historical 96-description assembly/IR libraries. New cases exercise
revoked callable proxies, heap BigInts, HTMLDDA, poisoned cached cells,
last-owner destruction and forced polling across each goto width. All 70
compiler checks pass. Full cached ELF profile-generation compilation audits
all 269 native functions; ELF runtime execution is not claimed.

The plain and cached native modules contain 139 and 269 functions respectively,
including nine shared continuations. All native audits report zero normal
calls/returns. The known for-await integration failure persists unchanged.
No new performance conclusion is made at this intermediate checkpoint.

[Batch 2 evidence](benchmarks/all-handler-migration-20261110/stage2/validation.json).

## Batch 3: checked frames, exception markers and returns

Fourteen more descriptions replace the checked local/reference accesses,
uninitialized-slot installation, catch/gosub/ret and the ordinary return
instructions. Coverage reaches 144 descriptions: 105 valid opcodes and invalid
remain. Shared IR performs the TDZ/init guards, retain/move decisions, slot
publication before old-owner destruction, code-offset arithmetic and return
ownership transfer. Only error creation and frame exit remain explicit bridges.
The compiler distinguishes gosub's registry push count (zero) from its one
transient finally-return marker, consumed by ret; both are audited explicitly.

Both storage modes pass 13,606 raw checks, the existing 16,399 differential
cases, 210 call, 244 ownership and 34 interrupt checks, 11 directed JS suites
and ten upstream suites. New raw checks exercise wide frame indexes, checked
reads/stores, reference cells, cached-top preservation, exact reference counts
and a finalizer observing the already-published uninitialized sentinel. The
known comprehensive for-await close-order failure remains. All 73 compiler
checks pass, including instrumented Mach-O/ELF checks for this batch. Native
modules contain 153/297 audited functions with zero normal calls or returns.
Performance is measured after the combined migration, not inferred here.

[Batch 3 evidence](benchmarks/all-handler-migration-20261110/stage3/validation.json).

## Batch 4: typed C results, iterator services and suspension

Twenty-four descriptions bring coverage to 168/250 slots, including invalid.
The eight object/closure/rest/delete producers use typed C-result IR entries;
seven basic iterator instructions retain their existing semantic C functions
but move operand decoding, completion tests, marker publication and VM-stack
movement to IR. Iterator object guards, six generator suspension instructions
and the using sentinel are generated as well. Existing opcode assembly bodies
are removed. Bridges only synchronize the VM, call the existing named service
once and tail-jump to its IR result entry. There is no added handler call.

The result ABI distinguishes owned JSValues, booleans and semantic stack
updates. Verification rejects forged C result lanes, unchecked result
publication, mismatched service arguments and substituted suspension markers.
Commit-before-error producers preserve their original exceptional stack state.
Both modes pass raw 13,606 checks, differential 16,399 cases (checksum
3225258874), bindings/cache/constructor/truthiness/indexed smoke suites.
All 78 compiler checks pass, including real ELF profile-instrumented service
continuations. Native modules contain 192/360 audited functions and zero
normal calls/returns. Per user instruction, subsequent batches use correctness
smoke tests; non-PGO Octane comparisons run at larger migration checkpoints.

[Batch 4 smoke evidence](benchmarks/all-handler-migration-20261110/stage4/validation.json).

### Intermediate non-PGO timing at 168 descriptions

Two alternate-order rounds compare frozen 96-description and 168-description
binaries using the same 21 bytecode files. Plain scores are old [7884,5841],
new [7666,6268]; medians 6862.5/6967 (+1.52%), with CV 21.05%/14.19%.
This is too variable for a stable plain-performance conclusion. Cached scores
are old [8186,7894], new [7629,7492]; medians 8040/7560.5 (-5.96%), with CV
2.57%/1.28%; both paired cached comparisons regress. All eight runs are kept.
Immediately after timing a separate region4web Python process was observed
at 399.7% CPU; it was not modified and its contribution is not quantified.
Byte-for-byte object comparison finds all 96/192 common native handler bodies
unchanged. New handlers and overall layout remain performance investigation
targets. This checkpoint does not justify a speedup claim.

[Timing evidence](benchmarks/all-handler-migration-20261110/stage4/benchmark/summary.json).

## Batch 5: multi-owner completions and invocation preparation

Coverage reaches 189/250 slots (61 valid opcodes remain). Thirteen fixed
property/control services now declare exactly which arguments C consumes,
which inputs remain rooted, their release order and whether failure is checked
before or after stack publication. Generated destruction continuations carry
the result ABI and exclude already-dead inputs from both the owner verifier
and native operand-read audit. No old opcode body is hidden behind a wrapper.

Eight ordinary/method/tail/fixed-argc call entries decode the argument span
and perform their bytecode-function guard in IR. Four shared assembly frame
boundaries retain the existing JS-frame entry/return cleanup and C-call bridge.
Ordinary bytecode calls still execute the same single internal frame BL, with
no added per-bytecode C call or bytecode-function C fallback. The source now
shares frame preparation across call0/call1/call2/call3 and variable argc.

Both modes pass 13,644 raw checks, 16,399 differential cases (checksum
3225258874), 210 call checks with zero ordinary-bytecode C fallbacks, and the
bindings/constructors/cache/indexed/comparison smoke suites. New raw checks
exercise successful and exceptional private reads with last-owner receiver
destruction, retained results and clobbered caller-saved registers. All 81
compiler checks pass, including real ELF-profile object auditing of calls and
multi-owner continuations. The 49 continuations are counted separately from
189 opcode descriptions (238 plain / 427 cache+plain native functions).
The known comprehensive for-await close-order failure remains unchanged.
No Octane run is added for this smaller batch; the next larger migration
checkpoint supplies the next non-PGO comparison.

[Batch 5 smoke evidence](benchmarks/all-handler-migration-20261110/stage5/validation.json).

## Checkpoint 6: keep primitive truthiness entries compact

Historical candidate checkpoint: its code changes are superseded by the repaired
130 layer. This is not a separate accepted code baseline on the repair branch;
its cached complex-value entries additionally keep their owner in registers.

Coverage stays at 189/250. The previous type-classification CFG let LLVM place
several comparisons before its integer/boolean path and duplicate dispatch
across complex cases. The integer/boolean entry now tail-jumps to a separately
audited IR continuation for complex values. This introduces five IR entries,
no C calls, no branch weights and no per-bytecode function call. Nullish,
floating, HTMLDDA, string/rope, symbol and BigInt behavior is unchanged.

Ordinary control handlers also snapshot their owned operand once per no-call
IR region. The opaque PC decoder invalidates LLVM memory knowledge; reloading
the tag for a later release prevented LLVM from using its earlier type proof.
The snapshot preserves that proof and the identity of the classified owner.
The cached if_true8 primary shrinks from 492 bytes at checkpoint 4 to 80 bytes;
its complex classification remains generated IR elsewhere. This is a native
code observation, not a measured speedup claim. The next larger coverage
checkpoint supplies the next non-PGO Octane comparison.

Both modes pass the same 13,644 raw / 16,399 differential / 210 call checks
and truthiness/bindings/cache/constructor smoke suites. All 81 compiler checks
pass. There are 54 continuations (243 plain / 432 cache+plain native functions),
with zero native handler calls/returns. C artifacts were reused after checking
all runtime-source/ABI hashes against the frozen checkpoint-4 corpus; only
IR and assembly objects were rebuilt. This avoids blocking further adaptation
on unchanged C compilation.

[Checkpoint 6 smoke evidence](benchmarks/all-handler-migration-20261110/stage6/validation.json).

## Batch 7: closure/global binding resolution

The four get_var/get_var_undef/put_var/put_var_init descriptions move to IR;
coverage reaches 193/250 (57 valid opcodes remain). Initialized cells retain
the existing no-C read path. IR handles initialization/const/lexical flags,
global lookup/existence/strictness branches, ownership transfer and global-set
completion. C services still perform only the existing metadata/property/error
operations. Their decoded closure index is preserved in an explicit third
continuation argument across C, rather than rereading the bytecode operand.
The metadata cell pointer remains tied to the var_refs frame root.

Both modes pass 13,644 raw, 16,399 differential and 210 call checks plus the
truthiness/cache/constructor/indexed and closure/language smoke suites. The
expanded binding suite passes 56 checks, including const assignment, same-owner
cell assignment, missing strict/sloppy globals and a throwing accessor setter.
All 83 compiler checks pass, including real instrumented ELF metadata/index
ABI verification. There are 66 continuations (259 plain / 452 cache+plain native
functions), and no added ordinary-bytecode C call. C runtime sources remain
unchanged and their verified objects are reused for the fast smoke cycle.

[Batch 7 smoke evidence](benchmarks/all-handler-migration-20261110/stage7/validation.json).

## Batch 8: post updates, guards, conversions and throw transfer

Eight more descriptions bring coverage to 201/250. Integer post-inc/dec use
checked IR arithmetic and preserve the original stack value; their existing
coercion services remain fixed C boundaries. Constructor-return checks and
new-target guards are generated; a successful constructor guard preserves a
cached top without materializing it. Throw pops and transfers its original
owned value exactly once to the existing exception service.

Object/property-key conversions retain their existing no-call identity paths.
Prototype updates skip the C service for inapplicable values while releasing
the ignored operand in the same order. The verifier requires dominating type
proofs for those shortcuts and rejects throwing a copy while leaking its input.
Both storage modes pass raw 13,644 / differential 16,399 / call 210 and the
binding/cache/constructor/indexed/truthiness/closure/language smoke suites.
All 86 compiler checks pass. There are 72 continuations (273 plain / 474
cache+plain native functions), with the C runtime unchanged. This batch adds
no separate Octane run; the planned ~210-description checkpoint is next.

[Batch 8 smoke evidence](benchmarks/all-handler-migration-20261110/stage8/validation.json).

## Batch 9: this and special environment objects

Coverage reaches 203/250. Shared IR implements object-receiver bypass,
strict/sloppy this selection, boxing/global-object selection and special-object
kind dispatch. Argument/mapped-argument objects, current function, home object,
new.target, null-prototype objects and import.meta keep their existing semantic
services or rooted state reads. Owned C results, borrowed C results and a
borrowed current-function pointer have distinct continuation ABIs. Borrowed
objects require an explicit retain, and the verifier rejects labeling them
as newly owned C results. Special-object creation preserves its original
publish-before-exception protocol. No new C calls are introduced.

Both modes pass the raw/differential/call and directed/upstream smoke set used
for batch 8; the this matrix includes objects, proxies, nullish values, numbers,
strings, booleans, symbols and BigInts in both strict and sloppy mode. All 88
compiler checks pass, including instrumented ELF owned/borrowed result ABIs.
There are 81 continuations (284 plain / 487 cache+plain native functions).

[Batch 9 smoke evidence](benchmarks/all-handler-migration-20261110/stage9/validation.json).

## Batch 10: composite operands, class/spread and fixed checks

Seven more descriptions bring coverage to 210/250. Throw-error kind dispatch
and class/class-computed operands use typed composite decoders; the native
audit verifies each component's order and PC increment, and a real machine-code
mutation test rejects an altered increment. Class definition retains its
existing pointer-based semantic API, with decode/result/stack completion in IR.

Spread append and copy-data-properties keep their existing semantic services.
IR computes selected stack operands and releases append's iterable after
successful enumeration; the decoded-hint selections are rooted borrows.
Brand checking preserves the additional error-construction call only for a
zero result. Using-check keeps its receiver rooted while obtaining its owned
method. No new normal C calls are introduced.

Both modes pass the same 13,644 raw / 16,399 differential / 210 call checks and
directed plus closure/language smoke suites. All 90 compiler checks pass,
including real ELF instrumentation for the new composite/class paths. There
are 88 continuations (298 plain / 508 cache+plain native functions). This is
the next non-PGO Octane checkpoint; timing is separate from smoke/build work.

[Batch 10 smoke evidence](benchmarks/all-handler-migration-20261110/stage10/validation.json).

### Intermediate non-PGO timing at 210 descriptions

Two alternate-order rounds retain all ten runs. Plain old/new values are
[7869,7765] / [7107,7087], medians 7817/7097 (-9.21%). Cached old-96, old-168
and new-210 values are [8224,8191], [8184,8224] and [7852,7739]; medians
8207.5/8204/7795.5. New-210 is -5.02% relative to old-96 and -4.98% relative
to old-168. The earlier -5.96% old-168 result is not reproduced in this batch;
old-168 and old-96 are essentially tied here. Scores are not discarded.

CPU observations were sampled every 30 seconds without changing other tasks.
The subsequent review identified shared per-kind call-resume dispatch sites,
a hot taken interrupt-poll branch and a separate sign-extension instruction
on branch displacement reads. Their corrections are separate from the frozen
210 timing; no speedup is claimed before another measured checkpoint.

[Timing evidence](benchmarks/all-handler-migration-20261110/stage10/benchmark/summary.json).

## Batch 11: owned atom resources and private invocation exits

Five property descriptions (delete, in, private_in and super reads/writes)
bring coverage to 215/250. Atom conversion, operation and atom release are
separate typed stages. The linear resource contract distinguishes a null
conversion result from a live atom, requires the same atom handle at the
property call/free boundary and carries the C result across atom release.
Brand-object private-in preserves its existing one-call alternate path.
Receiver/key conversion order and before/after-error cleanup match the original
handlers; no extra semantic C calls are introduced.

Invocation frame code is still authored once but now emits private resume
and dispatch locations for each call opcode. The assembled-root test checks
six distinct actual BR instruction addresses. Polling falls through on the hot
non-expired path and uses a local cold branch to its external poll bridge.
Signed branch offsets load directly into 64-bit registers, eliminating the
separate extension. These changes were made after freezing checkpoint 210;
their performance has not yet been measured.

Both modes pass the raw/differential/call and directed/upstream smoke set.
All 92 compiler checks pass, including atom ownership misuse tests and real
ELF profile object checks. There are 115 continuations (330 plain / 545
cache+plain native functions). The next performance run remains a larger
coverage checkpoint, not an Octane run after this individual change.

[Batch 11 smoke evidence](benchmarks/all-handler-migration-20261110/stage11/validation.json).
