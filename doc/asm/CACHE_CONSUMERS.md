# Cached consumers and execution ABI, 2026-11-09

The final candidate meets the requested complete-suite performance target in
this Apple M5 session, exceeding both pristine C and pre-internal-call ASM.
Changes are limited to interpreter execution paths.
The default C interpreter, GC policy, heap thresholds, bytecode format,
workloads, warmup settings and benchmark stack limit are unchanged.

The ASM configuration now selects the one-value stack cache by default.
`CONFIG_ASM_TOS_CACHE=` selects the plain ASM backend. x0/x1 hold an owned top
value whose slot is included in x21. x22/x23 are the normal/cache dispatch
tables; x24 holds the runtime in both modes. Cached-mode opcode fetch uses w9
only until its indirect branch. The C root pairs realm/pool loads to make room
for the invariant runtime without moving the old following handlers just to
initialize another register. Internal JS calls still have no C entry/prologue.

Three missing cache transitions are implemented:

- `get_field`, `get_field2` and `get_length` consume the register-owned receiver
  and keep their result cached. Ordinary/prototype data-property lookup uses
  the existing shape algorithm. Accessors/exotics materialize the receiver and
  use the unchanged generic property service. The receiver is released after
  duplicating the result; actual destruction preserves that result across C.
- Dense `get_array_el{,2}` consumes a cached integer key. Guards match the
  existing dense-array macro. On failure the key is materialized and control
  reaches the original slow entry with its already prepared borrowed operands.
  That entry retains key conversion/consumption and exception stack rules.
- Thirty-one base loads/constants/dup operations have a cached spill entry
  immediately before their ordinary entry. It stores the previous top and
  falls through. Ordinary dispatch skips that entry. This removes the old
  separate spill stub's branch without changing the actual load/refcount work.

Missing-argument filling, local initialization and capture-pointer
initialization use bottom-tested loops. Zero-capture return branches directly
to the local cleanup test after preparing its pointer in an existing slot.
Ownership order, polling frequency, frame size and stack checks are unchanged.
The state remains 176 bytes and the fixed child header remains 272 bytes.

## Controlled diagnostics

All accepted timings load identical serialized `.qbc` inputs, with no source
script loading, IC, tracing, sanitizers or LTO. Intrinsic workload dynamic
compilation is unchanged. Processes run serially in rotated order. Fixed-work
experiments are diagnostics, not official Octane scores.

Property/array controls compile all handlers into a common assembly body and
change only five cache dispatch entries. The same C core and linked symbol
addresses are shared. Loads and their fallthrough controls likewise differ
only in dispatch entries, keeping code positions identical.

| Median per invocation | Property cache off | Property cache on |
| --- | ---: | ---: |
| Richards | 1.736774 ms | 1.605450 ms |
| Typescript | 876.991500 ms | 823.572000 ms |

These five-round diagnostic effects are -7.56% / -6.09% elapsed time. They
identify a useful property-cache transition, not a percentage decomposition of
an older C/ASM gap. Native-call shortcuts had much smaller, mixed effects and
were withdrawn; see [NATIVE_CALL_EXPERIMENT.md](NATIVE_CALL_EXPERIMENT.md).

The first array-only extension does not show uniform gains. Adding producer
fallthrough then compares the following same-layout five-round controls:

| Median per invocation | Property cache | + producer fallthrough | + array cache |
| --- | ---: | ---: | ---: |
| Richards | 1.604541 ms | 1.587961 ms | 1.594826 ms |
| Typescript | 823.734000 ms | 828.029000 ms | 822.255000 ms |

Those are screening points, with noisy Typescript rounds. Effects from separate
cohorts must not be added. The final complete-suite comparison is the deciding
performance check, including the latency components.

An earlier ABI-only experiment also failed to establish the target: five full
rounds scored C 7107, earlier ASM 7194, old cache ABI 7146 and revised cache ABI
7214. Revised/earlier ASM is +0.28%, winning 2/5 pairs, with an exploratory
whole-round bootstrap interval 0.9581–1.0579. Revised/C is +1.51%, interval
0.9782–1.0590. That experiment is not a proven performance gain. Its initial
register change also moved handlers; the final candidate pairs root metadata
reads and retains the old root/cache-invalid instruction counts before adding
producer entries. Do not attribute final gains to register renaming alone.

## Correctness scope

Default cached ASM and explicit plain ASM each pass ten upstream and five
directed JS suites plus four internal suites: 137 call checks with zero
ordinary-bytecode C-helper fallbacks, 175 raw, 223 ownership and 34 interrupt
checks. The 78 new property checks also pass pristine C. They cover receiver
identity, ordinary/prototype/missing fields, accessors/proxies, fresh chains
whose intermediate owners are destroyed, dense/sparse/typed arrays, key
conversion/throw, indexed methods and exception restoration.

ASan+UBSan C-core validation passes the selected cached implementation.
Assembly memory accesses are not sanitizer-instrumented; leak detection is
off. Both plain and cached ELF assembly compile, and both objects pass the
250-handler check. The pre-existing integration for-await close-order failure
is recorded separately; `make test-asm` is not claimed all-green.

## Complete bytecode comparison

Five serial rotated rounds compare pristine non-IC C, the frozen pre-internal-call
ASM, cached property/producer entries, and the final default ASM including dense
array cache entries. All 20 fresh-process runs pass the unmodified Octane checks,
load the same 21 serialized inputs and load zero source scripts. Intrinsic
`eval`/`new Function` is unchanged. No clock discontinuity was excluded.

| Official total score, higher is better | C | Earlier ASM | Properties + producer entries | Final default ASM |
| --- | ---: | ---: | ---: | ---: |
| Five-round median | 7164 | 7077 | 7461 | **7593** |

Final/C is **+5.99%** and final/earlier ASM **+7.29%**, winning all five paired
rounds for both comparisons. Exploratory 95% intervals from 10,000 joint
whole-round bootstrap resamples are 1.0465–1.0825 and 1.0072–1.1171. These
support this local-session comparison, not a universal gain on every workload
or machine. Total-score CVs are C 3.56%, earlier ASM 2.73% and final 2.81%.

Array entries add +1.77% to the median versus the property/producer candidate,
but win only 3/5 pairs and have interval 0.9611–1.0600. That component is not
independently established as a reliable gain. The combined default candidate
is selected because its complete-suite comparison clears both required
baselines. Its executable text and strings are identical to the property-only
control; exactly two constant-section words select the array entries.

| Component median | C | Earlier ASM | Final ASM | vs C | vs earlier ASM |
| --- | ---: | ---: | ---: | ---: | ---: |
| Box2D | 9597 | 9199 | 9993 | +4.13% | +8.63% |
| CodeLoad | 38061 | 37443 | 37804 | -0.68% | +0.96% |
| Crypto | 2752 | 3118 | 3350 | +21.73% | +7.44% |
| DeltaBlue | 1977 | 1808 | 2138 | +8.14% | +18.25% |
| EarleyBoyer | 5660 | 5298 | 5789 | +2.28% | +9.27% |
| Gameboy | 20320 | 19637 | 21200 | +4.33% | +7.96% |
| Mandreel | 2540 | 2620 | 2831 | +11.46% | +8.05% |
| MandreelLatency | 21769 | 22763 | 22557 | +3.62% | -0.90% |
| NavierStokes | 5117 | 6671 | 6712 | +31.17% | +0.61% |
| PdfJS | 12767 | 12406 | 12620 | -1.15% | +1.72% |
| RayTrace | 4736 | 4418 | 4565 | -3.61% | +3.33% |
| RegExp | 1076 | 1058 | 1070 | -0.56% | +1.13% |
| Richards | 2102 | 1950 | 2225 | +5.85% | +14.10% |
| Splay | 9909 | 9445 | 9942 | +0.33% | +5.26% |
| SplayLatency | 25439 | 25032 | 25233 | -0.81% | +0.80% |
| Typescript | 33723 | 31868 | 33983 | +0.77% | +6.64% |
| zlib | 5252 | 5828 | 6130 | +16.72% | +5.18% |

Richards and Typescript now exceed C by 5.85% / 0.77% and earlier ASM by
14.10% / 6.64% in this complete-suite cohort. The result is not uniform:
RayTrace remains 3.61% below C; PdfJS, CodeLoad, RegExp and SplayLatency also
have lower C-relative medians. MandreelLatency is 0.90% below earlier ASM.
Those are score changes; do not combine them with fixed-work elapsed changes.

The current default build's executable code, constants and strings match the
frozen timed candidate. Engine source matches the frozen source manifest;
the C interpreter, public header and C interpreter include are unchanged from
`c064083`. Default cached and opt-out modes are both validated. The original
for-await integration failure remains outside the passing Octane result.

Build the selected backend with `make CONFIG_ASM_AARCH64=y`. To disable its
cache use `CONFIG_ASM_TOS_CACHE=`. The fixed-work runner accepts
`--tos-variants NAME...` for cached executables. The default C build remains
unchanged.

[Archived evidence](benchmarks/cache-consumers/) includes every accepted full
run, screening rounds, binary/source identities, comparison scripts, validation
and the completion audit. [Native entry evidence](benchmarks/cache-abi/native-entry/)
records the withdrawn shortcuts. Scripts are historical local experiments;
source snapshots/flags must match before rebuilding their controls. Large
immutable binaries remain in sibling `quickjs-ic-bench/arm64-cache-loads-20261109/`.
Earlier phases are `arm64-native-entry-20261109`, `arm64-call-loops-20261109`,
`arm64-cache-abi-20261109` and `arm64-cached-fields-20261109`.
