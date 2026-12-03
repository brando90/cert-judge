"""12-03-2026 exact rerun and independent headline checks; no inference."""
import collections,csv,hashlib,json,os,subprocess,sys
from pathlib import Path
import numpy as np
from evidence87 import E,CJ,stamp,dump,rev,sha

def main():
 names=['analysis.json','selection.json','per_task.csv','pool_audit.json','data_inventory.csv']
 before={n:sha(E/'results'/n) for n in names}
 env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
 for args,name in [(['test87.py'],'verification_tests.log'),(['analyze87.py','--audit'],'verification_pool.log'),(['analyze87.py'],'verification_analysis.log')]:
  with (E/'logs'/name).open('w') as f:
   f.write('12-03-2026 E87 deterministic verification '+stamp()+'\n');f.flush()
   subprocess.run([sys.executable,str(E/'scripts'/args[0]),*args[1:]],stdout=f,stderr=subprocess.STDOUT,env=env,check=True,timeout=3600)
 after={n:sha(E/'results'/n) for n in names};assert before==after,(before,after)
 a=json.loads((E/'results/analysis.json').read_text());rows=list(csv.DictReader((E/'results/per_task.csv').open()))
 checks=0
 for key,table in a['tables'].items():
  pool,frame=key.split('__')
  for arm,r in table.items():
   rr=sorted([x for x in rows if x['pool']==pool and x['frame']==frame and x['arm']==arm],key=lambda x:x['task'])
   cc=sorted([x for x in rows if x['pool']==pool and x['frame']==frame and x['arm']=='CONST'],key=lambda x:x['task'])
   assert [x['task'] for x in rr]==[x['task'] for x in cc]
   for metric in ['rps','ce','tvd']:
    values=np.array([float(x[metric]) for x in rr]);base=np.array([float(x[metric]) for x in cc]);rng=np.random.default_rng(87);idx=rng.integers(0,len(values),(10000,len(values)))
    expected=[values.mean(),*np.quantile(values[idx].mean(1),[.025,.975])]
    assert np.allclose(expected,r[metric],rtol=0,atol=1e-12),(key,arm,metric)
    delta=values-base;expected=[delta.mean(),*np.quantile(delta[idx].mean(1),[.025,.975])]
    assert np.allclose(expected,r['delta'][metric],rtol=0,atol=1e-12),(key,arm,metric,'delta')
    checks+=2
 if a['selection']:
  assert a['selected']==sorted(a['selection'],key=lambda x:(x['rps'],x['ce'],x['model'],x['handling']))[0]
  n=a['selected']['model']+'__'+a['selected']['handling'];d=a['tables']['old__loto25'][n]['delta']
  h1='REFUTED' if d['rps'][1]>0 else 'SUPPORTED' if d['rps'][2]<0 and d['ce'][0]<0 and d['tvd'][0]<0 else 'NOT SUPPORTED'
  assert a['H1']==h1
  g=a['gap'];h2='SUPPORTED' if g['raw'][0]>0 and g['half_gap_test'][2]<0 else 'REFUTED' if g['raw'][0]>0 and g['half_gap_test'][1]>0 else 'NOT SUPPORTED';assert a['H2']==h2
  def vals(pool,frame,arm,metric='rps'):
   return np.array([float(r[metric]) for r in sorted(rows,key=lambda r:r['task']) if r['pool']==pool and r['frame']==frame and r['arm']==arm])
  raw=a['selected']['model']+'__T0';o0=vals('old','loto25',raw);o1=vals('old','loto25',n);n0=vals('native_main','sealed10',raw);n1=vals('native_main','sealed10',n)
  rng=np.random.default_rng(87);oi=rng.integers(0,len(o0),(10000,len(o0)));ni=rng.integers(0,len(n0),(10000,len(n0)))
  rawgap=o0[oi].mean(1)-n0[ni].mean(1);adjustedgap=o1[oi].mean(1)-n1[ni].mean(1)
  for k,v,point in [('raw',rawgap,o0.mean()-n0.mean()),('adjusted',adjustedgap,o1.mean()-n1.mean()),('shrinkage',rawgap-adjustedgap,(o0-o1).mean()-(n0-n1).mean()),('half_gap_test',adjustedgap-.5*rawgap,(o1-.5*o0).mean()-(n1-.5*n0).mean())]:
   assert np.allclose([point,*np.quantile(v,[.025,.975])],g[k],rtol=0,atol=1e-12),k
  for metric in ['rps','ce','tvd']:
   v=vals('old','loto25',n,metric)-vals('old','loto25','STRONG_length_CE',metric)
   assert np.allclose([v.mean(),*np.quantile(v[oi].mean(1),[.025,.975])],a['selected_vs_strong'][metric],rtol=0,atol=1e-12),metric
 dump(E/'results/verification.json',{'date':'12-03-2026','as_of':stamp(),'source_commit':rev(CJ),'exact_rerun_match':True,'output_sha256':after,'independent_score_and_delta_interval_checks':checks,'absolute_tolerance':1e-12,'unit_tests':6,'selection_and_literal_decisions_verified':True,'independent_model_QA':'Not run; deferred until after 12-07-2026 by user','analysis_harness_Lean_or_DT_validation':False,'native_CLI_tool_event_streams':'not retained; no internal execution verification claimed'})
 print('Exact rerun verified;',checks,'independent score/interval checks',flush=True)
if __name__=='__main__':main()
