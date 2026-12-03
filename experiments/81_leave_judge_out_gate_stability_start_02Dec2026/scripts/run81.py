#!/usr/bin/env python3
"""12-02-2026 E81: independent CPU gate-deletion and proper-score analysis."""
import argparse, csv, hashlib, itertools, json, random, sys, warnings
from pathlib import Path
import numpy as np
from scipy.stats import rankdata
E=Path(__file__).resolve().parents[1]
R=next(p for p in E.parents if (p/'py_src/cert_judge').exists())
sys.path.insert(0,str(next((R/'experiments').glob('68_*/scripts'))))
import metrics as M
B=10000
SEED=81

def clean(x):
    if isinstance(x,np.ndarray) and x.ndim==0: return clean(x.item())
    if isinstance(x,dict): return {str(k):clean(v) for k,v in x.items()}
    if isinstance(x,(list,tuple,np.ndarray)): return [clean(v) for v in x]
    if isinstance(x,(float,np.floating)): return float(x) if np.isfinite(x) else None
    if isinstance(x,(np.integer,)): return int(x)
    if isinstance(x,(np.bool_,)): return bool(x)
    return x

def dump(p,x): p.write_text(json.dumps(clean(x),indent=2,allow_nan=False)+'\n')
def corr(x,y,rank=True):
    x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float))
    mask=np.isfinite(x)&np.isfinite(y)
    x=np.where(mask,x,np.nan);y=np.where(mask,y,np.nan)
    if rank: x=rankdata(x,axis=-1,nan_policy='omit');y=rankdata(y,axis=-1,nan_policy='omit')
    n=mask.sum(axis=-1)
    with np.errstate(invalid='ignore',divide='ignore'):
        x=x-np.nansum(x,axis=-1,keepdims=True)/n[...,None]
        y=y-np.nansum(y,axis=-1,keepdims=True)/n[...,None]
        v=np.nansum(x*y,axis=-1)/np.sqrt(np.nansum(x*x,axis=-1)*np.nansum(y*y,axis=-1))
    return np.where(n>=3,v,np.nan)
def ci(x):
    a=np.asarray(x); a=a[np.isfinite(a)]
    return {'lo':float(np.quantile(a,.025)) if len(a) else None,'hi':float(np.quantile(a,.975)) if len(a) else None,'finite':len(a),'draws':B}
def stat(value,draws): return {'value':float(value),**ci(draws)}
def boot_indices(tasks,seed=SEED):
    tasks=np.asarray(tasks); keys=sorted(set(tasks)); groups=[np.where(tasks==t)[0] for t in keys]
    picks=np.random.default_rng(seed).integers(len(keys),size=(B,len(keys)))
    # variable group sizes need a list; used only for scalar diagnostics.
    return [np.concatenate([groups[j] for j in row]) for row in picks]
BOOT_CACHE={}
def boot_corr(x,y,tasks):
    key=tuple(tasks)
    if key not in BOOT_CACHE:
        inds=boot_indices(tasks);width=max(map(len,inds));padded=np.full((B,width),len(x),int)
        for i,ix in enumerate(inds):padded[i,:len(ix)]=ix
        BOOT_CACHE[key]=padded
    ix=BOOT_CACHE[key];xx=np.append(x,np.nan)[ix];yy=np.append(y,np.nan)[ix]
    return np.column_stack([corr(xx,yy),corr(xx,yy,False)])

def losses(p,c):
    p=np.asarray(p);c=np.asarray(c);q=c/c.sum(axis=-1,keepdims=True)
    f=np.cumsum(p,axis=-1)[...,:5];g=np.cumsum(q,axis=-1)[...,:5]
    return np.stack([np.mean(f*f-2*f*g+g,axis=-1),-np.sum(q*np.log(np.maximum(p,1e-12)),axis=-1),.5*np.sum(abs(p-q),axis=-1)],axis=-1)
def task_means(v,tasks):
    return np.array([np.mean(v[np.asarray(tasks)==t],axis=0) for t in sorted(set(tasks))])
def proper_block(methods,c,tasks,baselines):
    tv={k:task_means(losses(p,c),tasks) for k,p in methods.items()}
    nt=len(set(tasks));pick=np.random.default_rng(SEED).integers(nt,size=(B,nt));out={}
    human=(c@np.arange(6))/c.sum(axis=1)
    for name,p in methods.items():
        v=tv[name];draw=v[pick].mean(axis=1)
        row={metric:stat(v[:,j].mean(),draw[:,j]) for j,metric in enumerate(['RPS','CE','TVD'])}
        row['differences']={}
        for base in baselines:
            d=v-tv[base];bd=d[pick].mean(axis=1)
            row['differences'][base]={m:stat(d[:,j].mean(),bd[:,j]) for j,m in enumerate(['RPS','CE','TVD'])}
        ev=p@np.arange(6)
        # Baseline CONST is exactly constant; never report roundoff correlations.
        if np.ptp(ev)<1e-12: bc=np.full((B,2),np.nan); sp=pe=np.nan
        else: bc=boot_corr(ev,human,tasks);sp=corr(ev,human);pe=corr(ev,human,False)
        row.update(Spearman=stat(sp,bc[:,0]),Pearson=stat(pe,bc[:,1]),n_items=len(c),n_tasks=nt,
                   mean_judge=float(ev.mean()),mean_human=float(human.mean()),bias=float((ev-human).mean()),MAE=float(abs(ev-human).mean()))
        out[name]=row
    return out,tv

def historical(out):
    d=json.loads((E/'data/historical.json').read_text());items=d['items'];units=d['units']
    models=sorted({u['model_key'] for u in units}); mid=np.array([models.index(u['model_key']) for u in units]);x=np.array([u['proxy'] if u['proxy'] is not None else np.nan for u in units])
    s=np.array([[np.median(v) if v else np.nan for v in u['repeats']] for u in units]);y=np.array([it['target_expert'] for it in items]);tasks=np.array([it['task'] for it in items]);held=np.array([it['split'] in ['val','test'] for it in items]);hi=np.where(held)[0]
    coverage=np.isfinite(s[:,hi]).mean(axis=1);r=corr(s[:,hi],y[hi]);r[coverage<.9-1e-9]=np.nan
    eligible=np.isfinite(r)&np.isfinite(x);saved=np.array([u['saved_criterion'] if u['saved_criterion'] is not None else np.nan for u in units]);g0={
        'criterion_max_abs_diff':np.nanmax(abs(r-saved)), 'same_finite_mask':np.array_equal(np.isfinite(r),np.isfinite(saved)), 'n_units':int(eligible.sum()),'n_models':len(models),'n_criterion_tasks':len(set(tasks[hi]))}
    xx,rr=x[eligible],r[eligible];rng=random.Random(39);ix=np.array([[rng.randrange(len(xx)) for j in xx] for b in range(B)]);bc=corr(xx[ix],rr[ix]);ss=np.sort(bc[np.isfinite(bc)])
    point=corr(xx,rr);lo=ss[int(.025*(len(ss)-1))];upper=ss[int(.975*(len(ss)-1))]
    g0.update(Spearman=point,configuration_ci=[lo,upper],passed=abs(point-.460)<=.002 and abs(lo-.292)<=.015 and abs(upper-.603)<=.015)
    rng=random.Random(39);perm=list(rr);n=0
    for b in range(B):
        rng.shuffle(perm);n+=int(corr(xx,perm)>=point-1e-12)
    g0['permutation_p']=(n+1)/(B+1);g0['original_gate_pass']=bool(point>=.45 and g0['permutation_p']<.05)
    dump(out/'g0.json',g0);print('G0',clean(g0),flush=True)
    # Recompute criterion for every sampled task panel. All historical tasks have 3 items.
    htasks=sorted(set(tasks[hi]));groups=np.array([np.where((tasks==t)&held)[0] for t in htasks]);assert groups.shape==(15,3)
    pick=np.random.default_rng(SEED).integers(len(groups),size=(B,len(groups)));idx=groups[pick].reshape(B,-1)
    cr=np.full((B,len(units)),np.nan)
    for start in range(0,B,200):
        ii=idx[start:start+200]
        cr[start:start+200]=corr(s[:,ii].transpose(1,0,2),y[ii][:,None,:])
    # Fixed eligibility excludes original unsupported/constant configurations.
    cr[:,~eligible]=np.nan
    variants=[()]+[(i,) for i in range(13)]+list(itertools.combinations(range(13),2))
    gate=[];bdraw=[]
    for drop in variants:
        mask=eligible & ~np.isin(mid,drop);z=cr[:,mask];b=corr(x[mask],z);b[np.isfinite(z).sum(axis=1)<8]=np.nan
        gate.append({'drop':[models[j] for j in drop],'n_units':int(mask.sum()),'Spearman':stat(corr(x[mask],r[mask]),b),'Pearson':float(corr(x[mask],r[mask],False)),'point_pass':bool(corr(x[mask],r[mask])>=.45)})
        bdraw.append(b)
    dump(out/'historical_gate.json',gate);np.save(out/'historical_gate_boot.npy',np.array(bdraw))
    # Historical 25-task deletion; the 10 training-task deletions cannot affect held-out gate.
    td=[]
    for t in sorted(set(tasks)):
        mask=held&(tasks!=t);rc=corr(s[:,mask],y[mask]);rc[~eligible]=np.nan
        td.append({'task':t,'affects_gate':bool(t in htasks),'Spearman':float(corr(x,rc)),'point_pass':bool(corr(x,rc)>=.45)})
    dump(out/'historical_task_deletions.json',td)
    subsets={}
    for size in [4,7,10]:
        combos=list(itertools.combinations(range(13),size));fixed=[]
        for sub in combos:
            m=eligible&np.isin(mid,sub);fixed.append(float(corr(x[m],r[m])))
        rng=np.random.default_rng(SEED+size);sel=rng.integers(len(combos),size=B);drawsel=rng.integers(B,size=B);vals=[]
        for j,b in zip(sel,drawsel):
            m=eligible&np.isin(mid,combos[j]); vals.append(float(corr(x[m],cr[b,m])))
        subsets[size]={'n_subsets':len(combos),'fixed_point_passes':sum(v>=.45 for v in fixed),'fixed_pass_fraction':np.mean(np.array(fixed)>=.45),'fixed_min':min(fixed),'fixed_max':max(fixed),'subset_task_distribution':ci(vals),'subset_task_pass_fraction':np.mean(np.array(vals)>=.45)}
        dump(out/f'subsets_{size}.json',{'models':models,'subsets':combos,'fixed_spearman':fixed,'subset_task_spearman':vals})
    dump(out/'subset_summary.json',subsets)
    shuffled=np.random.default_rng(8101).permutation(x[eligible]);dump(out/'negative_control.json',{'shuffled_proxy_spearman':float(corr(shuffled,r[eligible]))})
    # Authentic three-expert distributions; check means against historical criterion.
    counts=np.array([np.bincount(np.asarray(it['ratings'],int),minlength=6) for it in items]);means=(counts@np.arange(6))/counts.sum(axis=1)
    parity=float(np.max(abs(means/5-y)))
    # Full common support independent of removal; available repeats only, no imputation.
    common=np.all(np.isfinite(s),axis=0)&(counts.sum(axis=1)>0)
    probs=np.full((len(units),len(items),6),np.nan)
    for j,u in enumerate(units):
        for i,reps in enumerate(u['repeats']):
            if reps: probs[j,i]=M.binned_repeats_to_probs(reps,alpha=.5)
    mp=np.array([probs[mid==j].mean(axis=0) for j in range(13)])
    hp=probs[np.array([u['prompt_key']=='H2' for u in units])].mean(axis=0)
    train=np.array([it['split']=='train' for it in items]); ctrain=counts[train].sum(axis=0)+.5;const=ctrain/ctrain.sum()
    all_methods={'CONST':np.tile(const,(len(items),1)),'H2_mean':hp,'ensemble':mp.mean(axis=0)}
    for drop in variants[1:]: all_methods['drop:'+','.join(models[j] for j in drop)]=mp[~np.isin(np.arange(13),drop)].mean(axis=0)
    proper={}; vectors={}
    for scope,sel in [('test',np.array([it['split']=='test' for it in items])),('val_test',held)]:
        use=sel&common
        # Main full, 13 LOJO and H2/CONST get full scalar diagnostic intervals.
        methods={k:v[use] for k,v in all_methods.items() if k.count(',')==0}
        print('Historical proper',scope,int(use.sum()),flush=True)
        proper[scope],vectors[scope]=proper_block(methods,counts[use],tasks[use],['CONST','H2_mean'])
        # All 78 pair losses with paired task CIs (scalar correlations point only).
        pairs={k:v[use] for k,v in all_methods.items() if k.count(',')==1}
        nt=len(set(tasks[use]));bp=np.random.default_rng(SEED).integers(nt,size=(B,nt));pairout={}
        for name,p in pairs.items():
            v=task_means(losses(p,counts[use]),tasks[use]); bd=v[bp].mean(1)
            row={metric:stat(v[:,j].mean(),bd[:,j]) for j,metric in enumerate(['RPS','CE','TVD'])}
            row['differences']={}
            for base in ['CONST','H2_mean']:
                delta=v-vectors[scope][base]; dd=delta[bp].mean(1);row['differences'][base]={m:stat(delta[:,j].mean(),dd[:,j]) for j,m in enumerate(['RPS','CE','TVD'])}
            row['Spearman']=float(corr(p@np.arange(6),means[use]));row['Pearson']=float(corr(p@np.arange(6),means[use],False));pairout[name]=row
        dump(out/f'historical_proper_pairs_{scope}.json',pairout)
    dump(out/'historical_proper.json',proper)
    failures=sum(not row['point_pass'] for row in gate[1:14]);low=min(row['Spearman']['lo'] for row in gate[1:14]);full=proper['test']['ensemble']['differences']['CONST']['RPS'];cross=[k for k,v in proper['test'].items() if k.startswith('drop:') and full['hi']<0 and v['differences']['CONST']['RPS']['lo']<=0<=v['differences']['CONST']['RPS']['hi']]
    verdict='REFUTED' if failures>=2 or cross else ('SUPPORTED' if failures<=1 and low>=.25 and full['hi']<0 else 'NOT SUPPORTED')
    audit={'historical_verdict':verdict,'lojo_below_bar':failures,'lojo_lowest_ci_lower':low,'rps_ci_crossings':cross,'label_mean_max_diff':parity,'common_support_items':int(common.sum()),'common_support_tasks':len(set(tasks[common])),'common_by_split':{sp:int(sum(common[i] and it['split']==sp for i,it in enumerate(items))) for sp in ['train','val','test']},'historical_tasks':sorted(set(tasks)),'historical_items':[it['item'] for it in items]}
    assert parity<1e-12, 'Authentic label means differ from criterion: cannot interpret historical proper scores.'
    dump(out/'historical_summary.json',audit)
    return audit

def native(out,ha):
    f=json.loads((E/'data/native_forecasts.json').read_text()); names=sorted({r['judge'] for r in f}); assert len(names)==7
    forecasts={name:{r['item_id']:r for r in f if r['judge']==name} for name in names}
    output={};profiles={};deletions={};coverage={}
    for snap,n in [('N251',251),('N_live',316)]:
        rows=json.loads((E/f'data/{snap}.json').read_text());rows.sort(key=lambda r:r['item_id']);c=np.array([r['counts'] for r in rows]);tasks=np.array([r['task'] for r in rows]);splits=np.array([r['split'] for r in rows]);assert c.sum()==n and len(rows)==100 and len(set(tasks))==25
        p=np.array([[forecasts[name][r['item_id']]['probs'] for r in rows] for name in names]); assert p.shape==(7,100,6) and np.allclose(p.sum(-1),1) and np.all(p>=0)
        train=splits=='train';ct=c[train].sum(0)+.5;const=ct/ct.sum();lists=[np.repeat(np.arange(6),v).tolist() for v in c[train]];refidx=names.index('api_gpt_4_1');ev=p[refidx]@np.arange(6)
        ref=M.fit_ce_ordinal(ev[train],lists)(ev)
        methods={'CONST':np.tile(const,(100,1)),'ref_gpt41_cemap':ref,'ensemble7':p.mean(0)}
        for j,name in enumerate(names):methods['drop:'+name]=np.delete(p,j,axis=0).mean(0)
        output[snap]={}
        for scope,sel in [('test',splits=='test'),('pooled_descriptive',np.ones(100,bool))]:
            print('Native proper',snap,scope,flush=True)
            output[snap][scope],_=proper_block({k:v[sel] for k,v in methods.items()},c[sel],tasks[sel],['CONST','ref_gpt41_cemap'])
        # Pairs: test proper-score intervals; point scalar diagnostics.
        sel=splits=='test';nt=len(set(tasks[sel]));bp=np.random.default_rng(SEED).integers(nt,size=(B,nt));pairout={}
        for a,b in itertools.combinations(range(7),2):
            q=np.delete(p,[a,b],axis=0).mean(0)[sel];v=task_means(losses(q,c[sel]),tasks[sel]);bd=v[bp].mean(1)
            row={m:stat(v[:,j].mean(),bd[:,j]) for j,m in enumerate(['RPS','CE','TVD'])};row['differences']={}
            for baseline in ['CONST','ref_gpt41_cemap']:
                delta=v-task_means(losses(methods[baseline][sel],c[sel]),tasks[sel]);dd=delta[bp].mean(1);row['differences'][baseline]={m:stat(delta[:,j].mean(),dd[:,j]) for j,m in enumerate(['RPS','CE','TVD'])}
            h=(c[sel]@np.arange(6))/c[sel].sum(1);row['Spearman']=float(corr(q@np.arange(6),h));row['Pearson']=float(corr(q@np.arange(6),h,False));pairout[names[a]+','+names[b]]=row
        dump(out/f'native_pairs_{snap}.json',pairout)
        # All 25 leave-task-out descriptive pooled scores, train fit held fixed.
        dels=[]
        for t in sorted(set(tasks)):
            use=tasks!=t;tm=task_means(losses(methods['ensemble7'][use],c[use]),tasks[use]);h=(c[use]@np.arange(6))/c[use].sum(1);ee=methods['ensemble7'][use]@np.arange(6)
            dels.append({'task':t,**{m:tm[:,j].mean() for j,m in enumerate(['RPS','CE','TVD'])},'Spearman':corr(ee,h),'Pearson':corr(ee,h,False)})
        deletions[snap]=dels;prof={}
        for split in ['train','validation','test']:
            sel=splits==split;q=methods['ensemble7'][sel];h=(c[sel]@np.arange(6))/c[sel].sum(1);bc=boot_corr(q@np.arange(6),h,tasks[sel]);prof[split]=stat(corr(q@np.arange(6),h),bc[:,0])
        profiles[snap]=prof
        coverage[snap]={'ratings':int(c.sum()),'files':len(c),'tasks':len(set(tasks)),'historical_task_id_overlap':len(set(tasks)&set(ha['historical_tasks'])),'historical_item_id_overlap':len({r['candidate_file'] for r in rows}&set(ha['historical_items'])),'E58_config_ids_in_native_forecasts':len(set(names)&{u['config'] for u in json.loads((E/'data/historical.json').read_text())['units']}),'gate_verdict':'INCONCLUSIVE','gate_status':'NOT_COMPUTABLE: missing all E58 model-prompt forecasts on native_main'}
    old=profiles['N251'];new=profiles['N_live'];oldrange=max(v['value'] for v in old.values())-min(v['value'] for v in old.values());newrange=max(v['value'] for v in new.values())-min(v['value'] for v in new.values());ratio=(new['test']['hi']-new['test']['lo'])/(old['test']['hi']-old['test']['lo'])
    dump(out/'native_proper.json',output);dump(out/'native_task_deletions.json',deletions);dump(out/'native_coverage.json',coverage);dump(out/'split_jump.json',{'profiles':profiles,'old_range':oldrange,'new_range':newrange,'test_width_ratio':ratio,'passes':newrange<oldrange and ratio<=.85 and new['test']['value']>0})

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',default='results');args=ap.parse_args();out=E/args.out;out.mkdir(exist_ok=True)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning)
        h=historical(out);native(out,h)
    dump(out/'run_metadata.json',{'date':'12-02-2026','seed':SEED,'bootstrap_draws':B,'harness':'deterministic CPU code, no model call','lane':'vals-codex','cost_usd':0,'calls':0,'input_tokens':0,'output_tokens':0,'numpy':np.__version__,'input_sha256':{str(p.relative_to(E)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((E/'data').glob('*.json'))}})
    print('DONE',flush=True)
if __name__=='__main__': main()
