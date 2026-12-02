# Shared-cache capacity candidate evidence

Read [the candidate report](../../MEGA-CAPACITY.md) before interpreting samples.
The source reference is `41e2552`; its runtime equals `3012801` / `5ac716c`.
`capacity-source.patch.gz` contains the capacity-only implementation and
geometry-aware collision fixtures. Rebuild the C runtime, root assembly and
generated handlers coherently with private contract 13; bytecode remains v7.

`candidate/` preserves production build/validation and the uninstrumented fixed
hardware cohort. Its 48 samples are instructions-only because unrelated GUI
activity is observed. No scored performance acceptance is implied by fewer
instructions. Raw cycle/time values remain archived without being used as a
timing conclusion. The original-21 driver/checks and matching v7 inputs are kept.

`diagnostic/` is a separate C lifecycle counter image. Build production first,
then use `candidate/build-diagnostic.py`, which temporarily applies the separately
archived diagnostic patch and restores production sources exactly afterward.
All 144 known-count/owner/release-reason calibrations and all 24 selected
workload runs must pass. Every native/root archive member stays byte-identical
to the capacity candidate; only the counted C core and symbol index differ.
Compare against [the unchanged reference study](../cell-lifetimes/README.md),
not against a mixture of contract-11 and contract-13 archive members.

`provenance.json` records source/raw/stored hashes, bytecode/contract identity and
ignored frozen binary references. Gzip is lossless. The complete scored runner
is prepared but has not run; no result file from an older experiment is reused.
All heavy work acquires the canonical workspace `PERF_STATUS.json` inode lock.
