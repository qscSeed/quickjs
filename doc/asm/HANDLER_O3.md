# O3 for generated handler IR

Date: 2026-11-10. Change: `7dd573a`.

The native handler compiler now passes `-O3` to Clang instead of `-O2`.
This applies to plain and cached handlers, including subsequent standard PGO
builds. C runtime optimization flags remain unchanged. No paired-read
experiment, static branch weights, PGO, LTO or tail-duplication override is
included in this comparison.

## Matched complete-suite measurements

Only the generated handler object changes within each mode. O2 and O3 use
byte-identical input LLVM IR and bridge assembly, the same 32 non-handler
library objects, natural Make archive order, runner source and link options.
The frozen O2 controls come from the preceding paired-read experiment's
**control** variants, not its forced-pair variants. O3 binaries are independently
frozen before timing. Earlier benchmark scores are not reused.

Twelve valid runs execute serially: three rounds, four variants. Each run uses
the same complete Octane sequence and 21 bytecode files, with zero workload
source reads. No build or regression tests run during the timing loop.

| Mode | O2 total median | O3 total median | Change | O2 / O3 sample CV |
| --- | ---: | ---: | ---: | ---: |
| Plain | 7738 | 7722 | -0.21% | 0.70% / 0.65% |
| Top-of-stack cache | 8104 | 8203 | +1.22% | 0.65% / 0.17% |

Plain O2 totals: 7656, 7738, 7758; O3: 7722, 7720, 7808.
Within-round changes are +0.86%, -0.23%, +0.64%. The negative ratio of score
medians and mixed paired changes support treating plain mode as effectively
tied, not as a demonstrated repeatable regression. In particular, the first
round's +0.86% is not the final three-round result.

Cached O2 totals: 8078, 8104, 8179; O3: 8213, 8185, 8203.
Within-round changes are +1.67%, +1.00%, +0.29%. All three changes are positive,
although their shrinking magnitude and the rising control score limit the
strength of conclusions from three local rounds.

| Component | Plain change | Cached change |
| --- | ---: | ---: |
| zlib | +3.14% | +3.81% |
| CodeLoad | -0.17% | +2.54% |
| Mandreel | +0.46% | +1.84% |
| RayTrace | +1.85% | +1.43% |
| NavierStokes | +0.20% | +0.49% |
| PdfJS | 0.00% | +0.19% |
| Box2D | +1.92% | -1.37% |
| Typescript | -1.74% | +0.14% |
| SplayLatency | +0.27% | +5.39% |

These are ratios of three-score medians, not per-round speedup medians.
Several components are volatile: plain Typescript CV is 2.61% / 4.12%, cached
Box2D 0.77% / 2.89%, and cached SplayLatency 7.30% / 4.49%. Do not present their
median changes as established stable gains or losses. All component logs,
scores and CVs are preserved in the evidence.

The machine is unpinned and the order rotates rather than randomizes. Cached
O2 precedes O3 in every round, so order is not fully balanced. These measurements
show a local cached-mode benefit and no clear plain-mode total benefit; they
do not establish a general improvement across machines or workloads.

## What O3 changed

| Generated module | O2 text bytes | O3 text bytes | Change | O2 / O3 dispatch sites |
| --- | ---: | ---: | ---: | ---: |
| Plain, 96 functions | 8848 | 9696 | +9.58% | 138 / 159 |
| Cached, 192 functions | 17660 | 19052 | +7.88% | 289 / 318 |

Native instruction bodies differ in 32 of 96 plain functions and 65 of 192
cached-module functions. For example, plain `add` grows from 168 to 200 bytes.
O3 duplicates the floating addition/result/dispatch sequence on a mixed numeric
path, replacing a jump to a shared sequence. This is a concrete example of
the speed/size tradeoff, not a claim that it accounts for a particular suite's
score change. LLVM's default tail duplication remains enabled.

The materialized `get_array_el` entry still loads the two tags before the
guard and the receiver/index payloads afterward. O3 has not automatically
formed the cross-guard operand `ldp` pairs discussed in the preceding
diagnosis. Its existing array-element payload/tag load remains paired.

## Validation and resulting build

The existing 62 compiler/build checks pass, including native ABI/CFI audits
and compile-time ELF checks. Both complete O3 modules pass the native audit
with zero normal handler calls/returns. Per mode, runtime validation passes:

- 11,910 raw-bytecode checks and 16,399 differential cases, checksum 3225258874;
- 210 JS-call, 244 ownership and 34 interrupt checks;
- all 11 directed JS suites and the 10 standard upstream suites.

The comprehensive interpreter suite still fails at the previously documented
`test_for_await` close-order assertion in both modes: `next,close-start,after`
instead of `next,close-start,close-end,after`. This is the same issue previously
established on the C baseline; the comprehensive suite is not reported as
passing. No new sanitizer or full Test262 run is claimed. Generated LLVM
accesses remain outside sanitizer instrumentation.

The requested O3 default is retained. The normal cached-mode Make build is
also rebuilt after timing, so the workspace executable uses the changed
compiler path. Changing the compiler source invalidates the native-artifact
fingerprint, and manifests record the actual `-O3` command.

[Raw evidence and reproduction](benchmarks/handler-o3-20261110/README.md).
