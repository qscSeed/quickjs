from pathlib import Path
import json,shutil,statistics,hashlib
R=Path.cwd();O=R/'.obj-ic-acceptance-20261201';E=R/'doc/asm/inline-cache/evidence/full-suite';E.mkdir(exist_ok=True)
x=json.loads((O/'octane/results.json').read_text());t=json.loads((O/'test262/results.json').read_text());assert len(x['samples'])==12 and len(t)==5
assert all(a['valid'] for a in x['samples']);assert all(a['exact_upstream_failures'] and not a['introduced'] and a['failed']==19 and a['tested']==52644 for a in t)
original=R.parent/'quickjs-llvm-builtins/.obj-validation-20261201/upstream/errors.txt'
assert (O/'test262/upstream/errors.txt').read_bytes()==original.read_bytes()
for n in ['setup.py','octane.py','test262.py','run.py','report.py','provenance.json']:
 shutil.copy2(O/n,E/n)
for n in ['octane','test262']:
 shutil.copytree(O/n,E/n,dirs_exist_ok=True,ignore=shutil.ignore_patterns('markers'))
# Keep the exhaustive raw workflow log, including every timed process and test command.
shutil.copy2(O/'run.log',E/'run.log')
s=x['summary'];c=x['contrasts'];lines=['# Full Octane and upstream test262 comparison','',
'The completed named-IC checkpoint `cc50979` (documentation head `d65c164`) is compared with the accepted pre-IC baseline `68a1166`. **Performance acceptance fails: the current IC is slower in both modes.** The accepted baseline is not advanced. This is a verification checkpoint for the ongoing port, not completion of `PLAN.md`.','',
'The three uncommitted prototype-validity source edits were preserved separately and excluded: that draft was not yet connected to generated handlers. All tested artifacts are frozen and SHA-256 checked. Current engine archives and runners additionally match the named-stage evidence. `provenance.json` identifies source, archives, binaries and the excluded draft digest.','',
'## Octane','',
'Original 21 bytecode files, original correctness checks and Score version 9. Every full run reports `bytecode_files_loaded=21 source_files_loaded=0` and all 17 component scores. C is O2, generated handlers O3, without PGO or LTO. Both archives are linked with the same runner object. Four executables receive the same untimed Richards warmup in addition to normal suite warmups. Three serial rounds reverse/alternate order; no build, profiling or test262 execution overlaps these timings. AC power and thermal status are recorded at both ends.','',
'Scores below are geometric means of the three official totals, not reconstructed totals. Positive percentage means higher score. The throughput column excludes the two latency components and is diagnostic, not an alternative official score.','',
'| Mode | Baseline | Named IC | Change | Throughput components |','|---|---:|---:|---:|---:|']
for m,label in [('plain','Ordinary'),('tos','TOS cached')]:lines.append(f"| {label} | {s[m+'-baseline']['geometric_mean']:.2f} | {s[m+'-current']['geometric_mean']:.2f} | {c[m]['total']['change_percent']:+.2f}% | {c[m]['throughput']['change_percent']:+.2f}% |")
lines+=['','| Variant | Round 1 | Round 2 | Round 3 | Median | Total-score CV | Median peak RSS (MiB) |','|---|---:|---:|---:|---:|---:|---:|']
for v,a in s.items():lines.append('| '+v+' | '+' | '.join(f'{z:.0f}' for z in a['scores'])+f" | {a['median']:.0f} | {a['cv_percent']:.2f}% | {a['median_max_rss_bytes']/1048576:.2f} |")
lines+=['','| Component | Ordinary baseline | Ordinary IC | Change | Cached baseline | Cached IC | Change |','|---|---:|---:|---:|---:|---:|---:|']
for name in sorted(set(x['samples'][0]['scores'])-{'Score (version 9)'}):
 vals={v:statistics.geometric_mean(r['scores'][name] for r in x['samples'] if r['variant']==v) for v in s}
 lines.append(f"| {name} | {vals['plain-baseline']:.2f} | {vals['plain-current']:.2f} | {c['plain'][name]['change_percent']:+.2f}% | {vals['tos-baseline']:.2f} | {vals['tos-current']:.2f} | {c['tos'][name]['change_percent']:+.2f}% |")
lines+=['',
'All three paired official totals decline in both modes. Gameboy, RayTrace, Typescript and Splay throughput decline in all paired runs. Gameboy changes by '+f"{c['plain']['Gameboy']['change_percent']:.2f}% / {c['tos']['Gameboy']['change_percent']:.2f}%"+' (ordinary/cached). The throughput-only diagnostic also declines, so Splay latency/GC variance does not explain away the overall result. SplayLatency itself remains noisy: ordinary paired changes span '+f"{min(c['plain']['SplayLatency']['paired_changes_percent']):+.2f}% to {max(c['plain']['SplayLatency']['paired_changes_percent']):+.2f}%."+' No causal claim about a particular cache instruction, GC threshold or code address is established by these whole-suite timings.','',
'The known named-stage limitations remain: metadata guards precede existing fallback lookup for unsupported/prototype cases; true prototype/getter handlers and shared megamorphic/keyed integration are incomplete. These are implementation targets, not a measured attribution of the above regressions. See `NAMED.md` and `NEXT.md`. Profile/white-box attribution and a fresh integrated comparison are required before promotion.','',
'Elapsed suite duration and retired instructions are retained in raw evidence; adaptive benchmark iteration counts mean they are not normalized per-operation speed measurements.','',
'## test262','',
'Fresh executions after all Octane timing finishes. Pristine upstream `7d1c13c5d8f8c6b32893786ed35cdcebd88194d2`, both accepted pre-IC modes and both current IC modes use the same corpus `7ab7fafa0003f73fc85c1b95d88094d33f7eb8bd`, unchanged exclusions/features and the existing upstream harness patch. The shared runner only adds crash breadcrumbs/error checkpoints. Each execution starts with an empty expected-error file. `-u` can return zero on failing tests, so verification additionally requires complete counts and exact error-file equality.','',
'| Engine | Tested | Failed | Excluded | Skipped | New failures vs upstream | Exact upstream error file |','|---|---:|---:|---:|---:|---:|---|']
for a in t:lines.append(f"| {a['variant']} | {a['tested']:,} | {a['failed']} | {a['excluded']} | {a['skipped']} | {len(a['introduced'])} | {'yes' if a['exact_upstream_failures'] else 'no'} |")
lines+=['',
'The 19 failures are shared upstream failures: three using/await-using module export cases and 16 staging/sm cases. All error files match byte for byte, including test identities, source lines and errors. No introduced failure or crash was found, and no new engine correctness fix was required by this run. This is parity with upstream on this configured corpus, not a claim that upstream passes every test.','',
'## Evidence and next gate','',
'Raw per-process scores, resource usage, power/thermal metadata, hashes, full test262 logs/configs/error files and scripts are in `evidence/full-suite/`. `setup.py` uses the frozen engine archives described above; `run.py` runs Octane before test262. The original named-stage `build.py` records how the archives were built. The unfinished source draft is not part of this tested checkpoint.','',
'Keep `68a1166` as the performance baseline. Continue prototype/getter validity, shared megamorphic and keyed implementation and repair measured regressions; then repeat full correctness and whole-suite performance gates. Do not describe this result as a whole-suite IC optimization or completion of the V8-style port.','']
(R/'doc/asm/inline-cache/ACCEPTANCE-20261201.md').write_text('\n'.join(lines))
p=R/'doc/asm/inline-cache/NAMED.md';a=p.read_text().split('\n## Full-suite follow-up')[0];a+='\n## Full-suite follow-up\n\nThe fresh integrated comparison against `68a1166` finds '+f"ordinary total {c['plain']['total']['change_percent']:+.2f}% and cached total {c['tos']['total']['change_percent']:+.2f}%"+' across three non-PGO/non-LTO rounds. Throughput components also regress, so latency noise does not explain the whole result. Upstream, both baseline modes and both named-IC modes have exactly the same 19 test262 failures out of 52,644 tests. See [the full report](ACCEPTANCE-20261201.md) and `evidence/full-suite/`. Performance acceptance fails; the baseline remains unchanged.\n';p.write_text(a)
p=R/'doc/asm/inline-cache/PLAN.md';a=p.read_text().split('\nThe completed named stage now')[0];a+='\nThe completed named stage now has a fresh full-suite comparison: [full acceptance report](ACCEPTANCE-20261201.md). Both native modes regress in whole Octane; fresh upstream/baseline/current test262 failures are identical. Keep `68a1166` as the accepted baseline and repair regressions before promotion.\n';p.write_text(a)
print('REPORT WRITTEN',flush=True)
