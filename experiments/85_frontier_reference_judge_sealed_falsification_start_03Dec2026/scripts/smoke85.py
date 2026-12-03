"""12-03-2026 synthetic end-to-end fit/control/report smoke test; no human outcomes."""
import json,tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import numpy as np
import analyze85 as X
import render85 as R

def data(pool='native'):
 tasks=list(X.C.TRAIN)+list(X.C.VAL)+list(X.C.TEST) if pool=='native' else ['old_'+str(i) for i in range(25)]
 tl=[t for t in tasks for _ in range(2)]
 d=SimpleNamespace(ids=[pool+str(i) for i in range(50)],tasks=tl,rl=[[(i//2)%6,i%6] for i in range(50)],n=50,all_tasks=tasks)
 d.idx=lambda split:np.asarray([i for i,t in enumerate(tl) if t in {'train':X.C.TRAIN,'val':X.C.VAL,'test':X.C.TEST}[split]])
 return d

def forecasts(d):
 rng=np.random.default_rng(85);F={}
 for ref in X.REFS:
  q=rng.dirichlet(np.ones(6),size=d.n)
  F[ref+':raw']=q;F[ref+':variant8500']=q;F[ref+':variant8501']=q
 return F,{r:2*d.n for r in X.REFS}

if __name__=='__main__':
 print('12-03-2026 SYNTHETIC end-to-end smoke test; no human outcome scoring.',flush=True)
 old_nulls=X.A.Nulls
 with tempfile.TemporaryDirectory(prefix='e85_synthetic_') as td:
  out=Path(td)/'results';X.B=100;X.A.B_CORR=20
  with patch.object(X,'verify_freeze',return_value={'usage':{},'coverage':{},'gateway_ledger':{},'cli_probes':[]}),patch.object(X,'native',side_effect=lambda s:data()),patch.object(X,'old',side_effect=lambda:data('old')),patch.object(X,'load_q',side_effect=forecasts),patch.object(X,'historical',return_value={}),patch.object(X,'simple',side_effect=lambda d,is_old=False:np.linspace(0,1,d.n)),patch.object(X.A,'Nulls',side_effect=lambda S:old_nulls(S,n=100)),patch.object(X,'correlations',side_effect=lambda x,y,S:X.A.corr_cols(x,y,[S.tasks[t] for t in S.tix])):
   X.run(out)
  R.E=Path(td);R.render();text=(Path(td)/'results.md').read_text()
  assert '| Reference / control |' in text and 'CE lower / upper p' in text
  d=json.loads((out/'analysis.json').read_text());assert len(d['frames'])==5
  assert (out/'validation_selection_N_live.json').exists()
  for f in d['frames'].values():assert all(r['available'] for r in f['decisions'].values())
  print('PASS: synthetic five-frame refit, controls, selector persistence and report rendering. No human outcomes scored.')
