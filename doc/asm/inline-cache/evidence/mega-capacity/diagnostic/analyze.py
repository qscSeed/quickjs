from pathlib import Path
import json
O=Path('.obj-cell-diag');calibrations=json.loads((O/'calibration.json').read_text())
assert len(calibrations)==144
for r in calibrations:
    chosen=r['data']['groups'][2+r['purpose']];release=r['release'];owners=r['owners']
    expected_releases=[1,0,0,int(release>0) if owners==1 else 4,0,0,6 if owners==6 and release==2 else 0]
    expected_frees=[0]*7
    if release and owners==1:expected_frees[3]=1
    if release==2 and owners==6:expected_frees[6]=1
    assert chosen['releases_by_reason']==expected_releases,(r,expected_releases)
    assert chosen['frees_by_reason']==expected_frees,(r,expected_frees)
rows=json.loads((O/'workloads.json').read_text());assert len(rows)==24
summary={}
for suite in dict.fromkeys(r['suite'] for r in rows):
    values=[]
    for row in rows:
        if row['suite']!=suite:continue
        groups=[g for g in row['data']['groups'] if g['cohort']=='suite']
        fields=['allocated','bytes','dependencies','freed','freed_bytes','live','live_bytes','invalidated']
        record=dict(round=row['round'],**{field:sum(g[field] for g in groups) for field in fields})
        record['eviction_frees']=sum(g['frees_by_reason'][5] for g in groups)
        record['replacement_frees']=sum(g['frees_by_reason'][4] for g in groups)
        record['frees_by_reason']=[sum(g['frees_by_reason'][i] for g in groups) for i in range(7)]
        record['evicted_handlers_by_kind']=row['data']['megamorphic_clears'][1][5]
        assert record['freed']==sum(record['frees_by_reason'])
        values.append(record)
    assert len(values)==3
    summary[suite]=dict(samples=values,ranges={key:[min(v[key] for v in values),max(v[key] for v in values)] for key in ['allocated','bytes','freed','live','live_bytes','invalidated','eviction_frees','replacement_frees']})
(O/'summary.json').write_text(json.dumps(dict(scope='UNSCORED allocation cohort, selected setup/teardown included; not score/timing evidence',calibrations=144,workloads=24,summary=summary),indent=2)+'\n')
for suite,result in summary.items():print(suite,result['ranges'],flush=True)
print('Exact release-reason calibrations and all lifecycle conservation checks pass',flush=True)
