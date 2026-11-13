# Assembly-internal ordinary JS calls, 2026-11-08

This report describes the original internal-call checkpoint. The current cache
register mapping and later measurements are in [CACHE_CONSUMERS.md](CACHE_CONSUMERS.md).
The current SP-relative state and VM-owned root frame are documented in
[entry-frame evidence](benchmarks/entry-frame-20261113/README.md); the register
table below describes the historical checkpoint, not the current ABI.

Ordinary `call`, `call0`–`call3`, `call_method` and their tail-call variants now
switch to the callee in the same `js_asm_run` invocation. They neither call
`js_asm_control_call{,_method}` nor recursively enter `JS_CallInternal` for
ordinary bytecode functions. Return restores the caller and branches to its
handler continuation. Native functions and other callable classes retain C
semantic entry points.

## Frame and register design

The implementation follows `JS_CallInternal`'s semantics instead of assuming
that a function call is just a PC change:

- Reuse borrowed arguments when actual argc is sufficient. Otherwise copy and
  duplicate the actual arguments, then fill missing slots with undefined.
- Initialize locals to undefined and local capture slots to NULL.
- Link a real `JSStackFrame` into `rt->current_stack_frame`, preserving eval,
  arguments objects, captures, exception backtraces and native callbacks.
- Poll the caller context before selecting the callee's realm. Check stack
  space before touching the child allocation. Both cold paths invoke semantic
  helpers, never the ordinary C bytecode-call entry.
- On exit close captured slots, release the owned local/operand range in C's
  original order, unlink the frame, restore the parent and continue dispatch.
  Missing-argument copies are owned; reused borrowed arguments are not freed.

| Register | Internal call behavior |
| --- | --- |
| x19 | Current VM state |
| x20 / x21 | Live bytecode PC / operand SP |
| x22 | Dispatch table, invariant |
| w23 | Opcode, overwritten by next dispatch |
| x24 | Runtime, invariant; optional TOS backend uses its cache table instead |
| x25 / x26 / x27 | Current locals / arguments / constant pool |
| x28 | Current JSContext; polling addresses its counter by fixed offset |
| x29 | Root native unwind frame, invariant |
| x30 | Internal BL continuation, saved in the child metadata before helpers |

Only per-function state changes. Separate current-context/runtime/counter
fields are removed from the state record: C services derive context from `b->realm` and
runtime from that context. Same-realm calls naturally reload the same context;
there is no separate current-context or interrupt-pointer spill. A caller-context
pointer remains for C-compatible error-realm semantics. Cross-realm calls
restore the current context from the parent function. The dispatch and runtime registers are never switched on an
ordinary internal call.

The 144-byte state payload removes nine duplicated values: bytecode base,
bytecode length, local pointer, argument pointer, constant-pool pointer,
interrupt-counter pointer, current function value and runtime pointer, plus
the redundant context pointer. The six first entries occupied 48 bytes;
function value 16 bytes and runtime/context pointers 16 bytes. Canonical
bytecode/frame/context fields supply those values. (The original state before
adding a parent pointer was 216 bytes.)

Two 16-byte scratch cells follow the payload, making `sizeof(JSAsmState)`
176 bytes. All handlers address scratch through x19, not native SP. A child
allocation is:

| Region | Offset | Bytes |
| --- | ---: | ---: |
| State payload | 0 | 144 |
| Scratch cells | 144 | 32 |
| JSStackFrame, padded | 176 | 80 |
| Parent native SP / result continuation | 256 | 16 |
| Optional copied arguments, locals, maximum operand stack, capture pointers | 272 | Variable |

The local-area base is derived from SP + 272 rather than stored twice. No
128-byte C callee-save frame is allocated per JS child. The one C entry still
saves the required machine registers. CFA stays at the root x29 even as native
SP moves through internal JS frames. Native SP and all allocations stay aligned
to 16 bytes. Private field offsets, sizes and bitfields have static/startup
checks; Linux assembly compilation and Darwin runtime tests are separate.

## Controls and scope

The initial full-state prototype also closed JS calls internally, but kept a
224-byte state plus a 128-byte scratch/save-shaped prefix, for a 464-byte fixed
child header. Its five-round fixed-work run increased Richards time by 7.6%
and Typescript time by 4.2% relative to the earlier ASM. Tiny method probes
improved despite those workload regressions. Removing a C transition alone
therefore did not establish a recoverable whole-workload gain.

The final ABI has a 272-byte header (192 bytes smaller), fixed global registers,
canonical frame pointers and pointer-based local cleanup. Intermediate layouts
were superseded; their incomplete/unfrozen cohorts are excluded. Final accepted
measurements use frozen binaries, identical serialized `.qbc` inputs, fresh
processes and serial rotated rounds. No IC or TOS cache is enabled in timed runs.
See the accompanying evidence for raw values and identities.

Constructors, apply/eval, iterator/runtime callback invocations and special
callable classes are outside the ordinary-call fast entry. Captured-slot
closing, actual destruction, exceptions, interrupts and allocation may still
call C. A tail-call opcode uses the internal path but retains C's existing
frame-lifetime behavior; this is not proper tail-call elimination.

The reference interpreter uses the same canonical b/sf views and separately
passes its raw/ownership checks (host-model validation, not machine-code proof). The
C backend outside `JS_ASM_ENABLED` remains unchanged.

## Internal BL/RET without the C ABI

Recognizing a callable's value/class happens before an internal `BL`. Native
callees take the existing C branch without pushing an internal return address.
For an ordinary bytecode callee, `BL Ljs_call_enter` records exactly the call
handler's result continuation. Entry stores that LR in the child's metadata;
return reloads it and executes `RET x17`. There is no C call, recursive
`js_asm_run`, or per-child AAPCS64 callee-save prologue.

An expired interrupt poll preserves the pending LR across its C helper. A
poll/overflow exception before creating a child explicitly balances the pending
internal call before entering the parent exception continuation. Rare
nonordinary-kind guards likewise balance it before the C slow entry. Tail-call
opcodes retain their ordinary frame-lifetime behavior.

This preserves the processor's call/return classification instead of sending
all JS returns through a shared indirect `BR`. Correctness does not depend on
prediction; no hardware misprediction counter was measured.

## Final controlled measurements

Five serial rotated rounds execute the same frozen bytecode inputs. Richards
uses 1,000 fixed invocations after 30 warmups; Typescript uses two after one
warmup. Points below are per-workload-invocation medians; each process is fresh.
Timing uses CLOCK_MONOTONIC. This is one Apple M5 session with -O2, no IC/cache,
LTO, tracing or sanitizers in timed binaries.

| Variant | Richards | Typescript |
| --- | ---: | ---: |
| Earlier ASM, C-managed calls (`before`) | 1.677811 ms | 807.228500 ms |
| Final ABI, forced C entry (`slow`) | 1.687151 ms | 816.219000 ms |
| Final ABI, internal BL but BR return (`br`) | 1.775401 ms | 833.043000 ms |
| Final ABI, internal BL/RET (`asm`) | 1.757865 ms | 824.131500 ms |

The two controls each change **one instruction word** in the final assembly
text. All 6,676 words retain their positions; the linked C entry, interpreter
entry, property, conditional and method-call symbols have identical addresses.
The C core and all other assembly instructions are shared. The forced-C control
replaces the entry's bytecode-pointer load with a slow branch. The return
control replaces only `RET x17` with `BR x17`.

- RET saves 17.536 us in Richards and 8.9115 ms in Typescript versus the
  one-word BR control. All five paired rounds have the same direction.
  Exploratory block-bootstrap 95% intervals are 0.728–42.333 us and
  3.499–9.6145 ms. This supports a return-classification cost, without assigning
  a hardware miss count or attributing the whole slowdown to prediction.
- The direct path still exceeds the same-ABI C control by 70.714 us / 7.9125 ms
  (4.19% / 0.97%). Richards is positive in all five pairs; Typescript in four.
  Exploratory intervals are 25.779–79.842 us and -0.714–12.610 ms, respectively;
  the latter includes zero. This is the total effect of the alternative entry,
  frame setup, execution context and return path, not a measured split among
  individual stores, local initialization or cleanup.
- Relative to earlier ASM, final fixed-work times increase 4.77% / 2.09%.
  Both comparisons are positive in all five pairs. Removing the C transition
  and reducing the ABI therefore do **not** establish an overall performance
  win. The remaining per-component cost is unresolved.

Earlier tiny constant-return method probes improved while real workloads
regressed. They cannot establish real-workload causal percentages. In
particular, the prior conditional call-count transfer model is not evidence
that simply removing C can recover that fraction of Octane time.

### Validation and evidence

Release and ASan+UBSan C-core runs pass ten upstream suites, the four directed
assembly suites, raw bytecode (161), ownership (223), interrupt (34) and new
call checks (57). The latter cover arities, missing/copied/excess arguments,
mapped arguments, captures, eval, recursion, methods, tail opcodes, exceptions,
finally, interrupt expiry, stack exhaustion and cross-realm globals/this.
They report **zero ordinary-bytecode C-helper fallbacks**. Linking the same test
against the forced-C control fails exactly that assertion, so the diagnostic
also detects the old behavior. The optional TOS interpreter passes the call
checks. ASan does not instrument handwritten assembly memory accesses; leak
detection is off. C sanitizer objects are reused only after their core/header
identities match the validated build.

All 250 distinct handler entries validate; ELF assembly compiles, with no new
Linux runtime claim. The integration suite still passes its first 14 cases and
fails the known `for-await` close-order case shared with the pristine baseline.
It is not reported as an all-green test target.

One full unmodified Octane run passes its correctness checks, loads 21 `.qbc`
files and zero source files, and scores 7794. It is a smoke run, **not** a
repeated C/ASM score comparison. The accompanying monitor found no wall-clock
versus monotonic discontinuity above 100 ms during that run. A superseded,
unmonitored smoke produced anomalous individual scores and is not used as
performance evidence; its cause was not established. Intrinsic dynamic
`eval`/`new Function` inside Octane remains unchanged.

[Archived evidence](benchmarks/js-call-abi/) contains the exact controls,
source/binary identities, commands, raw timing rounds and validation output.
Large frozen binaries, sources and `.qbc` inputs remain in sibling artifacts
`quickjs-ic-bench/arm64-ras-js-calls-20261108/` and
`quickjs-ic-bench/arm64-bytecode-20261108/`. Baseline checkout is `047e240`;
the engine is ordinary non-IC ASM. The C backend outside JS_ASM_ENABLED stays
unchanged. Production code lands only the final internal BL/RET path, not the
forced-C/BR controls or intermediate layouts.

## Follow-up: remove redundant state management

[The call-path audit](CALL_PATH_AUDIT.md) removes two redundant child PC/SP
stores and reuses the already available parent-frame/context data on return.
A layout-matched 12-round confirmation reduces fixed-work times by 1.73% in
Richards and 0.65% in Typescript. This recovers part of the regression; it is
not evidence that all internal-call overhead has become lower than C entry.
