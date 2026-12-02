# Cell-lifetime diagnostic evidence

See [the study](../../CELL-LIFETIMES.md). These are unscored event counts, not
performance images or a claim of fixed-workload elapsed improvement.

Reproduce in a separate checkout of `41e2552`. Restore these helper files under
`.obj-cell-diag`, apply `final-source.patch`, and build with `build.py` before
running `collect.py` and `analyze.py`. The build uses the accepted frozen cached
library and the existing original21/v7 fixed driver. Adjust local input/driver
paths as needed; source and image hashes record the real originals. Generated
native and root-assembly members must remain byte-identical. All 144 exact
calibrations, reference-owner enumeration and all 24 original workload checks
must pass. The header tag occupies existing padding and is not serialized.

`round1/` retains the initial lifecycle study before release causes were added.
`first-calibration/` retains the initially incorrect expectation that freeing a
function necessarily frees shared runtime-owned metadata. The corrected 144
calibrations distinguish function release and shared-table clear; this was a
fixture assumption caught by independent enumeration, not a production defect.

Lossless gzip files preserve the complete original data. `provenance.json`
contains raw/stored hashes and frozen binary references. All three runs per
workload remain, including normal allocation/cache-lifetime count variation.
The backing binary archives themselves are ignored build artifacts.

Compilation, validation and archival acquire the common workspace's
`PERF_STATUS.json` inode lock. Timing and scored acceptance require a separate
quiet cohort. Capacity and hash-policy changes are separate experiments.
