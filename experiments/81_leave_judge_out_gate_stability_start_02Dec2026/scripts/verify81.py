#!/usr/bin/env python3
"""12-02-2026: byte-for-byte rerun and headline consistency checks."""
import hashlib,json
from pathlib import Path
E=Path(__file__).resolve().parents[1];a=E/'results';b=E/'results_recheck'
files=sorted(p.name for p in b.iterdir() if p.is_file());assert files
matches={name:hashlib.sha256((a/name).read_bytes()).hexdigest()==hashlib.sha256((b/name).read_bytes()).hexdigest() for name in files}
assert all(matches.values()),matches
g=json.loads((a/'historical_gate.json').read_text());s=json.loads((a/'historical_summary.json').read_text())
assert len(g)==92 and sum(not v['point_pass'] for v in g[1:14])==s['lojo_below_bar']==4
assert sum(not v['point_pass'] for v in g[14:])==36
assert s['historical_verdict']=='REFUTED' and s['label_mean_max_diff']==0
assert all(v['Spearman']['finite']==10000 for v in g)
assert len(json.loads((a/'historical_task_deletions.json').read_text()))==25
for snap in ['N251','N_live']:
    assert len(json.loads((a/f'native_pairs_{snap}.json').read_text()))==21
    assert len(json.loads((a/'native_task_deletions.json').read_text())[snap])==25
report=(E/'results.md').read_text()
assert '4/13' in report and '36/78' in report and 'REFUTED' in report and 'INCONCLUSIVE' in report
receipt={'date':'12-02-2026','status':'PASS','numeric_artifacts_compared':len(files),'all_byte_identical':True,'matches':matches,'gate_all_bootstrap_draws_finite':True,'headline_assertions':'PASS','note':'Main and scratch runs recomputed from committed scripts and portable inputs; report tables are generated directly from these outputs.'}
(a/'reproduction.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
