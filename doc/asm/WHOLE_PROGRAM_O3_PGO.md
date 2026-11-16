# Whole-program PGO with O3 handlers

Historical 96-handler checkpoint. The current 250-handler implementation is
measured separately in the [2026-11-16 whole-program PGO report](benchmarks/whole-program-pgo-20261116/README.md).

Date: 2026-11-10. Engine checkpoint `056acac`, based on O3 change `7dd573a`.
This resumes whole-program PGO at the user's request, covering all target C
translation units and the current 96 generated operation descriptions.

## Scope and validation

Both groups compile generated handler IR with O3. C optimization remains O2;
the experimental group adds standard LLVM PGO to C and handlers together.
The off group is byte-identical in executable native text to the preceding
O3 non-PGO controls. Neither group forces paired operand reads, adds static
handler weights, enables LTO or overrides LLVM tail duplication. Root assembly
native text is unchanged. Native handler audits pass with zero normal calls
and returns in both storage modes.

Each mode is trained independently on the existing complete 21-file Octane
bytecode corpus. Small auxiliary profiles cover differential/raw/call/ownership/
interrupt tests and qjsc/standalone hello. Bootstrap profiles are excluded.
Standard `llvm-profdata` merges the profiles; profile-use builds complete
without stale/mismatched-CFG diagnostics. No old O2 handler profile is reused.
Twenty-nine library C objects contain training counters; data-only objects
need not have counters. Both qjs.o and qjsc.o also contain counters in training.
All profile-use library/entry objects and timed binaries are counter-free.

The merged profiles contain 2229 C symbol names after normalizing private
translation-unit prefixes, 753 with nonzero counter sums in each mode.
Generated-function records are 96/96 executed for plain and 190/192 for cached.
These counter sums are not call counts or CPU-time shares, and the normalized
C-name count is not directly comparable with older reports counting raw
translation-unit-qualified names.

Per mode, the training and profile-use builds pass 11,910 raw-bytecode checks,
16,399 differential cases (checksum 3225258874), 210 JS-call, 244 ownership and
34 interrupt checks. Profile-use builds also pass all 11 directed JS suites
and ten upstream suites. Both comprehensive interpreter runs retain the known
`test_for_await` close-order failure previously established on the C baseline;
they are not reported as passing. Training and profile-use qjsc both compile,
link and execute standalone hello. No new sanitizer/full Test262, runtime ELF
or runtime unwinder result is claimed.

## Complete Octane results

Sixteen valid runs execute serially: four rounds of four frozen binaries.
Forward and reverse order alternate, so each off/PGO pair runs twice in each
order. The comparison records and checks its planned and actual order.
All runs load the same 21 bytecode files with zero workload source reads.
There is no build or other regression workload alongside the timing loop.

| Mode | Off scores | Whole-program PGO scores | Off median | PGO median | Change |
| --- | --- | --- | ---: | ---: | ---: |
| Plain | 7775, 7631, 7112, 7791 | 8146, 7532, 6899, 8030 | 7703 | 7781 | +1.01% |
| Cached | 8299, 8137, 8100, 8337 | 8689, 8812, 8398, 8766 | 8218 | 8727.5 | +6.20% |

Cached within-round changes are +4.70%, +8.30%, +3.68%, +5.15%: all positive.
Total-score sample CV is 1.43% off and 2.15% PGO. This supports a local
cached-mode improvement on the trained Octane corpus, with material variation.

Plain within-round changes are +4.77%, -1.30%, -3.00%, +3.07%. Total-score CV
is 4.20% off and 7.42% PGO, far larger than the +1.01% median difference. These
measurements do **not establish a stable plain-mode benefit**. All valid runs
are retained; low scores are not discarded to improve the result.

Other browser/window applications were observed consuming CPU during the
plain-score variation. A load-average snapshot and thermal state are retained;
no thermal/performance warning was reported. This makes interference plausible
but does not establish its causal contribution to any individual result.
CPU frequency/core assignment is unpinned. Training and evaluation use the
same corpus, so no held-out/general-workload gain is claimed.

Selected cached component changes, using ratios of four-score medians:

| Component | Change |
| --- | ---: |
| EarleyBoyer | +14.30% |
| CodeLoad | +12.95% |
| Splay | +12.29% |
| PdfJS | +10.45% |
| Crypto | +8.89% |
| zlib | +6.70% |
| NavierStokes | -1.99% |
| Mandreel | -4.60% |
| MandreelLatency | -3.14% |

The total improvement is not an all-components win. Full component values,
medians and CVs are retained, including the much noisier plain results.

## Generated code and resulting workspace

| Native text | Off bytes | PGO bytes |
| --- | ---: | ---: |
| Plain C core | 717244 | 644780 |
| Cached C core | 717244 | 644416 |
| Plain generated handlers | 9696 | 8920 |
| Cached generated handlers | 19052 | 17204 |

These are code-size measurements, not isolated explanations of speed gains.
Unlike the older 28-description experiment, this two-group comparison does
not isolate C PGO from handler PGO using a matched handler-only control.

The final top-level qjs/qjsc/library are the validated cached full-PGO build.
PGO remains an explicit Make option; the source default is O3 handlers with
the existing C flags. Profiles, frozen executables and full objects remain in
`.obj-handlerc-o3-full-pgo` locally. Historical scores from other batches are
not substituted for same-batch controls.

[Evidence and reproduction](benchmarks/whole-program-o3-pgo-20261110/README.md).
