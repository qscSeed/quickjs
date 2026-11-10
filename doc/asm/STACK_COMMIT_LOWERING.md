# Plain stack commit lowering

Date: 2026-11-10. Baseline: `99f1b0a` (94 generated descriptions).
Whole-program PGO remains deferred; this change uses no PGO or LTO.

## Problem and change

A plain producer stored its result using LLVM memory operations, then the
opaque dispatch assembly separately advanced reserved VM-SP x21. LLVM could
not combine that boundary into the original AArch64 store-with-writeback.

The common lowering now commits the value and VM-SP together in the audited
terminal template. It applies to the 34 producers and `get_field2`, whose
output occupies the current VM-SP cell and whose stack effect advances by one
16-byte value. Other stack effects retain their existing lowering; floating
numeric results still use direct FP stores. Zero immediate payloads/tags use
xzr without register materialization. Constant i32 widening preserves the
previous zero-extension semantics, including negative int32 bit patterns.

```asm
// Before (representative get_loc8 result commit):
stp x8, x9, [x21]
add x21, x21, #16
// After:
stp x0, x1, [x21], #16
```

The operation DSL retains shared semantics and ownership. This change belongs
to the common VM/LLVM boundary, rather than 35 handwritten handler bodies.
The machine audit validates the commit's declared output cells and net stack
effect, and checks actual post-index instruction bytes. Ordinary per-bytecode
calls are still absent.

## Tail duplication remains enabled

LLVM's layout pass can duplicate a common dispatch tail into predecessor
blocks to eliminate a jump. This copies code, not execution: each path still
dispatches once. It is a legitimate speed/size tradeoff. Inline assembly is a
coarse machine-instruction node in the duplication heuristic, so its internal
instruction count is not directly represented by that node count. This does
not prove the decision is harmful.

A compile-only probe with `-mllvm -tail-dup-placement=false` removes the extra
get_loc8 tail and reduces this plain module from 7,968 to 7,540 text bytes.
The accepted code retains the default LLVM policy. There is no runtime
comparison establishing that disabling it is faster, and no claim that tail
duplication caused the earlier noisy regression.

The previous module has 7,732 native text bytes; the fused version has 7,968
bytes because layout choices also change. The removed dynamic stack-pointer
instruction does not establish an overall throughput gain by itself.
Cached handler text is **byte-identical** before and after: 15,692 bytes,
SHA-256 `d860f0faed8f66a13f0e2d604285d0f215fb67560b622b4956d562cd18ba64f0`.

LLVM references: [layout threshold and tradeoff](https://github.com/llvm/llvm-project/blob/llvmorg-21.1.0/llvm/lib/CodeGen/MachineBlockPlacement.cpp),
[instruction-count heuristic](https://github.com/llvm/llvm-project/blob/llvmorg-21.1.0/llvm/lib/CodeGen/TailDuplicator.cpp).
The local toolchain is Apple Clang 21.0.0; upstream sources explain the design,
while local compile probes establish behavior for the installed toolchain.

## Reference-count semantics remain unchanged

The IR decrements a wrapping i32 counter, stores it and tests the resulting
signed value. Reusing a subtraction's signed LE/GT flags is not equivalent for
all i32 values: INT32_MIN minus one wraps to INT32_MAX, while subtraction
flags describe signed overflow. The existing C build also requests wrapping
integer behavior with `-fwrapv`. No positive-count assumption or `nsw` marker
is added. A minimal local probe also shows that adding `nsw` alone does not
necessarily remove the separate compare.

A safe follow-up must establish the ownership/range invariant before changing
this operation's arithmetic contract, or preserve exact wrapping behavior.
The separate compare is not classified as an automatically removable mistake.

## Validation

56 compiler/build checks pass. Four new checks inspect actual store-writeback
code, zero constant materialization, rejection of mutated writeback bytes and
rejection of a mismatched declared stack effect.

The plain and ASan+UBSan builds pass 16,399 differential cases (checksum
3225258874), 10,470 raw-bytecode checks, 210 JS-call checks, 34 interrupt checks
and 244 ownership checks. Plain mode passes ten upstream suites.
Mach-O plain/instrumentation/trace and ELF plain objects pass native audits.
The instrumentation probe is object compilation only, not whole-program PGO
training or measurement. No ELF runtime/unwinder/Test262 result is claimed.
Generated LLVM accesses are not sanitizer-instrumented.

The complete integration target still stops at the known C-baseline
`for await` close-order failure. That remains outside this lowering change.

[Raw evidence](benchmarks/stack-commit-20261110/README.md) preserves object
audits, text hashes and actual verification output.
