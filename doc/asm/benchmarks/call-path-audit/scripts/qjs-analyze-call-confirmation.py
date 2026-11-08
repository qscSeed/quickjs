from pathlib import Path
import json, statistics, random
r = Path('/Users/wangyimin/workspace/meituan/quickjs-ic-bench/arm64-call-path-audit-20261108')
runs = json.loads((r / 'confirmation-focus/runs.json').read_text())
rng = random.Random(93)
out = {}
for suite in ['richards', 'typescript']:
    values = {name: [x['ns_per_iteration'] for x in runs
                    if x['suite'] == suite and x['variant'] == name]
              for name in ['base', 'both']}
    medians = {name: statistics.median(x) for name, x in values.items()}
    bootstrap = []
    for _ in range(10000):
        indices = [rng.randrange(12) for _ in range(12)]
        bootstrap.append(statistics.median(values['base'][i] for i in indices) -
                         statistics.median(values['both'][i] for i in indices))
    bootstrap.sort()
    out[suite] = dict(median_ns=medians,
        saving_ns=medians['base'] - medians['both'],
        time_reduction_percent=100 * (1 - medians['both'] / medians['base']),
        exploratory95_ns=[bootstrap[250], bootstrap[9749]],
        positive_rounds=sum(a > b for a, b in zip(values['base'], values['both'])), rounds=12)
(r / 'confirmation-analysis.json').write_text(json.dumps(out, indent=2) + '\n')
