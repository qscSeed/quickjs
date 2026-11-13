# Captured-composition rejection guards

The preceding [complete cohort](../mainline-accept-20261114/README.md) exposes
cached zlib and NavierStokes losses from the final fusion increment. Compare
three frozen cached variants: repaired/no fusion, original/tag-first fusion,
and opcode-first fusion. The source patch only moves the first opcode guard
before the cached integer-tag guard. The read is the producer's guaranteed
next opcode; subsequent lookahead still requires the preceding opcode edge.
Ownership, captured-slot access, branch targets and polling are unchanged.

LLVM AArch64 combines the opcode comparison and cached tag comparison into
`CMP; CCMP; B.NE`. Previously these use `CBNZ; LDRB; CMP; B.NE`. There is one
fewer conditional branch, not fewer total prefix instructions. An object-tag
miss can now read its guaranteed next opcode rather than reject immediately;
there is no claim every miss gets cheaper. Both object texts are 74,296 bytes,
all symbols retain their addresses and only 18 instructions change, within
the first four instructions of the six speculative entries. Other handler
instructions and placement are identical. This controls code-size/layout
confounding for the guard-order comparison.

Six rotating rounds per suite, 36 valid focused processes, serially after
compilation/correctness checks. All still load 21 offline bytecodes but time
only the named suite. All source/binary/bytecode and wall/monotonic gates pass;
no sample is excluded. C O2, handlers O3, no PGO/LTO, compact-call inlining off.
These are diagnostics, not complete Octane scores.

| Metric | No fusion | Tag first | Opcode first | Tag first / no fusion | Opcode first / no fusion |
| --- | ---: | ---: | ---: | ---: | ---: |
| NavierStokes | 7471.5 | 7420 | 7438.5 | -0.69% | -0.44% |
| zlib | 7162 | 7055.5 | 7132 | -1.49% | -0.42% |

zlib's original fusion is lower in all six pairs; opcode-first has three
positive and three negative pairs. Its paired changes span -1.93% to +0.41%.
NavierStokes opcode-first is lower in five pairs, spanning -2.44% to +0.56%,
with CV 1.40% versus 0.48% for no fusion. The reduced median gaps do not prove
complete recovery or a general speedup. Full cached-suite confirmation is
required before advancing the accumulated baseline.

All 163 compiler/ABI/layout/object checks pass. The adjusted cached build passes
25,136 raw checks including real guard-page boundaries, 93 targeted captured
branch interrupt checks, 101 captured JS checks, 40,376 TypedArray checks, 61
prototype checks, native calls, differential/ownership/interrupt and existing
numeric/indexed/cache/protocol/frame/language suites. Exact results and build
commands are in checks.json and build.py. The C core is unchanged and reused
from the verified frozen build. Plain handlers are independently regenerated
and compared against the previous full-suite plain target; see identity.json.
Earlier C-core sanitizer limits and pre-existing integration failures still
apply; no new C code or memory capability is introduced by this reorder.

All values/CVs/pairs, source patch, binary hashes, commands, timing status,
machine delta, raw payloads and stdout are retained beside this file. The
original tag-first and no-fusion variants remain distinct controls; results
from different cohorts are not pooled into artificial paired rounds.
