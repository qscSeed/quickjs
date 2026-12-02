# Dense element completion: white-box diagnosis and rejected candidates

Accepted runtime parent: `5ac716c`; pre-sparse reference: `d4e4fe6`. Both
candidates below are rejected. Production handler code is restored byte for
byte; the retained change adds alternating dense/non-fast-array coverage and
keeps the full diagnostic evidence. No new overall Octane score is claimed.

## What actually changed

The original NavierStokes workload uses ordinary `new Array(size)`, not
TypedArray. Its steady-state numeric reads/writes normally use dense elements.
The sparse-array addition placed a descriptor hash loop and a separate owner/
result completion in the same LLVM functions as dense/typed access.

For a cached get_array_el with integer key, Array receiver, in-bounds index,
immediate result and receiver refcount above one, a recorded native control-flow
trace has 28 instructions / 7 branches in d4e4fe6 and 29 / 8 in 5ac716c. The
additional instruction is an unconditional branch between load and cleanup.
These traces specify all their branch assumptions; they are not general CPU
simulations or measurements of every dynamic handler invocation.

A separate fixed-work C driver evaluates the same small JS closure, initializes
one dense 1,024-element array, warms 10,000 iterations, then measures exactly
4,000,000 indexed reads or writes. It verifies the numeric result. macOS
proc_pid_rusage snapshots bracket JS_Call; construction/compilation/teardown
are outside the window. This is an unscored diagnostic, not modified Octane.
Three rotating rounds use frozen d4e4fe6, accepted 5ac716c and each candidate.

In the first cohort, accepted versus pre-sparse adds 0.9937/0.9932/1.0002
retired instructions per read, and 1.0032/1.0124/0.9943 per write. This agrees
with an approximately one-instruction increment. It does not prove that this
increment alone causes the previously isolated NavierStokes -0.73% score.
Cycles do not scale in direct proportion to instruction counts.

## Candidate A: one checked slot and common completion

Dense and sparse paths merge their proven SLOT values before one read retain/
finish or existing-value store replacement. The verifier recursively checks
all slot-merge inputs; tests reject hidden raw descriptor pointers and pointer
arithmetic on a merged checked slot. No new ABI, assembly or C call is added.
The cached immediate read returns to 28 instructions / 7 branches.

All 207 generator tests pass. Both native modes pass 253 sparse/alternating
checks, 2,968 keyed checks, 421 owner checks and 27,092 raw-bytecode checks.
Each complete test262 run has the exact upstream 19/52,644 failure records,
47 exclusions and 903 skips. Both modes pass ASan with default and zero
quarantine; C-interpreter fixture passes 252 checks.

Retired instructions fall by about one per micro read/write, but the fixed
original-workload phase does not establish a NavierStokes improvement:

| Cached fixed selected phase versus 5ac716c | Instructions | Cycles |
|---|---:|---:|
| NavierStokes | -0.87% | +1.08% |
| Crypto | -0.03% | +0.69% |
| Typescript | +0.23% | +0.23% |
| Splay | -0.10% | +0.30% |
| Gameboy | -0.01% | -0.85% |

NavierStokes cycle pairs are +1.74/-0.25/+1.77%. The write micro has a retained
third-round +42.71% cycle outlier; all samples are included. Its instruction
saving is not presented as a stable latency or throughput improvement. Reject
the candidate rather than promoting it on fewer instructions alone.

## Candidate B: separate sparse IR region

A closed elements continuation ABI preserves the original stack/cache operands
and consumes no second feedback operand. A new native tail branch enters a
separate IR function; it revalidates receiver/key/class and performs the existing
checked hash lookup and owner completion. Its fallback uses the same semantic
service. Dense/typed handler functions no longer contain the sparse hash loop.
There are no normal calls or extra hot dense-path branches, and no hand padding,
order files or static branch hints. The specified dense read is again 28 / 7.

All 208 generator tests pass, including closed operation/stack-effect checks,
duplicate feedback-decode rejection and retained-owner boundary checks. Native,
C, full test262 and four ASan fixture runs pass as above. Every new function
passes the existing inherited-root/register/object audits without relaxation.

| Cached fixed selected phase versus 5ac716c | Instructions | Cycles |
|---|---:|---:|
| NavierStokes | -0.91% | -0.77% |
| Crypto | +3.81% | +3.80% |
| Typescript | -0.11% | +0.10% |
| Splay | -0.09% | +0.45% |
| Gameboy | -0.20% | +0.47% |

NavierStokes cycle pairs improve -1.23/-0.74/-0.34%, but Crypto worsens
+4.46/+2.36/+4.59%. Repeated type/class validation and the extra sparse tail
boundary add real executed work to the now-native sparse accesses. The dense
micro also illustrates context dependence: fewer instructions accompany +1.22%
read cycles and +0.55% write cycles in this cohort. Reject this tradeoff.

## Retained state and next work

Neither candidate passes the preliminary performance gate, so do not spend
another full Octane cohort on either. The previously reported accepted scores
and unresolved component deficits remain unchanged. In particular, do not claim
that NavierStokes has been repaired or that every difference is GC/noise.

After restoring the accepted generator, both normal and cached regeneration
have byte-identical code/data/unwind sections, relocations, symbols and generated
assembly bridges compared with the frozen accepted image. The restored 205-test
generator suite passes. The new fixture deliberately alternates dense and
non-fast receivers at one bytecode site; it passes 253 checks in each native
mode, 252 in C and four native ASan runs. No new runtime instruction is retained.

Prioritize the larger cached Typescript/Splay/CodeLoad costs next. A useful next
diagnosis is feedback allocation/learning in cold functions: the local V8
reference JSFunction::InitializeFeedbackCell (src/objects/js-function.cc around
lines 715-747) distinguishes the cases needing a vector now from lazy allocation
using an interrupt budget. The current host allocates on its first eligible
feedback preparation. Measure the affected work/lifetimes before selecting a
threshold or claiming an improvement; hotness and ABI/layout costs matter.

All heavy validation and performance jobs in this follow-up exclusively hold
/Users/wangyimin/workspace/meituan/PERF_STATUS.json. A busy/unknown state defers
execution; the same file is updated in place and released to idle after the
owned child exits. Fixed-work measurements run serially under AC/caffeinate,
with unchanged source/binary hashes, no sleep/wake or overlapping compilation/
validation, and no competing VS Code search storm. Selected-suite snapshots
include selected setup/teardown; they are not official timed-region scores.
Complete candidate patches, code/CFG traces, micro/phase samples, native manifests,
correctness logs and restored-code proof are in the [evidence](evidence/element-completion/provenance.json). Raw patches/assembly and large JSON files use lossless gzip.
