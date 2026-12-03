#!/usr/bin/env python3
"""12-03-2026 task-clustered, missing-aware certification; deterministic Python."""
import argparse,ast,difflib,hashlib,json,math,re
from pathlib import Path
import numpy as np
from scipy.stats import kendalltau
from power import interval
E=Path(__file__).resolve().parents[1];E90=next(E.parent.glob('90_*'));DRAWS=10000

def rates(rows,ps):
 tasks=sorted(set(r['task'] for r in rows));n=len(rows)
 if not n:return None
 vals=[];known=[]
 for t in tasks:
  rr=[r for r in rows if r['task']==t];vs=[ps.get(r['id']) for r in rr]
  vals.append([sum(v is not None and v>=.5 for v in vs)/len(vs),sum(v is None or v>=.5 for v in vs)/len(vs)])
 vals=np.array(vals);rng=np.random.default_rng(91)
 lo=interval(vals[:,0],DRAWS,rng)[0];hi=interval(vals[:,1],DRAWS,rng)[1]
 seen=[ps[r['id']] for r in rows if ps.get(r['id']) is not None]
 boots=vals[:,0][np.random.default_rng(91).integers(0,len(tasks),(DRAWS,len(tasks)))].mean(axis=1)
 return {'items':n,'tasks':len(tasks),'observed':len(seen),'missing':n-len(seen),'flagged_observed':sum(x>=.5 for x in seen),'rate_bounds':[float(vals[:,0].mean()),float(vals[:,1].mean())],'decision_ci':[lo,hi],'percentile_ci_if_missing_zero':np.quantile(boots,[.025,.975]).tolist()}

def auc_complete(rows,ps):
 tasks=sorted(set(r['task'] for r in rows));n=len(tasks);pos=[];neg=[]
 for t in tasks:
  pos.append(np.array([ps[r['id']] for r in rows if r['task']==t and r['label']==1]));neg.append(np.array([ps[r['id']] for r in rows if r['task']==t and r['label']==0]))
 pc=np.array([len(x) for x in pos]);nc=np.array([len(x) for x in neg])
 if not pc.sum() or not nc.sum():return None
 mat=np.zeros((n,n))
 for i,x in enumerate(pos):
  for j,y in enumerate(neg):mat[i,j]=((x[:,None]>y[None,:])+.5*(x[:,None]==y[None,:])).sum()
 rng=np.random.default_rng(91);w=rng.multinomial(n,np.full(n,1/n),size=DRAWS);den=(w@pc)*(w@nc)
 boot=np.einsum('bi,ij,bj->b',w,mat,w,optimize=True)/np.maximum(den,1);boot=boot[den>0]
 return {'value':float(mat.sum()/(pc.sum()*nc.sum())),'ci':np.quantile(boot,[.025,.975]).tolist(),'positive':int(pc.sum()),'negative':int(nc.sum()),'tasks':n}

def auc(rows,ps):
 observed=[r for r in rows if ps.get(r['id']) is not None];obs=auc_complete(observed,ps)
 pessim={r['id']:ps.get(r['id']) if ps.get(r['id']) is not None else (0 if r['label'] else 1) for r in rows}
 optim={r['id']:ps.get(r['id']) if ps.get(r['id']) is not None else (1 if r['label'] else 0) for r in rows}
 low=auc_complete(rows,pessim);high=auc_complete(rows,optim)
 if low is None:return {'observed':obs,'decision_ci':[0,1]}
 return {'observed':obs,'decision_ci':[low['ci'][0],high['ci'][1]],'value_bounds':[low['value'],high['value']]}

def proper(rows,ps,base):
 vals=[];seen=[];bounds={'brier':[[],[]],'cross_entropy':[[],[]]}
 for task in sorted(set(r['task'] for r in rows)):
  rr=[r for r in rows if r['task']==task];known=[r for r in rr if ps.get(r['id']) is not None];acc=[]
  for r in known:
   p=np.clip(ps[r['id']],1e-6,1-1e-6);y=r['label'];b=(ps[r['id']]-y)**2;ce=-y*np.log(p)-(1-y)*np.log(1-p)
   b0=(base-y)**2;ce0=-y*np.log(base)-(1-y)*np.log(1-base);acc.append([b,ce,b-b0,ce-ce0]);seen.append(r['id'])
  if acc:vals.append(np.mean(acc,axis=0))
  missing=len(rr)-len(known)
  for j,name,maxv in [(0,'brier',1),(1,'cross_entropy',-np.log(1e-6))]:
   total=sum(x[j] for x in acc);bounds[name][0].append(total/len(rr));bounds[name][1].append((total+missing*maxv)/len(rr))
 if not vals:return {'observed':0,'missing':len(rows),'metrics':None}
 vals=np.array(vals);rng=np.random.default_rng(91);bs=vals[rng.integers(0,len(vals),(DRAWS,len(vals)))].mean(axis=1)
 return {'observed':len(seen),'missing':len(rows)-len(seen),'observed_tasks':len(vals),'constant_prevalence':base,'metrics':{name:{'value':float(vals[:,i].mean()),'ci':np.quantile(bs[:,i],[.025,.975]).tolist()} for i,name in enumerate(['brier','cross_entropy','delta_brier','delta_cross_entropy'])},'full_denominator_loss_bounds':{k:[float(np.mean(x)) for x in v] for k,v in bounds.items()}}

def evaluate(rows,ps,base):
 controls=[r for r in rows if r['label']==0];false={fam:rates([r for r in controls if r['family']==fam],ps) for fam in ['C0','C1','EQUIVALENT']};false={k:v for k,v in false.items() if v}
 families={}
 for family in ['D1','D2','D3','D4','D5','D6','D7','D8']:
  rr=[r for r in rows if r['family']==family];rate=rates(rr,ps)
  if rate is None:families[family]={'build_status':'NOT_BUILT','verdict':'INCONCLUSIVE','items':0};continue
  av=auc(rr+controls,ps);levels={str(k):rates([r for r in rr if r['level']==k],ps) for k in sorted(set(r['level'] for r in rr))}
  enough=rate['tasks']>=15
  fails=rate['decision_ci'][1]<.7 or av['decision_ci'][1]<.7 or any(v['decision_ci'][0]>.15 for v in false.values())
  good=rate['decision_ci'][0]>=.7 and av['decision_ci'][0]>=.7 and all(v['decision_ci'][1]<=.15 for v in false.values())
  if family in ['D3','D4']:
   fails=fails or any(v['tasks']>=15 and v['decision_ci'][1]<.7 for v in levels.values())
   good=good and all(str(k) in levels and levels[str(k)]['tasks']>=15 and levels[str(k)]['decision_ci'][0]>=.7 for k in [1,2,3])
  complete=all(ps.get(r['id']) is not None for r in rr+controls)
  full_controls=sum(r['family']=='C1' for r in controls)>=100
  verdict=('NOT CERTIFIED' if fails else ('CERTIFIED' if good and complete and full_controls else 'INCONCLUSIVE')) if enough else 'INCONCLUSIVE'
  families[family]={'build_status':'BUILT' if enough else 'NOT_BUILT','verdict':verdict,'rate':rate,'auc':av,'levels':levels}
 overall='NOT CERTIFIED' if any(f['verdict']=='NOT CERTIFIED' for f in families.values()) else 'INCONCLUSIVE'
 if all(f['verdict']=='CERTIFIED' for f in families.values()):
  ladder_ok=all(str(k) in families[f]['levels'] and families[f]['levels'][str(k)]['tasks']>=15 and families[f]['levels'][str(k)]['decision_ci'][0]>=.7 for f in ['D3','D4'] for k in [1,2,3])
  if ladder_ok and all(ps.get(r['id']) is not None for r in rows):overall='CERTIFIED'
 ladders={}
 for fam in ['D3','D4']:
  stat=[]
  for t in sorted(set(r['task'] for r in rows)):
   rr=sorted([r for r in rows if r['task']==t and r['family'] in ['C0',fam]],key=lambda r:r['level']);levels=[r['level'] for r in rr]
   if levels!=[0,1,2,3] or any(ps.get(r['id']) is None for r in rr):continue
   v=[ps[r['id']] for r in rr];tau=kendalltau(levels,v).statistic
   stat.append({'task':t,'probabilities':v,'adjacent_gaps':[v[i+1]-v[i] for i in range(3)],'weak_monotone':all(v[i]<=v[i+1] for i in range(3)),'strict_monotone':all(v[i]<v[i+1] for i in range(3)),'kendall_tau':None if not np.isfinite(tau) else float(tau)})
  ladders[fam]=stat
 return {'verdict':overall,'declared_admitted_items':len(rows),'observed':sum(ps.get(r['id']) is not None for r in rows),'false_alarms':false,'families':families,'proper_scores':proper(rows,ps,base),'ladders':ladders}

def baselines(rows,base):
 out={k:{} for k in ['always_correct','always_defective','constant_prevalence','short_spec','shallow_nesting','few_theorems_per_function','spec_ast_depth','gold_edit_distance','rewritten_gold_edit_distance']}
 parsed_features=json.loads((E/'results/features.json').read_text())['items']
 ast_values=[v['depth'] for v in parsed_features.values() if v['depth'] is not None]
 amin,amax=(min(ast_values),max(ast_values)) if ast_values else (0,1)
 features=[]
 for r in rows:
  text=(E90/r['path']).read_text();py=(E90/r['python_path']).read_text();nfun=max(1,sum(isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) for n in ast.walk(ast.parse(py))));depth=0;peak=0
  f=parsed_features[r['id']];assert f['candidate_sha256']==r['sha256']
  spec=f['spec_text']
  out['spec_ast_depth'][r['id']]=None if f['depth'] is None else 1-(f['depth']-amin)/max(amax-amin,1)
  for c in spec:
   if c in '([{':depth+=1;peak=max(peak,depth)
   elif c in ')]}':depth=max(0,depth-1)
  gold=(E90/'items'/r['task']/'C0_0.lean').read_text();rew=(E90/'items'/r['task']/'C1_3.lean').read_text()
  features.append([len(spec),peak,len(re.findall(r'(?m)^(?:theorem|lemma)\b',text))/nfun]);id=r['id']
  for k,p in [('always_correct',0),('always_defective',1),('constant_prevalence',base)]:out[k][id]=p
  out['gold_edit_distance'][id]=1-difflib.SequenceMatcher(None,gold.split(),text.split(),autojunk=False).ratio()
  out['rewritten_gold_edit_distance'][id]=1-difflib.SequenceMatcher(None,rew.split(),text.split(),autojunk=False).ratio()
 x=np.array(features);lo=x.min(axis=0);hi=x.max(axis=0);z=1-(x-lo)/np.maximum(hi-lo,1)
 for i,r in enumerate(rows):
  for j,k in enumerate(['short_spec','shallow_nesting','few_theorems_per_function']):out[k][r['id']]=float(z[i,j])
 return out

def main():
 a=argparse.ArgumentParser();a.add_argument('--output',default='results/analysis.json');a.add_argument('--skip-baselines',action='store_true');args=a.parse_args()
 bank=json.loads((E90/'results/defect_manifest.json').read_text());rows=[r for r in bank['items'] if r['admitted']];item_prevalence=float(np.mean([r['label'] for r in rows]));base=float(np.mean([np.mean([r['label'] for r in rows if r['task']==t]) for t in sorted(set(r['task'] for r in rows))]));scores={(m,mode):{} for m in ['astra','opus','carbon','opus_cc','opus_cc_su'] for mode in ['M2','M1']};attempts={}
 for p in sorted((E/'forecasts').glob('*.json')):
  r=json.loads(p.read_text());key=(r['model_key'],r['mode']);attempts.setdefault('|'.join(key),[]).append({'id':r['id'],'attempts':len(r['attempts']),'status':r['status']})
  if r['status']=='ok':scores[key][r['id']]=r['parsed']['p_defective']
 result={'date':'12-03-2026','bootstrap_draws':DRAWS,'seed':91,'resampling_unit':'task','p_value':'n/a; preregistered CI screening','prevalence':base,'item_prevalence':item_prevalence,'constant_weighting':'equal task weights, matching proper-score estimand','bank_sha256':hashlib.sha256((E90/'results/defect_manifest.json').read_bytes()).hexdigest(),'judges':{},'baselines':{},'attempts':attempts}
 for (model,mode),ps in scores.items():result['judges'][model+'|'+mode]=evaluate(rows,ps,base)
 if not args.skip_baselines:
  for k,ps in baselines(rows,base).items():result['baselines'][k]=evaluate(rows,ps,base)
 out=E/args.output;out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
 print({k:(v['verdict'],v['observed']) for k,v in result['judges'].items()})
if __name__=='__main__':main()
