"""12-02-2026 deterministic reproduction and reporting checks."""
import json,math,hashlib,subprocess
from pathlib import Path
import numpy as np
from prompts84 import EXP,REPO

def equal(a,b,path=''):
 if isinstance(a,dict):
  assert set(a)==set(b),path
  for k in a:equal(a[k],b[k],path+'/'+k)
 elif isinstance(a,list):
  assert len(a)==len(b),path
  for i,(x,y) in enumerate(zip(a,b)):equal(x,y,path+'/'+str(i))
 elif isinstance(a,float):
  assert (math.isnan(a) and math.isnan(b)) or a==b,(path,a,b)
 else:assert a==b,(path,a,b)
a=json.loads((EXP/'results/scored/summary.json').read_text());b=json.loads((EXP/'results/reproduced/summary.json').read_text());equal(a,b)
pa=np.load(EXP/'results/scored/predictions.npz');pb=np.load(EXP/'results/reproduced/predictions.npz');assert set(pa.files)==set(pb.files)
for k in pa.files:assert np.array_equal(pa[k],pb[k]),k
assert (EXP/'results/scored/per_task_losses.csv').read_bytes()==(EXP/'results/reproduced/per_task_losses.csv').read_bytes()
for frame in a['frames'].values():
 for row in frame['methods'].values():
  for k in ['rps','ce','tvd']:
   assert abs(row[k]['mean']-np.mean(row['task_losses'][k]))<1e-12
 assert abs(frame['comparisons']['CONST']['CONST']['rps']['mean'])<1e-15
# Previously published point estimates, broad enough for iterative optimizer version differences.
s=a['frames'];assert abs(s['sealed']['methods']['CONST']['rps']['mean']-.0558)<.0001
assert abs(s['loto']['methods']['CONST']['rps']['mean']-.0740)<.0001
assert abs(s['loto']['methods']['h4_codex_astra::raw']['rps']['mean']-.0381)<.0001
assert a['budget_total_usd']<=60
prereg=EXP/'PREREG.md';original=subprocess.check_output(['git','show','a433dbc:'+str(prereg.relative_to(REPO))],cwd=REPO);assert original==prereg.read_bytes()
report=(EXP/'results.md').read_text()
for h in ['H1','H2']:assert f"{h}: {s['sealed'][h]['verdict']}" in report
receipt={'date':'12-02-2026','summary_exact_reproduction':True,'per_task_csv_byte_identical':True,'constant_and_cached_frontier_point_parity':True,'prereg_unchanged_since_a433dbc':True,'budget_within_60':True,'summary_sha256':hashlib.sha256((EXP/'results/scored/summary.json').read_bytes()).hexdigest()}
(EXP/'results/verification.json').write_text(json.dumps(receipt,indent=2)+'\n')
print('PASS: exact headline/full-summary reproduction, per-task CSV identical, cached point parity, unchanged preregistration, budget, verdict text')
