# Whole-program O3 + PGO evidence

See [the report](../../WHOLE_PROGRAM_O3_PGO.md).

- `prepare.py`: sequential standard Make train/use builds, Octane and auxiliary
  training, profile merge and frozen binaries. Requires retained O3 baselines.
- `validate.py`: correctness checks against frozen PGO binaries, retaining the
  known comprehensive interpreter-suite failure explicitly.
- `benchmark/`, `benchmark.log`: all 16 valid runs, hashes, scores, CVs and the
  alternating execution plan; no run is removed due to a low score.
- `{plain,tos}/`: commands, object hashes/counter sections, build configurations,
  profile provenance, native ABI/CFI audits and runtime logs.
- `comparison-proof.json`, `entry-counter-proof.json`: unchanged root assembly,
  unchanged non-PGO executable text, changed C/handler text and counter scope.
- `variation-state.json`: load/thermal observation during score variation.
- `validation.json`: scope and limitations.

Make/command logs have trailing whitespace stripped. Binaries, profraw,
profdata and full counter dumps stay in `.obj-handlerc-o3-full-pgo`; counter-dump
hashes are retained in `validation.json`. Private application process snapshots
are kept locally, outside these committed records.

From repository root, use fresh output directories and run modes sequentially:

```sh
python3 doc/asm/benchmarks/whole-program-o3-pgo-20261110/prepare.py --mode plain \
  --bytecode-dir ../quickjs-ic-bench/arm64-original-bytecode-20261108/bytecode
python3 doc/asm/benchmarks/whole-program-o3-pgo-20261110/validate.py --mode plain
python3 doc/asm/benchmarks/whole-program-o3-pgo-20261110/prepare.py --mode tos \
  --bytecode-dir ../quickjs-ic-bench/arm64-original-bytecode-20261108/bytecode
python3 doc/asm/benchmarks/whole-program-o3-pgo-20261110/validate.py --mode tos
```

Preparation refuses existing mode directories. The recorded timing command is:

```sh
python3 tools/bench-asm-codegen.py .obj-handlerc-o3-full-pgo/benchmark \
  --bytecode-dir ../quickjs-ic-bench/arm64-original-bytecode-20261108/bytecode \
  --rounds 4 --order alternate \
  --plain plain_off=.obj-handlerc-o3-full-pgo/plain/bin/off-runner \
  --plain plain_pgo=.obj-handlerc-o3-full-pgo/plain/bin/use-runner \
  --cached tos_off=.obj-handlerc-o3-full-pgo/tos/bin/off-runner \
  --cached tos_pgo=.obj-handlerc-o3-full-pgo/tos/bin/use-runner
```
