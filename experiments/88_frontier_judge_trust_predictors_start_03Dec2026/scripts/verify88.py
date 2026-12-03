"""12-03-2026 Verify complete E88 numerical reproduction."""
from pathlib import Path
import json
import numpy as np
E=Path(__file__).resolve().parents[1];a=E/'results/scored';b=E/'results/reproduced'
x=json.loads((a/'summary.json').read_text());y=json.loads((b/'summary.json').read_text());n=0

def check(x,y):
 global n
 if isinstance(x,dict):
  assert x.keys()==y.keys()
  for k in x:check(x[k],y[k])
 elif isinstance(x,list):
  assert len(x)==len(y)
  for u,v in zip(x,y):check(u,v)
 elif isinstance(x,float):assert x==y or np.isnan(x) and np.isnan(y);n+=1
 else:assert x==y
check(x,y)
# Check every formatted table number appears in the report generated from the summary.
from report88 import f
report=(E/'results.md').read_text()
carbon=json.loads((E/'results/carbon_input_cost.json').read_text())
assert f"{carbon['input_only_usd_five_replicates_approx']:.5f}" in report
usage=json.loads((E/'results/usage.json').read_text());paid=sum(z['paid_usd'] for z in usage.values())
ledger=sum(z['budget_charge_usd'] for z in json.loads((E/'results/sol_ledger.json').read_text()))+sum(z['budget_charge_usd'] for z in json.loads((E/'results/gateway_probes.json').read_text()))
assert abs(paid-ledger)<1e-9 and paid<=25
assert f"${paid:.6f} / $25" in report
assert x['verdict'] in report

for pool in x['pools'].values():
 for model in pool['models'].values():
  for k in ['rps','ce','tvd']:assert f(model['all_answer'][k]) in report
  for pred in model['predictors'].values():
   if 'selected' in pred:
    for k in ['rps','ce','tvd']:assert f(pred['selected'][k]) in report
    assert f(pred['difference']['rps']) in report
for p in a.glob('*.npz'):
 u=np.load(p);v=np.load(b/p.name);assert u.files==v.files
 for k in u.files:np.testing.assert_array_equal(u[k],v[k])
(E/'results/verification.json').write_text(json.dumps({'date':'12-03-2026','exact_numeric_leaves':n,'arrays_equal':True,'status':'PASS'},indent=2)+'\n')
print('PASS',n,'exact numeric leaves; arrays identical')
