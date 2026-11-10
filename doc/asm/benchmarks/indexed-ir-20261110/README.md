# Indexed-read migration evidence

See [the report](../../INDEXED_IR_MIGRATION.md).

`baseline-proof.json` freezes the prior 94-description runners. `census.json`
ranks the same measured bytecode trace with the current generated set.
`native-audits.json` records actual native objects and indexed stack effects.
`text-proof.json` records unchanged cached C VM text and changed assembly/IR
text. `validation.json` and the test logs retain actual counts and the known
integration failure; `baseline-raw.log` runs the expanded checks against the
old handwritten indexed handlers. Profile instrumentation is tested only at
object-compilation level; no whole-program PGO runs are performed.
