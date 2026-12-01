# Exact probe-block counters

Diagnostic checkpoint after `214fb5a`; production code is unchanged and the
accepted original remains `68a1166`. All instrumented images live separately
under `.obj-ic-probe-counts` and are **not performance/scoring images**.

## Instrumentation and verification

Insert explicit `llvm.instrprof.increment` counters into emitted LLVM IR for
property entries, own-hit categories, secondary/poly/shared probes, slow exits
and special-handler branches. Each counter has an explicit block index and a
separate diagnostic profile name. Read the recorded array directly using
`llvm-profdata show --text`; do not infer entry frequencies from asm-unreachable
CFG exits or reweight optimizer-produced branch estimates.

The initial all-block experiment increases keyed-probe register pressure enough
to cause an illegal native frame. The existing root-CFI check rejects it; it is
never linked or executed. The final selected-block counters pass unchanged CFI,
register/frame, relocation and native-object audits in both ABIs, with zero
normal calls. Profiling globals use the existing standard-profile permissions;
no audit exemption or LLVM patch is added. Separate modules/maps preserve the
exact block-to-counter association.

All 16 fresh-process calibrations pass (8 cases × 2 ABIs):

| Calibration | Entries | Direct primary | Poly own | Shared own | Other |
|---|---:|---:|---:|---:|---|
| Mono | 1001 | 1000 | 0 | 0 | 1 cold-record exit |
| Poly | 1002 | 500 | 500 | 0 | 2 cold-record exits |
| Mega | 606 | 0 | 0 | 600 | 6 cold-record exits |
| Prototype data | 1001 | 0 | 0 | 0 | 1000 special entries |
| Getter | 1001 | 0 | 0 | 0 | 1000 special entries |
| Own store | 1001 | 1000 | 0 | 0 | 1 property-service exit |
| Keyed own read | 1001 | 1000 | 0 | 0 | 1 keyed-slow exit |
| Dense numeric read | 1001 | 0 | 0 | 0 | 0 keyed-IC probe entries |

Named-load cold-record exits and store/keyed slow exits are different events;
do not treat an absent load-record block as evidence of zero C cold records.

## Fixed-work observations

For each of Gameboy, Typescript, CodeLoad and RegExp, run three fresh processes
in each ABI: **24 valid unscored runs**. Load the same 21 bytecodes, keep original
workload/checksum code, disable warmup and configure every selected benchmark
body for exactly two deterministic runs. This includes suite setup and loading;
printed Octane scores and elapsed values are not used as performance evidence.
Only the diagnostic C driver changes benchmark execution settings.

Gameboy counts are identical across all six processes. It executes 30,024,085
get_field entries: 19,574,680 primary own hits, 9,491,697 polymorphic own hits and
775,197 prototype-data completions. The 5,971,485 method lookups include 1,851,263
poly own hits and 680,451 prototype-data completions. get_length completes
1,802,344 default TypedArray length hits. Almost all numeric indexed operations
avoid keyed IC probing, as intended.

Typescript executes exactly 107,164,951 get_field and 31,534,470 get_field2 entries
in each process. Primary/poly/shared distributions vary; keep all samples and
ranges. Its method path completes about 16.934 million prototype-data handlers,
over half of method-lookup entries, whereas plain get_field has only 161
prototype-data completions. This makes prototype method completion a concrete
candidate for optimization, without claiming any measured timing benefit yet.

RegExp executes 503,449 method-lookup entries. In every process, 254,639 special
entries immediately choose original lookup; only 185 complete a cached prototype
field. This is a concrete repeated-fallback problem, not a timing inference.
CodeLoad has much lower property counts and remains a separate cold compile/
allocation/free investigation; these counters do not explain its timing deficit.

## Confirmed delayed-initialization refresh hole

The separate C fixture passes **3021 checks in each ABI**:

1. Create a RegExp and a JS function returning `r.exec('x')`. Before first use,
   RegExp.prototype.exec has AUTOINIT descriptor flags (0x33).
2. The first IC record is FALLBACK (kind 2), without a validity cell. The actual
   property operation initializes the prototype method; its flags become normal
   data (0x3). Receiver layout/class remain unchanged.
3. Another 1000 real calls remain FALLBACK with no additional cold record. The
   original record never notices the prototype descriptor transition.
4. Explicitly rerun the same cold classifier, without changing JS behavior. It
   now produces LOAD_PROTO_FIELD (kind 3) and a valid dependency cell.
5. Temporarily disable the actual prototype hash bucket. The JS method call
   still succeeds with unchanged miss counts, proving an actual cached hit.

The diagnosis is established. A fix is not yet integrated in this checkpoint.
Watch prototype AUTOINIT observations using existing weak validity cells; after
initialization invalidates them, refresh that specific fallback once through
the existing cold path. Preserve genuine exotic/unsupported fallbacks, optional
allocation-failure behavior, same-guard replacement, atoms/owners and weak realm
lifetimes. Own AUTOINIT already changes the receiver layout and must not gain
an unnecessary ancestor dependency. A module AUTOINIT can resolve to VARREF;
it must stop at a safe fallback rather than repeatedly recording every read.

Do not claim every RegExp fallback is this case before comparing post-fix
counters. Do not add C work to ordinary own/prototype hits. Retain class checks
and validity-before-weak-holder proof. Validate allocation/error/mutation/GC
cases and standard profile instrumentation, then measure a coherent batch with
the original non-PGO/non-LTO suite. No function-address tuning.

Reproduction scripts, explicit mappings, calibration/workload counts, source
hashes and complete logs are under [evidence/probe-counts](evidence/probe-counts).

Archived profile-text and aggregate-log copies normalize trailing whitespace only.
Raw profile hashes and every parsed counter value are retained unchanged.
