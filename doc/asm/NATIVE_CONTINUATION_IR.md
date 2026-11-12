# Native continuation migration

Stage 1 moves property-get slow-path result/error handling, receiver destruction,
and ordinary call result checking and ordered operand-range cleanup into typed
SSA programs (`tools/asmgen/native_ir.py`). Both interpreter modes share those
programs. Fixed C services remain jump boundaries; no new C helper calls are
introduced. All six ordinary call opcodes retain separate generated BR sites.

Native continuations declare scalar lanes, readable VM registers, service
signatures and ownership roles. Their memory/owner operations use the existing
SSA verifier and native object audit. Ownership roles describe the algorithm;
they are not a full linear proof for arbitrary native memory ranges.

Validation: 118 compiler/native-object tests; both modes pass 14,292 raw checks,
16,399 differential cases (checksum 3225258874), 210 call checks, 2,855 native
base-constructor entries, with zero ordinary-bytecode/base-constructor C
fallbacks. Top-cache, bindings, numeric and protocol smoke tests pass. C/GC
sources unchanged, handler O3, C O2, PGO/LTO off. Frozen build and proof:
`.obj-native-ir/batch1`. Performance gate follows the larger frame migration.

Stage 2 moves prepared-constructor result selection/abandonment, constructor
operand cleanup, capture-close selection and child argument/local release into
IR. The child release loop reads tags first and preserves left-to-right order.
Parent restoration is a canonical fixed-register/SP/RET terminal, separately
reported as `native_frame_return_sites`, not an ordinary handler return.
Frozen smoke build: `.obj-native-ir/batch2`. Both modes pass the stage-1 checks;
ownership and interrupt/reentry suites additionally exercise destructor
clobbering, closure close ordering, nested reentry and stack limits. Native
constructor entry itself is the next stage.

Stage 3 replaces JS_FRAME_ENTER with shared typed frame-entry programs:
function-kind guards, interrupt ticks and poll results, aligned stack sizing and
limit checks, argument copy/retain, missing-argument and local initialization,
reference-slot clearing and runtime-frame publication are LLVM IR. The remaining
entry assembly only saves/reloads cold C argument lanes, switches native SP,
commits the fixed register bank, dispatches and returns at declared ABI exits.
Native terminal role/template checks separately audit these SP/RET permissions.
Additional native layout fields live in contract.json and are checked against C
`offsetof`. ELF profiling instrumentation still compiles/audits these programs.

Validation: 120 compiler/native tests; both-mode standard smoke plus ownership
265, interrupt/reentry/stack-limit 34, comparisons 3153, truthiness 122, indexed
149, constructors 40 and language/closure/loop/bigint/builtin tests pass. The
builtin test requires qjs --std. Frozen non-PGO build: `.obj-native-ir/batch3-final`.

Stage 3 performance repair: the first two full Octane rounds regressed 2.43%
plain and 2.88% cached. DeltaBlue stage isolation showed the initial call bridge
cleanup contributed already (-7.52% plain/-5.00% cached), with additional frame
entry overhead. These intermediate commits are not performance baselines.

The repair joins initialization and frame-cleanup IR regions, reads each fixed
register once per region, specializes compact call0..3 arities, keeps return
values/argv as immutable SSA snapshots, and spills them only on actual C
destructor exits. Cold resumes reload their protected state. No new C calls or
static branch weights are added. The object audit also checks that every call
opcode retains disjoint real dispatch PCs (LLVM may clone an exit).

121 compiler/native tests and extended smoke pass. Three alternating DeltaBlue
runs compare the pre-batch baseline with `.obj-native-ir/snapshots`: plain median
2034 -> 2067 (+1.62%), cached 2341 -> 2354 (+0.56%). This isolates the observed
regression repair; the final broader migration still needs full Octane timing.

Stage 4 moves root-state loading, NEXT/REBASE/action selection, cursor adjustment,
child/root return selection, arithmetic C-return stack/status handling and branch
interrupt ticks/poll continuations into IR. Normal branch outcomes keep separate
hot dispatch exits; counter reads/stores are ordinary LLVM memory operations.
The audit permits only the declared context-counter address through x28, and a
real-object mutation test rejects a store to the adjacent context field.
Root/frame terminals have narrow fixed-register/SP restoration templates.

First complete freeze `.obj-native-ir/final`: 122 compiler/native tests; both-mode standard
and extended correctness suites pass. Trace handlers and the real trace root
assemble. Native continuations compile/audit with standard ELF instrumentation.
C sources/GC rules are unchanged. Generated code contains no ordinary C calls;
six canonical native ABI return sites are counted separately from opcode returns.

Remaining handwritten assembly contains machine boundaries: root register saves,
CFI and epilogue, dispatch-table relocation/fetch/BR, bytecode decoder/register
commits, native-SP switching and internal JS-call BL/RET continuations, TOS
materialization and fixed C argument/save/restore bridges. There are no remaining
handwritten handler algorithms, ownership loops, constructor-result choices,
reference/boolean finish macros or interrupt/status policy branches in .S files
or C bridges. C runtime semantic services remain C by design.


Stage 4 follow-up removes the child-exit continuation hop by composing cleanup
into the root-exit IR graph. Native dispatch tails now share a single definition
and preserve each mode's existing opcode register (plain w23, cached-mode w9).
Interrupt ticks encode the counter's initialized/reset range; owned-header
reference decrements encode their valid count range. These are arithmetic facts,
not branch weights. Object code folds SUBS in the frame cleanup loop; the current
LLVM still emits a separate compare in some other paths.

Fixed-register frame restoration is a canonical ABI template: typed child and
previous-frame pointers select the frame, then loads target the final VM register
bank directly. This removes the extra temporary-register copies required by
reading all restore fields into SSA scalars first. Cleanup loops, ordering,
constructor choices and parent/root decisions remain IR. This template is the
retained native call-frame boundary requested by the design.

Latest freeze `.obj-native-ir/restore2`: 123 compiler/native-object tests and all
standard/extended smoke checks pass in both modes. Trace generation/assembly
passes. Seven declared native ABI return sites are counted separately. Full
non-PGO comparison of this final candidate is the remaining validation step.
