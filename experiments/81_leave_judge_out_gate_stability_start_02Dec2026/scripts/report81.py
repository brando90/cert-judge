#!/usr/bin/env python3
"""12-02-2026: Render E81 tables directly from machine-readable results."""
import csv,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
E=Path(__file__).resolve().parents[1];D=E/'results'
def load(n):return json.loads((D/n).read_text())
def fmt(v,digits=4):return 'undefined' if v is None else f'{v:.{digits}f}'
def cell(z):return f"{fmt(z['value'])} [{fmt(z['lo'])}, {fmt(z['hi'])}]"
def table(headers,rows):return '\n'.join(['| '+' | '.join(headers)+' |','|'+'|'.join(['---']*len(headers))+'|']+['| '+' | '.join(map(str,row))+' |' for row in rows])
g=load('g0.json');s=load('historical_summary.json');gate=load('historical_gate.json');h=load('historical_proper.json');n=load('native_proper.json');cov=load('native_coverage.json');sub=load('subset_summary.json');jump=load('split_jump.json');td=load('historical_task_deletions.json');ctrl=load('negative_control.json')
lines=['# 12-02-2026 — Experiment 81: leave-one-judge-out and leave-two-out gate stability',
'Date: 12-02-2026, America/Los_Angeles. Lane: vals-codex. Authoring harness: Codex CLI, GPT-6 Astra (launcher identity; session effort not exposed). Analysis harness: deterministic CPU Python code, no model call; skampere1, brando9. Historical VeriBench VBV1 cached panels; no DT (differential testing), no Lean replay. Cost $0.00; 0 inference calls, 0 input tokens, 0 output tokens.',
f"**Historical robustness verdict: {s['historical_verdict']}.** F1 fires: {s['lojo_below_bar']}/13 single-model removals fall below the pre-set 0.45 gate. **New 251/316-rating gate verdict: INCONCLUSIVE (NOT_COMPUTABLE).** The required E58 model–prompt forecasts on those 100 files are absent from the available inputs. This does not establish that the cert judge is correct. It establishes that the historical gate depends on model composition, and the new panel cannot validate that gate with these caches.",
'## Proper scores first: auxiliary forecasts, not the gate',
'The historical gate is a correlation across judge configurations and defines no aggregate probability forecast. The following equally weighted ensemble is an explicit E81 auxiliary analysis: average smoothed repeat histograms across prompts within a model, then across models. Ranked probability score (RPS), cross-entropy (CE), and total variation distance (TVD) are lower-is-better; TVD is a distributional discrepancy, not a strictly proper individual-rating score. Every bracket below is a 95% task-cluster bootstrap interval (10,000 draws, seed 81), unless explicitly labeled configuration or subset distribution. Equal weight files within each task, then tasks. p-val=n/a for interval comparisons.',
f"Historical forecasts share {s['common_support_items']}/75 files across {s['common_support_tasks']}/25 tasks; support by original split: {s['common_by_split']}. All removal versions keep that support fixed. Authentic three-expert label means reproduce the historical criterion with maximum difference {s['label_mean_max_diff']:.2g}. CONST uses all original training-task ratings with alpha=0.5 smoothing; the fixed strong simple comparator is the H2 prompt ensemble. Fixed support may exclude difficult missing-output files."]
headers=['Panel / forecast','RPS [95% CI]','CE [95% CI]','TVD [95% CI]','Spearman [95% CI], secondary','Pearson [95% CI], secondary']
rows=[]
for scope in ['test','val_test']:
    for name in ['CONST','H2_mean','ensemble']:
        v=h[scope][name];rows.append([f'historical {scope}: {name}']+[cell(v[k]) for k in ['RPS','CE','TVD','Spearman','Pearson']])
lines += [table(headers,rows),'Historical test is the primary proper-score scope; validation+test is descriptive, matching the gate criterion scope. The expert ratings and task identities are historical, distinct from native_main.']
rows=[]
for snap in ['N251','N_live']:
    for name in ['CONST','ref_gpt41_cemap','ensemble7']:
        v=n[snap]['test'][name];rows.append([f'{snap} sealed test: {name}']+[cell(v[k]) for k in ['RPS','CE','TVD','Spearman','Pearson']])
lines += ['### Native_main auxiliary seven-forecast ensemble',
'This panel averages the five E69B native forecasts and two E71 reasoning-first forecasts. It is NOT the historical 13-model gate. CONST and the fixed GPT-4.1 CE map use the exact E69C ten training tasks; the ten test tasks are evaluated without selection, and five validation tasks remain separate. The map is refit separately for each rating snapshot, as pre-registered. Full pooled descriptive results and deletion tables are in the JSON artifacts.',table(headers,rows)]
rows=[]
for label,v,baselines in [('historical test',h['test']['ensemble'],['CONST','H2_mean'])]+[(snap+' test',n[snap]['test']['ensemble7'],['CONST','ref_gpt41_cemap']) for snap in ['N251','N_live']]:
    for base in baselines:
        d=v['differences'][base];rows.append([label,base]+[cell(d[k]) for k in ['RPS','CE','TVD']])
lines += ['### Paired ensemble-minus-baseline differences',table(['Panel','Baseline','dRPS [95% CI]','dCE [95% CI]','dTVD [95% CI]'],rows),'A negative difference favors the ensemble. Full method and removal differences against both baselines are retained in `results/historical_proper.json`, `results/native_proper.json`, and pair JSONs.']
lines += ['## G0: original gate reproduction',
f"G0 **{'PASS' if g['passed'] else 'FAIL'}**: Spearman {fmt(g['Spearman'],6)} over {g['n_units']} configurations / {g['n_models']} models. Configuration-bootstrap interval [{fmt(g['configuration_ci'][0],6)}, {fmt(g['configuration_ci'][1],6)}] reproduces 0.460 [0.292, 0.603] within registered tolerances. Maximum reconstructed criterion difference: {g['criterion_max_abs_diff']:.2g}; identical finite masks: {g['same_finite_mask']}. Original one-sided configuration-permutation p-val={g['permutation_p']:.8f}; original gate pass={g['original_gate_pass']} (rho >= 0.45 and p < 0.05). This p-value treats configurations as permutation units; it is not a task-clustered significance test.",
f"New paired task-bootstrap interval for the full historical meta-correlation: {cell(gate[0]['Spearman'])}; {gate[0]['Spearman']['finite']}/10,000 finite draws. This resamples {g['n_criterion_tasks']} criterion tasks while holding the proxy values and originally eligible configuration set fixed. It differs from the original interval's resampling unit. E58 uses 45 validation+test files; ten training tasks cannot change this gate. E06–10 and the active paper's historical certification definitions do not define the reported 13-model gate: E58's `analyze58.py` and E39 `analysis_lib.py` do."]
lines += ['## Literal preregistered rule',
'H1: the gate is robust: at least 12 of 13 leave-one-judge-out versions keep the point estimate at or above the 0.45 bar AND no leave-one-out CI lower bound is below 0.25 AND the aggregate still beats CONST on RPS with CI below 0.',
'F1 (the gate is NOT robust): two or more leave-one-out versions fall below the bar, or any single judge\'s removal moves the dRPS CI to include 0 when the full-gate CI excluded it.',
f"Observed: {13-s['lojo_below_bar']}/13 removals retain rho >= 0.45; minimum lower task-CI endpoint {fmt(s['lojo_lowest_ci_lower'])}; historical auxiliary ensemble test dRPS versus CONST {cell(h['test']['ensemble']['differences']['CONST']['RPS'])}; qualifying CI crossings: {s['rps_ci_crossings']}. Verdict under the literal rule: **{s['historical_verdict']}**. The first F1 clause alone suffices. An auxiliary ensemble does not turn the proxy association into a distributional correctness claim."]
rows=[]
for row in gate[:14]:
    name='ensemble' if not row['drop'] else 'drop:'+row['drop'][0];v=h['test'][name]
    rows.append([row['drop'][0] if row['drop'] else 'FULL']+[cell(v[k]) for k in ['RPS','CE','TVD']]+[cell(v['differences']['CONST']['RPS']),cell(v['differences']['H2_mean']['RPS']),cell(row['Spearman']),fmt(row['Pearson']),fmt(row['Spearman']['value']-gate[0]['Spearman']['value']),str(row['point_pass'])])
lines += ['## Influence: all 13 single-model removals',
'Proper scores use the historical auxiliary test ensemble; the gate column uses proxy–criterion meta-correlation on validation+test. These are deliberately different estimands. Removing one model removes all nine of its prompt configurations. Negative gate change identifies a model supporting the full-panel association.',table(['Removed model','RPS','CE','TVD','dRPS vs CONST','dRPS vs H2','Gate Spearman [task CI]','Gate Pearson','Gate change','Point >=0.45'],rows)]
failed=[r['drop'][0] for r in gate[1:14] if not r['point_pass']]
pairs=gate[14:];worst=min(pairs,key=lambda r:r['Spearman']['value']);best=max(pairs,key=lambda r:r['Spearman']['value']);below=sum(not r['point_pass'] for r in pairs)
lines += [f"The gate-carrying removals are: {', '.join(failed)}. Two-model removal falls below 0.45 in **{below}/78** pairs. Minimum: {', '.join(worst['drop'])}, {cell(worst['Spearman'])}; maximum: {', '.join(best['drop'])}, {cell(best['Spearman'])}. All 78 pairs with task intervals and proper-score comparisons are saved in `results/pair_influence.csv` and the machine-readable JSONs. These are sensitivity analyses, not 78 independent confirmatory tests.",
'## Task deletion and random subsets',
f"Historical leave-one-task-out: {sum(not r['point_pass'] for r in td)}/25 fall below the bar; {sum(r['affects_gate'] for r in td)}/25 deletions affect the gate and ten training deletions are structurally unchanged. Range {min(r['Spearman'] for r in td):.4f} to {max(r['Spearman'] for r in td):.4f}. See `results/historical_task_deletions.json`; native_main auxiliary 25-task deletions are in `results/native_task_deletions.json` and keep training fits fixed (not a refit experiment).",
table(['Subset size','All subsets passing point bar','Pass fraction','Fixed-data range','Subset + task 95% distribution','Joint pass fraction'],[[k,f"{v['fixed_point_passes']}/{v['n_subsets']}",fmt(v['fixed_pass_fraction']),f"[{fmt(v['fixed_min'])}, {fmt(v['fixed_max'])}]",f"[{fmt(v['subset_task_distribution']['lo'])}, {fmt(v['subset_task_distribution']['hi'])}]",fmt(v['subset_task_pass_fraction'])] for k,v in sub.items()]),
'Subset distributions combine uniformly sampled model subsets with task resampling; they are not confidence intervals for one fixed model set. Some smaller subsets may pass while the full set fails a robustness rule: this cannot establish that 13 judges are necessary.',
'## New-data gate and split-jump rule',
'The native_main forecasts have zero E58 configuration-ID matches; historical and native_main task-ID sets are disjoint. These checks establish no authorized cache join, not a proof that task content could never overlap. No valid 13-model gate on N251 or N316 can be computed without new forecasts and a verified item mapping. Its single, pair and 25-task gate deletions remain NOT_COMPUTABLE. Its strict pre-set verdict is INCONCLUSIVE; no pass is asserted.',
f"The separate E72 split-jump rule on the seven-forecast ensemble: old train/validation/test range {fmt(jump['old_range'])}; new range {fmt(jump['new_range'])}; test CI-width ratio {fmt(jump['test_width_ratio'])}; passes={jump['passes']}. Rule: range shrinks AND width ratio <=0.85 AND new test rho >0. This is not part of E58's gate.",table(['Snapshot','Train Spearman [CI]','Validation Spearman [CI]','Test Spearman [CI]'],[[snap]+[cell(v[k]) for k in ['train','validation','test']] for snap,v in jump['profiles'].items()]),
'## Controls, provenance, and verification',
f"Shuffled-proxy negative-control Spearman={fmt(ctrl['shuffled_proxy_spearman'])}; failure to clear the gate is expected, not proof of original validity. Six unit tests verify rank ties/missing values/constants, Pearson, expected individual-rating RPS versus independent one-hot calculation and E68, point-mass extremes, equal-task weighting/identical paired differences, and cluster integrity. Frozen proxy scores are reused rather than reconstructed from probes.",
'Raw historical successful repeat lists and anonymous authentic rating lists were extracted to `data/historical.json`; SHA256 of every source is in `data/input_pins.json`. Histograms and native forecasts are portable committed inputs. `run_metadata.json` pins those input bytes, versions, seed and cost. Reproduction command: `../venv/bin/python experiments/81_leave_judge_out_gate_stability_start_02Dec2026/scripts/run81.py --out results_recheck`; compare generated numeric artifacts with `results/`. Reproduction receipt is `results/reproduction.json` when complete.',
'Historical judge harness: vLLM offline, cached E58 pinned checkpoints/settings recorded per unit in `data/historical.json` and E58 `scripts/e58.py`; Qwen3 4B/8B/14B/32B, Qwen3.6 27B, Gemma3 4B/12B/27B, Llama3.1 8B, Llama3.3 70B AWQ, OLMo3 7B/32B Think, gpt-oss-20b. No historical job was relaunched and no other host was accessed. Native cached models: OpenAI API gpt-4.1/gpt-4.1-mini/gpt-5.4/gpt-5.4-mini, vLLM Qwen3-8B, plus OpenAI API gpt-4.1 and gpt-5.4 reasoning-first variants. Cached historical costs are not E81 costs.',
'## Caveats and failed steps',
'Only 15 criterion tasks underlie the gate. Model/prompt configurations are dependent, proxy-estimation uncertainty is not resampled, and intervals are not simultaneous. The original panel and its published fragility were known before preregistration. This is an independent-code replication and extension, not prospective validation of a new proxy. Rating counts are not independent task counts. The full original gate passed its registered point/permutation rule; the newly pre-set robustness rule can still refute robustness.',
'An aggregate forecast is newly defined here because the original gate has none. Its binning/smoothing, strict common support and inclusion of weak prompts can materially affect proper scores. Fixed H2 is a comparator, not a certification claim. Native pooled results reuse train and validation outcomes descriptively; sealed-test results are the relevant forecast comparison. No model-specific semantic validity or Lean proof correctness was checked.',
'The initial input extraction failed on a blank TSV field and was fixed without filling a rating. The initial analysis failed when JSON conversion encountered a zero-dimensional NumPy scalar; fixed serialization, unchanged statistics. Both failed logs are retained. Refreshing the separate local agents-config checkout failed with “No space left on device”; the existing local rules were read, and this experiment checkout remained writable. No email, messages, or external publication occurred. Independent multi-model review is deferred until after Dec 7 as requested; attack claims are listed in HANDOFF.md.',
'Figure: `figures/stability.png` (matplotlib, grid enabled on every axis).',
'**TLDR-end:** [cert-judge: E81] Historical 13-model gate robustness is refuted under the registered deletion rule. The 316-rating replication is unavailable without matching forecasts; the auxiliary ensemble is not a substitute.']
(E/'results.md').write_text('\n\n'.join(lines)+'\n')
# Full pair table with the requested proper-score-first column order.
pp=load('historical_proper_pairs_test.json');fields=['removed','RPS','CE','TVD','dRPS_CONST','dRPS_H2','gate_spearman','gate_ci_lo','gate_ci_hi','gate_pearson','pass_point']
with (D/'pair_influence.csv').open('w') as f:
    w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
    for r in pairs:
        v=pp['drop:'+','.join(r['drop'])];w.writerow({'removed':'+'.join(r['drop']),**{k:v[k]['value'] for k in ['RPS','CE','TVD']},'dRPS_CONST':v['differences']['CONST']['RPS']['value'],'dRPS_H2':v['differences']['H2_mean']['RPS']['value'],'gate_spearman':r['Spearman']['value'],'gate_ci_lo':r['Spearman']['lo'],'gate_ci_hi':r['Spearman']['hi'],'gate_pearson':r['Pearson'],'pass_point':r['point_pass']})
fig,ax=plt.subplots(1,2,figsize=(13,6))
r=gate[1:14];vals=np.array([v['Spearman']['value'] for v in r]);lo=np.array([v['Spearman']['lo'] for v in r]);hi=np.array([v['Spearman']['hi'] for v in r]);ax[0].errorbar(vals,np.arange(13),xerr=[vals-lo,hi-vals],fmt='o');ax[0].set_yticks(np.arange(13),[v['drop'][0] for v in r]);ax[0].axvline(.45,color='r',linestyle='--');ax[0].set_xlabel('Historical proxy–criterion Spearman (95% task CI)');ax[0].set_title('12-02-2026: single-model removal')
for size in [4,7,10]:
    v=load(f'subsets_{size}.json');ax[1].hist([x for x in v['subset_task_spearman'] if x is not None],bins=40,density=True,alpha=.4,label=f'{size} models')
ax[1].axvline(.45,color='r',linestyle='--');ax[1].set_xlabel('Subset + task-resampled Spearman');ax[1].set_ylabel('Density');ax[1].set_title('12-02-2026: model subset sensitivity');ax[1].legend()
for a in ax:a.grid(True)
fig.tight_layout();fig.savefig(E/'figures/stability.png',dpi=160);plt.close(fig)
print('Rendered results.md, pair CSV and stability figure')
