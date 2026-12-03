#!/usr/bin/env python3
"""12-02-2026: render E80 tables and figure from checked machine-readable outputs."""
import json
import math
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import run_exp80 as R

E=R.EXP
D=json.loads((E/'results/exp80_results.json').read_text())
A=json.loads((E/'results/input_audit.json').read_text())
V=json.loads((E/'results/reproduction.json').read_text())
U=json.loads((E/'results/c1_support_posthoc.json').read_text())
S=D['snapshots']['N_live']; P=S['sealed'][R.PRIMARY]; F=S['sealed']['SEL:best_frontier_by_val_rps']
fmt=lambda x:'undefined' if x is None else f'{x:.6f}'
def ci(x):return f"{fmt(x.get('mean',x.get('point')))} [{fmt(x['lo'])}, {fmt(x['hi'])}]"
def tab(headers, rows):
    return '\n'.join(['| '+' | '.join(headers)+' |','|'+'|'.join(['---']*len(headers))+'|']+['| '+' | '.join(map(str,row))+' |' for row in rows])+'\n'
def scores(block,names):
    return tab(['Method','RPS [95% task CI]','CE [95% task CI]','TVD [95% task CI]'],[[n]+[ci(block[n][k+'_ci']) for k in ('rps','ce','tvd')] for n in names])
def differences(block,names):
    return tab(['Method − CONST','dRPS [95% task CI]','dCE [95% task CI]','dTVD [95% task CI]','Spearman [95% task CI]','Pearson [95% task CI]'],[[n]+[ci(block[n]['d'+k]) for k in ('rps','ce','tvd')]+[ci(block[n][k]) if k in block[n] else 'not computed' for k in ('spearman','pearson')] for n in names])
verdict=P['verdict']['verdict']
sentences={
 'INCONCLUSIVE':'On the sealed tasks the cert judge cannot be told apart from the constant forecast (the dRPS interval contains 0); this test shows neither that it is correct nor that it is not.',
 'NOT SUPPORTED':'The cert judge beats the constant forecast on RPS on the sealed tasks, but a control or CE/TVD sign condition fails, so the gain is not shown to come from file-level agreement with the human ratings; this test does not show the cert judge is correct.',
 'SUPPORTED':'On the 10 sealed test tasks the cert judge beats the constant forecast on RPS, CE and TVD, and its RPS gain is larger than 95% of within-task shuffled-label and permuted-rater nulls; this falsification test did not show that the cert judge is not correct.',
 'REFUTED':'On the sealed tasks the cert judge is not correct under the preregistered operational rule: '+P['verdict']['reason']+'.'}
lines=[f'# 12-02-2026: E80 sealed-split falsification with shuffle controls\n',
 '**Doc link:** <https://github.com/brando90/cert-judge/blob/main/'+str(E.relative_to(R.REPO))+'/results.md>\n',
 f'**Verdict: {verdict}.** '+sentences[verdict]+'\n',
 '**Scope qualification:** “cert judge” in that preregistered sentence means only `ref_gpt41_cemap` (GPT-4.1 native probabilities with a train-fit cumulative-logit map), not the certified-property trust index. The 10 tasks are held out of this fit, but are **not fresh or never inspected**: their outcomes appeared in earlier experiments. The stronger requested fresh-task claim remains **INCONCLUSIVE / not testable with these inputs**.\n',
 f'As of: {R.now_la()}. Lane: **personal-codex**, host **skampere1**, execution harness **deterministic CPU Python, no model call**. Agent harness: Codex (GPT-6-based runtime; exact model suffix and effort not exposed to this session). Earlier draft attribution: Claude Code, claude-opus-5-5, Stanford lane (from STATUS and draft, not independently verified). **$0.00 experiment inference cost; 0 calls, 0 input/output tokens for every evaluated model. No Lean checks; no DT applicable.** Scoring makes no network requests. Historical judge network restrictions were not verified.\n',
 '## Primary evidence\n',
 f'Ranked probability score (RPS), cross-entropy (CE, nats), then total variation distance (TVD): lower is better. RPS and CE are proper scores; TVD here is distance to each empirical rating distribution. RPS is normalized individual-rating ordinal loss, averaged first within file, so absolute RPS includes empirical rater disagreement; CE likewise averages individual-rating log loss. Equal file weight within task, equal task weight. Primary sample: {S["n_test_ratings"]} ratings / {S["n_test_files"]} files / 10 test tasks; full snapshot 316 ratings / 100 files / 25 tasks. CONST is the training marginal with Laplace alpha 0.5. Score and difference intervals resample tasks (10,000 draws, seed 80); they condition on fitted forecasts and observed rater composition. Correlation intervals use 2,000 draws, seed 69.\n']
names=['CONST',R.PRIMARY,'SEL:strong_simple_by_val_rps','SEL:best_frontier_by_val_rps','ORACLE:per_task_mean','ORACLE:per_file_empirical']
block=dict(S['sealed']);block['NOISE:Dirichlet_seed804_first_draw']=V['supplement']['N_live']['noise'];names.append('NOISE:Dirichlet_seed804_first_draw')
lines += [scores(block,names), differences(block,names),f'Best frontier chosen on the five validation tasks: **{S["selection"]["best_frontier"]}**; RPS then CE then name breaks ties. H3 excluded due to prompt leakage. Strong simple baseline fixed in advance: train-fit SequenceMatcher text similarity. Primary minus this simple baseline: RPS {ci(S["primary_minus_simple"]["drps"])}, CE {ci(S["primary_minus_simple"]["dce"])}, TVD {ci(S["primary_minus_simple"]["dtvd"])}.\n',
 'The per-task oracle pools test-label counts with Laplace alpha 0.5; it is a label-informed comparator, **not a mathematical upper bound** on file-level prediction. The per-file empirical comparator is an additional optimistic label-informed diagnostic, clipped at 0.001 per class and renormalized by the canonical smoothing helper. Noise row is one pre-seeded forecast, with task intervals; C4 below additionally integrates over 10,000 noise forecasts.\n',
 '## Controls and literal decision rule\n',
 'REFUTED if dRPS CI is entirely positive or C1 upper-tail permutation p ≤ 0.05. SUPPORTED requires dRPS CI entirely negative, negative dCE and dTVD points, and observed dRPS strictly below the fifth percentile of C1 and C3 with lower-tail p ≤ 0.05. NOT SUPPORTED means RPS beats CONST but another condition fails; otherwise INCONCLUSIVE. “Not distinguishable” means insufficient evidence, not equivalence. CE and TVD separately beat CONST only if their entire paired intervals are negative.\n']
for label,row in [('Primary reference',P),('Validation-selected frontier',F)]:
    lines += [f'### {label}: {row["verdict"]["verdict"]}\n', tab(['Control','Observed dRPS','Null mean dRPS','Null 5th / 95th percentile','Lower-tail p','Upper-tail p'],[[k,fmt(row['drps']['mean']),fmt(v['rps']['null_mean']),fmt(v['rps']['null_p05'])+' / '+fmt(v['rps']['null_p95']),fmt(v['rps']['p_one_sided']),fmt(v['rps']['p_upper'])] for k,v in row['controls'].items()]),
              'Metric-specific interval decisions: '+json.dumps(row['verdict']['per_metric_rule'])+'.\n']
lines += ['C1 permutes whole file rating distributions within each task; C2 permutes them across all test files; C3 shuffles individual rating values within each task and preserves each file’s number of ratings. C3 tests within-task rating/file association, **not rater identity or rater reliability**. Every null rescores CONST too. Monte Carlo p = (1 + count(null ≤ observed))/10,001; the upper-tail analogue includes ties. C4 is a noise benchmark, not an exchangeability-based permutation p-value. Full RPS/CE/TVD draws are in `results/null_draws_*_{primary,frontier}.npz`; summaries for every method are in the JSON.\n',
 'Post hoc descriptive power diagnostic (not a changed decision rule): only '+str(U['snapshots']['N_live']['informative_tasks'])+'/10 test tasks have differing file-level rating distributions at N316, versus '+str(U['snapshots']['N251']['informative_tasks'])+'/10 at N251. The C1 null has '+str(U['snapshots']['N_live']['distinct_joint_label_assignments'])+' distinct joint label assignments at N316; repeating 10,000 draws does not create more independent tasks. Non-rejection is therefore especially weak evidence for absence of within-task signal. See results/c1_support_posthoc.json.\n',
 '## Rating-snapshot comparison\n',tab(['Snapshot','Test ratings','dRPS [95% task CI]','dCE [95% task CI]','dTVD [95% task CI]','C1 p','C3 p','Literal verdict'],[[snap,x['n_test_ratings']]+[ci(x['sealed'][R.PRIMARY]['d'+k]) for k in ('rps','ce','tvd')]+[fmt(x['sealed'][R.PRIMARY]['verdict'][p]) for p in ('p_C1','p_C3')]+[x['sealed'][R.PRIMARY]['verdict']['verdict']] for snap,x in D['snapshots'].items()]),
 'N250 is historical context; N251 is the requested earlier snapshot. Maps and CONST are refit using only each snapshot’s training ratings. Thus the comparison changes both training and test ratings; it is not a randomized rater-count intervention.\n',
 '## All 13 available forecast judges, raw and train-fit maps\n',
 'This is the Exp72 forecast panel, **not** the historical 13-model certification gate. All rows are descriptive, with no selection on this test set. H3 rows are contaminated by prompt training on two test tasks. The 26 comparisons are not 26 confirmatory hypotheses.\n']
panel=['CONST','edit_similarity_seqmatcher:ce_map']+[f'{j}:{kind}' for j in R.THIRTEEN for kind in ('raw','ce_map')]
lines += [scores(S['sealed'],panel),differences(S['sealed'],panel),tab(['Forecast','C1 p','C3 p','Exploratory rule'],[[n,fmt(S['sealed'][n]['verdict']['p_C1']),fmt(S['sealed'][n]['verdict']['p_C3']),S['sealed'][n]['verdict']['verdict']] for n in panel if n!='CONST'])]
lines += ['## 25-task leave-one-task-out (LOTO)\n',
 'Each map and CONST is fitted on the other 24 tasks. Frontier identity remains the sealed-validation pick; because those validation tasks enter this 25-task report, this is descriptive, not an independent selected-frontier test. Task bootstrap does not refit inside each draw and does not capture uncertainty from overlapping training folds. Fixed-map LOTO permutation controls are diagnostics, not exact permutation inference for the full fitted pipeline.\n']
for snap,x in D['snapshots'].items():
    ns=['CONST','edit_similarity_seqmatcher:ce_map','api_gpt_4_1:ce_map',x['selection']['best_frontier']]
    ns=list(dict.fromkeys(ns));lines += [f'### {snap}: 25 tasks, 100 files, {x["n_ratings"]} ratings\n',scores(x['loto'],ns),differences(x['loto'],ns),tab(['Method','C1 p','C3 p','Descriptive rule'],[[n,fmt(x['loto'][n]['verdict']['p_C1']),fmt(x['loto'][n]['verdict']['p_C3']),x['loto'][n]['verdict']['verdict']] for n in ns if n!='CONST'])]
lines += ['Full LOTO results for all 13 forecast judges, both forecast forms and baselines are in `results/exp80_results.json`; all snapshot-specific test tables are in `results/tables.md`.\n',
 '## Leakage, missing inputs and scope\n',
 '- Exp69C and Exp71 published test results before E80; Exp72 rescored them; Exp74 cross-validation fitted across the 25 tasks. E80 therefore cannot certify that these tasks were never used to select or tune anything. No fitting on the ten designated test tasks occurs in E80’s sealed-split code. The chosen GPT-4.1 reference was already publicly favorable at N250 before this design.\n',
 '- H3: Exp27 `build_h3_requests.py` uses all Exp27 training ratings in its prompt base rate. Exp69C test tasks `task_12_mean_absolute_deviation` and `task_13_primality_testing` are in that training pool. `task_11_html_escaping` and `task_24_trusted_platform_module_hash_safe` are in Exp27 validation. The latter are exposure/selection concerns, not base-rate training.\n',
 '- H2 correction to the inherited draft: Exp25 PREREG explicitly uses four rated examples from old training tasks. It is not zero-demo. These old task names do not overlap the native_main task names in the audit; content-level or pretraining contamination is not ruled out. H4 Exp28 uses zero rated examples.\n',
 '- The trust index (`C_ms_gold`, `TI_var`, PTI) is a judge-level quantity, not a six-class forecast for each native_main file. Re-scoring GPT-4.1 does not validate or refute that index. The historical E58 full-13 gate has '+str(A['historical_gate_criterion_items'])+' criterion items and no task-name overlap with this 25-task pool. Its per-file forecasts on these 100 files were not found in the searched E58 full-13 artifacts, E64 protocol or E72 forecast inventory. Each original model’s requested sealed comparison is therefore unavailable:\n',
 tab(['Historical gate model','Sealed native_main comparison'],[[m,'NOT COMPUTABLE: missing forecasts on these files'] for m in A['historical_gate_models']]),
 '- Forecasts outside the 25 rated tasks are listed below and in `results/input_audit.json`. They are old-pool artifacts with a different rating collection/rubric; no new-pool rating is fabricated or joined to them.\n',tab(['Source','Outside-pool items'],[[k,len(v['item_ids'])] for k,v in A['outside_current_rated_pool'].items()]),
 'Old-pool task names: '+', '.join('`'+t+'`' for t in A['historical_gate_criterion_tasks'])+'.\n',
 '## Harness, model and cost ledger\n',tab(['Forecast','Historical harness/model (source metadata)','New calls / input tokens / output tokens / USD'],[[j,R.E72.JUDGE_INFO[j],'0 / 0 / 0 / 0.00'] for j in R.THIRTEEN]),
 'Raw forecasts and source settings are inherited rather than regenerated. A fitted map is deterministic CPU code, not a new judge-model call. Actual historical API usage is outside this experiment’s $0 ledger. No Llama 4 inference, GPU job, external messaging or Google Doc publication was performed.\n',
 '## Verification, reproduction and limitations\n',
 f'- PREREG and SHA-256 input manifest pushed before E80 outcome scoring: `201f4fa`. All pins verified before execution. {len(V["checks_passed"])} headline comparisons refitted and recomputed from scratch agree within {V["tolerance"]}; see `results/reproduction.json` and transcript logs. Eight synthetic tests check losses, permutation conservation, CONST invariance and verdict branches.\n',
 '- Code independence is partial: new vectorized losses/bootstrap/permutations are checked against existing canonical metrics, while loaders and fitters are reused from E72/E68. This avoids changing forecast semantics; it does not constitute independent validation of their entire implementation.\n',
 '- Before scoring, the recovered script disagreed with its draft PREREG on seeds, verdict, baseline selection and oracle smoothing. These were corrected and disclosed in the preregistration amendment before push. After launch, output-only additions saved full null draws and a single seeded noise comparator; the verification script produced them without changing headline scores or rules.\n',
 '- Fresh-sheet fetching was removed in the pre-scoring amendment: only the pinned 250/251/316 snapshots were used. The old exact-runtime and H2 zero-demo assumptions are not adopted. No generalization claim about never-seen tasks is supported by this experiment.\n',
 '- Ten tasks give wide intervals. Bootstrap intervals assume exchangeable tasks and condition on a small, nonrandom rater pool; they omit fit and rater sampling uncertainty. C1/C3 assume the corresponding labels are exchangeable under their nulls. Rater identities are not retained in these histograms. Passing these tests would support association, not universal correctness or causal validity.\n',
 '- Exp72 reconciliation uses its seed 69 and 2,000 draws; task ordering and optimizer environment can shift bootstrap endpoints. This run records Python/NumPy/SciPy versions and all task-level dRPS values. The prespecified 10,000-draw result decides E80.\n',
 '- Repository-wide layout validation reports other agents’ unregistered experiment directories (recorded in logs/layout_12-02-2026.log); E80 itself is registered. Other agents’ folders are not modified.\n',
 '- What failed last: shared agents-config refresh could not write FETCH_HEAD (No space left on device); existing local instructions were read. `python-Levenshtein` was missing and installed in the isolated work_E80 environment. No scoring failures were silently replaced with synthetic outcomes.\n',
 'Reproduce from `work_E80`: set `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1`; run `.venv/bin/python cert-judge/'+str(E.relative_to(R.REPO))+'/scripts/run_exp80.py --run`, then `verify_headlines.py`, `audit_inputs.py`, and `render_results.py` from the same script directory. Launch long runs with `setsid nohup timeout 10800`; logs are colocated.\n',
 '![12-02-2026 shuffle controls](results/shuffle_controls.png)\n']
C=json.loads((E/'results/comparison_grok75.json').read_text())
lines += ['## Comparison with Grok Bot’s Exp 75\n', 'As of '+C['as_of']+'; fetched main `'+C['remote_commit']+'`. '+C['note']+'\n']
(E/'results.md').write_text('\n'.join(lines))
full=['# 12-02-2026: E80 all snapshot score tables\n','As of: '+R.now_la()+'\n']
for snap,x in D['snapshots'].items():
 for scope in ('sealed','loto'):
    ns=['CONST','edit_similarity_seqmatcher:ce_map']+[f'{j}:{kind}' for j in R.THIRTEEN for kind in ('raw','ce_map')]
    full += [f'## {snap} / {scope}\n', scores(x[scope],ns), differences(x[scope],ns)]
(E/'results/tables.md').write_text('\n'.join(full))
fig,axes=plt.subplots(2,2,figsize=(11,7))
for row,(label,r) in enumerate([('primary',P),('frontier',F)]):
 z=np.load(E/'results'/f'null_draws_N_live_{label}.npz')
 for col,ctl in enumerate(['C1_within_task_label_shuffle','C3_permuted_rater']):
    ax=axes[row,col];ax.hist(z[ctl+'__rps'],bins=45,color='steelblue',alpha=.8);ax.axvline(r['drps']['mean'],color='darkred',label='Observed dRPS');ax.set_title(label+' / '+ctl.split('_')[0]);ax.set_xlabel('RPS judge minus CONST');ax.set_ylabel('Permutation count');ax.grid(True);ax.legend()
fig.suptitle('12-02-2026: frozen forecasts, previously opened 10-task test split');fig.tight_layout();fig.savefig(E/'results/shuffle_controls.png',dpi=160);plt.close(fig)
print('Rendered results.md, tables.md and shuffle_controls.png')
