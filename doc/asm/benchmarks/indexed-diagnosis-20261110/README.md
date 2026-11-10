# Indexed-read diagnosis evidence

See [the report](../../INDEXED_REGRESSION_DIAGNOSIS.md).

- `navier/`, `pdfjs/`: all final seven-round measurements, four variants each,
  with raw logs, source/binary/corpus hashes, CVs and power/thermal metadata.
- `order-proof.json`: identical instruction bodies and preserved old offsets.
- `*-array.asm`: actual representative emitted instructions.
- `*-native-audit.json`, `paired-raw.log`: ABI/CFI and raw-bytecode validation.
- `default-run.log`, `unknown-suite.log`, `missing-suite.log`: runner behavior.
- `final-binaries.json`: final diagnostic executable and library hashes.
- `build-controls.py`, `reproduction-proof.json`: equivalent final reproducer
  and native-text equality with the timed controls.
- `validation.json`: scope and important limitations.

From repository root, reproduce a fresh control with:

```sh
python3 doc/asm/benchmarks/indexed-diagnosis-20261110/build-controls.py paired
```

This requires the retained `.obj-handlerc-indexed-plain` objects. The default
output refuses an existing directory; use `--output-root` for another fresh
location. These experimental controls are not production compiler changes.
