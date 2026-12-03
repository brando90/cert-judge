"""12-03-2026 E87 deterministic CPU analysis; no inference or network access."""
import os,sys,json,csv,hashlib,argparse,warnings
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr,pearsonr
from sklearn.linear_model import LogisticRegression
E=Path(__file__).resolve().parents[1];CJ=E.parents[1];TTJ=CJ.parent/'ttj'
os.environ['TTJ_ROOT']=str(TTJ);os.environ['CJ_ROOT']=str(CJ)
sys.path.insert(0,str(next((CJ/'experiments').glob('77_*'))/'scripts'))
import cj_lib as L
M=L.M;K=np.arange(6);NBOOT=10000

def dump(path,obj):
 def clean(x):
  if isinstance(x,dict):return {str(k):clean(v) for k,v in x.items()}
  if isinstance(x,(list,tuple,np.ndarray)):return [clean(v) for v in x]
  if isinstance(x,(float,np.floating)):return float(x) if np.isfinite(x) else None
  if isinstance(x,np.integer):return int(x)
  return x
 path.write_text(json.dumps(clean(obj),indent=2,sort_keys=True)+'\n')
def ci(v,seed=87):return list(L.boot_ci(v,B=NBOOT,seed=seed))
def taskvals(v,d):return L.task_mean(np.asarray(v),d.tidx,len(d.all_tasks))
def loss(q,d):return L.item_losses(q,d.counts)
def report(q,d,c):
 z=loss(q,d);b=loss(c,d);r={k:ci(taskvals(z[k],d)) for k in z}
 r['delta']={k:ci(taskvals(z[k]-b[k],d)) for k in z}
 x=q@K;y=d.p@K
 with warnings.catch_warnings():
  warnings.simplefilter('ignore');r['spearman']=float(spearmanr(x,y).statistic);r['pearson']=float(pearsonr(x,y).statistic)
 r.update(bias=float(np.mean(x-y)),mae=float(np.mean(abs(x-y))),judge_mean=float(x.mean()),human_mean=float(y.mean()),n_items=d.n,n_tasks=len(d.all_tasks))
 return r

def datasets():
 n,o=L.load_native(),L.load_old()
 ot=sorted(o.all_tasks,key=lambda s:hashlib.sha256(('exp87|'+s).encode()).hexdigest())
 o.split=np.array(['train' if ot.index(t)<10 else 'val' if ot.index(t)<15 else 'test' for t in o.tasks])
 return {'native_main':n,'old':o}
def identities(ds):
 # Only verified mappings; native N251 is explicitly incomplete for N316.
 oldrows=[json.loads(x) for x in next((CJ/'experiments/archive').glob('44_*')).joinpath('inputs/items.jsonl').read_text().splitlines()]
 old={r['item']:{k:int(r[k]) for k in ['p1','p2','p3'] if r.get(k) is not None} for r in oldrows}
 for i,item in enumerate(ds['old'].ids):assert sorted(old[item].values())==ds['old'].rating_lists()[i]
 native={}
 for p in next((TTJ/'experiments').glob('09_*')).joinpath('ratings').glob('*native_main*.csv'):
  for r in csv.DictReader(p.open()):
   if r.get('rater_id')!='A1' and r.get('final_score_0_5','').strip() in list('012345'):
    native.setdefault(r['item_id'],{})[r['rater_id']]=int(r['final_score_0_5'])
 # These records must be compatible with frozen histograms, never silently expand labels.
 for i,item in enumerate(ds['native_main'].ids):
  c=np.bincount(list(native.get(item,{}).values()),minlength=6)
  assert np.all(c<=ds['native_main'].counts[i])
 return {'old':old,'native_main':native}
def poolaudit(ds):
 ids=identities(ds);out={}
 with (E/'results/data_inventory.csv').open('w') as f:
  fields=['pool','item','task','split','ratings','verified_rater_ids','missing_identity_count'];w=csv.DictWriter(f,fieldnames=fields,lineterminator="\n");w.writeheader()
  for pool,d in ds.items():
   for i,item in enumerate(d.ids):w.writerow(dict(pool=pool,item=item,task=d.tasks[i],split=d.split[i],ratings=int(d.nr[i]),verified_rater_ids=','.join(sorted(ids[pool].get(item,{}))),missing_identity_count=int(d.nr[i])-len(ids[pool].get(item,{}))))
 for pool,d in ds.items():
  rl=d.rating_lists();p=d.counts.sum(0)/d.counts.sum();mu=p@K
  r={'items':d.n,'tasks':len(d.all_tasks),'ratings':int(d.counts.sum()),'marginal':p,'mean':mu,'sd':np.sqrt(p@(K-mu)**2),'ratings_per_file':{str(int(k)):int(np.sum(d.nr==k)) for k in sorted(set(d.nr))},'identity_rows_available':sum(len(x) for x in ids[pool].values())}
  for alpha in [0,.5]:
   vals={k:[] for k in ['rps','ce','tvd']}
   for ys in rl:
    c=np.bincount(ys,minlength=6);single={k:[] for k in vals}
    for y in ys:
     z=c.copy();z[y]-=1;q=(z+alpha)/(len(ys)-1+6*alpha)
     single['rps'].append(M.rps_item(q,[y]));single['ce'].append(M.ce_item(q,[y]));single['tvd'].append(M.tvd_item(q,[y]))
    for k in vals:vals[k].append(np.mean(single[k]))
   r['human_heldout_'+str(alpha)]={k:ci(taskvals(v,d)) for k,v in vals.items()}
  F=np.cumsum(d.p,axis=1)[:,:5];noise=np.mean(F*(1-F),axis=1)
  r['empirical_noise_floor']=ci(taskvals(noise,d));r['unbiased_noise_floor']=ci(taskvals(noise*d.nr/(d.nr-1),d))
  pair=[np.mean([(a-b)**2 for j,a in enumerate(ys) for k,b in enumerate(ys) if j!=k]) for ys in rl]
  r['pairwise_squared_disagreement']=ci(taskvals(pair,d))
  strict={}
  for rid in sorted({r for x in ids[pool].values() for r in x}):
   vals=[];tasks=[];removed=[];allv=[]
   for item,t in zip(d.ids,d.tasks):
    rr=ids[pool].get(item,{})
    if rid in rr and len(rr)>1:vals.append(rr[rid]-np.mean([v for k,v in rr.items() if k!=rid]));tasks.append(t)
    allv.extend(rr.values());removed.extend([v for k,v in rr.items() if k!=rid])
   tv=[np.mean([v for v,t in zip(vals,tasks) if t==tt]) for tt in sorted(set(tasks))]
   strict[rid]={'shared_items':len(vals),'residual_vs_other_raters':ci(tv) if tv else None,'remove_rater_mean_shift':float(np.mean(removed)-np.mean(allv)) if removed else None}
  r['strictness_verified_identity_subset']=strict
  meta={r['id']:r for r in json.loads((E/'results/input_audit.json').read_text())['items']};x=np.array([meta[i]['length_ratio'] for i in d.ids]);base=np.zeros((d.n,6))
  for t in d.all_tasks:
   tr=np.where(d.tasks!=t)[0];te=np.where(d.tasks==t)[0];base[te]=baseline(d,tr,x,x[te])
  r['CONST_loto']={k:ci(taskvals(v,d)) for k,v in loss(L.const_loto(d),d).items()}
  r['STRONG_length_CE_loto']={k:ci(taskvals(v,d)) for k,v in loss(base,d).items()}
  complete=[rid for rid in strict if all(rid in ids[pool].get(item,{}) for item in d.ids)]
  if len(complete)>=2:
   matrix=np.array([[ids[pool][item][rid] for rid in complete] for item in d.ids])
   r['balanced_complete_rater_ids']=complete;r['balanced_ICC']={complete[a]+'__'+complete[b]:M.icc_two_way_both(matrix[:,a],matrix[:,b]) for a in range(len(complete)) for b in range(a+1,len(complete))}
  else:r['balanced_ICC']='unavailable: fewer than two complete identifiable raters'
  rng=np.random.default_rng(8704);v=[];peritem=[]
  for _ in range(200):
   vv=[np.mean(abs(np.diff(rng.choice(y,2,replace=False))))/5 for y in rl];peritem.append(vv);v.append(np.mean(vv))
  r['two_rater_RPS_task_CI']=ci(taskvals(np.mean(peritem,axis=0),d))
  r['two_rater_RPS_mean_and_resampling_interval']=[float(np.mean(v)),*np.quantile(v,[.025,.975]).tolist()]
  # For two point-mass raters RPS equals |a-b|/5. These intervals describe subsampling, not task uncertainty.
  out[pool]=r
 out['overlap']={'task_id_intersection':sorted(set(ds['old'].tasks)&set(ds['native_main'].tasks)),'item_id_intersection':sorted(set(ds['old'].ids)&set(ds['native_main'].ids)),'cross_pool_rater_identity':'unverified: old p1/p2/p3 and native roster identifiers lack a verified crosswalk; native identity source covers 251/316 ratings','causal_pool_effect':'not identified without shared rated artifacts or crossed assignments'}
 audit=json.loads((E/'results/input_audit.json').read_text())['items']
 out['overlap']['source_hash_intersection']=sorted({r['hashes']['py_sha256'] for r in audit if r['pool']=='old'}&{r['hashes']['py_sha256'] for r in audit if r['pool']=='native_main'})
 out['overlap']['reference_hash_intersection']=sorted({r['hashes']['ref_sha256'] for r in audit if r['pool']=='old'}&{r['hashes']['ref_sha256'] for r in audit if r['pool']=='native_main'})
 out['overlap']['candidate_hash_intersection']=sorted({r['hashes']['cand_sha256'] for r in audit if r['pool']=='old'}&{r['hashes']['cand_sha256'] for r in audit if r['pool']=='native_main'})
 dump(E/'results/pool_audit.json',out);print('Pool audit complete',flush=True)

def affine(qtrain,ptrain,qtest):
 a=qtrain.mean(0);b=ptrain.mean(0);ma=a@K;mb=b@K;sa=np.sqrt(a@(K-ma)**2);sb=np.sqrt(b@(K-mb)**2)
 support=np.clip(mb+(K-ma)*sb/max(sa,.1),0,5);T=np.zeros((6,6))
 for k,x in enumerate(support):
  lo=int(np.floor(x));hi=min(5,lo+1);T[k,lo]+=1-(x-lo);T[k,hi]+=x-lo
 return qtest@T

def fit(kind,q,d,tr,qe,poolx=None,testpool=None):
 assert len(tr)>0
 if kind=='T0':return qe.copy()
 if kind=='T1':return affine(q[tr],d.p[tr],qe)
 if kind=='T2':return M.fit_ce_ordinal(q[tr]@K,d.rating_lists(tr))(qe@K)
 raise ValueError(kind)
def const(d,tr,n):return L.const_from(d.counts[tr],n)
def baseline(d,tr,x,xe):return M.fit_ce_ordinal(x[tr],d.rating_lists(tr))(xe)
def t3(q,d,tr,qe,poolx,testpool):
 # C=1 multinomial logistic regression, per-rating likelihood as in CE map.
 X=np.column_stack([q@K,poolx]);Xe=np.column_stack([qe@K,testpool]);xx=[];yy=[]
 for i in tr:
  for y in d.rating_lists([i])[0]:xx.append(X[i]);yy.append(y)
 if len(set(yy))==1:
  r=np.full((len(qe),6),1e-12);r[:,yy[0]]=1;return r/r.sum(1)[:,None]
 clf=LogisticRegression(C=1,max_iter=1000,solver='lbfgs').fit(xx,yy);r=np.full((len(qe),6),1e-12);r[:,clf.classes_]=clf.predict_proba(Xe);return r/r.sum(1)[:,None]

def loto(kind,q,d):
 out=np.zeros_like(q)
 for t in d.all_tasks:
  tr=np.where(d.tasks!=t)[0];te=np.where(d.tasks==t)[0];out[te]=fit(kind,q,d,tr,q[te])
 return out

def loadfresh(ds):
 inputs=json.loads((E/'results/input_freeze.json').read_text())
 for rel,h in inputs['files'].items():assert hashlib.sha256((CJ.parent/rel).read_bytes()).hexdigest()==h,rel
 freeze=json.loads((E/'results/forecast_freeze.json').read_text())
 for rel,h in freeze['files'].items():assert hashlib.sha256((E/rel).read_bytes()).hexdigest()==h,rel
 for rel,h in freeze['external_files'].items():assert hashlib.sha256((CJ.parent/rel).read_bytes()).hexdigest()==h,rel
 for pattern,hashes in freeze['external_glob_hashes'].items():assert sorted(hashlib.sha256(p.read_bytes()).hexdigest() for p in CJ.parent.glob(pattern))==hashes,pattern
 by={};coverage={}
 for rel in freeze['files']:
  if not rel.startswith('results/cache/'):continue
  r=json.loads((E/rel).read_text());coverage.setdefault(r['model'],{'ok':0,'failed':0,'unattempted':0})
  if r.get('probs') is not None:by.setdefault(r['model'],{})[r['id']]=r['probs'];coverage[r['model']]['ok']+=1
  else:coverage[r['model']]['failed' if r.get('attempts') else 'unattempted']+=1
 valid={m:{p:np.array([b[i] for i in d.ids]) for p,d in ds.items()} for m,b in by.items() if all(i in b for d in ds.values() for i in d.ids)}
 return valid,coverage

def controls(q,d,identity):
 rng=np.random.default_rng(8701);orig={k:taskvals(v,d).mean() for k,v in loss(q,d).items()};null={k:[] for k in orig};ex={k:[] for k in orig}
 for b in range(1000):
  c=d.counts.copy();c2=d.counts.copy()
  for t in d.all_tasks:
   ix=np.where(d.tasks==t)[0];c[ix]=c[rng.permutation(ix)]
   # Identity-aware for complete old records; exchangeable-ratings fallback for N316.
   if all(len(identity.get(d.ids[i],{}))==int(d.nr[i]) for i in ix):
    new={i:dict(identity[d.ids[i]]) for i in ix}
    for rid in sorted({r for i in ix for r in new[i]}):
     cells=[i for i in ix if rid in new[i]];vs=rng.permutation([new[i][rid] for i in cells])
     for i,v in zip(cells,vs):new[i][rid]=v
    for i in ix:c2[i]=np.bincount(list(new[i].values()),minlength=6)
   else:
    rs=np.concatenate([np.repeat(K,d.counts[i].astype(int)) for i in ix]);rs=rng.permutation(rs);start=0
    for i in ix:n=int(d.nr[i]);c2[i]=np.bincount(rs[start:start+n],minlength=6);start+=n
  for k,v in L.item_losses(q,c).items():null[k].append(taskvals(v,d).mean())
  for k,v in L.item_losses(q,c2).items():ex[k].append(taskvals(v,d).mean())
 summary=lambda values:{k:{'mean':np.mean(values[k]),'interval':np.quantile(values[k],[.025,.975]),'tail_fraction':(1+sum(x<=orig[k] for x in values[k]))/1001} for k in ['rps','ce','tvd']}
 return {'original_scores':orig,'within_task_histogram_shuffle':summary(null),'rater_permutation':summary(ex),'identity_permutation_invariance':'aggregate histograms unchanged by bijective renaming; verified in tests','maps':'fixed; diagnostic conditional permutation, not full-pipeline inference'}

def verdict(delta):
 if delta['rps'][1]>0:return 'REFUTED'
 if delta['rps'][2]<0 and delta['ce'][0]<0 and delta['tvd'][0]<0:return 'SUPPORTED'
 return 'NOT SUPPORTED'

def analyze():
 ds=datasets();fresh,coverage=loadfresh(ds);native=ds['native_main'];old=ds['old'];ident=identities(ds)
 manifest={r['id']:r for r in json.loads((E/'results/input_audit.json').read_text())['items']}
 xx={p:np.array([manifest[i]['length_ratio'] for i in d.ids]) for p,d in ds.items()}
 selection=[];tr=np.where(native.split=='train')[0];dev=native.subset(tr)
 for model,qs in fresh.items():
  for kind in ['T1','T2']:
   q=loto(kind,qs['native_main'][tr],dev);v=loss(q,dev);selection.append({'model':model,'handling':kind,'rps':taskvals(v['rps'],dev).mean(),'ce':taskvals(v['ce'],dev).mean()})
 selection.sort(key=lambda r:(r['rps'],r['ce'],r['model'],r['handling']))
 dump(E/'results/selection.json',selection)
 out={'coverage':coverage,'selection':selection,'H1':'INCONCLUSIVE','H2':'INCONCLUSIVE','tables':{},'controls':{},'power':{}}
 # Historical arms are explicitly descriptive and cannot fill primary missingness.
 arms=dict(fresh)
 for model,filename in [('CACHED_astra','h4_codex_astra'),('CACHED_opus','h4_agy_opus'),('CACHED_argon','h4_agy_argon')]:
  f=next(L.E28.joinpath('results').glob(filename+'*.jsonl'));b,_=L._from_jsonl(f)
  arms[model]={p:np.array([b[i] for i in d.ids]) for p,d in ds.items()}
 b,_=L._from_jsonl(next((CJ/'experiments').glob('77_*'))/'forecasts/codex_astra_rerun_1202.jsonl')
 arms['CACHED_astra_1202']={p:np.array([b[i] for i in d.ids]) for p,d in ds.items()}
 predictions={};per_task=[]
 out['standardized_target_T1S']={}
 for pool,d in ds.items():
  for frame in ['loto25','sealed10','cross_from_other']:
   other='old' if pool=='native_main' else 'native_main';source=ds[other]
   te=np.where(d.split=='test')[0] if frame=='sealed10' else np.arange(d.n);target=d.subset(te)
   tr=np.where(d.split=='train')[0];sr=np.where(source.split=='train')[0]
   if frame=='loto25':
    c=L.const_loto(d);base=np.zeros((d.n,6))
    for t in d.all_tasks:
     a=np.where(d.tasks!=t)[0];b=np.where(d.tasks==t)[0];base[b]=baseline(d,a,xx[pool],xx[pool][b])
   elif frame=='sealed10':c=const(d,tr,len(te));base=baseline(d,tr,xx[pool],xx[pool][te])
   else:c=const(source,sr,d.n);base=baseline(source,sr,xx[other],xx[pool])
   qs={'CONST':c,'STRONG_length_CE':base,'NOISE_uniform':np.ones((len(te),6))/6}
   oracle=np.zeros_like(c)
   for t in target.all_tasks:
    ix=np.where(target.tasks==t)[0];h=target.counts[ix].sum(0)+.5;oracle[ix]=h/h.sum()
   qs['ORACLE_task_mean']=oracle
   for model,aq in arms.items():
    for kind in ['T0','T1','T2']:
     if frame=='loto25':pred=loto(kind,aq[pool],d)
     elif frame=='sealed10':pred=fit(kind,aq[pool],d,tr,aq[pool][te])
     else:pred=fit(kind,aq[other],source,sr,aq[pool])
     qs[model+'__'+kind]=pred
    # Joint source TRAIN plus target fitting tasks. Never held-out target labels.
    joint=L.DataSet('joint',source.ids+d.ids,list(source.tasks)+list(d.tasks),np.vstack([source.counts,d.counts]))
    # DataSet sorts; assemble explicitly by ID to avoid hidden row permutations.
    lookup={i:(aq[other][j],0) for j,i in enumerate(source.ids)};lookup.update({i:(aq[pool][j],1) for j,i in enumerate(d.ids)})
    jq=np.array([lookup[i][0] for i in joint.ids]);px=np.array([lookup[i][1] for i in joint.ids]);source_train={source.ids[i] for i in sr}
    def jointfit(target_train,qtest):
     train_ids=source_train|{d.ids[i] for i in target_train};ix=np.array([i for i,x in enumerate(joint.ids) if x in train_ids]);return t3(jq,joint,ix,qtest,px,np.ones(len(qtest)))
    if frame=='cross_from_other':
     ix=np.array([i for i,x in enumerate(joint.ids) if x in source_train]);pred=t3(jq,joint,ix,aq[pool],px,np.zeros(d.n))
    elif frame=='sealed10':pred=jointfit(tr,aq[pool][te])
    else:
     pred=np.zeros_like(aq[pool])
     for t in d.all_tasks:
      ti=np.where(d.tasks==t)[0];pred[ti]=jointfit(np.where(d.tasks!=t)[0],aq[pool][ti])
    qs[model+'__T3']=pred
   key=pool+'__'+frame;out['tables'][key]={};predictions[key]=qs
   for name,q in qs.items():
    assert np.isfinite(q).all() and np.all(q>=0) and np.allclose(q.sum(1),1)
    out['tables'][key][name]=report(q,target,c)
    ls=loss(q,target)
    for j,t in enumerate(target.all_tasks):per_task.append({'pool':pool,'frame':frame,'arm':name,'task':t,**{k:taskvals(v,target)[j] for k,v in ls.items()}})
   print('Scored',key,flush=True)
 # Explicit pool-standardized labels, prospective sensitivity; never selected for H1/H2.
 for pool,d in ds.items():
  transformed_counts=np.zeros_like(d.counts);allq=predictions[pool+'__loto25'];keep=['CONST','STRONG_length_CE']+[m+'__T0' for m in fresh];transformed_q={n:np.zeros((d.n,6)) for n in keep}
  for task in d.all_tasks:
   tr=np.where(d.tasks!=task)[0];te=np.where(d.tasks==task)[0];marg=d.p[tr].mean(0);mu=marg@K;sd=np.sqrt(marg@(K-mu)**2);support=np.clip(2.5+(K-mu)/max(sd,.1),0,5);T=np.zeros((6,6))
   for k,x in enumerate(support):
    lo=int(np.floor(x));hi=min(5,lo+1);T[k,lo]+=1-(x-lo);T[k,hi]+=x-lo
   transformed_counts[te]=d.counts[te]@T
   for n in keep:transformed_q[n][te]=allq[n][te]@T
  td=d.subset(range(d.n));td.counts=transformed_counts;td.p=td.counts/td.nr[:,None];td.h05=td.p@K
  out['standardized_target_T1S'][pool]={n:report(q,td,transformed_q['CONST']) for n,q in transformed_q.items()}
 if selection:
  sel=selection[0];name=sel['model']+'__'+sel['handling'];out['selected']=sel
  row=out['tables']['old__loto25'][name];out['H1']=verdict(row['delta'])
  oq=predictions['old__loto25'];nq=predictions['native_main__sealed10'];nt=native.subset(np.where(native.split=='test')[0]);raw=sel['model']+'__T0'
  selected_loss=loss(oq[name],old);strong_loss=loss(oq['STRONG_length_CE'],old)
  out['selected_vs_strong']={k:ci(taskvals(selected_loss[k]-strong_loss[k],old)) for k in ['rps','ce','tvd']}
  o0=taskvals(loss(oq[raw],old)['rps'],old);o1=taskvals(loss(oq[name],old)['rps'],old);n0=taskvals(loss(nq[raw],nt)['rps'],nt);n1=taskvals(loss(nq[name],nt)['rps'],nt)
  rng=np.random.default_rng(87);oi=rng.integers(0,len(o0),(NBOOT,len(o0)));ni=rng.integers(0,len(n0),(NBOOT,len(n0)))
  g0=o0.mean()-n0.mean();g1=o1.mean()-n1.mean();b0=o0[oi].mean(1)-n0[ni].mean(1);b1=o1[oi].mean(1)-n1[ni].mean(1)
  z=b1-.5*b0;bounds=np.quantile(z,[.025,.975]);out['H2']='SUPPORTED' if g0>0 and bounds[1]<0 else 'REFUTED' if g0>0 and bounds[0]>0 else 'NOT SUPPORTED'
  nf=lambda d:np.mean(np.cumsum(d.p,axis=1)[:,:5]*(1-np.cumsum(d.p,axis=1)[:,:5]),axis=1)*d.nr/(d.nr-1)
  no=taskvals(nf(old),old);nn=taskvals(nf(nt),nt);ng=(o0-no)[oi].mean(1)-(n0-nn)[ni].mean(1)
  out['noise_adjusted_raw_gap']=[float((o0-no).mean()-(n0-nn).mean()),*np.quantile(ng,[.025,.975])]
  out['gap']={'raw':[g0,*np.quantile(b0,[.025,.975])],'adjusted':[g1,*np.quantile(b1,[.025,.975])],'shrinkage':[g0-g1,*np.quantile(b0-b1,[.025,.975])],'half_gap_test':[g1-.5*g0,*bounds]}
  for pool,d in ds.items():out['controls'][pool]=controls(predictions[pool+'__loto25'][name],d,ident[pool])
  delta=taskvals(loss(oq[name],old)['rps']-loss(oq['CONST'],old)['rps'],old);sd=np.std(delta,ddof=1)
  for label,effect in [('observed',-delta.mean()),('0.01',.01),('0.03',.03)]:
   k=int(np.ceil((1.96+.8416)**2*sd**2/effect**2)) if effect>0 else None
   out['power'][label]={'benefit':effect,'task_sd':sd,'K80':k,'extra_tasks':max(0,k-25) if k else None}
 with (E/'results/per_task.csv').open('w') as f:
  w=csv.DictWriter(f,fieldnames=list(per_task[0]),lineterminator="\n");w.writeheader();w.writerows(per_task)
 dump(E/'results/analysis.json',out)
 print('VERDICTS',out['H1'],out['H2'],flush=True)
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--audit',action='store_true');args=ap.parse_args()
 if args.audit:poolaudit(datasets())
 else:analyze()
