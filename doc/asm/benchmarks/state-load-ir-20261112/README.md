# VM-state reads as ordinary LLVM memory operations

This implements the requested register-snapshot plus ordinary-load lowering.
It improves LLVM memory visibility but **is not a performance improvement** in
the recorded tests. Cached rest-parameter micro time regresses about 9.7% and
DeltaBlue scores about 1.5–1.7%; no stable performance baseline is advanced.

## Scope

Before is the tested d534f07 implementation in `.obj-native-repair/live-callee`.
After is `.obj-state-loads/final`. C runtime/header/GC input remains identical to
e05db22. Source change: `7e5b45a`, based on `0a8ded4` (documentation after
the d534f07 repair). Handler O3, C O2, PGO/LTO off, no static branch-weight metadata.

The following ordinary-handler reads change:

* `state_field`: bytecode and argv pointers.
* `state_scalar`: argc (i32) and new-target tag (i64).
* Closure-cell table root at `JS_ASM_STATE_VAR_REFS`.
* Current opcode at the invalid entry (unsigned byte at PC-1).

Only fixed-register capture remains inline assembly. Each semantic no-C region
captures the needed x19/x20 once; GEP and load are ordinary LLVM instructions.
C return/resume enters another region and takes fresh snapshots. Native/frame
continuation reads already use IR and retain their existing implementation.
Post-increment operand decoding, branch-offset decoding, the fixed binding-index
C interface, dispatch, C bridges, SP switches and register commits are unchanged.
The two storage modes share the lowering. 26 plain regions and 52 regions in the
plain+cached module declare the new snapshot access.

```asm
// Representative old closure-table root:
ldr x8, [x19, #72]
// New lowering (the second instruction comes from LLVM load):
mov x8, x19
ldr x8, [x8, #72]
```

The snapshot copies a pointer, not state contents. It can add a MOV; the current
handlers often read each field only once, so improved optimization visibility
does not automatically compensate for its cost. Register allocation, scheduling
and linked placement also change. The experiments do not isolate MOV latency
from those other effects.

## Audit and correctness

The manifest declares permitted snapshot registers. The object auditor rejects
undeclared banks, tracks copied root pointers/constant offsets through GPRs and
CFG joins, checks field offset/width and rejects writes through readonly state
snapshots. Opcode reads must remain unsigned bytes. This maintains state/PC
access authority after loads stop naming the fixed bank directly. A field load
ends root-pointer tracking, as with the old direct bank load; this is not a
complete memory-safety proof for arbitrary heap pointers.

130 compiler/build/object tests pass, including real Mach-O/ELF profile objects.
Five new machine-mutation checks cover another bank, forged permissions, a state
write, an undeclared field and a readonly alias at a CFG join. Both modes pass
raw bytecode 14,292; differential 16,399/checksum 3225258874; JS calls 210 with
zero ordinary-bytecode/base-constructor C fallbacks; TOS 1,738; binding/numeric/
protocol checks; ownership 421; interrupt/reentry 34; frame fallback 1,792;
comparisons 3,153; truthiness 122; indexed 149; constructors 40; and upstream
language/closure/loop/bigint/builtin smoke (builtin with --std).

Ordinary generated calls/returns remain zero. Existing unrelated async/rest
integration failures are not claimed fixed. `code-proof.json` verifies that
the timed first candidate and final audited object text are byte-identical.

## Performance evidence

Fixed work uses five forward/reverse rounds, fresh processes and identical
checksums. Values are process CPU-time changes, where positive means slower.
All raw samples remain, including the slow first local-control samples.

| Five million iterations | Plain time change | Cached time change |
| --- | ---: | ---: |
| Ordinary call control | -0.25% | +0.86% |
| Captured variable read | +0.67% | +1.88% |
| Captured variable write | +0.29% | +0.46% |
| Rest parameters | +0.43% | +9.96% |
| Derived constructor | +0.36% | -0.13% |

An additional five-round, 20-million-iteration rest/control cohort gives rest
+1.25% plain, +9.67% cached. Its ordinary-call control is +0.71%/+4.80%, showing
additional placement/host sensitivity; it does not justify attributing the whole
rest difference to the added MOV alone. The cached rest loss appears in every
round of both cohorts and is not dismissed as noise.

Standard isolated Octane comparisons use all 21 unchanged bytecode loads and
default suite timing, three forward/reverse rounds, no concurrent compiler or
correctness jobs. Positive score changes mean faster:

| Suite | Plain score change | Cached score change |
| --- | ---: | ---: |
| DeltaBlue | -1.73% | -1.54% |
| Typescript | +0.05% | -0.08% |

These are individual-suite scores, not a full Octane total. No full-suite or PGO
batch is added for this small structural change. No samples/metrics are excluded.
GC policy and C runtime remain unchanged; no GC-only explanation is claimed.

Two unadopted compile-only attempts remove the explicit MOV by binding an empty
asm output to x19. With the original calling convention LLVM inserts a native
stack save and fails the inherited-root CFI gate. With `preserve_nonecc` and a
pinned x19 input at exits, cached parameter registers change (x20/x21), failing
the VM bank audit. Neither object is linked into the tested implementation, and
no audit/ABI rule is relaxed to accommodate either. Their rejection records are
retained. The supported implementation keeps the explicit register-only MOV.

## Reproduction

Run from the worktree root, using fresh output directories. Build/test before
timing; execute benchmark jobs serially.

```sh
python3 -m unittest discover -s tools/asmgen -p 'test_*.py'
python3 doc/asm/benchmarks/layered-migration-20261111/build.py .obj-state-loads/reproduce --artifact-root ../quickjs-llvm-handlers
python3 doc/asm/benchmarks/native-continuation-ir-20261112/extra.py .obj-state-loads/reproduce
python3 doc/asm/benchmarks/state-load-ir-20261112/micro.py .obj-state-loads/reproduce-fixed \
  --rounds 5 --iterations 5000000 \
  --case local --case closure_read --case closure_write --case rest --case constructor \
  --variant before_plain=.obj-native-repair/live-callee/plain/qjs \
  --variant after_plain=.obj-state-loads/reproduce/plain/qjs \
  --variant before_tos=.obj-native-repair/live-callee/tos/qjs \
  --variant after_tos=.obj-state-loads/reproduce/tos/qjs
```

Repeat with 20 million iterations and only rest/local for the longer cohort.
`tools/bench-asm-codegen.py` reproduces the isolated suites with `--suite
DeltaBlue` or `--suite Typescript`, `--rounds 3 --order alternate`, the existing
21-file bytecode directory, and `--plain/--cached NAME=RUNNER` for the four frozen
runners recorded in metadata. `report.py` only archives/verifies completed runs;
`logs.json.gz` preserves exact stdout/stderr keyed by original relative log path.
