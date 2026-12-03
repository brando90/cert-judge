"""12-02-2026: complete ranking diagnostics; no selection or verdict changes."""
import csv,json
from pathlib import Path
import numpy as np
import e82lib as L
import run_e82 as R
E=L.EXP; res=E/'results'; result=json.loads((res/'e82_results.json').read_text())
R._init();d=R.G['d']; D25=L.boot_draws(25); D10=L.boot_draws(10);te=d.items_of(d.test_tasks)
cache={}
for p in (res/'fold_predictions').glob('*.npz'):
 with np.load(p) as z:cache[str(z['name'])]={k:z[k].copy() for k in ['F','inner','sealed_crit','sealed_F']}
strong=cache[R.STRONG_TESTS]; lt=R.task_losses_cv(strong['F'],d)
rows=[];diag={}
for rank,row in enumerate(result['ranked'],1):
 n=row['name'];f=cache[n];ev=R.ev_avg(f['F']); corr=L.corr_boot(ev,d.human05,d.tasks,d.all_tasks,D25)
 diff=L.diff_block(R.task_losses_cv(f['F'],d),lt,D25)
 entry={'rank':rank,'candidate':n,'rps':row['rps'],'ce':row['ce'],'tvd':row['tvd']}
 for m in ['rps','ce','tvd']:
  for k in ['lo','hi']:entry[m+'_'+k]=row['absolute_ci'][m][k]
  for k in ['mean','lo','hi']:entry['delta_'+m+'_vs_tests_'+k]=diff[m][k]
 for m in ['spearman','pearson']:
  for k in ['point','lo','hi']:entry[m+'_'+k]=corr[m][k]
 entry.update({'mean_forecast_05':float(ev.mean()),'mean_human_05':float(d.human05.mean()),'bias_05':float((ev-d.human05).mean()),'mae_05':float(np.abs(ev-d.human05).mean()),'leak_risk':row['leak_risk'],'maxT_delta_rps_lo':row['sim_lo_primary'],'maxT_delta_rps_hi':row['sim_hi_primary'],'holm_p':row['p_holm_primary']})
 rows.append(entry)
for pool in ['primary','no_h4','leak_risk','ce_map_only','judge_free_STRONG_HEUR']:
 names=[c['name'] for c in L.load_candidates() if (not c['leak_risk'] if pool!='leak_risk' else True) and (not c['has_h4'] if pool=='no_h4' else True) and (c['name'].endswith('|ce_map') if pool=='ce_map_only' else True) and (c['judge_free'] if pool=='judge_free_STRONG_HEUR' else True)]
 F,counts,_=R.select(cache,names); ev=R.ev_avg(F)
 per_repeat=[float(L.losses(f,d.C)['rps'].mean()) for f in F]
 diag[pool]={'mean_forecast_05':float(ev.mean()),'mean_human_05':float(d.human05.mean()),'bias_05':float((ev-d.human05).mean()),'mae_05':float(np.abs(ev-d.human05).mean()),'rps_by_repeat':per_repeat,'rps_repeat_sd':float(np.std(per_repeat,ddof=1))}
with (res/'ranked_candidates_full.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
(res/'selection_diagnostics.json').write_text(json.dumps({'date':'12-02-2026','diagnostics':diag},indent=2)+'\n')
print('Wrote 139 ranked candidates with task intervals, test-baseline contrasts, secondary correlations, mean bias and absolute error; selection repeat variability saved.')
