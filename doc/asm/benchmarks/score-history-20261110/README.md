# Refactor branch origin and historical scores

The workspace branch `refactor/aarch64-llvm-handlers` was created from
`master` at `21542dae643c7373e432bd4eacde276019f9163b`, on 2026-11-09 at
16:16:41 +0800. Both the branch-creation reflog and the current merge base
confirm the starting point. This is the user's historical row “存储缓存、短参数列表”.
Its saved same-batch scores are assembly 7988.5, pure C 7376.5, +8.30%.

`c03dec8` and `442c5c5` are later commits on the handwritten mainline and are
not ancestors of the refactor branch. The IR work therefore did not start
from the user's final 2026-11-10 handwritten checkpoint. This is a statement
about commit ancestry, not an audit of every subsequently rewritten feature.

`table.html` is the conversation table, with the starting row in theme-aware
red. The first 13 rows preserve the user's supplied historical table. New IR
rows come from saved benchmark JSON read with `git show COMMIT:PATH`, not from
recompiling historical commits or substituting current binaries. Full source
paths, source hashes, variants and scores are in `history-proof.json`.

The IR rows all refer to cached mode. Their historical batches did not measure
a pure-C interpreter control, so the C and relative-C cells are deliberately
empty. An assembly/non-PGO control is not a pure-C control. Do not divide new
IR scores by the earlier handwritten batches' C scores. Cross-batch absolute
scores document history and are not a controlled attribution of speed changes.

The latest cached O3+whole-program-PGO score is 8727.5, versus 8218 for its
same-batch O3 non-PGO control (+6.20%). The corresponding plain score is 7781,
versus 7703, with substantial variation and no established stable gain. See
the [complete measurement report](../../WHOLE_PROGRAM_O3_PGO.md).

Verification commands:

```sh
git merge-base refactor/aarch64-llvm-handlers master
git reflog show --date=iso refactor/aarch64-llvm-handlers
git show 21542da:doc/asm/benchmarks/cache-apply/full/summary.json
```
