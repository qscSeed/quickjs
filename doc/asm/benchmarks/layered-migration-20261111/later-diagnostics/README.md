# Later-layer diagnostics

The first isolated-suite cohort had plain201 SplayLatency, cached203 Crypto and
cached210 Mandreel losses. These are retained in layer193/original-cohort-diagnostic.json.
After the193 binding repair, focused repeat timing is in repeat/. SplayLatency
changes sign with substantial baseline spread; cached210 Mandreel is -0.49%
on throughput (both latency results retained). Crypto first repeats -1.75%.

A second Crypto block compares parent201, unchanged203 and an explicit read-only
state-value pair snapshot. Unchanged203 is now +1.40%, experimental203 +1.03%,
and the experiment is -0.36% versus unchanged203. There is no measured advantage
from forcing this pair. The experiment, including its added IR instruction, was
reverted before the final whole-suite cohort. Its patch and native offset-mutation
test are preserved for review; they are not accepted product changes.

Every result is an isolated-suite diagnostic, not a standard full-run Octane score.
Whole-suite timing is retained separately after the final candidate builds.
