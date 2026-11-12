# Native/frame continuation IR

All 250 primary opcode entries were already generated. This batch migrates the
remaining eligible assembly algorithms into shared typed IR for both interpreter
modes. The C runtime and GC source, frame layout and bytecode format are unchanged.

## Current implementation

| Logic | Shared source |
| --- | --- |
| Property slow results/errors and receiver ownership | `tools/asmgen/native_ir.py` |
| Call result checking, compact-arity specialization, ordered operand cleanup | `tools/asmgen/native_ir.py` |
| Constructor return selection and child frame cleanup | `tools/asmgen/native_frame.py` |
| Frame guards, sizing, argument retain/copy, undefined/locals/ref initialization | `tools/asmgen/native_entry.py` |
| Root NEXT/REBASE/exit decisions, arithmetic service results, interrupt ticks and poll results | `tools/asmgen/native_control.py` |
| Physical lowering, shared dispatch tails and fixed C-service boundaries | `tools/asmgen/native_backend.py` |

Native entries declare eight ABI lanes with typed parameter views, fixed-register
reads, service signatures and ownership roles. A frame guard returning to the C
fallback explicitly restores its original lanes; a verifier test rejects swapping
same-typed arguments. `test_asm_frame_fallback.js` covers generators, methods,
short arities and tail-return wrappers (1,792 checks per mode).

Return values and argv remain immutable SSA snapshots inside no-C regions. Only
actual destructor exits spill protected values/cursors. Compact call0..3 releases
use their declared arities. Captures close before local release, and ranges retain
left-to-right destruction order. Each call opcode owns disjoint actual dispatch
PCs, including LLVM-cloned exits.

Frame initialization also carries the selected borrowed/copied argument buffer
as an SSA merge through local/reference initialization, avoiding a header reload
at register commit. It keeps the frame-entry/fallback ABI unchanged.
The root/child exit guard's parent-frame snapshot is likewise reused through
no-C cleanup; destructor and capture-close continuations read the link afresh.
Successful compact calls refine the callee slot to OBJECT before release;
argument slots and post-destructor range resumes keep generic tag handling.
Ownership tests cover last-owner arrow/proxy/bound-C callees and results aliasing
an argument at each compact arity.
The live callee has a positive reference count, allowing an equality-to-zero
decrement check. LLVM emits SUBS/store/BEQ instead of SUB/store/CMP/branch. The
verifier confines this refinement to initial compact-call result roles; generic
GC/argument/frame releases retain the <=0 check. The repair suite has 125 compiler
checks and 421 ownership checks per mode.

Native memory ownership roles document the protocol; they are not a complete
linear proof for arbitrary frame-memory programs. Typed signatures, CFG checks,
C offsetof assertions, machine-code mutation tests and ownership/reentry tests
cover this boundary. LLVM profiling instrumentation still compiles and passes
native audits; these measurements use PGO off, handler O3, C O2, LTO off, and no
static branch-weight metadata.

## Remaining assembly

Root register saves/restores and CFI; dispatch table relocation, fetch and BR;
bytecode decoder/fixed-register commits; native-SP switches, internal JS BL/RET;
TOS materialization and fixed C argument/save/restore bridges remain machine ABI
boundaries. Frame fields are loaded in IR and a canonical terminal commits the
fixed VM register bank. Legacy labels may remain jump aliases.

There are no remaining handwritten opcode algorithms, ownership loops,
constructor choices, reference/boolean finish macros or interrupt/status policy
branches in .S files or C bridges. Existing C runtime semantic services remain C.
No new C call is introduced per opcode. Seven declared native ABI return sites
are audited separately from ordinary handler calls/returns (both zero).

## Validation and checkpoints

Latest correctness freeze: `.obj-native-ir/abi-final`. 124 compiler/native tests
pass. Both modes pass raw bytecode 14,292, differential 16,399 (checksum
3225258874), calls 210 with zero ordinary-bytecode/base-constructor C fallbacks,
ownership 265, interrupt/reentry/stack-limit 34, fallback 1,792, comparisons 3,153,
truthiness 122, indexed 149 and constructors 40. Language, closure, loop, bigint
and builtin tests pass; builtin requires qjs --std. Trace generation and assembly
pass. Existing unrelated async/rest integration failures are not claimed fixed.

| Commit | Change |
| --- | --- |
| `fa9be0c` | Property and call-return continuation IR |
| `f1e6bdf` | Constructor ownership and child cleanup |
| `7141df3` | Frame entry/initialization IR |
| `b1a0e50` | SSA snapshots, region composition and short-call specialization |
| `7a52e83` | Root/status/interrupt policy IR |
| `fd1eac2` | Child-exit composition, dispatch ABI; direct restore experiment |

The early frame batch regressed 2.43% plain/2.88% cached over two full Octane
rounds. Stage isolation and snapshot/arity repairs recovered the call-heavy
DeltaBlue case. The direct fixed-register-load experiment in fd1eac2 then produced
a large cached DeltaBlue regression in full-suite runs; that template is removed.
The final implementation restores the IR field loads and explicit register
commit, retains child-exit composition, and strengthens the C fallback ABI.

Raw evidence, source/binary hashes, test logs and reproducible commands are in
`doc/asm/benchmarks/native-continuation-ir-20261112`. Final performance validation
uses the latest freeze against `.obj-reference-ir/verified`, the pre-batch
987b144/cd1d021 checkpoint. The official score retains SplayLatency; the previously
accepted shared-runtime GC latency issue remains nonblocking.

Final two-round non-PGO full-suite medians: ordinary 7345.5 -> 7601 (+3.48%),
cached 8250.5 -> 7876.5 (-4.53%). The ordinary control alone varied 7810 -> 6881;
these measurements are not promoted to a stable performance baseline. Cached
RayTrace's full-suite -13.43% changed to -0.69% in a three-round isolated test;
isolated Splay throughput was +2.28% rather than the full-suite -11.84%. Background
load was present when inspected, and shared-runtime GC state remains relevant.
Official scores retain all latency metrics. See the evidence README for raw
samples, limits and commands; no overall speedup or GC-only attribution is claimed.

## Call-boundary repair checkpoint

`cc6996a`, `0236f0f`, `7953c06` and `d534f07` preserve argument/parent snapshots,
express the successful callee's object tag and positive count, and let LLVM fold
its decrement/compare. Latest repair freeze is `.obj-native-repair/live-callee`;
125 compiler checks and the smoke set above pass, with ownership expanded to
421 checks per mode. No production C/GC, entry lanes or SP/register templates
change. Native alignment controls were not adopted.

Cached fixed-work call0/method3 CPU time improves 3.94%/3.90%; plain improves
2.84%/2.02%. The final two-round full-suite comparison against unrepaired 86cdf5f
is plain -0.89%, cached +0.30%. Plain's large one-round NavierStokes drop does not
reproduce in five isolated rounds (+0.09% median); official samples remain intact.
These mixed, small aggregate measurements do not establish a stable overall
speedup. Source checkpoints, every failed alternative and the complete evidence
are in [the call-repair report](benchmarks/native-call-repair-20261112/README.md).

## Ordinary VM-state memory visibility

Ordinary state-field/scalar, closure-table-root and invalid-opcode reads now use
one fixed-register snapshot per region followed by LLVM GEP/load. Dispatch,
operand decoding, C bridges and register/SP commits retain their existing ABI.
The object auditor tracks snapshot aliases, declared field ranges and readonly
authority through CFG joins. 130 compiler/object checks and both modes' smoke
tests pass; the C runtime and GC policy are unchanged.

This is a structural refactor, not a performance-baseline advance. Five-round
cached rest-parameter fixed-work CPU time regresses 9.67%; three-round isolated
DeltaBlue scores regress 1.73% plain/1.54% cached, while Typescript stays near
flat. No full-suite or PGO batch is added. Measurements, limitations and rejected
zero-MOV alternatives are in [the state-read report](benchmarks/state-load-ir-20261112/README.md).

## VM-register ABI selection

The next checkpoint moves state to reserved x27 and reads it with the standard
named-register intrinsic, eliminating the ordinary state-load MOV. Runtime
remains in x24; normal/cached dispatch remain in x22/x23. The infrequent constant
pool is derived through state->b->cpool rather than kept in a tenth VM register.
Generated handlers no longer reference x19. The root prologue/epilogue and CFI
retain their physical C-ABI save slots. C layout constants and GC are unchanged.

131 compiler/object checks and both modes' smoke tests pass. x20-x28 direct-read
probes, x28/w28 pressure checks and the historical fixed-x28 prologue reproducer
pass on the tested Apple Clang 21. Reserved-bank writes and their 32-bit aliases
remain forbidden outside canonical boundaries. Alternate/custom architecture
spellings are rejected; Swift/Graal/Arm64EC/LFI conventions are not used.

The runtime-derived and legacy-lane alternatives were also tested and retained
as evidence. The compact pool-derived variant recovers the cached rest loss,
but cached DeltaBlue remains 1.6-2.8% below the original direct-load version in
two isolated cohorts. No full-suite total or stable performance-baseline advance
is claimed. Register-frequency rationale, LLVM bug references, code identity and
all raw measurements are in [the register-selection report](benchmarks/register-state-20261112/README.md).

The subsequent complete non-PGO comparison uses three rounds for original,
snapshot/MOV and current x27 builds in both modes. Official total medians are
plain 7901 / 7839 / 7755 and cached 8407 / 8071 / 8225. Current/original is
-1.85%/-2.16%; current/snapshot is -1.07%/+1.91%. All 18 runs pass validation and
all latency metrics/samples remain. Round 3 reverses current/original in both
modes and the cached snapshot control has high variance, so this is a measured
regression signal rather than an isolated stable code-only loss. No performance
baseline is advanced. See [the full-suite report](benchmarks/register-overall-20261112/README.md).
