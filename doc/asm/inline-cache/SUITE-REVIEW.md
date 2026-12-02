# Broader Octane review: retained IC implementation

Requested by the user after the guard-snapshot experiment. Runtime remains
`db57c0d`; original accepted pre-IC baseline is `68a1166`, not the C interpreter.
The guard-snapshot candidate was rejected and is not used as the current result.

## Full-suite score components

Use the same final three-round cohort in [guard-snapshot evidence](evidence/guard-snapshot/octane/results.json),
with original checks, 21 bytecodes and non-PGO/non-LTO scoring. All 18 processes
stayed on AC with no sleep/wake event. Values are geometric means across the
three processes; positive percentage means a higher score. There is no new
selective rerun or discarded sample.

| Component | Retained ordinary | vs original | Retained cached | vs original |
|---|---:|---:|---:|---:|
| Richards | 2510.99 | +24.97% | 2807.64 | +15.43% |
| DeltaBlue | 2452.60 | +23.92% | 2750.33 | +16.90% |
| Crypto | 3152.31 | -3.23% | 3400.29 | -4.48% |
| RayTrace | 4707.99 | +2.72% | 4918.15 | -2.18% |
| EarleyBoyer | 5845.93 | -1.90% | 6167.98 | -2.69% |
| RegExp | 1713.32 | +15.93% | 1705.99 | -0.02% |
| Splay | 10069.18 | -3.34% | 10400.70 | -5.67% |
| SplayLatency | 27519.80 | +3.03% | 29274.20 | -0.24% |
| NavierStokes | 7599.34 | -1.86% | 7156.99 | -1.33% |
| PdfJS | 13448.66 | +0.31% | 13753.20 | -1.87% |
| Mandreel | 3243.32 | -0.14% | 3581.00 | +1.08% |
| MandreelLatency | 28760.89 | -0.96% | 31888.19 | -1.28% |
| Gameboy | 23753.87 | -1.75% | 26497.26 | -4.95% |
| CodeLoad | 42436.38 | -2.94% | 42424.37 | -2.35% |
| Box2D | 11199.62 | +7.09% | 11892.65 | -0.99% |
| zlib | 6504.95 | +0.27% | 7008.35 | -1.23% |
| Typescript | 33684.15 | -2.17% | 35769.72 | -5.58% |

Ordinary RegExp's apparent +15.93% is affected by original scores
1129/1695/1687 against retained 1709/1721/1710. Preserve the low original sample,
but do not call that percentage a stable improvement. Ordinary Box2D's +7.09%
in this cohort has original 10438/10468/10468 versus retained
11196/11240/11163. SplayLatency and MandreelLatency remain separate from
throughput. The user's earlier permission to defer GC-sensitive latency does
not turn Splay's throughput loss into a latency-only issue.

Among the other cases, Splay throughput, EarleyBoyer and Crypto are lower than
the original in every same-round pair in both modes. Those are useful follow-up
targets. NavierStokes/PdfJS also have smaller losses; Richards/DeltaBlue already
benefit substantially. These score differences identify priorities, not causes.

## Fixed-work coverage of the other eleven suites

Build separate explicit-counter copies from the retained native handlers and
retained C core, with unchanged root-CFI/register/stack/object audits and zero
normal calls. All 16 known-event calibrations pass before expanding the scan.
One fresh process per ABI runs each of Richards, DeltaBlue, Crypto, RayTrace,
EarleyBoyer, Splay, NavierStokes, PdfJS, Mandreel, Box2D and zlib: 22 valid runs.
All load the 21 original bytecodes and preserve workload/checksum code.

This first inventory includes suite setup plus exactly two deterministic body
runs per benchmark, without warmup. It is not a timed-region profile, and setup
can dominate tiny/fast bodies. Counts guide follow-up work; they are not a
ranking of CPU time or an estimate of scored speedup. Latency names share their
suite body rather than being separate test registrations.

| Suite | Named read entries (ordinary) | Own hits | Own fraction | Special entries | Original IR routes |
|---|---:|---:|---:|---:|---:|
| Richards | 410798 | 323917 | 78.85% | 81257 | 57 |
| DeltaBlue | 674776 | 443283 | 65.69% | 225639 | 57 |
| Crypto | 1268197 | 1101825 | 86.88% | 153608 | 6935 |
| RayTrace | 1953136 | 1571368 | 80.45% | 375704 | 59 |
| EarleyBoyer | 3667579 | 3661458 | 99.83% | 384 | 71 |
| Splay | 1431048 | 1345873 | 94.05% | 79516 | 58 |
| NavierStokes | 7452 | 1573 | 21.11% | 363 | 57 |
| PdfJS | 4688076 | 2541000 | 54.20% | 576846 | 1034849 |
| Mandreel | 775158 | 675001 | 87.08% | 79912 | 14323 |
| Box2D | 17313932 | 16656608 | 96.20% | 648232 | 57 |
| zlib | 21882 | 15583 | 71.21% | 474 | 115 |

The cached run has the same principal distribution; keep exact per-op samples
for small differences in classification. EarleyBoyer is 99.83% own hits,
Splay 94.05%, Box2D 96.20%. Further optimizing only prototype-method completion
will touch little of EarleyBoyer's named-read work. The common own-hit path,
its field stores and metadata access are the next broader candidates. No guard
is removed on the strength of frequency alone.

## Actual C boundary: PdfJS and controls

A second diagnostic copy adds fixed-storage counters *inside the existing*
`js_asm_rt_get` C helper, grouped by original receiver tag/class and atom name.
It retains no atom, receiver or value, and runs no JS callback to obtain a name.
All groups fit the 512-entry table; names are limited to 63 UTF-8 bytes.
This adds no production code or per-bytecode call. It observes this explicit
interpreter boundary, not every C call in the engine. Again, setup and two body
runs are included and printed times/scores are not used for acceptance.

PdfJS's 1034849 original-IR routes must not be counted as C calls. Actual
`js_asm_rt_get` calls are 34041 in both ABIs:

| Receiver/query | Calls |
|---|---:|
| Integer `.charAt` | 32132 |
| Float `.charAt` | 1278 |
| Object class 23 `.byteLength` | 150 |
| Function `.prototype` | 148 |
| Object class 23 `.subarray` | 133 |
| Object class 23 `.buffer` | 104 |

The unmodified PdfJS source tests `if (command.charAt)` around line 17378;
these numeric property queries are not 33410 calls to a charAt builtin.
String prototype/method lookup largely already stays in the original IR.
Do not propose a million-call C bridge elimination based on the route counter.
A future primitive-number lookup/missing-result optimization must preserve
current realm/prototype changes and the original receiver for getters.

Controls in the same diagnostic (cached): Splay 182, EarleyBoyer 197, Crypto 183,
Mandreel 187 C-helper calls. 148 `.prototype` queries are common setup work.
C field-read fallback therefore does not explain millions of own hits in
Splay/EarleyBoyer, and these small counts do not exclude allocation, GC, calls,
keyed helpers or other engine C work.

## Follow-up and acceptance

Prioritize the ordinary own-hit path on EarleyBoyer and Splay, examining actual
instruction/dependency work and the current 64-byte feedback-site footprint.
V8's split of compact hot feedback from richer handler data is a relevant
representation reference; any implementation still needs canonical publication,
weak lifetime, class/key/layout, OOM and both-ABI proofs, followed by a coherent
performance batch. This report does not authorize unchecked indexing, dropping
class guards or manual code-position tuning.

PdfJS's numeric charAt queries are a concrete lower-frequency C boundary to
consider after the common path. Crypto needs setup/GC and timed body separated
before attributing its score loss. Keep the complete IC objective and original
performance baseline open. All scripts, raw counts and diagnostic-source patch
are in [suite-inventory evidence](evidence/suite-inventory/validation.json).
