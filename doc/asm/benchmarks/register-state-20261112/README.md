# Reserved-register selection for VM state

The selected candidate moves VM state from x19 to x27, keeps runtime in x24,
and derives the constant-pool pointer from `state->b->cpool` when needed.
Ordinary state reads use `llvm.read_register` plus normal GEP/load and compile
to direct x27 addressing without a snapshot MOV. No LLVM patch or new intrinsic
is needed. Final freeze is `.obj-register-state/adopted`; `code-proof.json`
checks its handler, assembly-root and linked qjs text against the timed compact
candidate byte for byte. This is not a proven whole-program performance win.
Source commit: `a293258`, based on `f1c2b8b`; native changes are also archived
in `source.patch`. The two unadopted alternatives retain their own patches.

## Why this register

Register numbers x20 through x28 are ordinary callee-saved GPRs under the C ABI.
Their existing VM roles already consume nine registers, plus x19. Moving state
therefore requires deriving one value or redesigning dispatch.

The existing 21-file Octane trace from `frequency-migration-20261110` counts
58,409,380,265 instructions. It is an older counter build with TOS disabled and
adaptive iteration counts, so these are selection heuristics, not CPU shares or
a new release profile:

| Candidate to derive | Observed share / scope | Additional work |
| --- | --- | --- |
| Constant pool, formerly x27 | push_const*/fclosure*: 15,467,061, 0.02648% | Two pointer loads per access; remove pool installation/restoration at frame boundaries |
| Runtime, x24 | Call opcodes: 380,231,138, 0.65098% | One ctx->rt load at each of three native frame operations; not all counted calls enter that path |
| Arguments, x26 | get/put/set_arg*: 4.83618% | Derive argument buffer on frequent reads and writes |
| Locals, x25 | Local operations: 25.99085% | Derive local buffer on frequent reads and writes |
| Context, x28 | Branch/poll and native-call boundaries | Adds dependent lookup to interrupt polling as well as frame/C work |
| Dispatch, x22/x23 | Used at every ordinary/cached dispatch | One base is possible, but needs extra address work or table-state updates at cache transitions and C/resume boundaries |

Runtime is **not cold**. The rejected-as-default x24-state candidate is kept as
an empirical control, not merely dismissed from static counts. Both dispatch
tables retain their existing three-instruction fetch/load/BR. A single-base
dispatch design was analyzed, not implemented or benchmarked in this batch.

## Register and LLVM conflict audit

| Registers | LLVM / platform concern | Policy here |
| --- | --- | --- |
| x0-x7 | C parameters/results | Explicit scalar entry/exit lanes; x0/x1 own the optional cached JSValue |
| x8 | C indirect aggregate-result address | Generated functions return void; no aggregate-return ABI; short boundary scratch/lane only |
| x9-x15 | Caller-saved temporaries | LLVM allocation / declared terminal scratch, no persistent VM roots |
| x16/x17 | Linker veneer/PLT scratch | No persistent VM roots; existing short bridge/return temporaries remain audited |
| x18 | Darwin/platform register; ShadowCallStack may also use it | Reserved, never used as a VM bank |
| x19 | LLVM may use it as an extra native stack base pointer | No live VM bank and no x19/w19 instructions in generated handlers; root assembly still preserves its physical C-ABI slot |
| x20 | PC; Swift self convention can use this register | +reserve-x20; no Swift calling convention |
| x21 | VM SP; Swift error convention can use this register | +reserve-x21; only explicit audited SP commits |
| x22 | Ordinary dispatch; Swift async conventions can use it | +reserve-x22; normal C calling convention |
| x23 | Cached dispatch, or plain w23 opcode scratch | +reserve-x23 |
| x24 | Runtime | +reserve-x24; retained across C and ordinary JS calls |
| x25/x26 | Locals / arguments | +reserve-x25/+reserve-x26 |
| x27 | VM state; Graal can reserve x27/x28 | +reserve-x27; no Graal calling convention |
| x28 | JSContext; Arm64EC/LFI have special uses | +reserve-x28; Windows, Arm64EC, LFI and arm64e are outside the supported target gate |
| x29/x30/SP | Root unwind frame / LR / native stack | Physical assembly boundaries and inherited CFI; arbitrary compiler reads/writes rejected |
| v8-v15 aliases | C callee-saved SIMD state | No persistent VM bank; compiler use rejected by existing machine audit |

The generated LLVM functions use the ordinary scalar C calling convention as a
compiler container, no ordinary LLVM calls/returns, and explicit terminal asm.
Private JS calls still use the existing native BL/RET protocol. Profiling objects
are tested separately. No Swift/Graal/Windows/SVE/SME function ABI is enabled.
The compiler target gate now rejects custom architecture spellings rather than
accepting every `aarch64*`/`arm64*` prefix.

Primary sources:
[AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst),
[LLVM register reservations and BP](https://github.com/llvm/llvm-project/blob/main/llvm/lib/Target/AArch64/AArch64RegisterInfo.cpp),
[AArch64 calling conventions](https://github.com/llvm/llvm-project/blob/main/llvm/lib/Target/AArch64/AArch64CallingConvention.td).

## x28 bug investigation

Three issues must be distinguished:

* [#111379](https://github.com/llvm/llvm-project/issues/111379): fixed registers
  were still saved/restored by function prologues/epilogues. This affects more
  than x28 and the issue is closed. The exact local-variable reproducer on
  Apple Clang 21.0.0 emits MOV/RET without a save/restore in this experiment.
* [#60740](https://github.com/llvm/llvm-project/issues/60740): a global x28
  register variable without the appropriate reservation used to crash the
  backend. This is distinct from inability to reserve x28.
* [#241605](https://github.com/llvm/llvm-project/issues/241605): compiler writes
  to reserved global-register variables can be hoisted/speculated; the issue
  mentions Apple Clang 21 too. Our persistent-bank writes remain side-effecting
  terminal assembly, not `llvm.write_register`/C global-register assignments.
  The auditor rejects any such writes elsewhere, including w20-w28 aliases.

`probe.py` tests named reads x20 through x28: all nine compile directly to
`ldr x0, [xN, #72]`, with no MOV or stack save. Both 64-bit and 32-bit pressure
probes exercise x28 without reservation and avoid x28/w28 with `-ffixed-x28`.
These checks do not establish universal absence of compiler bugs. They confirm
the tested lowering on this toolchain; the full object audit remains mandatory.

## Correctness and reproduction

131 compiler/build/object checks pass, including Mach-O/ELF instrumentation
objects. New mutation checks cover unauthorized writes to every x20-x28 bank
and its w alias. State-load mutations cover undeclared banks/offsets, readonly
stores and CFG-merged aliases after direct-register addressing.

All candidates, in plain and cached modes, pass the raw 14,292 checks,
differential 16,399/checksum 3225258874, JS calls 210 with ordinary/base-constructor
C fallback counts zero, TOS 1,738, binding/numeric/protocol checks, ownership 421,
interrupt/reentry 34, frame fallback 1,792, comparisons 3,153, truthiness 122,
indexed 149, constructors 40 and upstream language/closure/loop/bigint/builtin
smoke. Existing unrelated async/rest integration failures are not claimed fixed.

C runtime/GC/layout constants remain unchanged. Only assembler-guarded register
aliases in the generated header differ. The freezing harness permits this only
with `--allow-assembler-layout`, checking the identical C-visible prefix and a
guarded define-only suffix. All other C/header bytes must match e05db22. Native
root saves/CFI describe physical registers, independently of their new VM roles.

```sh
python3 -m unittest discover -s tools/asmgen -p 'test_*.py'
python3 doc/asm/benchmarks/register-state-20261112/probe.py .obj-register-probes
python3 doc/asm/benchmarks/layered-migration-20261111/build.py .obj-register-reproduce \
  --artifact-root ../quickjs-llvm-handlers --allow-assembler-layout
python3 doc/asm/benchmarks/native-continuation-ir-20261112/extra.py .obj-register-reproduce
```

Timing runs are serial, with no concurrent compile/correctness jobs, PGO/LTO
off, handler O3 and the same C O2 objects. Fixed work uses five alternating
rounds, fresh processes and matching checksums. Isolated Octane uses three
alternating rounds and all 21 original bytecode loads. All samples remain;
no full-suite total or PGO result is claimed for this batch.

## Measurements and adoption

Raw tags: `original` is d534f07's direct assembly loads; `snapshot` is 7e5b45a's
x19 MOV plus IR loads; `runtime` derives runtime and uses x24 for state;
`constants`/`packed` derive the pool and use x27 for state. The raw tag `selected`
in the second cohort is the **unadopted legacy-lane experiment**: it preserves
the former context x6 and SP/LR x9/x10 lanes, leaving unused pool lanes. The
adopted compact variant binds its logical arguments consecutively, using x5
for committed context and x8/x9 for native SP/return continuation. This is a
private terminal ABI, not a change to C helper parameters or JS call semantics.

The legacy-lane variant has mixed results: its cached DeltaBlue score is better
than compact in the repeat, but cached call0/missing-argument time is worse by
about 2.7%/7.9%. It does not show a consistent benefit warranting unused lanes
and special binding rules; the simpler compact lowering is adopted. No variant
is claimed to dominate every workload.

The first five-round, ten-million-iteration cohort gives these CPU-time changes
against `original` (positive means slower):

| Case | Runtime-derived plain / cached | Pool-derived plain / cached |
| --- | ---: | ---: |
| call0 | +0.41% / +4.25% | -1.40% / -1.42% |
| method3 | +3.82% / +1.30% | -1.03% / +1.03% |
| Missing arguments | +0.83% / -9.36% | +0.84% / -8.77% |
| Eight locals | -4.27% / -5.39% | -3.16% / -2.95% |
| Constructor | +0.07% / +0.84% | +0.17% / +0.65% |
| Repeated 1.25 constant | -0.60% / -1.44% | +0.20% / +0.78% |
| Loop control | -0.28% / +0.36% | -0.51% / -0.16% |

In the second five-round call cohort, the same compact binary's cached call0
is -0.69%, method3 +1.34%, missing arguments +0.18%, constructor +1.69%, and
constant +0.61% against its contemporaneous original. Missing-argument and
constructor samples vary materially between cohorts. The results support
keeping runtime resident, but do not establish a universal per-call speedup.

Twenty-million-iteration state tests, five rounds, compact/original CPU time:

| Case | Plain | Cached |
| --- | ---: | ---: |
| Rest | -0.63% | -2.31% |
| Closure read | +2.70% | -0.46% |
| Closure write | -0.13% | -0.43% |
| Ordinary call control | -0.34% | +1.80% |

The same cohort's snapshot variant has cached rest +9.88%. Direct addressing
therefore recovers that observed loss, while the plain closure-read +2.70%
remains an unfavorable sample and is not omitted. The second state cohort tests
the legacy-lane alternative, not the adopted binary; its data are archived but
not substituted for compact results.

Three-round isolated Octane score changes against each cohort's `original`:

| Cohort / variant | DeltaBlue plain / cached | Typescript plain / cached |
| --- | ---: | ---: |
| First: snapshot | -1.30% / -2.02% | -0.10% / +0.19% |
| First: runtime-derived | -0.95% / -1.26% | +0.03% / -1.04% |
| First: compact pool-derived | -0.45% / -2.82% | +0.40% / +0.22% |
| Repeat: snapshot | -0.05% / -1.98% | +0.07% / -0.30% |
| Repeat: same compact pool-derived | +0.61% / -1.60% | +0.28% / -0.66% |
| Repeat: legacy lanes | +0.66% / -0.59% | +0.53% / 0.00% |

Cached DeltaBlue remains about 1.6–2.8% below the original direct-load version.
No overall Octane total, stable performance-baseline advance or GC-only cause
is claimed. Code placement/register allocation change with these native ABI
variants; removing the MOV is not evidence that every regression must vanish.
All samples, including slow controls, remain in the archives and `analysis.json`.

`call-micro.py` reproduces call cohorts with explicit `--case` and `--variant`
arguments; the existing state-load `micro.py` reproduces rest/closure cohorts.
Use five rounds and the iteration counts above. `tools/bench-asm-codegen.py`
uses `--suite DeltaBlue`/`--suite Typescript`, `--rounds 3 --order alternate`,
the unchanged 21-file directory and frozen runners identified by metadata.
`report.py` verifies/archives existing outputs and never starts timing jobs.
