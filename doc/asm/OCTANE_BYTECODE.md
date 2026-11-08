# Octane: offline bytecode C / ARM64 comparison — 2026-11-08

The complete unmodified Octane suite passed in all ten measured runs (five
fresh processes per backend). The current ARM64 assembly implementation has
**no aggregate speedup**: the median Octane version-9 score falls from
**7396 to 6220 (-15.9%, ASM/C 0.841x)**.

## Conditions and input identity

- Apple M5 / macOS 27.2; Apple Clang 21; both backends built with `-O2`.
- Same patched QuickJS source, 16-byte JSValue, no tracing, sanitizers or LTO.
- All 21 Octane files, including `base.js` and `run.js`, compiled offline.
  The two backends independently produced identical serialized bytecode
  (20,341,830 bytes), and every measured run used the same files.
- A native C loader runs `JS_ReadObject` / `JS_EvalFunction` from an empty
  working directory. Every process confirms 21 bytecode files loaded and zero
  source files loaded. There is no source-script loader in the timed process.
- Original warmup, correctness checks and scoring are unchanged. Five serial
  pairs alternate C/ASM order; stack limit is 8 MiB.
- Intrinsic dynamic `eval` / `new Function` inside Octane remains unchanged,
  including CodeLoad and zlib. This does not claim zero runtime compilation.
- Machine was on battery, from 71% to 66%; no thermal or performance warning
  was reported. Results describe this local machine/configuration.

## Overall results

| Metric | C | ARM64 assembly | Difference |
| --- | ---: | ---: | ---: |
| Median Octane score (higher is better) | 7396 | 6220 | -15.9% |
| Score range | 7320–7406 | 6161–6274 | |
| Score coefficient of variation | 0.48% | 0.76% | |
| Median complete-process duration | 63.77 s | 69.95 s | +9.7% |

Total process duration includes loading and cleanup. Octane scores measure
its benchmark operations and combine throughput/latency results; these two
metrics are not direct inverses.

Crypto has a small consistent gain (+2.3%, score CV 0.20% C / 0.12% ASM).
CodeLoad's median gain is +2.1%, with more variation (CV 1.71% / 1.07% and
individual rounds in both directions), so that gain needs more evidence.
The largest median regressions are Richards (-32.4%), Gameboy (-28.1%),
Typescript (-27.4%) and Box2D (-23.6%). These measurements do not identify
which implementation detail causes the regressions; no profiler was run.

## Full component comparison

| Benchmark | C median | ASM median | ASM/C | Change |
| --- | ---: | ---: | ---: | ---: |
| Box2D | 9759 | 7457 | 0.764x | -23.6% |
| CodeLoad | 38018 | 38807 | 1.021x | +2.1% |
| Crypto | 2876 | 2942 | 1.023x | +2.3% |
| DeltaBlue | 1999 | 1579 | 0.790x | -21.0% |
| EarleyBoyer | 5828 | 4956 | 0.850x | -15.0% |
| Gameboy | 20639 | 14838 | 0.719x | -28.1% |
| Mandreel | 2594 | 2309 | 0.890x | -11.0% |
| MandreelLatency | 22355 | 19174 | 0.858x | -14.2% |
| NavierStokes | 5227 | 5189 | 0.993x | -0.7% |
| PdfJS | 12968 | 11049 | 0.852x | -14.8% |
| RayTrace | 4836 | 4026 | 0.833x | -16.7% |
| RegExp | 1091 | 1058 | 0.970x | -3.0% |
| Richards | 2132 | 1442 | 0.676x | -32.4% |
| Score (version 9) | 7396 | 6220 | 0.841x | -15.9% |
| Splay | 10089 | 8263 | 0.819x | -18.1% |
| SplayLatency | 27379 | 20980 | 0.766x | -23.4% |
| Typescript | 34991 | 25420 | 0.726x | -27.4% |
| zlib | 5431 | 4695 | 0.864x | -13.6% |

## Reproduction and raw evidence

[Experiment README](../../../quickjs-ic-bench/arm64-bytecode-20261108/README.md)
contains complete offline compilation and runtime commands.

Artifacts under `quickjs-ic-bench/arm64-bytecode-20261108/`:

- `runs.json`: all ten accepted runs and their complete score sets.
- `summary.json` / `comparison.md`: individual samples, medians and ratios.
- `metadata.json` / `manifest.json`: environment, source/binary/bytecode hashes.
- `binary-audit.json`: backend identity and absence of trace/sanitizer/oracle code.
- `logs/01-c.log` through `logs/05-asm.log`: full measured output.
- `logs/preflight-asm-missing-read.log`: excluded host-adapter bringup failure.

Reusable engine tools: `tools/octane-bytecode.c` and
`tools/bench-octane-bytecode.py`. No performance tuning or Octane source changes
were made during this comparison.
