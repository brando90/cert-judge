"""12-03-2026 E85 deterministic CPU analysis. Frozen forecasts required; no network."""
import argparse,csv,hashlib,json,sys,os,itertools
from pathlib import Path
from types import SimpleNamespace
import numpy as np
E=Path(__file__).resolve().parents[1];CJ=E.parents[1];TTJ=CJ.parent/'trustworthy-theorem-judges'
sys.path.insert(0,str(next((CJ/'experiments').glob('80_*'))/'scripts'))
import run_exp80 as A
M=A.M; C=A.C
A.SEED_C1,A.SEED_C2,A.SEED_C3,A.SEED_C4=851,852,853,854
A.B_CORR,A.SEED_CORR=2000,850
B=10000
REFS=json.loads((E/'REFERENCE_SELECTION.json').read_text())['primary_references']
assert len(REFS)==3 and len(set(REFS))==3
METRICS=['rps','ce','tvd']
def dump(p,d):p.write_text(json.dumps(A.jsonable(d),indent=2,allow_nan=False)+'\n')
def native(snap):
 items=A.E72.items_from_hist(A.HIST[snap]);return A.E72.Data(items,snap)
def old():
 p=next((TTJ/'experiments').glob('28_*'))/'data_11-26-2026/human_ratings_old_11-26-2026.csv'
 rows=sorted(csv.DictReader(p.open()),key=lambda r:r['item'])
 return SimpleNamespace(ids=[r['item'] for r in rows],tasks=[r['task'] for r in rows],rl=[[int(x) for x in r['ratings_sorted_0to5_rater_identity_removed'].split()] for r in rows],n=len(rows),all_tasks=sorted({r['task'] for r in rows}))
def verify_freeze():
 receipt=json.loads((E/'FORECAST_PUSHED.json').read_text());assert receipt['pushed'] is True
 assert hashlib.sha256((E/'FORECAST_FREEZE.json').read_bytes()).hexdigest()==receipt['freeze_sha256']
 freeze=json.loads((E/'FORECAST_FREEZE.json').read_text())
 for p,h in freeze['files'].items():assert hashlib.sha256((E/p).read_bytes()).hexdigest()==h,p
 for p,h in freeze['external'].items():assert hashlib.sha256((CJ.parent/p).read_bytes()).hexdigest()==h,p
 for p,h in json.loads((E/'input_pins.json').read_text()).items():assert hashlib.sha256((CJ.parent/p).read_bytes()).hexdigest()==h,p
 return freeze

def load_q(data):
 got={r:{} for r in REFS};coverage={}
 for p in sorted((E/'forecasts').glob('*.json')):
  r=json.loads(p.read_text())
  if r.get('status')=='ok' and r['ref'] in got:got[r['ref']][(r['id'],r['seed'])]=r['parsed']['probs']
 F={}
 for ref in REFS:
  coverage[ref]=sum((i,s) in got[ref] for i in data.ids for s in [8500,8501])
  if coverage[ref]!=2*data.n:continue
  qs=[]
  for seed in [8500,8501]:
   q=np.asarray([got[ref][(i,seed)] for i in data.ids]);assert q.shape==(data.n,6) and np.isfinite(q).all() and np.allclose(q.sum(1),1)
   F[f'{ref}:variant{seed}']=q;qs.append(q)
  F[f'{ref}:raw']=np.mean(qs,axis=0)
 return F,coverage

def historical(data):
 E28=next((TTJ/'experiments').glob('28_*'));F={}
 for label,file in [('HIST:Astra','h4_codex_astra_11-26-2026.jsonl'),('HIST:Opus','h4_agy_opus_11-26-2026.jsonl'),('HIST:Argon','h4_agy_argon_11-26-2026.jsonl')]:
  got={}
  for r in map(json.loads,(E28/'results'/file).read_text().splitlines()):
   if r.get('status')=='ok' and r.get('parsed',{}).get('probs') is not None:got[r['id']]=r['parsed']['probs']
  if all(i in got for i in data.ids):F[label+':raw']=np.asarray([got[i] for i in data.ids])
 return F

def simple(data,is_old=False):
 import difflib
 if is_old:
  a={r['id']:r for r in map(json.loads,(E/'old_artifacts.jsonl').read_text().splitlines())}
  return np.asarray([difflib.SequenceMatcher(None,a[i]['ref_text'],a[i]['cand_text']).ratio() for i in data.ids])
 packet=TTJ/A.E72.PACKET_DIR_TTJ
 return np.asarray([difflib.SequenceMatcher(None,(packet/it['task']/'gold_lean/reference.lean').read_text(errors='replace'),(packet/it['candidate_file']).read_text(errors='replace')).ratio() for it in data.items])

def predict(data,loto=False,is_old=False):
 F,coverage=load_q(data);F.update(historical(data));sc={k.replace(':raw',':ce_map'):v@np.arange(6)/5 for k,v in F.items() if k.endswith(':raw')};sc['SIMPLE:seqmatcher']=simple(data,is_old)
 pred={**F,**{k:np.zeros((data.n,6)) for k in sc},'CONST':np.zeros((data.n,6))};fits=[]
 tasks=np.asarray(data.tasks)
 folds=[(np.where(tasks!=t)[0],np.where(tasks==t)[0],t) for t in sorted(set(data.tasks))] if loto else [(data.idx('train'),np.arange(data.n),'E69C_train')]
 for tr,te,fold in folds:
  rl=[data.rl[i] for i in tr];pred['CONST'][te]=M.fit_const(rl)(np.zeros(len(te)))
  for k,v in sc.items():pred[k][te]=M.fit_ce_ordinal(v[tr],rl)(v[te])
  fits.append({'fold':fold,'train_tasks':sorted(set(tasks[tr])),'prediction_tasks':sorted(set(tasks[te]))})
 if loto:assert all(f['fold'] not in f['train_tasks'] for f in fits)
 else:assert set(fits[0]['train_tasks'])==set(C.TRAIN) and not set(C.TRAIN)&set(C.TEST)
 return pred,coverage,fits

def boot_samples(v,S,seed=85):
 rng=np.random.default_rng(seed)
 if all(t.startswith(('native_main::','old::')) for t in S.tasks):
  blocks=[]
  for pool in ['native_main','old']:
   ii=np.asarray([i for i,t in enumerate(S.tasks) if t.startswith(pool+'::')]);blocks.append(ii[rng.integers(0,len(ii),(B,len(ii)))])
  ix=np.concatenate(blocks,axis=1)
 else:ix=rng.integers(0,S.T,(B,S.T))
 return v[ix].mean(1)
def interval(v,S):
 bs=boot_samples(v,S);lo,hi=np.percentile(bs,[2.5,97.5]);p=min(1.,2*min((1+sum(bs>=0))/(B+1),(1+sum(bs<=0))/(B+1)))
 return {'mean':float(v.mean()),'lo':float(lo),'hi':float(hi),'bootstrap_tail_p':float(p)}
def correlations(x,y,S):
 if not all(t.startswith(('native_main::','old::')) for t in S.tasks):
  return A.corr_cols(x,y,[S.tasks[t] for t in S.tix])
 rng=np.random.default_rng(850);blocks=[]
 for pool in ['native_main','old']:
  ii=np.asarray([i for i,t in enumerate(S.tasks) if t.startswith(pool+'::')]);blocks.append(ii[rng.integers(0,len(ii),(2000,len(ii)))])
 ti=np.concatenate(blocks,axis=1);indices=[np.concatenate([np.where(S.tix==t)[0] for t in row]) for row in ti];out={}
 for kind,fn in [('spearman',M.spearman_corr),('pearson',M.pearson_corr)]:
  bs=np.asarray([fn(x[ix],y[ix]) for ix in indices],dtype=float);finite=bs[np.isfinite(bs)];point=fn(x,y)
  out[kind]={'point':point,'lo':float(np.percentile(finite,2.5)) if len(finite) else None,'hi':float(np.percentile(finite,97.5)) if len(finite) else None,'finite_draws':len(finite),'draws':2000}
 return out

def report(F,Fc,S,controls=None):
 ls=A.per_task(F,S);lc=A.per_task(Fc,S);o={};obs={}
 for m in METRICS:
  o[m]=interval(ls[m],S);o['d'+m]=interval(ls[m]-lc[m],S);obs[m]=o['d'+m]['mean']
 o['per_task']={m:dict(zip(S.tasks,ls[m].tolist())) for m in METRICS};o['per_task_delta']={m:dict(zip(S.tasks,(ls[m]-lc[m]).tolist())) for m in METRICS}
 o.update(correlations(F@np.arange(6),S.human05,S));o.update(mean_judge=float((F@np.arange(6)).mean()),mean_human=float(S.human05.mean()),bias=float(((F@np.arange(6))-S.human05).mean()),mae=float(np.abs((F@np.arange(6))-S.human05).mean()))
 if controls is not None:
  draws={};o['controls']=A.control_block(F,Fc,S,controls,obs,draws_out=draws)
  return o,draws
 return o,{}

def decide(r,adj=None):
 if r is None:return 'INCONCLUSIVE'
 d=r['drps'];c=r['controls'];p=adj or {m:r['d'+m]['bootstrap_tail_p'] for m in METRICS}|{'C1':c['C1_within_task_label_shuffle']['rps']['p_one_sided'],'C3':c['C3_permuted_rater']['rps']['p_one_sided']}
 if d['lo']>0:return 'REFUTED' if adj is None or p['rps']<=.05 else 'INCONCLUSIVE'
 if d['hi']>=0:return 'INCONCLUSIVE'
 if adj is not None and p['rps']>.05:return 'INCONCLUSIVE'
 ok=all(r['d'+m]['mean']<0 for m in ['ce','tvd']) and all(c[n]['rps']['obs_below_p05'] and p[k]<=.05 for n,k in [('C1_within_task_label_shuffle','C1'),('C3_permuted_rater','C3')])
 return 'SUPPORTED' if ok else 'NOT SUPPORTED'

def decisions(block):
 ps={m:{ref:block.get(ref+':ce_map',{}).get('d'+m,{}).get('bootstrap_tail_p',1.) for ref in REFS} for m in METRICS}
 for short,long in [('C1','C1_within_task_label_shuffle'),('C3','C3_permuted_rater')]:
  ps[short]={ref:block.get(ref+':ce_map',{}).get('controls',{}).get(long,{}).get('rps',{}).get('p_one_sided',1.) for ref in REFS}
 adjusted={k:A.holm(v) for k,v in ps.items()};out={}
 for ref in REFS:
  r=block.get(ref+':ce_map');adj={k:v[ref] for k,v in adjusted.items()};out[ref]={'uncorrected':decide(r),'holm_corrected':decide(r,adj),'available':r is not None,'p_raw':{k:v[ref] for k,v in ps.items()},'p_holm':adj}
  if r:
   out[ref]['metrics']={m:{'uncorrected':'SUPPORTED' if r['d'+m]['hi']<0 else 'REFUTED' if r['d'+m]['lo']>0 else 'INCONCLUSIVE','holm_corrected':('SUPPORTED' if r['d'+m]['hi']<0 else 'REFUTED') if (r['d'+m]['hi']<0 or r['d'+m]['lo']>0) and adj[m]<=.05 else 'INCONCLUSIVE'} for m in METRICS}
 return out

def frame(name,data,pred,idx,outdir):
 S=A.Scored(data,idx);N=A.Nulls(S);P={k:v[S.idx] for k,v in pred.items()};P.update(A.oracles(S));P['ORACLE:per_file_empirical']=S.P.copy();P['NOISE:Dirichlet']=N.dir[0]
 block={};outdir.mkdir(exist_ok=True,parents=True)
 for k,F in P.items():
  controls=N if k in [r+':ce_map' for r in REFS] else None
  block[k],draws=report(F,P['CONST'],S,controls)
  if draws:np.savez_compressed(outdir/(name+'_'+k.replace(':','_')+'_nulls.npz'),**draws)
 result={'n_files':S.n,'n_tasks':S.T,'n_ratings':int(S.ncount.sum()),'tasks':S.tasks,'methods':block,'decisions':decisions(block)}
 result['frontier_minus_simple']={k:report(P[k],P['SIMPLE:seqmatcher'],S)[0] for k in P if k in [r+':ce_map' for r in REFS] or k=='SELECTED:validation'}
 # Informative C1 support: differing histograms within a task, not independent new ratings.
 result['heterogeneous_tasks']=sum(len({tuple(x) for x in S.P[S.tix==t]})>1 for t in range(S.T))
 dump(outdir/(name+'.json'),result);print(name,'complete',result['decisions'],flush=True);return result

def save_predictions(data,pred,name,outdir):
 outdir.mkdir(exist_ok=True,parents=True);path=outdir/('predictions_'+name+'.jsonl')
 rows=[{'date':'12-03-2026','id':data.ids[i],'task':data.tasks[i],'forecasts':{k:v[i].tolist() for k,v in pred.items()}} for i in range(data.n)]
 path.write_text(''.join(json.dumps(r,sort_keys=True,allow_nan=False)+'\n' for r in rows))
 return {'file':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'written_before_frame_scoring':True}

def run(outdir):
 freeze=verify_freeze();assert max(A.self_test().values())<1e-12
 out={'date':'12-03-2026','primary_references':REFS,'freeze':freeze,'settings':{'bootstrap_draws':B,'seed':85,'permutations':10000,'seeds':[851,852,853,854]},'frames':{},'coverage':{},'fits':{},'selection':{},'prediction_files':{}}
 for snap in ['N_live','N251']:
  d=native(snap);P,cov,fits=predict(d);out['coverage'][snap]=cov;out['fits'][snap]=fits
  va=A.Scored(d,d.idx('val'));cand=[r+':ce_map' for r in REFS if r+':ce_map' in P]
  scores={k:{m:float(A.per_task(P[k][va.idx],va)[m].mean()) for m in ['rps','ce']} for k in cand}
  if cand:
   chosen=min(cand,key=lambda k:(scores[k]['rps'],scores[k]['ce'],k));P['SELECTED:validation']=P[chosen];out['selection'][snap]={'selected':chosen,'validation_scores':scores}
  outdir.mkdir(exist_ok=True,parents=True);dump(outdir/('validation_selection_'+snap+'.json'),out['selection'].get(snap,{'selected':None}))
  out['prediction_files']['sealed_'+snap]=save_predictions(d,P,'sealed_'+snap,outdir)
  out['frames']['sealed_'+snap]=frame('sealed_'+snap,d,P,d.idx('test'),outdir)
 dn=native('N_live');do=old();pn,cn,fn=predict(dn,True);po,co,fo=predict(do,True,True)
 out['coverage']['old']=co;out['fits']['native_loto']=fn;out['fits']['old_loto']=fo
 out['prediction_files']['native_loto']=save_predictions(dn,pn,'native_loto',outdir);out['prediction_files']['old_loto']=save_predictions(do,po,'old_loto',outdir)
 out['frames']['native_loto']=frame('native_loto',dn,pn,np.arange(dn.n),outdir)
 out['frames']['old_loto']=frame('old_loto',do,po,np.arange(do.n),outdir)
 dp=SimpleNamespace(ids=['native_main::'+i for i in dn.ids]+['old::'+i for i in do.ids],tasks=['native_main::'+t for t in dn.tasks]+['old::'+t for t in do.tasks],rl=dn.rl+do.rl,n=dn.n+do.n)
 pp={k:np.concatenate([pn[k],po[k]]) for k in pn if k in po}
 out['prediction_files']['pooled_loto']=save_predictions(dp,pp,'pooled_loto',outdir)
 out['frames']['pooled_loto']=frame('pooled_loto',dp,pp,np.arange(dp.n),outdir)
 dump(outdir/'analysis.json',out)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--run',action='store_true');a.add_argument('--out',default='results');z=a.parse_args();assert z.run;run(E/z.out)
