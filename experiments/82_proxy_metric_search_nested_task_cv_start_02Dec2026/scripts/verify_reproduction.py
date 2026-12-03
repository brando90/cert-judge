"""12-02-2026: compare two independently refitted full runs, including every saved fold forecast."""
import json,math
from pathlib import Path
import numpy as np
E=Path(__file__).resolve().parents[1]; R=E/'results'
a=json.loads((R/'e82_results.json').read_text());b=json.loads((R/'reproduction/e82_results.json').read_text())
count=0; maxdiff=0.
def check(x,y,path=''):
 global count,maxdiff
 if isinstance(x,dict):
  assert set(x)==set(y),path
  for k in x:
   if k not in ('date','runtime_s'):check(x[k],y[k],path+'/'+k)
 elif isinstance(x,list):
  assert len(x)==len(y),path
  for i,(u,v) in enumerate(zip(x,y)):check(u,v,path+'/'+str(i))
 elif isinstance(x,(int,float)) and not isinstance(x,bool):
  if isinstance(x,float) and math.isnan(x):assert math.isnan(y),path
  else:
   count+=1; maxdiff=max(maxdiff,abs(x-y));assert abs(x-y)<=1e-12,path
 else:assert x==y,path
check(a,b)
files=sorted((R/'fold_predictions').glob('*.npz'))
assert len(files)==139
for p in files:
 with np.load(p) as x,np.load(R/'reproduction/fold_predictions'/p.name) as y:
  for k in ('F','inner','sealed_crit','sealed_F'):
   np.testing.assert_allclose(x[k],y[k],rtol=0,atol=1e-12); maxdiff=max(maxdiff,float(np.max(np.abs(x[k]-y[k]))))
out={'date':'12-02-2026','status':'PASS','numeric_json_leaves':count,'candidates_refitted_twice':len(files),'max_absolute_difference':maxdiff,'tolerance':1e-12,'scope':'Full fresh fits, inner selections, outer/sealed forecasts, permutation controls, task bootstrap, all decision clauses; no reuse of prediction caches.'}
(R/'reproduction_check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
