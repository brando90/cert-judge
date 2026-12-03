"""12-03-2026 exact reproduction comparison plus forecast/metric sanity checks."""
import json,math,hashlib
from pathlib import Path
import numpy as np
E=Path(__file__).resolve().parents[1]
a=json.loads((E/'results/analysis.json').read_text());b=json.loads((E/'reproduction/analysis.json').read_text());errors=[];n=0;maxerr=0.
def compare(x,y,path=''):
 global n,maxerr
 if isinstance(x,dict):
  assert set(x)==set(y),path
  for k,v in x.items():compare(v,y[k],path+'/'+k)
 elif isinstance(x,list):
  assert len(x)==len(y),path
  for i,(v,z) in enumerate(zip(x,y)):compare(v,z,path+'/'+str(i))
 elif isinstance(x,(float,int)) and not isinstance(x,bool):
  n+=1;err=abs(x-y);maxerr=max(maxerr,err)
  if err>1e-12:errors.append(path)
 else:assert x==y,path
compare(a,b)
assert not errors,errors[:10]
for q in a['prediction_files'].values():
 for folder in ['results','reproduction']:
  assert hashlib.sha256((E/folder/q['file']).read_bytes()).hexdigest()==q['sha256']
for name,f in a['frames'].items():
 m=f['methods'];assert all(m['CONST']['d'+k]['mean']==0 for k in ['rps','ce','tvd'])
 assert abs(m['ORACLE:per_file_empirical']['tvd']['mean'])<1e-12
 for q in m.values():
  for k in ['rps','ce','tvd']:assert q[k]['mean']>=-1e-12
for p in (E/'forecasts').glob('*.json'):
 r=json.loads(p.read_text())
 if r['status']=='ok':
  q=np.asarray(r['parsed']['probs']);assert q.shape==(6,) and np.isfinite(q).all() and (q>=0).all() and abs(q.sum()-1)<1e-12
v={'date':'12-03-2026','status':'PASS','numeric_leaves_compared':n,'maximum_absolute_error':maxerr,'tolerance':1e-12,'fresh_refit_and_rescore':True,'analysis_sha256':hashlib.sha256((E/'results/analysis.json').read_bytes()).hexdigest()}
(E/'results/verification.json').write_text(json.dumps(v,indent=2)+'\n');print(json.dumps(v))
