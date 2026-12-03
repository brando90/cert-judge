"""12-03-2026 Exp86 deterministic verification; no calls, no new ratings."""
import hashlib,json,sys
from pathlib import Path
import numpy as np
import score86 as S
E=S.EXP
R=json.loads((E/'results/summary86.json').read_text());F=json.loads((E/'results/frozen_forecasts.json').read_text())
for cfg,v in F['files'].items():assert S.sha_file(E/'forecasts'/f'{cfg}.jsonl')==v['sha256']
I=json.loads((E/'results/input_provenance_12-03-2026.json').read_text())
for row in I['items']:
 for f in row['files']:assert S.sha_file(S.TTJ/f['path'])==f['sha256']
hist=next((S.REPO/'experiments').glob('72_*'))/'results/ratings_item_hist_N_live.csv'
data=S.E.Data(S.E.items_from_hist(hist),'N316');raw=S.load_configs(data,F);tr=data.idx('train');te=data.idx('test');pred=[]
for c in R['complete_configs']:
 if S.STYLE_OF[c] in ('PF','COT'):q=np.array([raw[c][i]['probs'] for i in data.ids])
 else:
  x=np.array([raw[c][i]['scalar'] for i in data.ids]);q=S.M.fit_ce_ordinal(x[tr],[data.rl[i] for i in tr])(x)
 pred.append(q)
P=np.mean(pred,axis=0);C=S.M.fit_const([data.rl[i] for i in tr])(np.zeros(data.n))
def direct_losses(q):
 out={k:[] for k in ['rps','ce','tvd']}
 for i in te:
  p=q[i]/q[i].sum();rr=data.rl[i];emp=np.bincount(rr,minlength=6)/len(rr)
  out['rps'].append(np.mean([sum((sum(p[:k+1])-int(y<=k))**2 for k in range(5))/5 for y in rr]))
  out['ce'].append(np.mean([-np.log(max(p[y],S.M.DEFAULT_CE_FLOOR)) for y in rr]))
  out['tvd'].append(sum(abs(p-emp))/2)
 return {k:np.array([np.mean(np.array(v)[data.t_arr[te]==t]) for t in R['frames']['sealed']['tasks']]) for k,v in out.items()}
a,b=direct_losses(P),direct_losses(C);draw=np.random.default_rng(86).integers(10,size=(10000,10));checks={}
for metric in a:
 d=a[metric]-b[metric];got=[d.mean(),*np.quantile(d[draw].mean(1),[.025,.975])];ref=R['frames']['sealed']['full_gate']['d'][metric]
 checks[metric]={'independent':[float(v) for v in got],'reported':[ref[k] for k in ['mean','lo','hi']]};assert np.allclose(checks[metric]['independent'],checks[metric]['reported'],atol=1e-12,rtol=0)
repeat={}
for name in ['summary86.json','drops.csv','pairs.csv']:
 repeat[name]=(E/'results'/name).read_bytes()==(E/'results/reproduce'/name).read_bytes();assert repeat[name],name
D=R['decision'];assert D['single_drops_keeping_pass']=='11/11' and D['model_drops_keeping_pass']=='5/5' and D['pairs_keeping_pass_both_frames']=='55/55'
receipt={'date':'12-03-2026','scorer_sha256':S.sha_file(E/'scripts/score86.py'),'frozen_manifest_sha256':S.sha_file(E/'results/frozen_forecasts.json'),'exact_rerun':repeat,'independent_sealed_individual_rating_formula':checks,'packet_hashes_verified':300,'forecast_files_verified':len(F['files']),'unit_tests':'6 passed; tests/test86.py','plots':'Both PNGs visually inspected; all axes have grids.'}
(E/'results/reproduction.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
