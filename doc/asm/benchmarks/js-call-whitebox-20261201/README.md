# White-box diagnosis of the cached JS-to-JS loop

The dedicated-class implementation at 1b60508 is compared with direct IR builtin entries at f735dff. All measured executables remain non-PGO. The isolated loop calls a small ordinary JS function and never enters an IR builtin body.

The reproduced slowdown comes from greater CPU cycle cost for essentially identical work. Placement controls identify the native frame and return continuation region as a substantial contributor. These controls establish an address/layout effect. They do not identify a particular instruction-cache set or branch predictor structure.

## Executed paths and machine instructions

A separate LLVM counter-instrumented build executes jsCalls(65536). Both binaries have 932 profiled functions, 41 active functions, and identical CFG hashes and every block counter for those 41 functions. This includes call1, frame_enter_call, frame_init_call, invoke_result_call1 and root_exit. These instrumented binaries provide path counts only.

The JS branch of call1 and the shared frame entry, guards, cleanup and integer loop operations retain the same instructions and register assignments. The call1 machine-code difference is in its IR-only branch. C JS_CallInternal and js_asm_run retain their frame sizes. The initialized JS_UNDEFINED vector has identical bytes in all binaries.

root_exit handles ordinary child returns when its parent field is non-null. In the counted case its child-return block executes 65,537 times. It is a hot ordinary JS return continuation in this workload.

## Fixed-work hardware measurements

The original frozen executable runs with --std so the case can stop itself with os.kill at two boundaries. An external parent uses proc_pid_rusage(RUSAGE_INFO_V4) while the child is stopped, then computes deltas of the OS-maintained per-process instruction and cycle counters. Startup and warmup are excluded. The timed interval contains jsCalls(8388608), two boundary timing calls and the matching stop boundary. No probe runs in an individual handler or loop iteration. Counter overhead at the two boundaries is negligible relative to approximately 2.972 billion instructions.

Each executable is launched at an equal-length path. The main control cohort has 28 rounds with seven variants, rotating every variant through every run position and reversing direction in alternate groups of seven rounds. All checksums agree. Individual runs and paired comparisons are in [measurements.json](measurements.json).

| Variant | Median retired instructions, million | Median CPU cycles, million | Median elapsed ms |
|---|---:|---:|---:|
| class | 2971.820 | 416.757 | 97.504 |
| direct | 2971.836 | 426.635 | 99.973 |
| late | 2971.797 | 416.441 | 97.157 |
| root_exit | 2971.843 | 421.021 | 98.446 |
| tail28 | 2971.823 | 424.412 | 99.002 |
| tail128 | 2971.844 | 428.853 | 100.131 |
| table8 | 2971.858 | 430.927 | 101.143 |


The paired direct/class cycle change is +3.41%, while the paired instruction change is approximately +0.00006%. In earlier balanced cohorts the cycle regression was also reproducible. The result is an efficiency change per retired instruction.

## Causal address controls

The first placement experiments measured two address groups. Most generated loop handlers moved by 68 bytes modulo 128, and the native frame/return region moved by 100 bytes modulo 128. Unexecuted filler restores the old relative positions without altering any original object instruction bytes. The linker resolves PC-relative references to their new targets.

- late adds 28 bytes before the unused IR builtin function region. The later frame/return code and following sections move.
- root_exit adds 28 bytes immediately before root_exit and 100 bytes after it. Following sections have the same positions as tail128.
- tail28 and tail128 add filler only after the last native function. Handler addresses remain unchanged. These controls account for the accompanying movement of following sections and constants.
- table8 changes the dispatch table placement by eight bytes and keeps the interpreter code positions unchanged.

The late/tail28 constant vector address is exactly 0x10015d6a0 in both. The root_exit/tail128 constant address is exactly 0x10015d710 in both. Its contents are always 00000000000000000300000000000000.

| Matched comparison | Paired cycle change | Paired instruction change | Ordering-block bootstrap interval for cycles |
|---|---:|---:|---|
| direct/class | +3.407% | +0.00006% | +2.904% to +4.087% |
| late/tail28 | -2.148% | -0.00283% | -2.932% to -1.053% |
| root_exit/tail128 | -1.478% | +0.00100% | -2.508% to -0.437% |
| late/direct | -3.185% | -0.00380% | -3.757% to -2.270% |
| tail28/direct | -1.060% | -0.00098% | -1.432% to -0.540% |
| table8/direct | -0.035% | +0.00223% | -1.493% to +1.239% |


The matched late/tail28 comparison attributes about a 2.15% cycle reduction to moving the frame/return code, beyond the effect of moving the following sections. The matched root_exit/tail128 comparison isolates a substantial return-continuation contribution, about 1.48%. Moving the dispatch table alone does not produce a reliable improvement in this cohort.

Another 24-round cohort separately moved frame_enter_call, frame_init_call and root_exit. Moving either frame_enter_call or root_exit recovered roughly two thirds of that cohort's cycle gap. Moving frame_init_call alone had a smaller effect. The raw object text checks verify that removing the inserted gaps recovers every original instruction byte.

A content control replaces the seven zero words in late with seven ARM64 NOPs. Both executables have identical symbol addresses and differ in exactly those seven words. Their hardware counters remain close, and instruction counts do not increase. The filler is unexecuted.

These are diagnostic address interventions. The byte counts reproduce particular positions in these frozen executables and are not a general function alignment policy.

## Sampling evidence and limits

CPU Counters recordings provided PC distributions and pipeline-level metrics. All runs used Super cores at approximately 4.25 GHz. The largest ordinary handler sampling difference was near local-slot loads and dispatch in get_loc_check, with substantial samples also in frame initialization, entry and return.

The first pair had an Instruction Delivery Bottleneck increase from 2.47% to 3.97%. Repeated recordings did not retain that ordering. These broad sampling fractions are therefore not used to declare an instruction-cache or predictor root cause. The primary attribution uses fixed-work process counters, matched address interventions, identical block counts and instruction-byte proofs.

The current localization is the address/neighborhood sensitivity of native JS frame entry and return code, with an additional contribution from following-section placement. More specific attribution to I-cache, BTB, return prediction or a cache bank remains unproven.

Full local Instruments recordings and exported XML remain under .obj-direct/whitebox. The JSON retains all counter cohorts, the PC distribution summaries, paired comparisons, addresses and proofs. The independent [counter-probe.py](counter-probe.py) runs the two-boundary measurement against a selected executable.
