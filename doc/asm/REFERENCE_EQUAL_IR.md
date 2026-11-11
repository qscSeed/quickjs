# Reference equality and boolean completion in IR

`REFERENCE_EQUAL` and `ARITH_BOOL_FINISH` have been removed from production
assembly. Object identity, strict type separation, null/undefined equality and
the HTMLDDA compatibility flag now use the shared typed description in
`tools/asmgen/reference_ir.py`. The original numeric primary paths are unchanged.

Ordinary and TOS numeric misses enter the same materialized-stack comparison
continuations. TOS spills its operand only at that boundary, as before. The
reference fast path allocates no native scratch frame. Strict C comparison
results are normalized/inverted in IR. Loose comparisons requiring coercion
continue to use the existing fixed C arithmetic service and exception protocol.
No bytecode dispatcher or additional semantic C call is introduced.

The ownership completion releases the left owner (VM input1) before the right
owner (input0), then replaces both with one boolean. Tag checks, refcount updates,
destruction tests and stack-result publication are generated IR. Only actual C
destruction uses a thin bridge with16 bytes of native temporary storage to keep
the boolean. Its continuation declares which owners have already been consumed;
a read or reclassification of a consumed owner, or a retained-copy leak, is
rejected by the compiler. The boolean stays live through either or both C calls.

Fourteen shared comparison/result/release continuations cover the four equality
opcodes. They use the existing inherited-root ABI. Generated objects contain no
normal calls or returns, and no native SP access for these paths. Necessary
assembly dispatch, JS/native frames and fixed C ABI bridges remain.

## Correctness checkpoint

115 compiler/native checks pass, including deliberately invalid ownership/ABI
programs and real ELF profile instrumentation. Both native modes pass14292 raw
bytecode checks,16399 differential cases (checksum3225258874),210 call checks,
1738 TOS cases,56 bindings,40 numeric paths and64 protocol cases. Ordinary
bytecode C fallback remains zero;2855 base constructions have zero C fallback.

Extended ownership tests pass265 checks per mode, including fresh/aliased objects,
HTMLDDA and newly added mixed string/object strict comparisons. C finalizers
actively clobber scratch registers, and directed checks verify left-to-right
finalization and correct booleans. Interrupt/reentry34 checks and comparisons3153
cases per mode pass, as do the cached/indexed/property/call tests and upstream
language, closure, loop, BigInt and builtin suites. The previously documented
broader interpreter integration failures are not claimed fixed here.

The final freeze's root/handler `__text` bytes match the source-cleanup precursor
on which extended tests ran; the evidence records their hashes. Compared to the
pre-change250 control, all250 ordinary entry instruction byte sequences and
all500 entry sequences in the cached build match when alignment padding is
excluded. These are **unrelocated** bytes: the slow-path relocation targets
intentionally change. Continuation code and final code layout change, so byte
matching alone does not establish performance equivalence.

Evidence: [reference-equality-ir-20261111](benchmarks/reference-equality-ir-20261111/).
C/ABI source is unchanged; the frozen C libraries are reused only after the
source-equality gate passes. HandlerO3/C O2, no PGO/LTO, no static handler weights.
The pre-change250 binary is the performance control for this batch; no GC policy
is changed, and Splay's diagnosed GC-sensitive latency remains recorded without
blocking this migration by itself.

## Non-PGO batch result

Two complete forward/reverse rounds compare the pre-cleanup250 control to this
batch. Cached total medians8591.5→8594.5 (+0.03%); ordinary8155→7982 (−2.12%).
The ordinary control itself varied8352→7958 (4.72%), so the ordinary performance
gate remains open; no no-regression or speedup claim is made. A three-round
Crypto diagnostic did not consistently reproduce its full-run component loss.
Every sample/component is retained in the [batch report](benchmarks/reference-equality-ir-20261111/README.md).
The user-approved GC-sensitive SplayLatency finding is not independently blocking;
its score is still recorded in the unchanged official total. Product GC policy
is unchanged.
