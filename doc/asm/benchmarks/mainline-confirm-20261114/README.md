# Final cached cohort and fusion decision

Frozen opcode-first fusion implementation cb46a23, repository HEAD 87562db.
Three cached variants: accepted pre-port c692549, repaired/no-fusion 5e8254f,
and opcode-first fusion. Nine valid complete non-PGO processes, three rotating
rounds; each variant occupies each ordering position once. Handlers O3, C O2,
compact-call inlining off, no PGO/LTO or static IR branch weights. Default GC
thresholds, heap limits, triggers, warmup/adaptive work and scoring are unchanged.

The same 21 offline bytecodes load, with zero source loads and one runtime per
complete original suite. Both latency metrics remain in official version-9
scoring. All source/binary/bytecode hashes and wall/monotonic gates pass; all
samples remain, including low RegExp in the first fusion run. No compiler,
correctness check or other benchmark runs concurrently.

| Stage | Rounds | Median | CV | Median / pre-port |
| --- | --- | ---: | ---: | ---: |
| Pre-port | 8683 / 8597 / 8525 | 8597 | 0.92% | — |
| Repaired, no fusion | 8945 / 8733 / 8830 | 8830 | 1.20% | +2.71% |
| Opcode-first fusion | 8783 / 8863 / 8941 | 8863 | 0.89% | +3.09% |

No-fusion/pre-port paired changes are +3.02% / +1.58% / +3.58%. Fusion/no-fusion
total changes are -1.81% / +1.49% / +1.26%, with a +0.37% median ratio. The
fusion increment does **not** establish an overall gain. Its SplayLatency
median is +20.70% versus no fusion, while several throughput cases regress;
retain the formal total and the full latency distribution rather than using
that total alone to accept the increment.

| Fusion / no fusion | Median | Paired changes | CV no fusion / fusion |
| --- | ---: | --- | --- |
| zlib | -1.84% | -1.84% / -1.78% / -1.99% | 0.95% / 1.06% |
| NavierStokes | -1.02% | -1.22% / -1.42% / -0.20% | 0.20% / 0.52% |
| PdfJS | -1.26% | -0.87% / -2.21% / -0.78% | 0.30% / 0.63% |

**Decision: keep captured fusion off by default.** Guard reordering reduces
the focused median gap, but this complete confirmation still shows consistent
case losses. The final accepted default is the `repaired_tos` control, not
`current_tos`; those immutable historical labels describe the variants when
this cohort was frozen. No instruction-level mechanism is claimed to explain
every remaining case difference. Speculative miss checks and a separate
producer continuation remain concrete costs; fewer dispatches on a matched
sequence are insufficient to establish interpreter-wide value.

The implementation remains available with `ASM_CAPTURED_FUSION=y` (generator
`--fuse-captured-branches`) for further work. Plain and trace modes do not enable
it. The [final default identity and checks](../mainline-default-20261114/README.md)
connect freshly rebuilt defaults to the measured no-fusion controls, including
linked runner code/data/symbols and unchanged support objects. All 250 opcode
handlers remain IR-generated; disabling fusion does not restore handwritten
opcode semantics. Current source/binary identities and configuration-cache
checks accompany that decision.

The [earlier complete cohort](../mainline-accept-20261114/README.md) provides
same-cohort ordinary and cached results for the final default: plain 7990 ->
8272 (+3.53%), cached 8631 -> 8878 (+2.86%). This separate cached confirmation
is 8597 -> 8830 (+2.71%). Do not combine absolute scores across cohorts or
quote the disabled fusion variant's totals as final-default performance.

Full [case medians](cases.md), CVs, paired changes, raw samples and stdout are
retained. `archive.py` verifies complete rounds, exact score/load sets, clock
status and engine/binary/bytecode identity before publishing the evidence.
The original C-only interpreter is not a timed variant in these cohorts.
