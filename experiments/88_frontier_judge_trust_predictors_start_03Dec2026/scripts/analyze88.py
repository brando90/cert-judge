"""12-03-2026 E88 task-nested reliability analysis; no model calls."""
import os,sys,json,csv,hashlib,argparse,warnings
from pathlib import Path
import numpy as np
from scipy.stats import rankdata
E=Path(__file__).resolve().parents[1];R=E.parents[1];T=R.parent/'ttj'
os.environ['CJ_ROOT']=str(R);os.environ['TTJ_ROOT']=str(T)
sys.path.insert(0,str(next((R/'experiments').glob('77_*'))/'scripts'));import cj_lib as L
NREP=20;B=2000;SEED=880088
FAMILIES=['self_consistency','cross_judge_disagreement','entropy','confidence','deterministic_agreement','certified_property_index','edit_similarity']

def save(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=True)+'\n')
def corr(x,y):
 x=np.asarray(x);y=np.asarray(y);a=x-x.mean(-1,keepdims=True);b=y-y.mean(-1,keepdims=True);den=np.sqrt((a*a).sum(-1)*(b*b).sum(-1));return np.divide((a*b).sum(-1),den,out=np.full(den.shape,np.nan),where=den>1e-14)
def stat(point,draws):
 f=np.asarray(draws);f=f[np.isfinite(f)];q=np.quantile(f,[.025,.975]) if len(f) else [np.nan,np.nan]
 return dict(mean=float(point),lo=float(q[0]),hi=float(q[1]),finite_draws=len(f))
def groups(tasks):return [np.flatnonzero(tasks==t) for t in sorted(set(tasks))]
def taskavg(x,tasks):return np.stack([np.mean(x[...,g],axis=-1) for g in groups(tasks)],axis=-1)
def folds(tasks,seed):
 ts=np.array(sorted(set(tasks)));np.random.default_rng(seed).shuffle(ts);return np.array_split(ts,5)
def ridge(X,y,tr,te,alpha,tasks):
 mu=X[tr].mean(0);sd=X[tr].std(0);sd[sd<1e-12]=1
 a=np.column_stack([np.ones(len(tr)),(X[tr]-mu)/sd]);z=np.column_stack([np.ones(len(te)),(X[te]-mu)/sd])
 w=np.array([1/np.sum(tasks[tr]==tasks[i]) for i in tr]);w=w/w.mean();D=np.eye(a.shape[1])*alpha;D[0,0]=0
 beta=np.linalg.solve(a.T@(w[:,None]*a)+D,a.T@(w*y[tr]));return z@beta

def nested(X,y,tasks,ids,repeats=NREP):
 n=len(y);pred=np.zeros((repeats,n));masks=np.zeros((10,repeats,n));alphas=[]
 jitter=np.array([int(hashlib.sha256(i.encode()).hexdigest()[:8],16)/2**32*1e-11 for i in ids])
 for rep in range(repeats):
  for f,tt in enumerate(folds(tasks,88+rep)):
   te=np.flatnonzero(np.isin(tasks,tt));tr=np.flatnonzero(~np.isin(tasks,tt));inner=folds(tasks[tr],8800+rep*5+f);candidates=[]
   for alpha in [.1,1.,10.]:
    pp=np.zeros(n)
    for vt in inner:
     va=tr[np.isin(tasks[tr],vt)];it=tr[~np.isin(tasks[tr],vt)];pp[va]=ridge(X,y,it,va,alpha,tasks)
    loss=taskavg((pp[tr]-y[tr])**2,tasks[tr]).mean();candidates.append((loss,-alpha,pp))
   _,neg,pp=min(candidates,key=lambda v:(v[0],v[1]));alpha=-neg;alphas.append(alpha)
   pred[rep,te]=ridge(X,y,tr,te,alpha,tasks)
   for j,q in enumerate(np.arange(.1,1.01,.1)):
    masks[j,rep,te]=(pred[rep,te]+jitter[te]<=np.quantile(pp[tr]+jitter[tr],q)) if j<9 else 1
 return pred,masks,alphas

def risk(loss,mask,tasks,ix):
 # mask repeats x files, loss same or vector; equal task weighting in numerator/denominator.
 num=taskavg(mask*loss,tasks).mean(0);den=taskavg(mask,tasks).mean(0)
 point=num.mean()/den.mean() if den.mean()>0 else np.nan
 ds=np.divide(num[ix].mean(1),den[ix].mean(1),out=np.full(len(ix),np.nan),where=den[ix].mean(1)>0)
 return point,ds

def metrics(losses,mask,tasks,ix):
 out={};draw={}
 for k,v in losses.items():p,d=risk(v,mask,tasks,ix);out[k]=stat(p,d);draw[k]=d
 return out,draw

def assoc(x,y,tasks,ix):
 gg=groups(tasks);assert len(set(map(len,gg)))==1
 ii=np.array(gg)[ix].reshape(len(ix),-1);out={};ds={}
 for key,rank in [('spearman',True),('pearson',False)]:
  a=rankdata(x) if rank else x;b=rankdata(y) if rank else y;p=corr(a,b)
  a=rankdata(x[ii],axis=1) if rank else x[ii];b=rankdata(y[ii],axis=1) if rank else y[ii];d=corr(a,b);out[key]=stat(p,d);ds[key]=d
 return out,ds

def ranking_error(q,h,tasks):
 out=np.zeros(len(h));s=q@np.arange(6)
 for g in groups(tasks):
  for i in g:
   vals=[]
   for j in g:
    if i==j:continue
    a=np.sign(s[i]-s[j]);b=np.sign(h[i]-h[j]);vals.append(0 if a==b else .5 if a==0 or b==0 else 1)
   out[i]=np.mean(vals)
 return out

def baselines(ds,edit):
 qs={k:np.zeros((NREP,ds.n,6)) for k in ['CONST','edit_similarity_ce_map']}
 for rep in range(NREP):
  for tt in folds(ds.tasks,88+rep):
   te=np.flatnonzero(np.isin(ds.tasks,tt));tr=np.flatnonzero(~np.isin(ds.tasks,tt))
   qs['CONST'][rep,te]=L.const_from(ds.counts[tr],len(te))
   qs['edit_similarity_ce_map'][rep,te]=L.M.fit_ce_ordinal(edit[tr],ds.rating_lists(tr))(edit[te])
 return qs

def feature(ds,model,allq,struct,compile_rows):
 reps=allq[model];q=reps.mean(1);mu=q@np.arange(6)/5;ed=np.array([float(struct[i]['edit_similarity']) for i in ds.ids]);det=[np.abs(mu-ed)]
 for name in ['thm_ratio','stmt_seq_sim','cand_sorry_count']:det.append(np.array([float(struct[i][name]) for i in ds.ids]))
 det.append(np.array([min(1,float(struct[i]['cand_lines'])/max(1,float(struct[i]['gold_lines']))) for i in ds.ids]))
 if all(i in compile_rows for i in ds.ids):
  for name in ['compile_ok_packet','test_pass_frac']:det.append(np.array([float(compile_rows[i][name]) for i in ds.ids]))
 out={'self_consistency':np.var(reps@np.arange(6)/5,axis=1)[:,None],'entropy':(-np.sum(q*np.log(np.maximum(q,1e-12)),axis=1)/np.log(6))[:,None],'confidence':(1-q.max(1))[:,None],'deterministic_agreement':np.column_stack(det),'edit_similarity':ed[:,None]}
 if len(allq)==3:
  means=[v.mean(1) for v in allq.values()];out['cross_judge_disagreement']=np.mean([.5*np.abs(means[a]-means[b]).sum(1) for a in range(3) for b in range(a)],axis=0)[:,None]
 return out

def bootstrap_p(draw,point,threshold,direction):
 f=np.asarray(draw);f=f[np.isfinite(f)]
 if not len(f) or not np.isfinite(point):return 1.
 centered=f-point
 hits=np.sum(centered>=point-threshold) if direction=='greater' else np.sum(centered<=point-threshold)
 return float((1+hits)/(1+len(f)))

def main(out):
 out.mkdir(parents=True,exist_ok=True)
 sources=json.loads((E/'results/input_sources.json').read_text())
 for rel,h in sources['sha256'].items():assert hashlib.sha256((R/rel).read_bytes()).hexdigest()==h,rel
 manifest=json.loads((E/'results/freeze.json').read_text())
 for rel,h in manifest['sha256'].items():assert hashlib.sha256((E/rel).read_bytes()).hexdigest()==h,rel
 raw={};coverage={};cost={}
 for p in sorted((E/'results/cache').glob('*.json')):
  z=json.loads(p.read_text());m=z['model'];coverage.setdefault(m,{'ok':0,'failed':0});coverage[m][z['status'] if z['status']=='ok' else 'failed']+=1
  if z['status']=='ok':raw.setdefault(m,{}).setdefault(z['id'],{})[z['seed']]=z['parsed']['probs']
 struct={r['item']:r for r in csv.DictReader((E/'results/structural_features.csv').open())}
 cr={r['item_id']:r for r in csv.DictReader((next((R/'experiments').glob('82_*'))/'results/lean_test_pass.csv').open())}
 summary={'date':'12-03-2026','coverage':coverage,'pools':{},'hypotheses':[],'bootstrap':{'B':B,'seed':SEED,'unit':'task','conditions_on':'fitted overlapping cross-validation predictions and fixed observed labels'}}
 models=[x[1] for x in json.loads((E/'results/selected_lanes.json').read_text())]
 for ds in [L.load_native(),L.load_old()]:
  allq={}; eligible={}; original_n=ds.n;original_tasks=list(ds.all_tasks);original_ratings=int(ds.counts.sum())
  for m in models:
   coverage.setdefault(m,{'ok':0,'failed':0})
   good={i for i in ds.ids if set(raw.get(m,{}).get(i,{}))==set(range(8800,8805))}
   coverage[m][ds.name+'_complete5']=len(good)
   ts={t for t in ds.all_tasks if all(ds.ids[i] in good for i in np.flatnonzero(ds.tasks==t))}
   coverage[m][ds.name+'_complete_tasks']=len(ts)
   if len(ts)>=20:eligible[m]=ts
  common=set.intersection(*eligible.values()) if eligible else set()
  if len(common)>=20:
   ds=ds.subset(np.flatnonzero(np.isin(ds.tasks,sorted(common))))
   for m in eligible:allq[m]=np.array([[raw[m][i][s] for s in range(8800,8805)] for i in ds.ids])
  pool={'original_files':original_n,'original_tasks':len(original_tasks),'original_ratings':original_ratings,'included_task_ids':list(ds.all_tasks) if allq else [],'excluded_task_ids':sorted(set(original_tasks)-set(ds.all_tasks)) if allq else original_tasks,'files':ds.n,'tasks':len(ds.all_tasks),'ratings':int(ds.counts.sum()),'models':{},'baselines':{},'missing':{}}
  for missing in set(models)-set(allq):pool['missing'][missing]='Fewer than 20 complete-five tasks or shared support gate failed'
  summary['pools'][ds.name]=pool
  # No partial task is scored; shared complete-task support fixed without outcomes.
  if not allq:
   pool['missing']['all']='Fewer than 20 shared complete-five tasks among eligible judges';continue
  ix=np.random.default_rng(SEED).integers(len(ds.all_tasks),size=(B,len(ds.all_tasks)));one=np.ones((NREP,ds.n));ed=np.array([float(struct[i]['edit_similarity']) for i in ds.ids])
  bq=baselines(ds,ed);bl={name:{key:np.array([L.item_losses(q,ds.counts)[key] for q in qs]) for key in ['rps','ce','tvd']} for name,qs in bq.items()}
  for name,ll in bl.items():
   pool['baselines'][name]=metrics(ll,one,ds.tasks,ix)[0]
   er=taskavg(np.array([ranking_error(q,ds.h05,ds.tasks) for q in bq[name]]),ds.tasks).mean(0)
   pool['baselines'][name]['within_task_pair_error']=stat(er.mean(),er[ix].mean(1))
   pool['baselines'][name].update(assoc(bq[name].mean(0)@np.arange(6),ds.h05,ds.tasks,ix)[0])
  for m,qrep in allq.items():
   q=qrep.mean(1);ll=L.item_losses(q,ds.counts);base,base_draw=metrics(ll,one,ds.tasks,ix);base.update(assoc(q@np.arange(6),ds.h05,ds.tasks,ix)[0]);base.update(bias=float((q@np.arange(6)-ds.h05).mean()),mae=float(np.abs(q@np.arange(6)-ds.h05).mean()),judge_mean=float((q@np.arange(6)).mean()),human_mean=float(ds.h05.mean()))
   noise=L.item_losses(ds.p,ds.counts)['rps'];pool['models'][m]={'all_answer':base,'predictors':{},'repeat_sd_mean':float(np.std(qrep@np.arange(6),axis=1,ddof=1).mean()),'mean_excess_rps':float(taskavg(ll['rps']-noise,ds.tasks).mean())}
   mr=pool['models'][m];feat=feature(ds,m,allq,struct,cr);rankerr=ranking_error(q,ds.h05,ds.tasks)
   er=taskavg(rankerr,ds.tasks);base['within_task_pair_error']=stat(er.mean(),er[ix].mean(1))
   for name in FAMILIES:
    if name not in feat:
     mr['predictors'][name]={'verdict':'INCONCLUSIVE','reason':'file-aligned feature unavailable','p_joint':1.};continue
    X=feat[name];pred,masks,aa=nested(X,ll['rps'],ds.tasks,ds.ids);mask=masks[4];sel,sd=metrics(ll,mask,ds.tasks,ix);co,cd=assoc(pred.mean(0),ll['rps'],ds.tasks,ix)
    delta={k:stat(sel[k]['mean']-base[k]['mean'],sd[k]-base_draw[k]) for k in ll}
    pc=bootstrap_p(cd['spearman'],co['spearman']['mean'],.2,'greater');pd=bootstrap_p(sd['rps']-base_draw['rps'],delta['rps']['mean'],0,'less')
    r={'all_answer':{k:base[k] for k in ll},'selected':sel,'difference':delta,'coverage':stat(taskavg(mask,ds.tasks).mean(),taskavg(mask,ds.tasks).mean(0)[ix].mean(1)),'loss_association':co,'ranking_error_association':assoc(pred.mean(0),rankerr,ds.tasks,ix)[0],'p_spearman':pc,'p_selectivity':pd,'p_joint':max(pc,pd),'alpha_counts':{str(a):aa.count(a) for a in sorted(set(aa))},'curves':[],'baselines':{}}
    ep,eb=risk(ll['rps']-noise,one,ds.tasks,ix);sp,sb=risk(ll['rps']-noise,mask,ds.tasks,ix)
    np0,nb0=risk(noise,one,ds.tasks,ix);np1,nb1=risk(noise,mask,ds.tasks,ix)
    r['noise_floor_diagnostic']={'all_excess_rps':stat(ep,eb),'selected_excess_rps':stat(sp,sb),'difference_excess_rps':stat(sp-ep,sb-eb),'difference_empirical_noise_floor':stat(np1-np0,nb1-nb0)}
    if np.isfinite(delta['rps']['mean']):assert abs((sp-ep)+(np1-np0)-delta['rps']['mean'])<1e-12
    for k in bl:
     bs,bds=metrics(bl[k],mask,ds.tasks,ix);ba,bad=metrics(bl[k],one,ds.tasks,ix)
     r['baselines'][k]={'all_answer':ba,'selected':bs,'judge_minus_baseline_selected':{kk:stat(sel[kk]['mean']-bs[kk]['mean'],sd[kk]-bds[kk]) for kk in ll},'judge_minus_baseline_all':{kk:stat(base[kk]['mean']-ba[kk]['mean'],base_draw[kk]-bad[kk]) for kk in ll}}
    for j in range(10):
     mm=masks[j];sc,_=metrics(ll,mm,ds.tasks,ix);r['curves'].append({'nominal_coverage':(j+1)/10,'actual_coverage':float(taskavg(mm,ds.tasks).mean()),**sc})
    rng=np.random.default_rng(880089);gg=groups(ds.tasks);perm=rng.permutation(len(gg));ys=np.zeros(ds.n)
    for a,b in enumerate(perm):ys[gg[a]]=ll['rps'][gg[b]]
    sp,sm,_=nested(X,ys,ds.tasks,ds.ids,repeats=1);r['shuffled_control']={'shuffled_target':assoc(sp.mean(0),ys,ds.tasks,ix)[0],'true_target':assoc(sp.mean(0),ll['rps'],ds.tasks,ix)[0]}
    # Additional pre-outcome diagnostic breaks shared file-position patterns too.
    rng2=np.random.default_rng(880091);perm2=rng2.permutation(len(gg));ys2=np.zeros(ds.n)
    for a,b in enumerate(perm2):ys2[gg[a]]=ll['rps'][rng2.permutation(gg[b])]
    sp2,_,_=nested(X,ys2,ds.tasks,ds.ids,repeats=1)
    r['shuffled_task_and_file_control']={'shuffled_target':assoc(sp2.mean(0),ys2,ds.tasks,ix)[0],'true_target':assoc(sp2.mean(0),ll['rps'],ds.tasks,ix)[0],'seed':880091}
    # Historical native sealed supplement.
    if ds.split is not None and all(len(set(ds.tasks[ds.split==sp]))==nt for sp,nt in [('train',10),('val',5),('test',10)]):
     tr=np.flatnonzero(ds.split=='train');va=np.flatnonzero(ds.split=='val');te=np.flatnonzero(ds.split=='test');choices=[]
     for alpha in [.1,1.,10.]:pv=ridge(X,ll['rps'],tr,va,alpha,ds.tasks);choices.append((taskavg((pv-ll['rps'][va])**2,ds.tasks[va]).mean(),-alpha))
     alpha=-min(choices)[1];pr=ridge(X,ll['rps'],tr,te,alpha,ds.tasks);cut=np.median(ridge(X,ll['rps'],tr,tr,alpha,ds.tasks));ms=(pr<=cut)[None,:];ti=ds.tasks[te];bi=np.random.default_rng(SEED).integers(len(set(ti)),size=(B,len(set(ti))));sl={k:v[te] for k,v in ll.items()};sb,sbd=metrics(sl,np.ones_like(ms),ti,bi);ss,ssd=metrics(sl,ms,ti,bi)
     r['sealed']={'alpha':alpha,'coverage':float(ms.mean()),'all_answer':sb,'selected':ss,'difference':{k:stat(ss[k]['mean']-sb[k]['mean'],ssd[k]-sbd[k]) for k in ll}}
     r['sealed']['baselines']={}
     sealed_q={'CONST':L.const_from(ds.counts[tr],len(te)),'edit_similarity_ce_map':L.M.fit_ce_ordinal(ed[tr],ds.rating_lists(tr))(ed[te])}
     for bn,bqq in sealed_q.items():
      bll=L.item_losses(bqq,ds.counts[te]);bs,bd=metrics(bll,ms,ti,bi)
      r['sealed']['baselines'][bn]={'selected':bs,'judge_minus_baseline':{k:stat(ss[k]['mean']-bs[k]['mean'],ssd[k]-bd[k]) for k in ll}}
    elif ds.split is not None:r['sealed_unavailable_reason']='Complete-five support does not retain all historical 10 train / 5 validation / 10 test tasks; no reduced sealed split substituted.'
    mr['predictors'][name]=r;summary['hypotheses'].append({'pool':ds.name,'model':m,'predictor':name,'p_joint':r['p_joint']})
    np.savez_compressed(out/f'{ds.name}_{m}_{name}.npz',pred=pred,masks=masks,loss_rps=ll['rps'],tasks=ds.tasks,ids=np.array(ds.ids))
    print(ds.name,m,name,'computed',flush=True)
   random=np.random.default_rng(880090).uniform(size=(NREP,ds.n))<.5;oracle=np.zeros((1,ds.n));tm=taskavg(ll['rps'],ds.tasks);keep=np.argsort(tm)[:len(tm)//2]
   for k in keep:oracle[0,groups(ds.tasks)[k]]=1
   mr['controls']={}
   for name,mask in [('random_abstention',random),('per_task_mean_oracle',oracle)]:
    s,d=metrics(ll,mask,ds.tasks,ix);mr['controls'][name]={'selected':s,'coverage':float(taskavg(mask,ds.tasks).mean()),'difference':{k:stat(s[k]['mean']-base[k]['mean'],d[k]-base_draw[k]) for k in ll}}
 # Holm includes unavailable comparisons with p=1, full fixed family size 42.
 hs=sorted(summary['hypotheses'],key=lambda h:h['p_joint']);last=0
 for j,h in enumerate(hs):
  adj=min(1,max(last,(42-j)*h['p_joint']));last=adj;r=summary['pools'][h['pool']]['models'][h['model']]['predictors'][h['predictor']];r['p_holm']=adj
  if not np.isfinite(r['loss_association']['spearman']['mean']) or r['coverage']['mean']==0:r['verdict']='INCONCLUSIVE'
  elif r['loss_association']['spearman']['lo']>.2 and r['difference']['rps']['hi']<0 and adj<=.05:r['verdict']='SUPPORTED'
  elif r['difference']['rps']['lo']>0:r['verdict']='REFUTED'
  else:r['verdict']='NOT SUPPORTED'
 verdicts=[r['verdict'] for p in summary['pools'].values() for m in p['models'].values() for r in m['predictors'].values()]
 summary['verdict']='SUPPORTED' if 'SUPPORTED' in verdicts else 'INCONCLUSIVE' if 'INCONCLUSIVE' in verdicts or len(verdicts)<42 else 'NOT SUPPORTED'
 summary['planned_hypotheses']=[]
 for pool_name,pool in summary['pools'].items():
  for model in models:
   for family in FAMILIES:
    row=pool['models'].get(model,{}).get('predictors',{}).get(family,{})
    summary['planned_hypotheses'].append({'pool':pool_name,'model':model,'predictor':family,'evaluated':'selected' in row,'verdict':row.get('verdict','INCONCLUSIVE'),'p_joint':row.get('p_joint',1.),'p_holm':row.get('p_holm',1.),'reason':row.get('reason',pool['missing'].get(model,''))})
 assert len(summary['planned_hypotheses'])==42
 save(out/'summary.json',summary)
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();main(a.out)
