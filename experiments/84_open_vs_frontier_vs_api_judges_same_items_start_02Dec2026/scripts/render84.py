"""12-02-2026 E84 reports generated directly from scored JSON."""
import json,math
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from prompts84 import EXP

def fmt(v):return 'undefined' if not math.isfinite(v['mean']) else f"{v['mean']:.5f} [{v['lo']:.5f}, {v['hi']:.5f}]"
def table(rr,names):
 s='| Method | RPS [95% CI] | CE [95% CI] | TVD [95% CI] | Spearman | Pearson |\n|---|---|---|---|---|---|\n'
 for n in names:
  if n not in rr:continue
  r=rr[n];s+='| '+n+' | '+' | '.join(fmt(r[k]) for k in ['rps','ce','tvd','spearman','pearson'])+' |\n'
 return s

def main():
 d=json.loads((EXP/'results/scored/summary.json').read_text());now=datetime.now(ZoneInfo('America/Los_Angeles'));date=now.strftime('%m-%d-%Y');sealed=d['frames']['sealed'];s=d['selection'];h1=sealed['H1'];h2=sealed['H2']
 lines=[f"# {date} — E84: open-weight, frontier and API judges on the same files\n",f"Date: {date}. As of {now.isoformat()}. Lane: personal-codex. Author/harness: Codex experiment agent for ub9sc (ultimate_brando9); model gpt-6-astra, configured effort ultra (verified from the running Codex process and its configuration). Numerical analysis: deterministic CPU Python, no model call. Judge inference is model reading, no Lean checks, no differential testing (no DT).\n",f"**H1: {h1['verdict']}. H2: {h2['verdict']}.** These are the literal preregistered decisions. Local F1 was selected on validation as `{s['local_F1']}`; frontier comparator was `{s['frontier']}`. H2's validation-selected paired model is `{s['paired_local']}`.\n"]
 if h1['difference']:lines.append('H1 sealed-test open minus frontier RPS: **'+fmt(h1['difference']['rps'])+'**; noninferiority margin +0.003, upper bound must be strictly below the margin.\n')
 if h2['difference']:lines.append('H2 sealed-test native minus verbalized RPS: **'+fmt(h2['difference']['rps'])+'**; superiority requires upper bound below zero.\n')
 lines+=['A failure to establish noninferiority is not proof of inferiority. These judge–human comparisons do not establish that a label-free certification proxy is correct; this experiment measures forecast quality, not proxy selection validity.\n',
 '## Primary comparison\n',
 '100 files / 25 tasks / 316 non-A1 ratings; sealed Exp 69C split: 10 train / 5 validation / 10 test tasks. Headline: 40 files / 10 test tasks. Historical test tasks have been reused in prior experiments. Original VeriBench human-rating packet; no new benchmark release or proof run. RPS = normalized expected individual-rating ranked probability score, CE = cross-entropy in nats, TVD = total variation distance against the item histogram. Lower is better. Equal item weights within each task and equal task weights. Every interval is a 95% task-cluster percentile bootstrap, 10,000 draws, seed 84; p-val=n/a. Correlations are secondary.\n']
 headline=['CONST','length_ratio_baseline','ref_gpt41_cemap','selected_frontier','selected_open_F1','selected_paired_F2']
 lines.append(table(sealed['methods'],headline))
 lines+=['\n## Model and output-format comparisons\n',
 'PH4 preserves the same full source, reference, candidate, rubric and conventions. F1 requests one digit and reads its six native probabilities. F2 requests structured JSON probabilities plus a rationale. F3 is the scalar from that F2 response, converted to a distribution; it is not an independent scalar-only prompt. P69 has a shorter rubric and capped input text, so cross-family comparisons are descriptive and cannot isolate format. API F1 is top-5 truncated-support and is excluded from the primary format hypothesis.\n']
 names=['CONST','length_ratio_baseline','ref_gpt41_cemap']+[n for n in sealed['methods'] if n.endswith('::raw') and (('__PH4_' in n) or n.startswith('h4_'))]
 lines.append(table(sealed['methods'],names))
 lines+=['\n## Paired differences\n','Positive difference means the first method has greater loss. Every complete model is retained; per-model intervals are exploratory, unadjusted for multiplicity. The primary decision uses the validation-selected model.\n']
 for frame in ['sealed','loto']:
  rr=d['frames'][frame];lines.append(f"### {frame}: native minus verbalized\n\n| Model | dRPS [95% CI] | dCE [95% CI] | dTVD [95% CI] |\n|---|---|---|---|\n")
  for n,v in rr['format_differences'].items():lines.append('| '+n+' | '+' | '.join(fmt(v[k]) for k in ['rps','ce','tvd'])+' |\n')
 lines.append('\n### Each primary local F1 versus validation-selected frontier\n\n| Local minus frontier | dRPS [95% CI] | dCE [95% CI] | dTVD [95% CI] |\n|---|---|---|---|\n')
 for name in s['all_local_F1']:
  v=sealed['comparisons'][name+'::raw']['selected_frontier'];lines.append('| '+name+' | '+' | '.join(fmt(v[k]) for k in ['rps','ce','tvd'])+' |\n')
 # Preregistered descriptive average across complete primary paired models.
 from score84 import boot
 import numpy as np
 lines.append('\n### Descriptive mean format difference across complete primary paired models\n\n| Split | dRPS [95% CI] | dCE [95% CI] | dTVD [95% CI] |\n|---|---|---|---|\n')
 for frame in ['sealed','loto']:
  rr=d['frames'][frame]['methods'];vals={}
  for metric in ['rps','ce','tvd']:
   paired=[np.array(rr[n+'::raw']['task_losses'][metric])-np.array(rr[n[:-2]+'F2::raw']['task_losses'][metric]) for n in s['paired_local_F1']]
   vals[metric]=boot(np.mean(paired,axis=0))
  lines.append('| '+frame+' | '+' | '.join(fmt(vals[k]) for k in ['rps','ce','tvd'])+' |\n')
 lines.append('\n### Sealed selected methods versus baselines\n\n| Method minus reference | dRPS [95% CI] | dCE [95% CI] | dTVD [95% CI] |\n|---|---|---|---|\n')
 for n in ['selected_open_F1','selected_paired_F2','selected_frontier']:
  for ref,v in sealed['comparisons'].get(n,{}).items():lines.append('| '+n+' minus '+ref+' | '+' | '.join(fmt(v[k]) for k in ['rps','ce','tvd'])+' |\n')
 lines+=['\n## LOTO and fitted CE-map sensitivity\n','LOTO = leave-one-task-out. Each CE-map and CONST is fit on the other 24 tasks. Raw-model selectors are rerun using only the other 24 tasks. Sealed maps use only 10 train tasks; model selection uses five validation tasks. No map hyperparameters are tuned. Intervals condition on fitted maps and saved forecasts; overlapping LOTO training sets and prior H4 prompt development limit the interpretation of nominal intervals.\n',table(d['frames']['loto']['methods'],headline), '\nSealed CE-map results (separate from raw primary hypotheses):\n']
 mapped=['CONST','length_ratio_baseline','ref_gpt41_cemap']+[n for n in sealed['methods'] if n.endswith('::ce_map') and ('__PH4_F1' in n or '__PH4_F2' in n or n.startswith('h4_'))]
 lines.append(table(sealed['methods'],mapped))
 lines+=['\n## Controls and agreement\n',table(sealed['methods'],['CONST','length_ratio_baseline','length_ratio_capped::raw','shuffled_H4::raw','seeded_random_uniform::raw']),
 '\nIndependent synthetic checks cover the normalized individual-rating RPS, CE and TVD formulas, perfect/all-wrong predictions, constant correlations, paired-bootstrap identity and malformed JSON rejection. All 100 P69 prompt hashes match saved forecasts; all 300 H4 source/reference/candidate file hashes match the prior input audit. The original H4 request bundle is not in the clone; the system/user text was reconstructed from its committed builder. No semantic-control model batch or new label-reproduction batch was run. F2_renorm is a prospectively added, separately labeled sensitivity for probability sums outside the strict tolerance; it never changes primary F2 coverage or H2.\n',
 '| Method | Mean predicted rating | Mean human rating | MAE | Bias (judge minus human) |\n|---|---|---|---|---|\n']
 for n in headline:
  if n in sealed['methods']:
   r=sealed['methods'][n];lines.append(f"| {n} | {r['judge_mean']:.5f} | {r['human_mean']:.5f} | {r['mae']:.5f} | {r['bias']:.5f} |\n")
 lines+=['\n## Harness, usage, wall time and cost\n',
 'Initial setup was Claude Code, claude-opus-5-5, stanford-claude lane, per the inherited STATUS record; its unreceipted connectivity probes are covered by the historical reserve. Current implementation and analysis: Codex, gpt-6-astra, configured ultra, personal-codex. Local: vLLM 0.34.0, transformers 5.22.2, torch 2.14.0+cu130, bfloat16, temperature 0, seed 84, thinking disabled, max context 40,960, F2 max output 1,024; skampere1 GPU 2 for the primary models; supplemental Coder on GPU 3 concurrently with 32B under the hardware amendment. Cached checkpoint revisions are recorded in results/model_cache_revisions.json. API: Stanford gateway OpenAI-compatible chat completions, temperature 0, reasoning_effort none, F1 max output 1 / F2 1,024. API response model IDs and usage are saved per request. Cached model identities and harnesses are listed below. Single forecast per file/condition; repeated-score variability not measured.\n',
 '| Model | Requests | Valid responses | Input tokens | Output tokens | Missing usage requests | Sum request seconds | Known API cost USD | Conservative budget charge USD |\n|---|---|---|---|---|---|---|---|---|\n']
 for n,u in d['usage'].items():lines.append(f"| {n} | {u['requests']} | {u['ok']} | {u['input_tokens']} | {u['output_tokens']} | {u['missing_usage_requests']} | {u['request_seconds_sum']:.1f} | {u['known_api_cost_usd']:.6f} | {u['budget_charge_usd']:.6f} |\n")
 lines.append(f"\nTotal conservative budget charge **${d['budget_total_usd']:.6f} / $60**, including a $2 reserve for historic/setup probes without retained usage. Known cost is a lower bound when usage/cost is missing; failure reservations are included in budget charge. Cached forecasts cost $0 to reuse tonight; their historical cost is not counted as new spending. API request seconds overlap due to three concurrent requests. Local batch seconds are divided by batch size for this sum; model loading time is in separate local receipts.\n")
 for p in sorted((EXP/'results').glob('local_*_receipt.json')):
  r=json.loads(p.read_text());lines.append(f"- {r['model']}: end-to-end wall time {r['wall_seconds']:.1f} seconds, GPU {r['gpu']}, $0.\n")
 lines.append('\n| Forecast | Harness and model |\n|---|---|\n')
 for n,m in d['metadata'].items():lines.append('| '+n+' | '+m['harness_model']+' |\n')
 lines.append('\n## Native readout and format compliance\n\n| Model / condition | Valid unique items | Native digit mass min / median / max | Digit support counts | Responses ending at token limit | Mean forecast entropy (nats) |\n|---|---|---|---|---|---|\n')
 for n,r in d['diagnostics'].items():
  mass=r.get('digit_mass');m=' / '.join(f'{mass[k]:.6g}' for k in ['min','median','max']) if mass else 'not applicable';entropy=r.get('mean_entropy_nats')
  lines.append(f"| {n} | {r['valid_items']} / {r['unique_items']} | {m} | {r['digit_support']} | {r['finish_length']} | {entropy if entropy is not None else 'unavailable'} |\n")
 lines.append('\nThese diagnostics use the final attempt per item; native digit mass includes failed zero-mass responses when recorded. Full status and modal-class counts are in summary.json. Tiny native mass values above one reflect floating-point rounding.\n')
 lines+=['\n## Completeness, limitations and failures\n', '| Forecast | Valid files / 100 | Complete |\n|---|---|---|\n']
 for r in d['coverage']:lines.append(f"| {r['judge']} | {r.get('files_covered',0)} / 100 | {r.get('complete',False)} |\n")
 lines+=['\n- Failed and missing predictions are not imputed. Incomplete conditions are excluded from primary all-file comparisons; failures stay in raw JSONL and coverage. This completeness rule makes model selection conditional on output validity and may induce selection bias; the separate normalization sensitivity does not remove all missingness. API top-k probabilities omit unreturned digit mass, so they are not full native six-class forecasts.\n',
 '- Frontier forecasts were originally produced through Codex/Antigravity harnesses; new API calls use a gateway. There is no new frontier native-logprob comparison: one-token gateway probes for Astra and Opus returned no logprobs. Cached frontier F2 versus local F1 combines format and model differences, as specified by H1.\n',
 '- Local initialization failed twice before a forecast: CUDA 12.4 could not compile FlashInfer sampling, then transformers 5 returned a tokenization dictionary. Both recovered without prompt or scientific-setting changes; logs retained. API top-20 probes failed HTTP 400; top-5 recovery is documented in AMENDMENTS.md.\n',
 '- DeepSeek conditions remained incomplete after at most two attempts per item; retained responses and failures appear in the coverage and usage tables. gpt-oss-120b was downloaded by the prior setup but not run: it was supplemental, and its reasoning-channel native readout requires a separately specified format. This is an unrun arm, not a measured loading failure.\n',
 '- H4 conventions were developed from earlier human-label work. LOTO refitting does not remove this prompt-development exposure. With ten test tasks, a +0.003 margin can be unresolved even when point estimates look close. No new tasks or ratings were collected.\n',
 '- CE uses floor 1e-12; one-hot F3 can incur large CE. Zero probabilities and parser failures remain visible. Native logprobs measure next-token preference, not necessarily a calibrated random-rater distribution.\n',
 '- CE-map scalar input is expected rating / 5 for new distributions, the original scalar convention for cached forecasts (P69 expected rating on 0–5; H4 final_score / 5). Because regularization is fixed, mapped cross-model contrasts also reflect that convention; raw primary comparisons do not.\n',
 '- The gateway and local generation each use one run. No repeated-generation uncertainty or new Lean/DT validation is included. The cert-judge operational reference is ref_gpt41_cemap from Exp 71, not the paper certification index itself.\n',
 '\n## Reproduction and independent QA handoff\n',
 'Run scripts/test84.py, then scripts/score84.py --out results/scored and again --out results/reproduced; compare summary.json numerical leaves and per_task_losses.csv. Render with scripts/render84.py. See logs/, results/input_audit.json and HANDOFF.md. The independent post-Dec-7 review should attack prompt pairing, top-k mass, test reuse, CE-map scalar conventions, model-selection leakage, and the interpretation of noninferiority. No emails or outside-repository posts were sent.\n']
 lines.append('\n![Sealed-test RPS with task-clustered intervals](results/scored/rps.png)\n')
 comparison=EXP/'results/comparison_grok77.md'
 if comparison.exists():lines.append('\n'+comparison.read_text())
 (EXP/'results.md').write_text(''.join(lines))
 # Every complete forecast, all metrics and references, stays in a machine-generated appendix.
 appendix=[f'# {date} — E84 complete comparison tables\n\nDate: {date}. As of {now.isoformat()}.\n']
 for frame,r in d['frames'].items():appendix+=['\n## '+frame+'\n\n',table(r['methods'],list(r['methods']))]
 (EXP/'results/scored/tables.md').write_text(''.join(appendix))
 import matplotlib;matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 fig,ax=plt.subplots(figsize=(9,4));names=[n for n in headline if n in sealed['methods']];vals=[sealed['methods'][n]['rps'] for n in names]
 ax.errorbar([v['mean'] for v in vals],range(len(vals)),xerr=[[v['mean']-v['lo'] for v in vals],[v['hi']-v['mean'] for v in vals]],fmt='o');ax.set_yticks(range(len(names)),names);ax.invert_yaxis();ax.set_xlabel('RPS (lower is better), 95% task-bootstrap interval');ax.set_title('E84: sealed 10-task test, 316-rating snapshot');ax.grid(True);fig.tight_layout();fig.savefig(EXP/'results/scored/rps.png',dpi=180);plt.close(fig)
 print('Rendered results.md, tables.md, rps.png')
if __name__=='__main__':main()
