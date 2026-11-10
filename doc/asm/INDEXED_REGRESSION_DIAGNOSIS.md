# Indexed-read regression diagnosis

Date: 2026-11-10. Production checkpoint `841c164` remains unchanged.
No PGO, LTO, artificial handler weights or tail-duplication disabling is used.

## What is established

NavierStokes allocates its six numerical fields with ordinary `new Array`,
not numeric typed arrays (`navier-stokes.js`, reset at lines 389-394 in the
local Octane source). Typed-array class selection is not its timed data path.
The previous suggestion that an indirect-table-to-conditional-tree change
explains both regressions is therefore insufficient.

The original assembly reads receiver and key as two `ldp` pairs. Migrated
plain code first loads two tags, branches, then loads payloads: four scalar
loads across a control-flow boundary. Reference-element retain can also force
receiver reloads because the generated memory operations carry no alias proof.
That reference-element case is distinct from NavierStokes' numerical arrays.
A separate decrement/compare also remains for exact wrapping-counter semantics;
it is not changed in these experiments.

An IR-only immutable snapshot does not force pairing: LLVM can sink the
payload loads again. The final `paired` control instead captures the two full
64-bit lanes of each operand with one audited `ldp`, then reuses those SSA
values. Full i64 outputs preserve arbitrary upper payload bits; integer
indices are explicitly truncated/extended as required. No unsupported
zero-extension promise is made to the register allocator.

## Controlled suite measurements

`octane-bytecode --run DIR --suite NAME` loads the same 21 bytecode files,
then a native wrapper selects one registered suite before the original
RunSuites function executes. Workload bytecode is not modified or recompiled;
no workload source files are read. The default invocation still runs the
entire suite. Unknown or missing selection arguments fail explicitly.

Four plain-mode variants are run seven times per suite, serially in rotating
order. No compilation or regression tests run alongside the final 56 runs.

- `before`: 94-description engine, original handwritten indexed handlers.
- `migrated`: committed 96-description engine.
- `paired`: experimental paired immutable operand reads, same operation DSL.
- `order_last`: same 96 function instruction bodies, with indexed functions
  moved after the other generated functions. All 96 bodies are byte-identical
  to `migrated` in relocatable objects, and the prior 94 relative entry offsets
  are preserved. Bridge relocations are independently audited.

| Suite | Before median | Migrated median | Paired median | Order-last median |
| --- | ---: | ---: | ---: | ---: |
| NavierStokes | 7764 | 7663 | 7772 | 7656 |
| PdfJS | 13019 | 12993 | 12917 | 12917 |

NavierStokes: migrated is **-1.30%** versus before, with negative paired
changes in all seven rounds. Paired reads are **+1.42%** versus migrated and
**+0.10%** versus before. Merely moving the same handler bodies is **-0.09%**
versus migrated and does not restore the regression. This supports operand
storage lowering as a useful corrective direction. It does not isolate all
load cost from the accompanying register/block layout changes.

PdfJS: migrated is **-0.20%** versus before in these seven standalone runs.
The original full-suite **-3.94%** magnitude is not reproduced here. Paired
reads are **-0.58%** versus migrated, so the Navier improvement cannot be
applied globally as an established fix. No single cause for the original
full-suite PdfJS result is established.

Filtering changes which suites execute first, and therefore heap/GC/cache
history. Relinking the diagnostic harness/archives also changes placement
relative to the original frozen binaries. Thus these measurements neither
invalidate the original full-suite observations nor establish that they were
merely background noise. Restoring that exact context and inspecting hardware
counters remain possible follow-ups. Frequency/core assignment is unpinned;
all per-run scores, CVs, hashes and power/thermal metadata are retained.

## Validation and adoption

The final paired control passes 11,910 raw-bytecode checks and native ABI/CFI
audits with zero normal handler calls. The order control changes no per-handler
instruction bytes. `build-controls.py` reproduces both final controls; native
text hashes match the timed controls. The script uses process-local compiler
overrides in fresh output directories, not production registry edits.

The tool compiles with `-Wall -Wextra -Wno-unused-parameter -Werror`; the
default full-suite smoke run still produces every expected score, loads all
21 bytecodes and reads zero source files. Unknown-suite exit 1 and missing-name
exit 2 are recorded. Source and native-code controls are preserved separately.

No experimental lowering is adopted into the engine. It still has 96 migrated
descriptions, default tail duplication and the existing unresolved full-suite
component results. A paired-read change needs cached-mode and complete-suite
validation before acceptance.

[Evidence](benchmarks/indexed-diagnosis-20261110/README.md).

Follow-up: the [complete-suite paired-read comparison](PAIRED_OPERAND_OVERALL.md)
validates both storage modes. Total-score changes are -0.30% plain and -0.16%
cached; the cached result is mixed across rounds. There is no demonstrated
overall benefit, so the experimental lowering remains unadopted.
