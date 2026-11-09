# Static hint ablation / cached PGO evidence

See [the experiment report](../../HANDLER_STATIC_HINTS_PGO.md).

- `experiment.json`: source checkpoints and frozen hinted-control provenance.
- `validation.json`, `*-tests.log`, `*-upstream.log`, `compiler-tests.log`:
  actual regression results, including the known C-baseline integration stop.
- `coverage-*.json`: native registry and machine-code audits.
- `octane.profdata.json`: fresh standard profile training, commands/checksums
  and exercised generated functions. Raw/binary profiles stay local.
- `profile-use-proof.json`: no artificial input/optimized non-PGO weights,
  plus the profile-use entry-count and branch-weight checks.
- `code-comparison.json`: function-text equality counts and affected entries;
  equality includes alignment padding, before final-link relocations.
- `benchmark-metadata.json`, `benchmark-logs/`, `runs.json`, `summary.json`:
  all 12 serial measurements, source/binary/input hashes, power/thermal state,
  scores, medians and variation. All performance groups use the cached
  interpreter; plain storage is validated for correctness only.
