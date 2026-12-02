# Feedback lifetime and active-guard evidence

Read [the checkpoint report](../../FEEDBACK-LIFETIMES.md) for scope and decisions.
Production reference is `3012801`, whose runtime instructions are identical to
`5ac716c`. Original Octane sources/checks and version-7 bytecodes are retained.
`provenance.json` identifies lossless artifacts, source hashes and frozen images.
Gzip files preserve exact uncompressed bytes; no scored sample is removed.

The three directories describe separate builds, not compatible archive members:

- `diagnostic`: private contract 11, explicit lifetime IR-query increments and
  C allocation/free hooks. These images are unscored. Recreate a separate
  `3012801` checkout, restore the diagnostic files under `.obj-feedback`, apply
  `source/diagnostic.patch`, then use `build.py` and `collect.py`. The 42 known-
  count calibrations and allocation/free/live conservation checks must pass.
  The fixed driver includes selected setup/teardown, not just timed bodies.
- `conjoined`: rejected contract-11 bounds/layout conjunction. Its source patch,
  tests, fixed-work samples, invalid isolated scores and process observations
  remain together. Restore this patch only in a separate reference checkout.
  The noisy score cohort is not a speedup or regression acceptance result.
- `active`: contract-12 invalid-empty-guard candidate. Rebuild C runtime, root
  assembly and generated handlers together; never mix new handlers with old
  zero-initialized metadata. The completed final validation is distinguished
  from the earlier stopped attempt. Use the final frozen-image hashes and
  corresponding final validation records, not the initial `build.json` hashes.

Build, validation, archival and measurements acquire the common workspace
`PERF_STATUS.json` lock and update its inode in place. Scored work additionally
requires a quiet preflight and records ongoing process activity. Source paths
in scripts record the real local worktrees and immutable driver images; adjust
those paths when reproducing on another checkout. They are not a claim that
the ignored binary archives are included in this evidence directory.
