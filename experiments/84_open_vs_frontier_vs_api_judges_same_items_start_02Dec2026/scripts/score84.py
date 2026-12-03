"""12-02-2026 E84 deterministic paired scoring; no model calls."""
import argparse,csv,hashlib,json,sys,platform
from pathlib import Path
import numpy as np
from scipy.stats import rankdata
from prompts84 import EXP,REPO,TTJ,build_all,check_p69_pairing,items,PACKET
sys.path.insert(0,str(next((REPO/'experiments').glob('72_*'))/'scripts'))
import run_exp72 as E
M=E.M
B=10000;SEED=84
PRIMARY=['Qwen3-8B','Qwen3-14B','Qwen3-32B']
def write(p,d): p.write_text(json.dumps(d,indent=2,allow_nan=True)+'\n')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def losses(p,rl):return M.per_item_losses(p,rl)
def boot(v):
 v=np.array(v);ix=np.random.default_rng(SEED).integers(len(v),size=(B,len(v)));q=np.quantile(v[ix].mean(1),[.025,.975]);return dict(mean=float(v.mean()),lo=float(q[0]),hi=float(q[1]))
def correlations(x,y,t):
 ts=sorted(set(t));groups=[np.where(t==z)[0] for z in ts];assert len(set(map(len,groups)))==1
 ix=np.array(groups)[np.random.default_rng(SEED).integers(len(ts),size=(B,len(ts)))].reshape(B,-1)
 def corr(a,b):
  a=a-a.mean(-1,keepdims=True);b=b-b.mean(-1,keepdims=True);den=np.sqrt((a*a).sum(-1)*(b*b).sum(-1));return np.divide((a*b).sum(-1),den,out=np.full(den.shape,np.nan),where=den>1e-14)
 out={}
 for name,rank in [('spearman',True),('pearson',False)]:
  a=rankdata(x) if rank else x;b=rankdata(y) if rank else y
  point=float(corr(a,b));a=rankdata(x[ix],axis=1) if rank else x[ix];b=rankdata(y[ix],axis=1) if rank else y[ix]
  draws=corr(a,b);finite=draws[np.isfinite(draws)];q=np.quantile(finite,[.025,.975]) if len(finite) else [np.nan,np.nan]
  out[name]=dict(mean=point,lo=float(q[0]),hi=float(q[1]),finite_draws=len(finite))
 return out

def collect(data):
 panel,coverage=E.load_panel_a(data);pb,cb=E.load_panel_b(data,TTJ);panel.update(pb);coverage+=cb
 meta={k:{'harness_model':E.JUDGE_INFO[k],'origin':'cached','family':'P69' if k in E.PANEL_A_JUDGES else 'PH4' if k.startswith('h4_') else 'other','format':'F1' if k in E.PANEL_A_JUDGES else 'F2' if k.startswith('h4_') or k.startswith('H3_') else 'other'} for k in panel}
 # E72's H4 scalar-fit convention is preserved; correlations here consistently use expected score.
 for k,v in panel.items(): v['judge05']=v['probs']@np.arange(6)
 rows={};logs=[];inputs=[]
 for path in sorted((EXP/'results').glob('local_*.jsonl'))+sorted((EXP/'results').glob('api_forecasts.jsonl')):
  inputs.append({'path':str(path.relative_to(REPO)),'sha256':digest(path)})
  for line in path.read_text().splitlines():
   r=json.loads(line);name=r['model'].split('/')[-1]+'__'+r['condition'];logs.append(r)
   if r['status']=='ok' and 'probs' in r:rows.setdefault(name,{})[r['item_id']]=r
   # Prospective sensitivity: normalize finite nonnegative verbalized vectors of any positive sum.
   # Never changes strict F2 coverage or either primary verdict.
   if r['condition']=='PH4_F2' and r.get('text'):
    try:
     text=r['text'].strip()
     if text.startswith('```'):text=text.split('\n',1)[1].rsplit('```',1)[0].strip()
     obj=json.loads(text);sc=obj['final_score_0_5']
     if isinstance(sc,(int,float)) and not isinstance(sc,bool) and int(sc)==sc and 0<=sc<=5:
      one=np.eye(6)[int(sc)];gauss=np.exp(-.5*((np.arange(6)-sc)/.75)**2);gauss/=gauss.sum()
      for suffix,pr in [('F3_onehot',one),('F3_gauss075',gauss)]:
       rows.setdefault(name[:-2]+suffix,{})[r['item_id']]=r|{'probs':pr.tolist(),'score':int(sc)}
     pp=np.array([obj['score_distribution'][str(i)] for i in range(6)],float)
     if np.isfinite(pp).all() and min(pp)>=0 and pp.sum()>0 and isinstance(sc,(int,float)) and not isinstance(sc,bool) and int(sc)==sc and 0<=sc<=5:
      rows.setdefault(name+'_renorm',{})[r['item_id']]=r|{'probs':(pp/pp.sum()).tolist(),'score':int(sc)}
    except (ValueError,KeyError,TypeError):pass
 allnames=sorted(set(r['model'].split('/')[-1]+'__'+r['condition'] for r in logs)|set(rows))
 for name in allnames:
  have=rows.get(name,{});complete=all(i in have for i in data.ids)
  coverage.append({'judge':name,'files_covered':len(have),'files_total':data.n,'complete':complete})
  if not complete:continue
  rr=[have[i] for i in data.ids];p=np.array([r['probs'] for r in rr]);assert p.shape==(100,6) and np.allclose(p.sum(1),1) and np.min(p)>=0
  panel[name]={'probs':p,'judge05':p@np.arange(6),'scalar_fit':p@np.arange(6)/5}
  meta[name]={'harness_model':rr[0]['harness']+', '+rr[0]['model'],'origin':'local' if rr[0]['harness']=='vLLM' else 'API','family':rr[0]['condition'].split('_')[0],'format':rr[0]['condition'].split('_')[1],'full_support':all(r.get('digit_support',6)==6 for r in rr)}
  if name.endswith('_renorm'):meta[name]['format']='F2_renorm_sensitivity'
  if '__PH4_F3_' in name:
   panel[name]['scalar_fit']=np.array([r['score'] for r in rr])/5
   meta[name]['format']=name.split('__PH4_')[1]
 # Cached H4 scalar outputs also support F3, without another model call.
 for name in [k for k in panel if k.startswith('h4_')]:
  scores=panel[name]['scalar_fit']*5;assert np.allclose(scores,np.rint(scores));scores=np.rint(scores).astype(int)
  one=np.eye(6)[scores];gauss=np.exp(-.5*((np.arange(6)[None,:]-scores[:,None])/.75)**2);gauss/=gauss.sum(1,keepdims=True)
  for suffix,pr in [('F3_onehot',one),('F3_gauss075',gauss)]:
   n=name+'__'+suffix;panel[n]={'probs':pr,'judge05':pr@np.arange(6),'scalar_fit':scores/5};meta[n]=meta[name]|{'format':suffix}
 # deterministic negative control; shuffle at item level, not human labels
 rng=np.random.default_rng(SEED);base=panel['h4_codex_astra']['probs'];pr=base[rng.permutation(data.n)]
 panel['shuffled_H4']={'probs':pr,'judge05':pr@np.arange(6),'scalar_fit':pr@np.arange(6)/5};meta['shuffled_H4']={'harness_model':'deterministic CPU, no model call','origin':'control','family':'control','format':'shuffle'}
 return panel,meta,coverage,logs,inputs

def prediction_matrices(panel,data):
 out={'sealed':{},'loto':{}};tr=data.idx('train')
 for frame in out:
  const=np.zeros((data.n,6));folds=[(tr,np.arange(data.n))] if frame=='sealed' else [(np.where(data.t_arr!=t)[0],np.where(data.t_arr==t)[0]) for t in data.all_tasks]
  for train,test in folds:const[test]=M.fit_const([data.rl[i] for i in train])(np.zeros(len(test)))
  out[frame]['CONST']=const
  for name,v in panel.items():
   out[frame][name+'::raw']=v['probs'];mapped=np.zeros_like(v['probs'])
   for train,test in folds:mapped[test]=M.fit_ce_ordinal(v['scalar_fit'][train],[data.rl[i] for i in train])(v['scalar_fit'][test])
   out[frame][name+'::ce_map']=mapped
  out[frame]['ref_gpt41_cemap']=out[frame]['api_gpt_4_1::ce_map']
  out[frame]['length_ratio_baseline']=out[frame]['length_ratio_capped::ce_map']
  print('fitted',frame,len(out[frame]),flush=True)
 return out

def summarize(mat,data,idx):
 L=losses(mat[idx],[data.rl[i] for i in idx]);t=data.t_arr[idx];tasks=sorted(set(t));out={};vectors={}
 for metric in ['rps','ce','tvd']:
  v=np.array([L[metric][t==task].mean() for task in tasks]);out[metric]=boot(v);vectors[metric]=v.tolist()
 x=mat[idx]@np.arange(6);y=data.human05[idx];out.update(correlations(x,y,t));out.update(mae=float(np.abs(x-y).mean()),bias=float((x-y).mean()),judge_mean=float(x.mean()),human_mean=float(y.mean()),items=len(idx),tasks=len(tasks),task_ids=tasks,task_losses=vectors)
 return out

def main():
 a=argparse.ArgumentParser();a.add_argument('--out',default=str(EXP/'results/scored'));args=a.parse_args();outdir=Path(args.out);outdir.mkdir(parents=True,exist_ok=True)
 for pin in json.loads((EXP/'results/frozen_inputs.json').read_text())['files']:
  source=(REPO if pin['root']=='cert-judge' else TTJ)/pin['path'];assert digest(source)==pin['sha256'], str(source)
 hist=next((REPO/'experiments').glob('72_*'))/'results/ratings_item_hist_N_live.csv';data=E.Data(E.items_from_hist(hist),'N316');assert data.n==100 and data.n_ratings==316 and len(data.all_tasks)==25
 panel,meta,coverage,logs,inputs=collect(data);assert all(np.isfinite(v['probs']).all() for v in panel.values())
 mats=prediction_matrices(panel,data)
 # Validation-only selection, fixed before test loss evaluation.
 frontier=[k for k in E.H4_FILES if k in panel];local=[m+'__PH4_F1' for m in PRIMARY if m+'__PH4_F1' in panel]
 paired=[k for k in local if k[:-2]+'F2' in panel]
 def select(names,idx):return min(names,key=lambda k:(float(losses(panel[k]['probs'][idx],[data.rl[i] for i in idx])['rps'].mean()),k)) if names else None
 selection={'frontier':select(frontier,data.idx('val')),'local_F1':select(local,data.idx('val')),'paired_local':select(paired,data.idx('val')),'primary_complete':len(local),'primary_expected':len(PRIMARY),'all_local_F1':local,'paired_local_F1':paired}
 selection['validation_rps']={k:float(losses(panel[k]['probs'][data.idx('val')],[data.rl[i] for i in data.idx('val')])['rps'].mean()) for k in frontier+local}
 write(outdir/'selection.json',selection)
 # Nested raw selection: each held-out task gets selectors trained on other 24 tasks.
 for label,names in [('selected_frontier',frontier),('selected_open_F1',local),('selected_paired_F1',paired)]:
  if not names:continue
  sealed=select(names,data.idx('val'));mats['sealed'][label]=panel[sealed]['probs'];pr=np.zeros((data.n,6));choices={}
  for t in data.all_tasks:
   tr=np.where(data.t_arr!=t)[0];te=np.where(data.t_arr==t)[0];pick=select(names,tr);pr[te]=panel[pick]['probs'][te];choices[t]=pick
  mats['loto'][label]=pr;selection[label+'_loto']=choices
  if label=='selected_paired_F1':
   mats['sealed']['selected_paired_F2']=panel[sealed[:-2]+'F2']['probs'];p2=np.zeros_like(pr)
   for t,pick in choices.items():p2[data.t_arr==t]=panel[pick[:-2]+'F2']['probs'][data.t_arr==t]
   mats['loto']['selected_paired_F2']=p2
 result={'selection':selection,'metadata':meta,'coverage':coverage,'frames':{},'bootstrap':{'draws':B,'seed':SEED,'unit':'task','p_value':'n/a'},'inputs':inputs+[{'path':str(hist.relative_to(REPO)),'sha256':digest(hist)}],'environment':{'python':platform.python_version(),'numpy':np.__version__,'scipy':__import__('scipy').__version__}}
 for frame,methods in mats.items():
  idx=data.idx('test') if frame=='sealed' else np.arange(data.n);stats={}
  for name,p in methods.items():stats[name]=summarize(p,data,idx)
  def diff(a,b):return {k:boot(np.array(stats[a]['task_losses'][k])-np.array(stats[b]['task_losses'][k])) for k in ['rps','ce','tvd']}
  comparisons={}
  for name in stats:
   comparisons[name]={base:diff(name,base) for base in ['CONST','length_ratio_baseline','ref_gpt41_cemap','selected_frontier'] if base in stats}
  formats={}
  for name in panel:
   if name.endswith('__PH4_F1') and name[:-2]+'F2' in panel:formats[name]=diff(name+'::raw',name[:-2]+'F2::raw')
  for name in panel:
   if name.endswith('__PH4_F1') and name[:-2]+'F2_renorm' in panel:formats[name+' [renormalized sensitivity]']=diff(name+'::raw',name[:-2]+'F2_renorm::raw')
  h1=diff('selected_open_F1','selected_frontier') if local else None
  h2=diff('selected_paired_F1','selected_paired_F2') if paired else None
  hi_all=[diff(k+'::raw','selected_frontier')['rps'] for k in local]
  if h1 is None:v1='INCONCLUSIVE'
  elif h1['rps']['hi']<.003:v1='SUPPORTED'
  elif len(local)==len(PRIMARY) and all(v['lo']>.003 for v in hi_all):v1='REFUTED'
  elif all(v['hi']>.003 for v in hi_all):v1='NOT SUPPORTED'
  else:v1='INCONCLUSIVE'
  v2='INCONCLUSIVE' if h2 is None else 'SUPPORTED' if h2['rps']['hi']<0 else 'REFUTED' if h2['rps']['lo']>0 else 'NOT SUPPORTED'
  result['frames'][frame]={'methods':stats,'comparisons':comparisons,'format_differences':formats,'H1':{'verdict':v1,'difference':h1},'H2':{'verdict':v2,'difference':h2}}
  print(frame,'H1',v1,'H2',v2,flush=True)
 # Inference receipts: never interpret missing token counts as zero.
 usage={}
 for r in logs:
  k=r['model'];u=usage.setdefault(k,{'requests':0,'ok':0,'input_tokens':0,'output_tokens':0,'missing_usage_requests':0,'known_api_cost_usd':0.,'budget_charge_usd':0.,'request_seconds_sum':0.})
  u['requests']+=1;u['ok']+=r['status']=='ok';api=r.get('usage',{});it=r.get('input_tokens',api.get('prompt_tokens'));ot=r.get('output_tokens',api.get('completion_tokens'))
  if it is None or ot is None:u['missing_usage_requests']+=1
  else:u['input_tokens']+=it;u['output_tokens']+=ot
  u['known_api_cost_usd']+=r.get('cost_usd') or 0;u['budget_charge_usd']+=r.get('budget_charge_usd',0);u['request_seconds_sum']+=r.get('wall_seconds',r.get('batch_wall_seconds',0)/r.get('batch_size',1))
 diagnostics={}
 from collections import Counter
 for model,condition in sorted(set((r['model'],r['condition']) for r in logs)):
  rr=[r for r in logs if r['model']==model and r['condition']==condition];latest={r['item_id']:r for r in rr};valid=[r for r in latest.values() if r['status']=='ok'];mass=[r['digit_mass'] for r in latest.values() if 'digit_mass' in r]
  block={'requests':len(rr),'unique_items':len(latest),'valid_items':len(valid),'latest_status':dict(Counter(r['status'] for r in latest.values())),'digit_support':dict(Counter(r.get('digit_support') for r in latest.values() if 'digit_support' in r)),'finish_length':sum(r.get('finish_reason')=='length' for r in latest.values())}
  if mass:block['digit_mass']={'min':float(min(mass)),'median':float(np.median(mass)),'max':float(max(mass))}
  if valid:
   pp=np.array([r['probs'] for r in valid]);modes=np.argmax(pp,axis=1);block['modal_class_counts']=dict(Counter(map(int,modes)));block['mean_entropy_nats']=float(-np.sum(pp*np.log(np.maximum(pp,1e-12)),axis=1).mean())
  diagnostics[model+'__'+condition]=block
 result['diagnostics']=diagnostics
 result['usage']=usage;result['historical_probe_reserve_usd']=2.;result['budget_total_usd']=2+sum(u['budget_charge_usd'] for u in usage.values())
 write(outdir/'summary.json',result)
 np.savez_compressed(outdir/'predictions.npz',**{frame+'___'+k:v for frame,d in mats.items() for k,v in d.items()})
 with (outdir/'per_task_losses.csv').open('w') as f:
  w=csv.writer(f);w.writerow(['frame','method','task','rps','ce','tvd'])
  for frame,rr in result['frames'].items():
   for k,s in rr['methods'].items():
    for i,t in enumerate(s['task_ids']):w.writerow([frame,k,t,*[s['task_losses'][m][i] for m in ['rps','ce','tvd']]])
 print('DONE',outdir,flush=True)
if __name__=='__main__':main()
