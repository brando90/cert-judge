"""12-02-2026 deterministic checks, synthetic labels only."""
import json
import numpy as np
from score84 import M,boot,correlations,EXP,TTJ,PACKET,items,digest,build_all,check_p69_pairing,write
from run_local84 import parse_json
rng=np.random.default_rng(84)
for _ in range(30):
 p=rng.dirichlet(np.ones(6));labels=rng.integers(0,6,size=5).tolist();cdf=np.cumsum(p)[:5]
 expected=np.mean([np.mean((cdf-(np.arange(5)>=y))**2) for y in labels]);ce=np.mean([-np.log(max(p[y],1e-12)) for y in labels]);h=np.bincount(labels,minlength=6)/len(labels);tvd=np.abs(p-h).sum()/2
 got=M.per_item_losses(np.array([p]),[labels]);np.testing.assert_allclose([got[k][0] for k in ['rps','ce','tvd']],[expected,ce,tvd],atol=1e-12)
np.testing.assert_allclose(M.per_item_losses(np.array([[0,0,0,0,0,1]]),[[5,5]])['rps'],0)
np.testing.assert_allclose(M.per_item_losses(np.array([[1,0,0,0,0,0]]),[[5,5]])['rps'],1)
assert boot(np.zeros(25))=={'mean':0.,'lo':0.,'hi':0.}
x=np.arange(100,dtype=float);c=correlations(x,x,np.repeat(np.arange(25),4));assert abs(c['spearman']['mean']-1)<1e-12
assert np.isnan(correlations(np.ones(100),x,np.repeat(np.arange(25),4))['pearson']['mean'])
s=json.dumps({'score_distribution':{str(i):float(i==3) for i in range(6)},'final_score_0_5':3});assert parse_json(s)[1]==3
for bad in ['{}','not json',s.replace('1.0','-1.0')]:
 try:parse_json(bad)
 except Exception:pass
 else:raise AssertionError('invalid JSON accepted')
prompts=build_all();assert check_p69_pairing(prompts['P69_F1'])['sha_match_69b']==100
for a,b in zip(prompts['PH4_F1'],prompts['PH4_F2']):assert a['user']==b['user']
audit=json.loads((next((TTJ/'experiments').glob('28_*'))/'results/input_hash_audit_11-26-2026.json').read_text());old={r['item']:r for r in audit['items']};rows=[]
for it in items():
 paths={'py_sha256':PACKET/it['task']/'python_source/source.py','ref_sha256':PACKET/it['gold_file'],'cand_sha256':PACKET/it['candidate_file']}
 h={k:digest(v) for k,v in paths.items()};assert all(h[k]==old[it['item_id']][k] for k in h)
 rows.append({'item_id':it['item_id'],**h})
write(EXP/'results/input_audit.json',{'date':'12-02-2026','p69_prompt_hashes_match':100,'h4_file_hashes_match':100,'h4_system_rebuilt_from_committed_builder':True,'h4_original_request_bundle':'not present in clone; cached forecasts record whole-bundle hash only','items':rows,'prompt_hashes':{k:[{'item_id':r['item_id'],'sha256':r['prompt_sha256']} for r in v] for k,v in prompts.items()}})
print('PASS: independent metric parity, extremes, bootstrap pairing, constant correlation, JSON parser, 100 P69 prompt hashes, 300 H4 file hashes')
