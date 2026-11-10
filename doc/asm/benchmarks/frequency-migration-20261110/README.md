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
