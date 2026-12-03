#!/usr/bin/env python3
"""12-02-2026: output integrity and privacy checks before publication."""
import json,re,hashlib
from pathlib import Path
import numpy as np
import run_exp80 as R
E=R.EXP
assert R.pins()==json.loads((E/'input_pins.json').read_text())
D=json.loads((E/'results/exp80_results.json').read_text())
V=json.loads((E/'results/reproduction.json').read_text())
assert len(V['checks_passed'])==24
assert D['primary_verdict']['verdict']=='INCONCLUSIVE'
checks=0
for snap,d in D['snapshots'].items():
    assert d['n_test_files']==40 and len(d['test_tasks'])==10
    assert len([j for j in R.THIRTEEN if j+':raw' in d['sealed']])==13
    for label,name in [('primary',R.PRIMARY),('frontier','SEL:best_frontier_by_val_rps')]:
        row=d['sealed'][name];z=np.load(E/'results'/f'null_draws_{snap}_{label}.npz')
        for ctl,block in row['controls'].items():
            for metric in ('rps','ce','tvd'):
                x=z[ctl+'__'+metric];b=block[metric]
                assert x.shape==(10000,) and np.isfinite(x).all()
                assert abs(x.mean()-b['null_mean'])<1e-12
                assert abs(np.percentile(x,5)-b['null_p05'])<1e-12
                assert abs(np.percentile(x,95)-b['null_p95'])<1e-12
                assert R.perm_p(x,row['d'+metric]['mean'])==b['p_one_sided']
                checks+=1
# Report numbers are rendered directly, including all proper-score/CI table entries.
report=(E/'results.md').read_text();tables=(E/'results/tables.md').read_text()
for snap,d in D['snapshots'].items():
    for scope in ('sealed','loto'):
        for name in ['CONST','edit_similarity_seqmatcher:ce_map']+[f'{j}:{k}' for j in R.THIRTEEN for k in ('raw','ce_map')]:
            row=d[scope][name]
            for k in ('rps','ce','tvd'):
                assert f'{row[k]:.6f}' in tables
                for v in ('mean','lo','hi'):assert f'{row["d"+k][v]:.6f}' in tables
for k in ('rps','ce','tvd'):
    for v in ('mean','lo','hi'):assert f'{D["snapshots"]["N_live"]["sealed"][R.PRIMARY]["d"+k][v]:.6f}' in report
pattern=re.compile(r'(?:api[_-]?key|password|secret|bearer)\s*[:=]\s*[\"\x27]?[A-Za-z0-9_/+\-]{16,}',re.I)
scanned=0
for p in E.rglob('*'):
    if not p.is_file() or '__pycache__' in p.parts or p.suffix not in {'.py','.md','.json','.log','.csv','.txt'}:continue
    text=p.read_text(errors='replace');assert not pattern.search(text),f'Potential credential in {p.name}'
    assert not re.search(r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}',text),f'Email address in {p.name}'
    scanned+=1
receipt={'date':'12-02-2026','as_of':R.now_la(),'input_hashes_verified':True,'headline_reproductions':24,'null_summary_checks':checks,'text_files_scanned':scanned,'figure_exists':(E/'results/shuffle_controls.png').is_file(),'primary_verdict':D['primary_verdict']['verdict'],'api_calls':0,'input_tokens':0,'output_tokens':0,'usd':0}
(E/'results/final_checks.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2))
