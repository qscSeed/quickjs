# Stack commit evidence

See [the report](../../STACK_COMMIT_LOWERING.md).

`text-proof.json` records native text size/hash comparisons, including the
compile-only tail-duplication probe. `native-audits.json` records the compiled
plain/cached/ELF/instrumentation/trace objects. `*-tests.log` and
`plain-upstream.log` retain actual validation output and the known complete
integration failure. The instrumentation object is not a whole-program PGO
experiment. Default tail duplication remains enabled.

`cached-tests.log` records cached directed checks. `c-and-root-proof.json`
confirms unchanged C/root text. `comparison-proof.json` records the controlled
comparison and limits. `metadata.json`, `runs.json`, `summary.json`, `logs/`
and `background-load.json` preserve all six non-PGO measurements and their
input/binary/source hashes. Both runtime groups keep default tail duplication.
