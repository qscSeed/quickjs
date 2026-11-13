# Native cleanup function alignment screen

Same cached call-result semantics and C library; only cleanup function alignment
changes (base/default 4, 16, 32, 64 bytes). Three serial rounds, 20M iterations,
all samples retained. No PGO/LTO. Each candidate passes native object/CFI audit
and the differential smoke. The 64-byte candidate improves the missing-argument
median in this short screen; this does not isolate a hardware cause. A separate
five-round longer validation is in ../cached-result-final-micro.

The compiler uses standard LLVM function alignment, applied to root_exit and
frame_return_{start,init,range}, not a per-bytecode instruction or a benchmark
name special case. Artifacts .obj-entry-frame/align-probe-{16,32,64} retain the
full generated manifest with command, hashes and object audit.
