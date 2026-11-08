#!/usr/bin/env python3
"""Resolve counters from the separate ASM diagnostic instrumentation patch."""
import argparse
import json
from pathlib import Path
import re


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('profile_dir', type=Path)
    args = parser.parse_args()
    root = args.profile_dir
    ids = {int(m[1], 16): m[2] for m in re.finditer(
        r'^([0-9a-f]+) a DIAG_ID_(\w+)$', (root / 'count-symbols.txt').read_text(), re.M)}
    summary = {}
    for suite in ('richards', 'typescript'):
        path = root / ('typescript-warm-counts.txt' if suite == 'typescript' else 'richards-counts.txt')
        ops, helpers, frames = {}, {}, None
        for line in path.read_text().splitlines():
            fields = line.split()
            if fields[0] == 'aarch64':
                assert fields[2] not in ops, 'duplicate dump; use a fresh output file'
                ops[fields[2]] = int(fields[3])
            elif fields[0] == 'diag_helper':
                helpers[ids[int(fields[1])]] = int(fields[2])
            elif fields[0] == 'diag_frames':
                assert frames is None, 'duplicate dump'
                frames = int(fields[1])
        helpers.pop('js_asm_trace_hit', None)
        assert frames is not None
        summary[suite] = dict(scope='one fixed-work iteration after warmup; initialization/reset excluded',
                              source_file=path.name, frames=frames,
                              opcodes=dict(sorted(ops.items(), key=lambda p: -p[1])),
                              helpers=dict(sorted(helpers.items(), key=lambda p: -p[1])))
    (root / 'counts-summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps({s: {'frames': d['frames'], 'opcodes': sum(d['opcodes'].values()),
                          'helper_calls': sum(d['helpers'].values())} for s, d in summary.items()}, indent=2))


if __name__ == '__main__':
    main()
