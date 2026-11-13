# Full non-PGO Octane after SP-relative entry/frame refactoring

Three rounds, 12 serial complete-suite runs, all valid. The current version is
`7f9a675` (VM-owned root state, SP-relative state, caller pool saved at child+248).
The before version is the frozen x27-state selection used in the preceding
[register comparison](../../register-overall-20261112/README.md) and the call microbenchmark.
This is a new same-batch comparison, not a ratio against an old dated score.

Handlers O3, C O2, PGO/LTO off. Each run starts a fresh process and loads the same
21 serialized bytecode files, with zero source-file loads. All 17 metrics, including
SplayLatency and MandreelLatency, remain in the official total. No samples are excluded.
No compilation, correctness tests or engine/runner source changes occurred during timing.

## Complete total scores

| Mode / version | Round 1 | Round 2 | Round 3 | Median | CV |
| --- | ---: | ---: | ---: | ---: | ---: |
| Plain, before | 7915 | 7281 | 7566 | 7566 | 4.19% |
| Plain, current | 7777 | 7706 | 7679 | 7706 | 0.66% |
| Cached, before | 8425 | 8368 | 8377 | 8377 | 0.37% |
| Cached, current | 8394 | 8217 | 8317 | 8317 | 1.07% |

| Mode | Median change | Round 1 | Round 2 | Round 3 |
| --- | ---: | ---: | ---: | ---: |
| Plain | +1.85% | -1.74% | +5.84% | +1.49% |
| Cached | -0.72% | -0.37% | -1.80% | -0.72% |

Plain has a higher median in this cohort, but its before-version CV is 4.19%
and the paired direction reverses between rounds. This does not establish a stable
1.85% implementation improvement. Cached is lower in all three paired rounds
(-0.37%, -1.80%, -0.72%); treat this as a small regression signal, with uncertain
magnitude given only three rounds and current-version CV 1.07%. The 5.51% call0
time regression does not translate into a 5.51% full-suite score regression.

No performance baseline is promoted. Cached Box2D is a notable median regression
(-5.95%); Richards is -1.81%. RayTrace has high current-version CV (11.81%)
and an especially low second-round score, so its precise delta is uncertain.
These measurements do not isolate the instruction-level cause of any item.

## All metric medians

| Metric | Plain before | Plain current | Change | Cached before | Cached current | Change |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Box2D | 10448 | 10348 | -0.96% | 11940 | 11229 | -5.95% |
| CodeLoad | 37931 | 38459 | +1.39% | 37924 | 38853 | +2.45% |
| Crypto | 3129 | 3225 | +3.07% | 3495 | 3556 | +1.75% |
| DeltaBlue | 1944 | 1986 | +2.16% | 2310 | 2285 | -1.08% |
| EarleyBoyer | 5655 | 5867 | +3.75% | 6270 | 6241 | -0.46% |
| Gameboy | 21373 | 21607 | +1.09% | 24432 | 24386 | -0.19% |
| Mandreel | 2906 | 3044 | +4.75% | 3355 | 3341 | -0.42% |
| MandreelLatency | 25306 | 26377 | +4.23% | 28816 | 28816 | +0.00% |
| NavierStokes | 7318 | 7719 | +5.48% | 7214 | 7192 | -0.30% |
| PdfJS | 12548 | 12981 | +3.45% | 13373 | 13436 | +0.47% |
| RayTrace | 4435 | 4579 | +3.25% | 5139 | 5002 | -2.67% |
| RegExp | 1078 | 1083 | +0.46% | 1103 | 1087 | -1.45% |
| Richards | 2017 | 1980 | -1.83% | 2437 | 2393 | -1.81% |
| Score (version 9) | 7566 | 7706 | +1.85% | 8377 | 8317 | -0.72% |
| Splay | 9249 | 9754 | +5.46% | 10382 | 10276 | -1.02% |
| SplayLatency | 26246 | 26732 | +1.85% | 28779 | 27373 | -4.89% |
| Typescript | 33344 | 33344 | +0.00% | 36894 | 37033 | +0.38% |
| zlib | 6207 | 6192 | -0.24% | 6805 | 6643 | -2.38% |

## Provenance and reproduction

Timing: 2026-11-13T11:01:33+0800 to 2026-11-13T11:13:19+0800. AC power and thermal status are
recorded in metadata. The shared interactive desktop remained active; process
observations are retained rather than attributing all variation to code.

Frozen artifacts: `.obj-register-state/adopted/{plain,tos}/runner` before,
`.obj-entry-frame/saved-pool/{plain,tos}/runner` current. The current freeze was
prepared before its final source commit, so its build proof records parent
`9299c6b`; all captured native source hashes match the tested current tree.
The current C core is rebuilt for the entry-frame stack-limit guard; unchanged
runtime library objects are reused under the existing C-source hash gate.

Binary and source hashes were verified against build proofs before timing;
the driver verifies frozen binary hashes before each run and bytecode hashes
afterward. `octane_report.py` checks every run, recomputes medians, checks all
source/binary hashes and archives the raw logs without changing them.

From the QuickJS worktree, use a new output directory:

```sh
python3 tools/bench-asm-codegen.py .obj-entry-frame/octane-reproduce \
  --bytecode-dir ../quickjs-ic-bench/arm64-bytecode-20261108/bytecode \
  --plain before_plain=.obj-register-state/adopted/plain/runner \
  --plain current_plain=.obj-entry-frame/saved-pool/plain/runner \
  --cached before_tos=.obj-register-state/adopted/tos/runner \
  --cached current_tos=.obj-entry-frame/saved-pool/tos/runner \
  --rounds 3 --order alternate
```
