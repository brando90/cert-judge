"""12-02-2026: render Exp 82 tables directly from machine-readable results."""
from pathlib import Path
import json
import math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
EXP=Path(__file__).resolve().parents[1]
def fmt(x):
 return f"{x['mean']:.5f} [{x['lo']:.5f}, {x['hi']:.5f}]"
def cor(x,k):
 c=x.get('corr',{}).get(k,{})
 return f"{c['point']:.3f} [{c['lo']:.3f}, {c['hi']:.3f}]" if c and math.isfinite(c['point']) else 'undefined'
def esc(s):return s.replace('|',r'\|')
def write(r):
 lines=['# Experiment 82: proxy search with nested task selection — '+r['date'].split()[0], '', 'As of '+r['date']+'.', '', '**'+r['decision']['verdict']+'** under the frozen PREREG decision rule. Failed clauses: '+(', '.join(r['decision']['failed_clauses']) or 'none')+'. F1 holds: '+str(r['decision']['F1'])+'.', '',
 'This tests forecasts of human ratings, not semantic correctness of Lean specifications. A useful forecast does not certify that the certified-property index is correct.', '',
 '## Primary comparisons', '', 'Ranked probability score (RPS), cross-entropy (CE, natural-log units), and total variation distance (TVD) are lower-is-better. RPS is the normalized individual-rating score used in Exp 68, including empirical rater disagreement. TVD is a distribution distance, not a strictly proper scoring rule. Every interval below resamples tasks, not files or raters: 10,000 draws, seed 82. Decision intervals are unadjusted paired intervals for the nested procedure; p-val=n/a (registered interval rule).', '',
 '| Clause | Comparison | RPS difference [95% interval] | CE difference [95% interval] | TVD difference [95% interval] | Pass |', '|---|---|---|---|---|---|']
 for k,label in [('N1','Nested selected − CONST'),('N2','Nested selected − STRONG_TESTS'),('S1','Sealed selected − CONST'),('S2','Sealed selected − STRONG_TESTS')]:
  lines.append('| '+k+' | '+label+' | '+' | '.join(fmt(r[k][m]) for m in ['rps','ce','tvd'])+' | '+str(r['decision'][k])+' |')
 for key,title in [('headline_cv','Nested cross-validation: 25 tasks, 100 files'),('headline_sealed','Historical sealed split: 10 test tasks, 40 files')]:
  lines+=['','## '+title,'','| Procedure | RPS [95% interval] | CE [95% interval] | TVD [95% interval] | Spearman (secondary) | Pearson (secondary) |','|---|---|---|---|---|---|']
  for name,x in r[key].items():
   lines+=['| '+esc(name)+' | '+' | '.join(fmt(x['absolute_ci'][m]) for m in ['rps','ce','tvd'])+' | '+cor(x,'spearman')+' | '+cor(x,'pearson')+' |']
 lines+=['','## Selection and multiplicity','',f"Tried {r['n_candidates_total']} proxy/calibration candidates: {r['n_primary']} primary and {r['n_candidates_total']-r['n_primary']} additional leak-risk candidates. Baselines CONST and UNIFORM are separate references. Max-|t| simultaneous 95% intervals correct the fixed-candidate ranking across all {r['n_primary']} primary candidates; critical value {r['decision']['max_t_q_primary']:.5f}. Holm-adjusted one-sided centered-bootstrap p-values are also in the full ranking. Candidate/calibration selection is repeated within training tasks for every outer fold.", '',
 'Sealed chosen candidate: `'+r['sealed']['primary']['chosen']+'`, selected exclusively using the 15 non-test tasks. Its test rank is '+str(r['sealed_rank_of_chosen'])+' of '+str(r['sealed_n_ranked'])+' (includes leak-risk rows).', '',
 'Nested selection counts: `'+json.dumps(r['nested']['primary']['pick_counts'],sort_keys=True)+'`.', '',
 'Nested RPS selection regret versus best fixed candidate in hindsight (`'+r['regret_vs_best_fixed_hindsight']['best_fixed']+'`): '+fmt(r['regret_vs_best_fixed_hindsight'])+'. Sealed RPS regret versus best primary candidate in hindsight (`'+r['sealed_best_primary']+'`): '+fmt(r['sealed_regret'])+'. Hindsight winners are held fixed for these intervals; intervals do not correct winner selection.', '',
 '## Certified-property index as selector','',
 'H2 holds: **'+str(r['H2']['H2_holds'])+'**. Its language-model-only pick is `'+r['H2']['cert_pick']['candidate']+'`; RPS difference versus CONST '+fmt(r['H2']['vs_const']['rps'])+', versus nested selection '+fmt(r['H2']['vs_P*']['rps'])+'. Registered noninferiority margin: 0.003 RPS.', '',
 'F2 holds: **'+str(r['H2']['F2_holds'])+'**. With deterministic controls allowed, the index picks `'+r['H2']['cert_pick_with_controls']['candidate']+'`; RPS difference versus CONST '+fmt(r['H2']['F2_vs_const']['rps'])+'. These index values are inherited judge-family proxies from Exp 70, not newly measured certificates for the current model versions.', '',
 '| Index / pool | Pick | RPS difference versus CONST | CE difference | TVD difference |', '|---|---|---|---|---|']
 for n,x in r['H2']['other_indices'].items():
  lines+=['| '+esc(n)+' | '+esc(x['pick']['candidate'])+' | '+' | '.join(fmt(x['vs_const_cv'][m]) for m in ['rps','ce','tvd'])+' |']
 lines+=['','## Controls and sensitivities','',f"Permutation control: {r['permutation_control']['n_perm_le_real']}/20 shuffled-input runs were as good as the real fixed candidate `{r['permutation_control']['candidate']}` by RPS improvement over CONST. This is a diagnostic, not a selection-adjusted permutation test; all 20 differences are saved in e82_results.json.", '',
 '| Sensitivity | RPS difference [95% interval] | CE difference [95% interval] | TVD difference [95% interval] |','|---|---|---|---|']
 for n,x in r['sensitivities'].items():lines+=['| '+esc(n)+' | '+' | '.join(fmt(x[m]) for m in ['rps','ce','tvd'])+' |']
 lines+=['','## Ranked candidates','', 'Full 139-row ranking with paired intervals, simultaneous primary-pool RPS intervals, Holm p-values and sealed results: [ranked_candidates.csv](results/ranked_candidates.csv). All absolute score intervals are in [e82_results.json](results/e82_results.json). First 20 rows below are descriptive, selected in hindsight; primary verdict uses the nested procedure.', '',
 '| Candidate | RPS [95% interval] | CE [95% interval] | TVD [95% interval] | Simultaneous RPS difference vs CONST | Leak risk |','|---|---|---|---|---|---|']
 for x in r['ranked'][:20]:
  sim=f"[{x['sim_lo_primary']:.5f}, {x['sim_hi_primary']:.5f}]" if x['sim_lo_primary'] is not None else 'excluded from primary'
  lines+=['| '+esc(x['name'])+' | '+' | '.join(fmt(x['absolute_ci'][m]) for m in ['rps','ce','tvd'])+' | '+sim+' | '+str(x['leak_risk'])+' |']
 (EXP/'results/tables.md').write_text('\n'.join(lines)+'\n')
 # Main report adds an audited narrative after numerical analysis completes.
 fig,ax=plt.subplots(figsize=(9,6)); rows=[x for x in r['ranked'] if not x['leak_risk']][:15]
 for i,x in enumerate(rows):ax.plot([x['sim_lo_primary'],x['sim_hi_primary']],[i,i],color='tab:blue'); ax.plot(x['d_rps']['mean'],i,'o',color='tab:blue')
 ax.set_yticks(range(len(rows)),[x['name'] for x in rows]);ax.invert_yaxis();ax.axvline(0,color='black',ls='--');ax.grid(True);ax.set_xlabel('RPS difference versus CONST; simultaneous 95% task intervals');ax.set_title('Exp 82: descriptive top 15 of primary pool (12-02-2026)');fig.tight_layout();fig.savefig(EXP/'results/forest_e82.png',dpi=160);plt.close(fig)
if __name__=='__main__':write(json.loads((EXP/'results/e82_results.json').read_text()))
