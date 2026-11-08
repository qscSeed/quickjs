#!/usr/bin/env python3
"""Summarize main-thread self samples; resolve collapsed ASM names using PCs."""
import argparse
from bisect import bisect_right
from collections import Counter
import json
from pathlib import Path
import re
import subprocess


def summarize(path, binary):
    text = path.read_text()
    load = int(re.search(r'Load Address:\s+(0x[0-9a-f]+)', text)[1], 16)
    symbols = subprocess.check_output(['nm', '-n', str(binary)], text=True)
    rows = [(int(m[1], 16), m[2]) for m in re.finditer(
        r'^([0-9a-f]+) [tT] (_(?:qjs_asm_handler_\w+|js_asm_run))$', symbols, re.M)]
    base = int(re.search(r'^([0-9a-f]+) [tT] __mh_execute_header$', symbols, re.M)[1], 16)
    # The final native handler is followed by js_asm_run's shared epilogue.
    # Resolve its branch target rather than attributing exits to using_check.
    if rows:
        dis = subprocess.check_output([
            '/Library/Developer/CommandLineTools/usr/bin/llvm-objdump', '-d',
            '--no-show-raw-insn', str(binary)], text=True)
        entry = dis.split('<_js_asm_run>:', 1)[1].split('\n\n', 1)[0]
        exits = re.findall(r'\bb\s+(0x[0-9a-f]+)\s+<handler_using_check\+', entry)
        assert len(exits) == 1, 'cannot identify shared ASM exit'
        rows.append((int(exits[0], 16), 'asm_exit'))
        rows.sort()
    positions = [r[0] for r in rows]
    tree = text.split('Call graph:\n', 1)[1].split('Total number in stack', 1)[0]
    started = False
    stack, nodes = [], []
    total = 0
    for line in tree.splitlines():
        match = re.match(r'^([ +!:|]*)(\d+) (.*)$', line)
        if not match:
            continue
        depth, count, desc = len(match[1]), int(match[2]), match[3]
        if 'Thread_' in desc:
            if started:
                break
            if 'main-thread' not in desc:
                continue
            started, total = True, count
        if not started:
            continue
        while stack and stack[-1]['depth'] >= depth:
            stack.pop()
        node = dict(depth=depth, count=count, children=0, description=desc)
        if stack:
            stack[-1]['children'] += count
        stack.append(node)
        nodes.append(node)
    functions, handlers, call_lines = Counter(), Counter(), Counter()
    leaf_total = 0
    for node in nodes:
        own = node['count'] - node['children']
        assert own >= 0, node
        if not own:
            continue
        leaf_total += own
        desc = node['description']
        name = desc.split('  (in ', 1)[0]
        functions[name] += own
        if name == '<deduplicated_symbol>':
            addresses = re.findall(r'0x[0-9a-f]+', desc)
            names = set()
            for address in addresses:
                pc = int(address, 16) - load + base
                idx = bisect_right(positions, pc) - 1
                names.add(rows[idx][1].removeprefix('_qjs_asm_handler_') if idx >= 0 else 'unresolved')
            label = next(iter(names)) if len(names) == 1 else 'ambiguous:' + ','.join(sorted(names))
            handlers[label] += own
        if name == 'JS_CallInternal':
            location = re.search(r'/(quickjs[^ /]*|quickjs-interpreter\.inc):(\d+)', desc)
            if location:
                call_lines[location[1] + ':' + location[2]] += own
    assert leaf_total == total, (path, leaf_total, total)
    builtin = text.split('Sort by top of stack, same collapsed', 1)[1].split('Binary Images:', 1)[0]
    for match in re.finditer(r'^\s+(.+?)  \(in .+?\)\s+(\d+)\s*$', builtin, re.M):
        assert functions[match[1]] == int(match[2]), (path, match[1], functions[match[1]], match[2])
    return dict(main_thread_samples=total, self_counts=dict(functions.most_common()),
                self_percent={k: v / total * 100 for k, v in functions.most_common()},
                resolved_asm_self_counts=dict(handlers.most_common()),
                call_internal_self_source_lines=dict(call_lines.most_common()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('artifact_dir', type=Path)
    args = parser.parse_args()
    root = args.artifact_dir.resolve()
    result = {}
    for suite in ('richards', 'typescript'):
        result[suite] = {}
        for variant in ('c', 'asm'):
            result[suite][variant] = summarize(root / f'profiles/{suite}-{variant}-sample.txt',
                                               root / f'bin/focus-{variant}')
    (root / 'profiles/flat-summary.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
