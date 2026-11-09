# Cached unary/store consumers and short apply lists, 2026-11-09

The target remains every one of Octane's 17 components exceeding both pristine
non-IC C and the pre-internal-call ASM baseline. The repeated complete-suite
comparison of this candidate has finished. No total-score or focused
result establishes completion.

## Cache consumers

Cached lnot handles primitive integer/boolean/null/undefined values directly,
and uses the existing inline truth conversion for floats, strings, ropes,
objects, Symbols and short BigInts. Its result remains owned in registers.
Reference inputs materialize before possible C destruction; heap BigInts and
unsupported tags retain the original path.

Cached put_array_el consumes the register-owned new value, with the original
object/integer/class/count guards. Existing dense slots publish the new owner
before releasing the old slot and then the receiver. C destruction first
materializes all operands. Append guards and generic setters reuse the
original normal handler at new labels, avoiding repeated decoding without
changing any existing instruction. Key conversion, exotic/proxy/typed-array,
property restrictions and exception rules stay in their semantic services.

Both new bodies are appended. Every instruction byte of the previous complete
assembly text is identical; two cache-table pointers choose the new entries.
Four controls compile the same text and C core and share all linked symbol
positions, enabling lnot and store independently. A diagnostic counts hits,
never supplying accepted timings. Over original fixed work (including setup),
RayTrace has 10,790,850 cached lnot entries; NavierStokes has 13,627,568 cached
stores, all in bounds. Box2D has 1,650,804 store entries, of which 1,575,337 are
in bounds. RegExp uses neither new entry in this diagnostic.

Seven rotated rounds use identical serialized functions, fixed 100 RayTrace
runs/five warmups and 60 NavierStokes runs/five warmups. They are elapsed-time
diagnostics, not Octane scores. All executable path lengths and argv[0] match.

| Combined elapsed change | vs matched entries disabled | vs previous actual binary | vs C | vs earlier ASM |
| --- | ---: | ---: | ---: | ---: |
| raytrace | -0.77% | -0.90% | +1.67% | -4.45% |
| navier-stokes | -1.75% | -0.71% | -30.28% | +0.15% |

These small, variable effects do not establish the whole target. A pointer
change for an entry the workload does not execute cannot explain its entire
timing difference. Do not assign all differences between the factorial arms
to those entry bodies or sum their median effects.

## Short apply argument lists

The ASM backend retains the original native apply frame and public JS_Call /
JS_CallConstructor2 entries, including COPY_ARGV. A guarded helper substitutes
a fixed four-value native stack buffer for build_arg_list's temporary heap
buffer. It duplicates and releases values in the same order and retains the
second callee argument copy; assignments in the callee cannot mutate the input
list or prematurely release the original list values.

Eligibility requires an ordinary fast array or mapped/unmapped arguments,
count at most four, and an own ordinary integer length equal to that count.
Guards perform no observable property access. Accessors, proxies, holes,
length mismatches, large lists and other classes retain the original generic
list preparation. Mapped arguments copy through the existing var-ref views.
Neither GC policy/thresholds nor heap/stack limits are tuned; eligible calls
actually avoid a temporary allocation/free.

quickjs.c adds a call guarded by JS_ASM_ENABLED. The helper resides in the
backend's control-runtime include. Default C preprocessed tokens match this
phase's frozen baseline when file/line metadata is normalized; its 20 upstream
and directed JS suites pass in a fresh C-core build. The timed C baseline is
still the frozen pristine executable, not this rebuilt validation binary.

A same-core control changes only the helper's first two ARM words to
`mov w0,#0; ret`, before any prologue executes. It returns ineligible without
observable operations, then uses the original heap-list path. All linked
symbol positions match the enabled candidate. The separate previous binary
is frozen before the apply change. Counter-only builds confirm 6,992,057
eligible calls in RayTrace's 100/five diagnostic (including setup), with zero
ordinary-bytecode C-helper fallbacks. NavierStokes has zero eligible calls.

Five rotated fixed-work RayTrace rounds produce the following medians:

| Per original render | C | Earlier ASM | Previous candidate | Same-core heap control | Short-list candidate |
| --- | ---: | ---: | ---: | ---: | ---: |
| Milliseconds | 15.343350 | 16.288160 | 15.602450 | 15.492740 | 15.169130 |

The short-list path reduces median elapsed time by 2.09% versus the matched
heap control, 2.78% versus the previous actual candidate, 1.14% versus pristine
C and 6.87% versus earlier ASM. It beats C and the heap control in all five
paired rounds. These local diagnostics are not a complete-suite claim.

## Correctness and pending completion audit

Cached release, plain release and fresh C-core ASan+UBSan each pass 24 suites:
ten upstream JS suites, ten directed JS suites and four internal suites.
Internal checks include 210 calls, 9101 raw bytecode, 244 ownership and 34
interrupt checks. New apply checks cover 44 JS cases and pass pristine C too.
Additional native checks verify argument padding, cross-realm contexts, native
apply frame visibility and native-to-JS reentry. Ownership checks retain list
values after callee parameter mutation and verify original release order.
Assembly memory accesses remain uninstrumented; leak detection is off.

Both ELF assembly modes compile; native object validation confirms all 250
handler entries and no C opcode oracle. The default cached build is restored,
and its C/ASM text and constants match the frozen candidate. The known earlier
for-await integration failure remains separate; make test-asm is not claimed
all-green.

Six complete rounds were predeclared, with pristine C / earlier ASM / candidate
orders rotated evenly. Each process is fresh, loads the same 21 serialized
inputs, and leaves original warmup, intrinsic eval/new Function, GC settings
and the 8 MiB stack limit unchanged. Only explicit clock discontinuities above
100 ms may be excluded. Completion still requires inspecting every component;
a focused win or total score alone is insufficient.

Large immutable sources, binaries and logs remain in sibling artifact folders
quickjs-ic-bench/arm64-cache-consumers2-20261109 and
quickjs-ic-bench/arm64-small-apply-20261109. Local scripts refer to frozen
artifacts and must not be run blindly against arbitrary working trees.


## Six-round complete bytecode result

All 18 fresh-process runs pass every unmodified workload check, load exactly
21 identical serialized inputs and load zero source scripts. No clock-jump
exclusion occurs. Total medians are C 7376.5, earlier ASM 7501 and candidate
7988.5: +8.30% versus C and +6.50% versus earlier ASM. These totals do not
establish the all-component target.

| Component median score | C | Earlier ASM | Candidate | vs C | vs earlier ASM |
| --- | ---: | ---: | ---: | ---: | ---: |
| Box2D | 9576 | 9653.5 | 10291.5 | +7.47% | +6.61% |
| CodeLoad | 39013 | 38264 | 38192.5 | -2.10% | -0.19% |
| Crypto | 2877 | 3312.5 | 3468 | +20.54% | +4.69% |
| DeltaBlue | 2002 | 1840 | 2169.5 | +8.37% | +17.91% |
| EarleyBoyer | 5850 | 5646 | 6013 | +2.79% | +6.50% |
| Gameboy | 20478 | 20428 | 22394.5 | +9.36% | +9.63% |
| Mandreel | 2592.5 | 2728 | 3002.5 | +15.81% | +10.06% |
| MandreelLatency | 22405.5 | 23853 | 24318 | +8.54% | +1.95% |
| NavierStokes | 5217 | 7119 | 6994 | +34.06% | -1.76% |
| PdfJS | 13032 | 12828.5 | 13045 | +0.10% | +1.69% |
| RayTrace | 4833 | 4529 | 4881.5 | +1.00% | +7.78% |
| RegExp | 1096 | 1090.5 | 1099 | +0.27% | +0.78% |
| Richards | 2133 | 1998 | 2255 | +5.72% | +12.86% |
| Splay | 10154 | 9811.5 | 10235 | +0.80% | +4.32% |
| SplayLatency | 26756 | 25815 | 28088.5 | +4.98% | +8.81% |
| Typescript | 35043.5 | 33396 | 35315.5 | +0.78% | +5.75% |
| zlib | 5462.5 | 6101 | 6704 | +22.73% | +9.88% |

Every score is higher-is-better, including the latency components. The target
is **not achieved**: CodeLoad is -2.10% versus C and -0.19% versus earlier ASM;
NavierStokes is -1.76% versus earlier ASM. A joint whole-round paired bootstrap
(10,000 resamples, exploratory local-session intervals) places NavierStokes /
earlier ASM at 0.9745–0.9980, with only one of six paired wins. CodeLoad / C
is 0.9713–1.0069, two of six wins; CodeLoad / earlier ASM is 0.9859–1.0222,
three of six wins. Thus the former is a more consistent remaining regression;
the latter remains noisy and needs profiling rather than a guessed cause.

PdfJS / C is +0.10% (interval 0.9955–1.0045) and RegExp / C +0.27%
(0.9986–1.0185). These are not established stable wins either. Positive
component medians must not be substituted for the remaining confidence audit.
Typescript / C wins all six pairs, with interval 1.0030–1.0198. All raw values,
intervals, settings, source/binary identities and validation are in the
[archive](benchmarks/cache-apply/). There is no hardware-counter attribution
of the remaining slowdown.

Next work should isolate NavierStokes's dispatch/cache transitions and profile
CodeLoad's native compilation versus bytecode execution. Neither can be
explained by short apply calls based on the current diagnostics. Keep the full
17-component / two-baseline objective active.
