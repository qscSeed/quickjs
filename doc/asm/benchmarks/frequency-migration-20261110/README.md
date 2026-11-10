# Frequency-directed migration evidence

The trace uses the existing 21-file offline Octane bytecode corpus. It counts
58,409,380,265 executed instructions over 155 observed opcode names. The initial
28 generated operations cover 28.8123% of executions.

`octane-opcodes.txt` is the unmodified trace. `baseline-census.json` freezes
the initial generated set; `trace-provenance.json` records binary/corpus hashes.
Recompute the remaining priority with:

```sh
python3 tools/handler-frequency.py doc/asm/benchmarks/frequency-migration-20261110/octane-opcodes.txt
```

These are execution counts, not CPU-time shares. Trace mode adds counters and
disables TOS caching; adaptive Octane iteration counts differ from release.
The instrumented trace score is not a performance result.

Correctness and native object results are in `validation.json`,
`native-audits.json`, `*-tests.log` and `*-upstream.log`. The expanded raw tests
also pass against the frozen pre-migration assembly (`raw-before-plain.log`).
`c-text-proof.json` confirms that unprofiled C VM text is unchanged.

`full-profile-proof.json`, `octane.profdata.json`, `training-*.log` and
`full-build-final.log` preserve training and correctness already completed
before the user deferred whole-program PGO performance work. These do not
establish a new PGO speedup. The initial profile-use attempt missed a qjsc
auxiliary training case; adding that case and rebuilding removes the diagnostic
in the final accepted build.

`benchmark-interrupted/` retains all initial logs and the stop annotation.
`benchmark-no-pgo/` retains the two subsequent non-PGO rounds and the observed
background-load note. `runs.json` and `summary.json` combine only complete
non-PGO rounds. `comparison-provenance.json` records that selection and hashes;
`excluded-from-primary.json` retains the unpaired plain-after and PGO pilot
records. All component scores and CV values are available. Because of large
environment drift, these results do not establish stable performance changes.
