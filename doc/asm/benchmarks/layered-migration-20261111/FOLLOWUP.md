# Follow-up decisions

No storage-policy or forced state-pair experiment is promoted. Restoring stack
output for post updates is -0.96% versus unchanged 201 in the isolated zlib
comparison, while unchanged 201 itself changes from a full-run -2.25% against 193
to isolated +1.74%. Environment stack output has no Crypto benefit. Forced
state-pair reads partially reduce plain DeltaBlue's isolated gap (-1.78% to
-0.93%), but show no consistent overall benefit, and unchanged 210 already
recovers DeltaBlue with identical shared function bodies. The clean state-value
prototype passes 94 compiler/native checks and 13,980 raw checks; it remains an
experiment, and its added primitive is absent from product source.

Box2D's full-run 203->210 -5.32% becomes -0.38% in four isolated paired rounds;
its original 96 full runs themselves span 9878/10408, showing why two-point
subtest comparisons require review. SplayLatency's full 203 -13.85% becomes
+1.16% in the isolated follow-up. Typescript's full 215 loss (about 2.36% against 201)
is -0.11% in four isolated rounds against 201. These follow-ups do not erase
the full-run losses or prove a specific hardware cause: isolation resets heap
history, code addresses/layout can matter, and within-launch/environment
variation remains. Every result is retained.

Use 201->215 as one 14-description acceptance batch (environment, composite and
atom-resource handlers); do not establish 203/210 as separate accepted baselines.
This batch size is comparable to earlier accepted 14/24-description batches.
The final full medians against 201 are +0.08% plain/+0.40% cached, and against
original 96 are +0.01%/+2.55%. They describe two whole-run rounds, not statistical
significance for small deltas. The earlier -9.21%/-5.02% cumulative losses
are not reproduced. No benchmark-specific padding or branch weights are added.

Final native product source is unchanged from the timed 215 candidate. Added
post-update tests retain the same executable sections in both modes, including
code, constants, function pointers and unwind tables; the exact section hashes
are retained under layer215. Final native compiler source is the already
verified 97-check version; both modes now pass 14,200 raw/16,399 differential/210
call checks. C source/ABI objects, PGO and LTO settings remain unchanged.
