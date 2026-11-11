# Equality IR batch validation

Source commit: `cd1d021`. Opcode coverage stays250/250. `REFERENCE_EQUAL` and `ARITH_BOOL_FINISH` are absent from production assembly; necessary dispatch/frames/fixed C ABI bridges remain.

115 compiler/native tests and both-mode smoke pass. See [implementation notes](../../REFERENCE_EQUAL_IR.md), compiler.log, smoke.log, proof.json and extra-tests.json. Ownership265, comparisons3153 and interrupt/reentry34 checks pass per mode. Frozen C/ABI source is unchanged. The final freeze matches the extended-test precursor in all handler/root text bytes and continuation manifests; extra-tests-code-proof.json records this.

## Full-suite non-PGO checkpoint

The pre-change250 binaries are the controls, not215 or the original all-assembly version. HandlerO3/C O2, no PGO/LTO/static handler weights; same frozen bytecode, identical frozen C inputs within each mode. Two serial rounds, forward then reverse order; no concurrent builds/tests. All8 runs valid, each loading21 bytecode files and zero source files from disk. No sample discarded.

| Mode | Before samples / median | IR samples / median | Change | Before CV | IR CV |
|---|---|---|---:|---:|---:|
| Ordinary | [8352.0, 7958.0] /8155 | [8108.0, 7856.0] /7982 | -2.12% | 3.42% | 2.23% |
| Cached | [8588.0, 8595.0] /8591.5 | [8592.0, 8597.0] /8594.5 | +0.03% | 0.06% | 0.04% |

Cached total scores are essentially equal. Ordinary measured−2.12%, with both same-round ratios negative, but the identical control dropped8352→7958 (4.72%) across rounds. Two rounds do not distinguish a small real loss from run variation. This is **not** a passed ordinary performance gate, and no speedup or complete absence of regressions is claimed. It also is not grounds to declare the source/ownership migration incomplete.

SplayLatency measured−11.19% ordinary/+2.32% cached. Per the user’s instruction, the diagnosed GC-sensitive latency does not independently block this batch; its samples remain included in the official total and are not removed or reweighted. Other components remain visible.

| Component | Ordinary change | Cached change |
|---|---:|---:|
| Box2D | -1.54% | +1.44% |
| CodeLoad | -0.73% | -1.71% |
| Crypto | -3.19% | -2.61% |
| DeltaBlue | -0.94% | -0.32% |
| EarleyBoyer | -3.89% | -0.46% |
| Gameboy | -1.15% | -0.05% |
| Mandreel | -0.86% | +1.68% |
| MandreelLatency | -0.57% | +0.29% |
| NavierStokes | +1.81% | -0.34% |
| PdfJS | -1.40% | -0.82% |
| RayTrace | -2.93% | +0.90% |
| RegExp | -4.51% | +0.13% |
| Richards | -0.77% | -0.12% |
| Splay | -1.17% | +0.11% |
| SplayLatency | -11.19% | +2.32% |
| Typescript | -0.56% | +0.18% |
| zlib | -1.37% | +0.03% |

## Focused check and limits

The full-run Crypto component showed−3.19% ordinary/−2.61% cached. A separate three-round, alternating single-suite diagnostic measured+0.18% ordinary/−0.80% cached, with inconsistent round directions. This does not establish a stable Crypto loss, but does not replace or erase the full-suite observation. All12 focused runs are preserved under crypto-diagnostic. No speculative padding, GC threshold changes or unrelated optimization was introduced to chase the result.

Unrelocated entry instruction bytes (alignment padding excluded) match the old250 object for250 ordinary entries and500 entries in the cached build. Slow-exit relocation targets intentionally change, and cold continuation/body layout changes; byte matching is not a performance proof.

## Evidence

- [Full raw runs](benchmark/runs.json), [summary](benchmark/summary.json), [metadata](benchmark/metadata.json), [logs](benchmark/logs/).
- [Focused runs](crypto-diagnostic/runs.json) and [summary](crypto-diagnostic/summary.json).
- [Native/source proof](proof.json), [additional native tests](extra-tests.json), [code equality proof](extra-tests-code-proof.json), [primary entry comparison](primary-code-comparison.json).
- [Ordinary coverage](coverage-plain.json), [cached coverage](coverage-tos.json). These validate native entries/objects; they do not imply every opcode or all Test262 behaviors were executed.
