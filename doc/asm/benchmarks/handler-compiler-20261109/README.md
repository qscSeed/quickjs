# Typed handler compiler evidence

See [validation and interpretation](../../HANDLER_COMPILER_VALIDATION.md).

- `validation.json`: configuration-specific checks, hashes and audit summaries.
- `*-tests.log`, `*-upstream.log`, `compiler-tests.log`: actual test output;
  integration logs retain the known C-baseline `for await` failure.
- `coverage-*.json`: symbol/source/machine-code checks and observed trace counts.
- `final-*.profdata.json`: standard PGO training provenance, raw-profile hashes
  and nonzero generated-handler counts. The profiles themselves are local build
  products. Counter sums identify exercised functions, not bytecode frequency.
- `add.handler-ir.txt`: the compiler's readable typed-IR inspection output.
- `benchmark-metadata.json`, `benchmark-logs/`, `runs.json` and `summary.json`:
  all 15 serialized frozen-binary runs, compiler/input/binary/source hashes,
  host/power state, medians, ratios and variation.

The old frozen runners match the preceding checkpoint's accepted binaries:
plain SHA-256 `d2b6b1c31033b4393f8f0f5522f397a7d6f92b2f2ce0626cf05ef26ec4ad3ca6`,
cached SHA-256 `d6f63f13b6fa953a86f5edec8581c1916c89c616a3f4a84c0865b567d91f1bea`.
They compare this compiler against the prior LLVM fragment extractor, not
against the original all-handwritten interpreter or pristine C.
