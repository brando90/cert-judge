#!/usr/bin/env python3
"""12-02-2026: refit and rescore headline results from input files; no saved predictions reused."""
import json
import time
import numpy as np
import run_exp80 as R

assert R.pins() == json.loads((R.EXP/'input_pins.json').read_text())
deadline = time.monotonic() + 10500
checks = []
supplement = {}
def check(new, old, label):
    # All numerical score/interval/control leaves, excluding correlation diagnostics, must reproduce.
    keys = ['rps','ce','tvd','rps_ci','ce_ci','tvd_ci','drps','dce','dtvd','mae_05','bias_05','mean_judge_05','mean_human_05']
    if 'controls' in old: keys += ['controls']
    def compare(a,b,path):
        if isinstance(a,dict):
            for k in a: compare(a[k],b[k],path+'/'+k)
        elif isinstance(a,(float,int)) and not isinstance(a,bool):
            assert abs(a-b) <= 1e-12, (path,a,b)
        else: assert a == b, (path,a,b)
    for k in keys: compare(new[k],old[k],label+'/'+k)
    checks.append(label)
    print('PASS',label,flush=True)

for snap in R.SNAPS:
    path = R.EXP/'results'/f'{snap}.json'
    print('Waiting for completed snapshot',snap,flush=True)
    while not path.exists():
        if time.monotonic() > deadline: raise TimeoutError('Snapshot not completed within bounded verification window')
        time.sleep(5)
    saved = json.loads(path.read_text())
    data = R.load_data(snap,False)
    F, const, meta = R.sealed_forecasts(data)
    S = R.Scored(data,data.idx('test')); N = R.Nulls(S)
    assert meta == saved['selection']
    extra = {'nulls':{},'noise':{}}
    for name in [R.PRIMARY,'SEL:best_frontier_by_val_rps','SEL:strong_simple_by_val_rps','CONST']:
        pred = const[S.idx] if name=='CONST' else F[name][S.idx]
        n = None if name=='CONST' else N
        result = R.report(pred,const[S.idx],S,n,with_corr=False)
        check(result,saved['sealed'][name],snap+'/sealed/'+name)
        if name in [R.PRIMARY,'SEL:best_frontier_by_val_rps']:
            assert R.verdict(result)==saved['sealed'][name]['verdict']
            draws={}
            R.control_block(pred,const[S.idx],S,N,{k:result['d'+k]['mean'] for k in ('rps','ce','tvd')},draws_out=draws)
            label='primary' if name==R.PRIMARY else 'frontier'
            np.savez_compressed(R.EXP/'results'/f'null_draws_{snap}_{label}.npz',**draws)
    extra['noise']=R.report(N.dir[0],const[S.idx],S,None,with_corr=False)
    check(R.report(F[R.PRIMARY][S.idx], F['SEL:strong_simple_by_val_rps'][S.idx],S,None,with_corr=False), saved['primary_minus_simple'],snap+'/primary_minus_simple')
    names = sorted({'api_gpt_4_1:ce_map',meta['best_frontier'],'edit_similarity_seqmatcher:ce_map'})
    ent=R.entries(data); Fc=np.zeros((data.n,6)); Fl={name:np.zeros((data.n,6)) for name in names}
    for task in data.all_tasks:
        te=np.where(data.t_arr==task)[0];tr=np.where(data.t_arr!=task)[0];ratings=[data.rl[i] for i in tr]
        Fc[te]=R.M.fit_const(ratings)(np.zeros(len(te)))
        for name in names:
            judge,kind=name.split(':');e=ent[judge]
            Fl[name][te]= e['probs'][te] if kind=='raw' else R.M.fit_ce_ordinal(e['scalar_fit'][tr],ratings)(e['scalar_fit'][te])
    S=R.Scored(data,np.arange(data.n));N=R.Nulls(S)
    for name in names:
        check(R.report(Fl[name][S.idx],Fc[S.idx],S,N,with_corr=False),saved['loto'][name],snap+'/loto/'+name)
    supplement[snap]=extra
out={'date':'12-02-2026','as_of':R.now_la(),'checks_passed':checks,'tolerance':1e-12,'supplement':supplement,
     'source_script_sha256':R.sha256_file(R.HERE/'run_exp80.py')}
(R.EXP/'results/reproduction.json').write_text(json.dumps(R.jsonable(out),indent=2,allow_nan=False)+'\n')
print('ALL HEADLINES REPRODUCED',len(checks),flush=True)
