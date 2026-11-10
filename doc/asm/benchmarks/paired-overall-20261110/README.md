# Complete-suite paired-read evidence

See [the report](../../PAIRED_OPERAND_OVERALL.md).

- `build.py`: builds fresh plain/cached controls and paired captures without
  modifying the production backend. Requires the retained production
  `.obj-handlerc-indexed-{plain,tos}` objects; refuses an existing output.
- `benchmark/`: all twelve complete-suite runs, summary, raw logs and metadata
  including source/binary/corpus hashes and power/thermal state.
- `benchmark.log`: accepted execution order and total scores.
- `control-proof.json`: equality of production/control native text.
- `library-input-proof.json`: all 32 non-handler objects match within each mode.
- `{plain,tos}/{control,paired}/`: library input order/hashes and native audits.
- `*-raw.log`, `*-differential.log`: directed correctness results.
- `validation.json`: scope and limitations.

From repository root, build each of the four combinations in fresh output
directories, for example:

```sh
python3 doc/asm/benchmarks/paired-overall-20261110/build.py paired --mode tos
```

With all four binaries built, reproduce the comparison with:

```sh
python3 tools/bench-asm-codegen.py .obj-handlerc-paired-overall/benchmark \
  --bytecode-dir ../quickjs-ic-bench/arm64-original-bytecode-20261108/bytecode \
  --rounds 3 \
  --plain plain_control=.obj-handlerc-paired-overall/plain/control/runner \
  --plain plain_paired=.obj-handlerc-paired-overall/plain/paired/runner \
  --cached tos_control=.obj-handlerc-paired-overall/tos/control/runner \
  --cached tos_paired=.obj-handlerc-paired-overall/tos/paired/runner
```
