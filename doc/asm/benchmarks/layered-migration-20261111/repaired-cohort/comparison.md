# Full non-PGO cohort

O3 handlers, C O2, unchanged C source/objects, no PGO/LTO/static branch weights.
Two alternate-order rounds. Values are standard full-run Octane scores.
Each candidate is compared with its adjacent migration parent and original96.

| Mode | Layer | Round scores | Median | vs parent | vs96 | vs189 |
|---|---|---|---:|---:|---:|---:|
| plain | base96 | [7785.0, 7821.0] | 7803 | +0.00% | +0.00% | -0.44% |
| plain | parent189 | [7839.0, 7836.0] | 7837.5 | +0.44% | +0.44% | +0.00% |
| plain | layer193 | [7836.0, 7797.0] | 7816.5 | -0.27% | +0.17% | -0.27% |
| plain | layer201 | [7808.0, 7788.0] | 7798 | -0.24% | -0.06% | -0.50% |
| plain | layer203 | [7781.0, 7702.0] | 7741.5 | -0.72% | -0.79% | -1.22% |
| plain | layer210 | [7819.0, 7791.0] | 7805 | +0.82% | +0.03% | -0.41% |
| plain | layer215 | [7781.0, 7827.0] | 7804 | -0.01% | +0.01% | -0.43% |
| cached | base96 | [8181.0, 8231.0] | 8206 | +0.00% | +0.00% | -1.53% |
| cached | parent189 | [8357.0, 8310.0] | 8333.5 | +1.55% | +1.55% | +0.00% |
| cached | layer193 | [8358.0, 8350.0] | 8354 | +0.25% | +1.80% | +0.25% |
| cached | layer201 | [8369.0, 8395.0] | 8382 | +0.34% | +2.14% | +0.58% |
| cached | layer203 | [8400.0, 8353.0] | 8376.5 | -0.07% | +2.08% | +0.52% |
| cached | layer210 | [8309.0, 8357.0] | 8333 | -0.52% | +1.55% | -0.01% |
| cached | layer215 | [8420.0, 8411.0] | 8415.5 | +0.99% | +2.55% | +0.98% |

## Per-suite repeated-loss review

These flags mean both within-round candidate/parent changes are below -2%.
They require review with the retained isolated-suite experiments and baseline drift.

| Mode | Layer | Suite | Round deltas | Median delta |
|---|---|---|---|---:|
| plain | layer203 | SplayLatency | [-9.350273889227022, -18.404247133953987] | -13.85% |
| plain | layer210 | Box2D | [-5.27426160337553, -5.361260568793236] | -5.32% |
| cached | layer201 | zlib | [-2.3527692532514966, -2.1469256608733778] | -2.25% |
