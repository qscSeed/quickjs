# Stack commit evidence

See [the report](../../STACK_COMMIT_LOWERING.md).

`text-proof.json` records native text size/hash comparisons, including the
compile-only tail-duplication probe. `native-audits.json` records the compiled
plain/cached/ELF/instrumentation/trace objects. `*-tests.log` and
`plain-upstream.log` retain actual validation output and the known complete
integration failure. The instrumentation object is not a whole-program PGO
experiment. Default tail duplication remains enabled.
