# Repeat of class-based dispatch after background tasks were closed

The preceding interrupted repeat was stopped and discarded after the user closed other tasks. This fresh repeat uses the exact four frozen Octane executables from the earlier class-dispatch comparison. Every binary hash matches the previous cohort. The old engines are 69237ec; the new engines are 1b60508. C uses O2 and generated handlers use O3, with PGO and LTO off. Ordinary and top-of-stack cached engines both execute offline bytecode.

Four rounds run serially. The starting executable rotates by one position each round, so each executable occupies every run position once. All 16 fresh processes loaded the same 21 bytecode files and passed every suite. Scores use the original Octane version 9 calculation, including latency components. Every timed sample is retained.

| Mode | Old scores | New scores | Old median | New median | Paired score change | Throughput change |
|---|---|---|---:|---:|---:|---:|
| plain | 8021 / 8079 / 8222 / 8263 | 7870 / 8247 / 8248 / 8147 | 8150.5 | 8197 | -0.23% | -0.57% |
| tos | 8905 / 8756 / 8886 / 8902 | 8848 / 8782 / 8733 / 8865 | 8894 | 8815 | -0.62% | -1.03% |

Before this cohort, the measured CPU idle fraction was 86.13%. AC power was connected, and the thermal report had no warning. The preflight snapshot is retained in the measurement data.

Paired changes geometrically average the four within-round new/old ratios. Throughput changes geometrically average all within-round ratios of the 15 throughput components. Median changes and every per-round ratio are retained in [measurements.json](measurements.json).

All results in this report come from the fresh cohort. Earlier cohorts are excluded. Binary hashes, source hashes, input hashes, run order, durations, power and thermal reports, and all component scores are in the measurement data.

Both ordinary and cached totals remained within narrower ranges than the earlier cohorts. The paired changes in this fresh cohort were -0.23% ordinary and -0.62% cached. Across throughput components the changes were -0.57% and -1.03%. The previous -9.05% cached result did not repeat. These samples do not show a clear overall performance gain for class-based dispatch.
