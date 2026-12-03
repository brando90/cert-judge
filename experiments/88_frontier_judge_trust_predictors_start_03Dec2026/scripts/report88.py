"""12-03-2026 Render E88 directly from numeric receipts."""
import json,collections,hashlib,datetime
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
E=Path(__file__).resolve().parents[1]
def f(v):
 if not isinstance(v,dict) or not np.isfinite(v.get('mean',np.nan)):return 'unavailable'
 return f"{v['mean']:.5f} [{v['lo']:.5f}, {v['hi']:.5f}]"
def table(rows):return '\n'.join('| '+' | '.join(map(str,r))+' |' for r in rows)
def usage():
 out={}
 for p in (E/'logs').glob('*.json'):
  d=json.loads(p.read_text());
  if 'lane' not in d:continue
  if d['lane']=='stanford_api':continue
  if d['lane']=='agy' and p.name.endswith('_meter.json'):continue # /usage is a quota query, not model inference
  m=d.get('model','unknown');v=out.setdefault(m,dict(attempts=0,usage_receipts=0,input_tokens=0,output_tokens=0,cached_input_tokens=0,cache_write_input_tokens=0,paid_usd=0));v['attempts']+=1
  try:
   if d['lane']=='codex':
    es=[json.loads(l) for l in d['stdout'].splitlines() if l.startswith('{')];u=next((x['usage'] for x in es if x.get('type')=='turn.completed'),None)
   elif d['lane'] in ('claude','claude_personal','claude_generic','claude_s1'):
    try:u=json.loads(d['stdout']).get('usage')
    except ValueError:
     es=[json.loads(l) for l in d['stdout'].splitlines() if l.startswith('{')];u=next((x.get('usage') for x in es if x.get('type')=='result'),None)
   else:u=None
   if u:
    v['usage_receipts']+=1
    for key in ['input_tokens','output_tokens','cached_input_tokens','cache_write_input_tokens']:v[key]+=int(u.get(key,0) or 0)
    v['cached_input_tokens']+=int(u.get('cache_read_input_tokens',0) or 0);v['cache_write_input_tokens']+=int(u.get('cache_creation_input_tokens',0) or 0)
  except (ValueError,KeyError):pass
 for z in json.loads((E/'results/gateway_probes.json').read_text()) if (E/'results/gateway_probes.json').exists() else []:
  v=out.setdefault(z['model'],dict(attempts=0,usage_receipts=0,input_tokens=0,output_tokens=0,cached_input_tokens=0,cache_write_input_tokens=0,paid_usd=0));v['attempts']+=1;v['paid_usd']+=z['budget_charge_usd']
  if z.get('usage') is not None:
   v['usage_receipts']+=1;v['input_tokens']+=z['usage'].get('prompt_tokens',0);v['output_tokens']+=z['usage'].get('completion_tokens',0)
 for z in json.loads((E/'results/sol_ledger.json').read_text()) if (E/'results/sol_ledger.json').exists() else []:
  v=out.setdefault(z['model'],dict(attempts=0,usage_receipts=0,input_tokens=0,output_tokens=0,cached_input_tokens=0,cache_write_input_tokens=0,paid_usd=0));v['attempts']+=1;v['paid_usd']+=z['budget_charge_usd']
  if z.get('usage') is not None:
   v['usage_receipts']+=1;v['input_tokens']+=z['usage'].get('prompt_tokens',0);v['output_tokens']+=z['usage'].get('completion_tokens',0)
   details=z['usage'].get('prompt_tokens_details',{});v['cached_input_tokens']+=details.get('cached_tokens',0);v['cache_write_input_tokens']+=details.get('cache_write_tokens',0)
 (E/'results/usage.json').write_text(json.dumps(out,indent=2)+'\n');return out

def main():
 s=json.loads((E/'results/scored/summary.json').read_text());u=usage();spent=sum(z['paid_usd'] for z in u.values());end=json.loads((E/'results/collection_end.json').read_text());opus_support=end['complete_five_support']['claude-opus-5-5']
 passing=[h for h in s['planned_hypotheses'] if h['verdict']=='SUPPORTED']
 scope='; '.join(h['model']+' / '+h['predictor']+' / '+h['pool'] for h in passing) or 'none'
 headline=f"Passing comparisons: {scope}. {len(passing)} of 42 planned comparisons pass the registered rule."
 if passing:
  h=passing[0];r=s['pools'][h['pool']]['models'][h['model']]['predictors'][h['predictor']]
  headline+=f" For the first passing feature in the preregistered family order, selective-minus-all RPS is {f(r['difference']['rps'])}, CE {f(r['difference']['ce'])}, and TVD {f(r['difference']['tvd'])}; coverage is {100*r['coverage']['mean']:.2f}%, Holm p={r['p_holm']:.5f}."
 if not any(h['pool'].startswith('old') for h in passing):headline+=' No old-pool predictor passes. Evidence is limited to the model/pool combinations named here; broad label-free correctness certification is not established.'
 control_note=''
 if passing:
  rand=s['pools'][h['pool']]['models'][h['model']]['controls']['random_abstention']
  control_note=f"Control caveat for {h['model']} on {h['pool']}: the fixed random-abstention mask has selective-minus-all RPS {f(rand['difference']['rps'])}, CE {f(rand['difference']['ce'])}, and TVD {f(rand['difference']['tvd'])}. For {h['predictor']}, the registered task-shuffled-target loss Spearman is {f(r['shuffled_control']['shuffled_target']['spearman'])}; the additional task-and-file shuffle gives {f(r['shuffled_task_and_file_control']['shuffled_target']['spearman'])}. The random control has a small nominal RPS win, and the shuffled associations are negative. These are descriptive controls, not additional H1 gates. Independent QA must assess what they imply for interpreting the conditional intervals before making certification claims."

 lines=['# 12-03-2026 — Exp 88: when can a frontier forecast be trusted?',
 f'Date: 12-03-2026, America/Los_Angeles. As of {datetime.datetime.now().astimezone().isoformat()}. Lane: personal-codex; host skampere1. Authoring: Codex, gpt-6-astra, configured ultra. Analysis: deterministic CPU Python, no model call. Judge forecasts: model readings, no new Lean verification, no differential testing (no DT).',
 f"**H1: {s['verdict']}.** This is the literal preregistered global verdict. Fresh five-sample frontier forecasts were evaluated using task-nested reliability prediction. Missing forecast/feature comparisons preclude a fully evaluable negative global test; they do not invalidate a positive comparison that passes the registered gate. A successful selective forecast is not a semantic correctness certificate.",
 headline,
 control_note,
 f"Operational missingness was fixed before outcome scoring: Opus has {end['counts']['claude-opus-5-5/ok']}/875 valid samples, with {opus_support['new']['complete_files']} complete-five native files across {opus_support['new']['complete_tasks']} complete native tasks, and {opus_support['old']['complete_files']} old files across {opus_support['old']['complete_tasks']} complete old tasks. The native Opus arm fails the registered minimum of 20 complete tasks. Native Astra/Sol retain all 25 tasks; their three-judge disagreement feature is unavailable there. The old-pool comparison uses the shared 24 complete tasks across all three frontier judges. Missing forecasts are operational missingness, not a scientific refutation.",
 'Ranked probability score (RPS), cross-entropy (CE, nats) and total variation distance (TVD) are lower-is-better. RPS is expected individual-rating RPS, including empirical rater disagreement; TVD is a distribution distance, not a strictly proper individual-rating score. Every displayed interval is a 95% task-cluster percentile bootstrap, 2,000 draws, seed 880088, conditional on fitted cross-validation models and the observed rater pools. Repeats and files are not independent task samples. Bootstrap draws with zero accepted coverage have undefined selective risk and are omitted from percentile limits; finite-draw counts are retained in summary.json.',
 'The historical E69C 10/5/10 task split is retained for the supplemental table. Primary analysis uses five outer task folds, 20 repeats, and five inner task folds; ridge alpha is selected from 0.1, 1, 10 using inner training outcomes. A training-derived median cutoff targets 50% coverage; actual held-out coverage can differ. Deployment features are label-free; fitting the loss predictor uses training-task human labels. Each rater pool is fitted and evaluated separately: old-pool cross-validation trains on other old tasks, so it is not a test of native-trained reliability transferring to the old pool.',
 'Each frontier forecast averages five fresh probability vectors. CONST is the outer-training rating marginal with 0.5 pseudocount per class; edit_similarity_ce_map is the strong simple forecast baseline, an ordinal map fitted by CE on outer-training ratings.',
 'Reliability features: self_consistency is the variance of five normalized expected ratings; cross_judge_disagreement is mean pairwise TVD between the three averaged forecasts; entropy is normalized forecast entropy; confidence is one minus the largest class probability; deterministic_agreement combines forecast–edit-similarity discrepancy with structural features and, for native files, measured compile/test features. edit_similarity alone is the strong simple reliability baseline. Each feature family is fitted separately to training-task RPS loss. Reported loss correlations compare fitted held-out loss predictions with realised loss, not raw feature values.',
 'Within-task pair error is secondary: compare expected-rating order with human-mean order inside each task; opposing orders count 1, one tied order counts 0.5, both tied count 0. Lower is better. Its intervals also resample whole tasks; repeated fits do not create additional independent pairs. Baseline correlations use mean out-of-fold expected ratings; CONST can vary between held-out tasks because its training marginal changes, so its pooled correlations do not represent within-task discrimination.',
 '## Fresh frontier forecast quality']
 decisions=[]
 for name,p in s['pools'].items():
  lines +=[f"### {name}: {p['files']} files / {p['tasks']} tasks / {p['ratings']} ratings"]
  lines +=[f"Available input before forecast-completeness exclusions: {p['original_files']} files / {p['original_tasks']} tasks / {p['original_ratings']} ratings. Exact included/excluded task IDs and model-specific completeness counts are retained in summary.json."]
  rows=[['Forecast','RPS [95% CI]','CE [95% CI]','TVD [95% CI]','Spearman (secondary)','Pearson (secondary)','Within-task pair error (secondary)'],['---']*7]
  for m,r in p['models'].items():
   a=r['all_answer'];rows.append([m]+[f(a[k]) for k in ['rps','ce','tvd','spearman','pearson','within_task_pair_error']])
  for m,r in p['baselines'].items():rows.append([m]+[f(r[k]) for k in ['rps','ce','tvd','spearman','pearson','within_task_pair_error']])
  for m,reason in p['missing'].items():rows.append([m]+['unavailable']*6)
  lines+=[table(rows)]
  if p['missing']:lines +=['Unavailable: '+json.dumps(p['missing'])]
  paired=[['Frontier minus forecast baseline (answer all)','RPS difference','CE difference','TVD difference'],['---']*4]
  for m,mr in p['models'].items():
   z=next((r for r in mr['predictors'].values() if 'baselines' in r),None)
   if z is not None:
    for bn,bb in z['baselines'].items():paired.append([m+' minus '+bn]+[f(bb['judge_minus_baseline_all'][k]) for k in ['rps','ce','tvd']])
  if len(paired)>2:lines +=['Descriptive paired all-answer differences; unadjusted 95% task-bootstrap intervals, p-val=n/a. These do not determine H1.',table(paired)]
  for m,mr in p['models'].items():
   lines +=[f'### {name}: {m} reliability predictors']
   rr=[['Predictor','Selective RPS','Selective CE','Selective TVD','RPS difference vs all','Coverage','Loss Spearman','Holm p','Verdict'],['---']*9]
   fig,ax=plt.subplots(figsize=(8,5))
   for pn,r in mr['predictors'].items():
    if 'selected' not in r:rr.append([pn]+['unavailable']*7+[r['verdict']]);continue
    rr.append([pn]+[f(r['selected'][k]) for k in ['rps','ce','tvd']]+[f(r['difference']['rps']),f(r['coverage']),f(r['loss_association']['spearman']),f"{r['p_holm']:.6g}",r['verdict']]);decisions.append((name,m,pn,r['verdict']))
    c=r['curves'];x=[a['actual_coverage'] for a in c];y=[a['rps']['mean'] for a in c];ax.plot(x,y,marker='.',label=pn);ax.fill_between(x,[a['rps']['lo'] for a in c],[a['rps']['hi'] for a in c],alpha=.08)
   for bn,bb in p['baselines'].items():ax.axhline(bb['rps']['mean'],linestyle=':',label=bn+' all-answer')
   ax.axhline(mr['all_answer']['rps']['mean'],color='black',linestyle='--',label='answer all');ax.set(xlabel='Observed held-out coverage',ylabel='RPS',title=f'12-03-2026 | {name}: {m}');ax.grid(True);ax.legend(fontsize=7);fig.tight_layout();fp=f'{name}_{m}_risk_coverage.png';fig.savefig(E/'results/scored'/fp,dpi=150);plt.close(fig)
   lines +=[table(rr),f'![Risk versus coverage](results/scored/{fp})']
   nr=[['Predictor','RPS difference vs all','Empirical-noise-floor difference','Excess-RPS difference'],['---']*4]
   for pn,z in mr['predictors'].items():
    if 'noise_floor_diagnostic' in z:nr.append([pn,f(z['difference']['rps']),f(z['noise_floor_diagnostic']['difference_empirical_noise_floor']),f(z['noise_floor_diagnostic']['difference_excess_rps'])])
   lines +=['Descriptive RPS decomposition: selecting files with less observed human disagreement can lower RPS even without lowering forecast error relative to their empirical rating distributions. These components do not alter H1.',table(nr)]
   br=[['Selection predictor / forecast baseline','Selective RPS','Selective CE','Selective TVD','Frontier minus baseline RPS','CE','TVD'],['---']*7]
   for pn,z in mr['predictors'].items():
    for bn,bb in z.get('baselines',{}).items():br.append([pn+' / '+bn]+[f(bb['selected'][k]) for k in ['rps','ce','tvd']]+[f(bb['judge_minus_baseline_selected'][k]) for k in ['rps','ce','tvd']])
   lines +=['Baselines on the same selected files (same masks as the frontier row):',table(br)]
   lines +=[f"Mean within-file five-repeat expected-rating SD: {mr['repeat_sd_mean']:.6f} on the 0–5 rating scale. Empirical-noise-subtracted RPS: {mr['mean_excess_rps']:.6f}. Mean bias (judge minus human): {mr['all_answer']['bias']:.6f}; judge mean {mr['all_answer']['judge_mean']:.6f}, human mean {mr['all_answer']['human_mean']:.6f}; mean absolute error {mr['all_answer']['mae']:.6f}."]
   sr=[['Predictor','Shuffled-target Spearman (secondary)','True-target Spearman after shuffle (secondary)','Task-and-file shuffled-target Spearman (secondary)','Within-task rank-error Spearman (secondary)'],['---']*5]
   for pn,z in mr['predictors'].items():
    if 'shuffled_control' in z:sr.append([pn,f(z['shuffled_control']['shuffled_target']['spearman']),f(z['shuffled_control']['true_target']['spearman']),f(z['shuffled_task_and_file_control']['shuffled_target']['spearman']),f(z['ranking_error_association']['spearman'])])
   lines +=['The registered task-block shuffle preserves file position within each block. The additional task-and-file shuffle also permutes positions within each received block (seed 880091), while preserving task-level outcome multisets. Both refit once, are descriptive controls, and do not alter H1; one permutation is not a full randomization test.',table(sr)]
   cr=[['Control','RPS','CE','TVD','RPS difference vs all','Coverage'],['---']*6]
   for cn,r in mr['controls'].items():cr.append([cn]+[f(r['selected'][k]) for k in ['rps','ce','tvd']]+[f(r['difference']['rps']),f"{r['coverage']:.5f}"])
   for bn,bb in p['baselines'].items():cr.append([bn+' (answer all)']+[f(bb[k]) for k in ['rps','ce','tvd']]+['reference','1.00000'])
   lines +=[table(cr),'The per-task-mean oracle sees held-out losses and is nondeployable. Random abstention is a fixed seeded control. Shuffled task-block loss controls, within-task ranking-error associations, selective CONST and edit-similarity baseline scores are fully retained in summary.json.']
   seal=[['Predictor','Sealed selective RPS','CE','TVD','RPS difference vs all','Coverage'],['---']*6]
   for pn,r in mr['predictors'].items():
    if 'sealed' in r:
     z=r['sealed'];seal.append([pn]+[f(z['selected'][k]) for k in ['rps','ce','tvd']]+[f(z['difference']['rps']),f"{z['coverage']:.5f}"])
     for bn,bb in z['baselines'].items():seal.append([pn+' / '+bn]+[f(bb['selected'][k]) for k in ['rps','ce','tvd']]+['same selection mask',f"{z['coverage']:.5f}"])
   if len(seal)>2:lines +=['Historical sealed supplemental check (cannot override H1):',table(seal)]
   for reason in sorted({z['sealed_unavailable_reason'] for z in mr['predictors'].values() if 'sealed_unavailable_reason' in z}):lines +=['Sealed supplement unavailable: '+reason]
 lines +=['## Decision rule and completeness',
 'A predictor is SUPPORTED only when loss Spearman lower bound exceeds 0.2, selective-minus-all RPS upper bound is below zero, and the joint one-sided centered-bootstrap p-value passes Holm correction over all 42 planned comparisons. Joint p is the maximum of the two component p-values. Unavailable comparisons get p=1. NOT SUPPORTED does not establish equivalence. REFUTED identifies an opposite-direction selective effect whose RPS lower bound exceeds zero. Global INCONCLUSIVE can coexist with useful or negative partial evidence.',
 f"Evaluated comparisons: {len(decisions)} / 42 planned. Per-evaluated-comparison verdict counts: "+json.dumps(dict(collections.Counter(x[3] for x in decisions)))+f". Unavailable comparisons: {42-len(decisions)}; all retained with p=1 in Holm.",
 'Full planned family below: unavailable comparisons are INCONCLUSIVE and receive an assigned p=1, not a measured p-value.',
 table([['Pool','Frontier model','Predictor','Evaluated','Holm p','Verdict'],['---']*6]+[[h['pool'],h['model'],h['predictor'],h['evaluated'],f"{h['p_holm']:.6g}",h['verdict']] for h in s['planned_hypotheses']]),
 'Complete-five coverage and failed forecasts: `'+json.dumps(s['coverage'])+'`.',
 '## Harness, tokens and cost',
 f'Astra: Codex CLI, gpt-6-astra high reasoning, personal ChatGPT included plan. Opus: Claude Code, claude-opus-5-5 high, initially Stanford and then personal OAuth included plans; same-model Antigravity fallback for plan-limit failures; two other existing subscription credentials were probed and reported the same weekly reset. All route changes are retained in attempt receipts. Carbon: Antigravity CLI, gemini-4-carbon-high. Each CLI forecast uses a fresh process; each API forecast uses a separate stateless request. All use the matched H4 packet and one of five preregistered paraphrases. These are fresh calls, not a guarantee of independent provider randomness. Sol fallback: Stanford gateway chat completions, gpt-6.1-sol high, 4,096 output-token cap including reasoning. Carbon’s uncached input-only forecast estimate was $36.80446, above the experiment cap; no Carbon API forecasts were requested. Its partial included-plan responses are retained, but it was replaced by the preregistered availability fallback before scoring. Total key-billed calls plus conservative unresolved-call reservations: **${spent:.6f} / $25**, including two gateway probes. Sol receipts include cache-creation charges; API headers settle successful calls and failures retain reservations. No purchased credits or overflow was authorised. Counts cover retained judge probes, Claude one-word native meter probes and forecast attempts, not coordinator authoring tokens; Antigravity /usage meter queries do not run a model and are excluded; they omit the overwritten initial seven-probe round and interrupted in-flight attempts (at most 24 across two restarts). They are lower bounds on included-plan consumption; provider usage absent from a response is unavailable rather than zero. Antigravity forecast responses do not provide token counters in these receipts, so Opus token counts omit that route. Token columns retain provider-native definitions: cache-read and cache-write counts can be separate from or included within input tokens, so the columns are not universally additive.',
 table([['Model','Retained attempts','Usage receipts','Input tokens','Output tokens','Cached input tokens','Cache write tokens','Counted API USD'],['---']*8]+[[m,z['attempts'],z['usage_receipts'],z['input_tokens'] if z['usage_receipts'] else 'unavailable',z['output_tokens'] if z['usage_receipts'] else 'unavailable',z['cached_input_tokens'] if z['usage_receipts'] else 'unavailable',z['cache_write_input_tokens'] if z['usage_receipts'] else 'unavailable',f"{z['paid_usd']:.6f}"] for m,z in u.items()]),
 '## Limits and failures',
 '- Fresh calls do not create fresh task labels. E75–E84 outcomes and H4 rater-derived conventions were already public. Nested fitting prevents outer-label access during predictor fitting, not historical prompt-development exposure.',
 '- Complete-task inclusion depends on fresh forecast availability and may favor easier or shorter tasks. Results do not establish performance on excluded tasks.',
 '- Rater pools differ. Native and old results are separate; a difference between them is not an identified causal effect of task novelty.',
 '- Task-bootstrap intervals condition on overlapping fitted cross-validation models and one observed rater sample. They do not resample training of the whole pipeline or capture provider model updates.',
 '- The two passing features share one Sol forecaster and one native cohort. Their Holm-adjusted p-values are approximately 0.042 at the 0.05 cutoff using 2,000 fixed bootstrap draws. Independent QA should assess Monte Carlo stability and whole-pipeline fitting uncertainty; these are not two independent replications.',
 '- Where all three judges have adequate complete-task support, cross-judge disagreement spans three frontier model IDs but two provider families because Sol replaced unavailable Carbon. CLI and API harnesses differ; self-consistency can include route effects after quota recovery. See forecast_audit.json for successful route counts and mixed-route files.',
 '- A stable judge can be wrong. Repeat spread, forecast entropy and agreement are candidate predictors, not proofs. Exact compile/test features are historical syntactic/elaboration evidence; no new Lean proof or DT was run.',
 '- The certified-property index is unavailable for these fresh judge/file pairs. E82 carries judge-level proxy values bridged from historical configurations; assigning one constant to every file cannot answer file-level reliability.',
 '- Initial Claude calls could not save transcripts to the full home filesystem. Session storage was redirected to the writable E88 work area. Fable requested usage credits on the Stanford Claude plan, but answered a counted gateway probe; Sol was unsupported on ChatGPT and returned empty text under the gateway one-token cap; Argon failed its probe. No silent switch to an older model.',
 f"- Last inference stop: the Antigravity weekly meter crossed the 80% admission ceiling after Opus reached {end['counts']['claude-opus-5-5/ok']}/875 valid samples. {end['missing_Opus_samples']} Opus samples remain missing. Stanford and personal Claude resets were beyond the deadline. The Grok 4.7 high-requested connectivity probe answered OK, but no Grok forecast arm was run; the registered three-slot analysis retained the requested Opus family where complete support existed.",
 '## Reproduction',
 'The repository-wide layout check at 13:33 PST flagged unregistered sibling directories E89 and E92, not E88. They were left untouched under the user’s scope restriction; see results/layout_check_final.json. This does not affect the reproduced E88 numerical checks.',
 'scripts/test88.py checks synthetic score formulas against E68, parser rejection, task folds, training-only fits and selective-risk ratios. Scripts and feature inventory were committed before outcome scoring. Retained forecast-cache and model-response JSON transcript hashes are frozen in results/freeze.json; job logs are retained in Git. scripts/analyze88.py is run independently into results/scored and results/reproduced; scripts/verify88.py compares all numerical leaves and arrays. See HANDOFF.md for post-Dec-7 independent review targets. No emails, messages, Google Docs or other outside-repository posts were sent.',
 '## Comparison with E75–E84',
 f"E88’s literal H1 verdict is {s['verdict']}; E78 reported NO GOOD PROXY FOUND because its old-pool transfer clause failed, while E82 reported SUPPORTED for within-native forecast selection and rejected the certified-index selector. These verdicts address different registered claims.",
 'E75/E77 reported a native-task win for GPT-6-astra and no clear win over CONST on their separate 25-task old comparison. E80/E81 exposed reference/gate limitations; E82 found useful fitted forecast selection without validating the certified index; E83 examined task/file/rater variance; E84 compared model/output formats. E88 asks a different question: whether deployment features predict realised loss and improve selective forecasting. Its old comparison retains 24 shared complete tasks rather than the original 25, and trains reliability predictors on other old tasks within each outer fold. Its five-repeat means, fresh paraphrases, nested fits and training-derived coverage cutoffs differ from their cached single forecasts. Those older verdicts cannot substitute for this preregistered H1.']
 (E/'results.md').write_text('\n\n'.join(lines)+'\n')
if __name__=='__main__':main()
