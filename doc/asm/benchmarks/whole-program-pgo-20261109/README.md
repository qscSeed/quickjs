# Whole-program PGO evidence

See [the experiment report](../../WHOLE_PROGRAM_PGO.md).

- `full-profile-proof.json`: merged profile SHA-256, input hashes, C/generated
  function names and selected block-counter sums over matching CFG versions.
- `octane.profdata.json`: main Octane training invocation/provenance.
- `c-instrumentation.json`: actual C object profile-counter section sizes.
- `comparison-proof.json`: unchanged C text for handler-only, changed C text for
  full-program, identical handler objects and no release instrumentation.
- `validation.json`, `*-tests.log`, `*-upstream.log`, `compiler-tests.log`:
  actual regression counts, scope and known integration failure.
- `training-*.log`, `profile-use-qjsc-link.log`: instrumented executable tests
  and standalone qjsc-generated executable linking/running.
- `coverage-*.json`: source/symbol registry and native machine-code audits.
- `profile-rebuild-proof.json`, `profile-rebuild-probe.log`: actual same-path
  valid-profile replacement check, accounting for GNU Make 3.81 timestamp granularity.
- `benchmark-metadata.json`, `benchmark-logs/`, `runs.json`, `summary.json`: all
  nine serial runs, input/source/binary hashes, power/thermal state and scores.

All performance groups use cached mode, O2 and disabled artificial handler
branch weights. Only the selected PGO scope changes. LTO is not enabled.
