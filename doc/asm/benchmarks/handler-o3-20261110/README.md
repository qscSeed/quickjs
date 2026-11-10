# Handler O3 evidence

See [the report](../../HANDLER_O3.md).

- `build.py`: compile O3 IR and link it with the exact retained O2 runtime
  inputs, checking identical input IR, bridge assembly and object hashes.
- `benchmark/`: all twelve complete-suite logs, scores, CVs, source/binary/corpus
  hashes and power/thermal metadata; `benchmark.log` records execution order.
- `{plain,tos}/proof.json`: build commands, unchanged runtime inputs and hashes.
- `{plain,tos}/*-native-audit.json`: O2/O3 ABI/CFI audits and actual commands.
- `{plain,tos}/*.asm`: representative arithmetic/indexed disassemblies.
- `{plain,tos}/validation/`: directed and upstream runtime logs, including the
  known comprehensive-suite failure.
- `native-comparison.json`: generated text sizes, function offsets/body hashes.
- `validation.json`: counts, invocation details and limitations.
- `production-make.log`, `production-proof.json`: final normal Make build and
  equality of its generated handler text with the timed O3 cached variant.
  Only trailing whitespace is stripped from the Make log.

From repository root with the retained indexed objects and previous frozen
O2 controls available:

```sh
python3 doc/asm/benchmarks/handler-o3-20261110/build.py --mode plain
python3 doc/asm/benchmarks/handler-o3-20261110/build.py --mode tos
```

Existing output binaries are refused. Use `--output-root` for a fresh build
location. The O2 baseline was built with the pre-`7dd573a` compiler at `-O2`;
the script checks its object inputs before replacing only `handlers.o`.

The recorded complete-suite invocation is:

```sh
python3 tools/bench-asm-codegen.py .obj-handlerc-o3/benchmark \
  --bytecode-dir ../quickjs-ic-bench/arm64-original-bytecode-20261108/bytecode \
  --rounds 3 \
  --plain plain_o2=.obj-handlerc-paired-overall/plain/control/runner \
  --plain plain_o3=.obj-handlerc-o3/plain/runner \
  --cached tos_o2=.obj-handlerc-paired-overall/tos/control/runner \
  --cached tos_o3=.obj-handlerc-o3/tos/runner
```
