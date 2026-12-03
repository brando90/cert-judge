"""12-03-2026 render E85 results solely from machine-readable analysis and ledger."""
import json
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
E=Path(__file__).resolve().parents[1]
SENTENCES={'SUPPORTED':'The frontier reference judge passes the registered distribution-tracking and within-task controls on this historical task split; H1 is SUPPORTED.','REFUTED':'The frontier reference judge is worse than CONST on these held-out tasks; its registered distribution-tracking claim is REFUTED.','INCONCLUSIVE':'The frontier reference judge cannot be distinguished from CONST on these held-out tasks; correctness is INCONCLUSIVE.','NOT SUPPORTED':'The frontier reference judge beats CONST on RPS but fails a registered distribution or shuffle-control condition; H1 is NOT SUPPORTED.'}
def fmt(x):return 'undefined' if x is None else f'{x:.6f}'
def ci(x):return f"{fmt(x.get('mean',x.get('point')))} [{fmt(x['lo'])}, {fmt(x['hi'])}]"
def render():
 d=json.loads((E/'results/analysis.json').read_text());primary=d['frames']['sealed_N_live'];dec=primary['decisions'];refs=d['primary_references'];lines=[]
 w=lines.append
 w('# 12-03-2026 — E85 frontier reference judge falsification')
 w('Date: 12-03-2026, America/Los_Angeles. As of '+datetime.now(ZoneInfo('America/Los_Angeles')).isoformat()+'.')
 w('**Primary verdicts (Holm-corrected): '+', '.join(k+' '+v['holm_corrected'] for k,v in dec.items())+'.**')
 for k,v in dec.items():w(k+': '+(SENTENCES[v['holm_corrected']] if v['available'] else 'Missing complete fresh forecasts prevent the registered test; correctness is INCONCLUSIVE.'))
 w('**Never-inspected-task correctness: INCONCLUSIVE.** These ten test tasks were already reported and used in other experiments’ cross-validation. Fresh calls do not erase prior exposure. This experiment tests distribution prediction by three frontier references, not correctness of the certified-property index, and does not establish universal judge correctness.')
 w('Author: Codex experiment agent for ub9sc (ultimate_brando9), GPT-6-based runtime; exact author suffix/effort not exposed in this session. Lane vals-codex, host skampere1. Inference: R1 gpt-6-astra high via Codex CLI (included Vals ChatGPT plan); R2 claude-opus-5-5 high via Claude Code Stanford subscription; R4 gpt-6.1-sol high via Stanford gateway. Original R3 gemini-4-carbon-high via Antigravity CLI was quota-limited and is NOT_COMPUTABLE; its partial outputs remain archived. R4 replaces R3 by the registered availability-only rule before human scoring, with exactly three Holm slots (R1/R2/R4). Standalone gemini-4-argon was not recognized by the installed CLI; an orchestrator alias was not substituted for a fixed model. Statistical harness: deterministic CPU Python, no model call. Judge forecasts are model readings; no Lean compilation, no differential testing (no DT). R2 additionally uses the Stanford gateway after included-plan exhaustion; R1 recovered entirely on the included Codex lane after HTTP429 failures; its authorized gateway fallback was not used. The per-file ledger identifies actual routes. Paid calls are counted below against a hard $25 cap.')
 w('Preregistration pushed at `8834c8e0`; see [PREREG.md](PREREG.md), [AMENDMENTS.md](AMENDMENTS.md), [FORECAST_FREEZE.json](FORECAST_FREEZE.json), and [machine-readable analysis](results/analysis.json).')
 w('## Metrics and scope')
 w('RPS = normalized expected individual-rating ranked probability score; CE = cross-entropy, nats; TVD = total variation distance to the empirical file histogram. Lower is better. RPS and CE are proper scores; TVD is a distribution distance. RPS includes within-file human disagreement. All score/difference intervals are 95% task-cluster percentile bootstrap intervals (10,000 draws, seed 85), equal files within task and equal tasks. Correlation intervals use 2,000 task draws, seed 850. Pooled intervals resample 25 tasks within each rater pool. Intervals condition on fitted forecasts and raters; they omit training-fit and rater-sampling uncertainty. CIs are unadjusted; multiplicity correction is reported separately.')
 w('VeriBench historical human-rating packet: native_main 100 files/25 tasks/316 non-A1 ratings; earlier N251 snapshot has 251 ratings. Old pool: 75 files/25 disjoint tasks/195 ratings, a different rater collection/rubric. Exact source/reference/candidate hashes match TTJ28’s historical audit. These are historical packet versions, not a newly generated benchmark release. No ratings were invented or refreshed from live Sheets.')
 w('Each primary reference averages two fresh verbalized six-class vectors, takes their expected score divided by 5, and fits E68’s cumulative-logit CE map on the ten training tasks only. Raw and per-variant forecasts are diagnostics. Each fitted per-file forecast is saved and hashed before its frame is scored (results/predictions_*.jsonl); validation selection is saved separately before test scoring. CONST is the train marginal with alpha=0.5; it is constant within a fold, and its LOTO predictions can vary across held-out tasks. SIMPLE is the train-fit SequenceMatcher edit-similarity map; it is fixed, not selected on test. Historical forecasts are explicitly prefixed HIST. Per-task oracle uses pooled task labels and alpha=0.5; it is optimistic, not a mathematical upper bound. The empirical per-file oracle uses the observed distribution exactly. Both oracles use evaluation labels and are not deployable. Noise is one seeded Dirichlet(1,...,1) forecast.')
 for name,f in d['frames'].items():
  w('## '+name+f" — {f['n_files']} files, {f['n_tasks']} tasks, {f['n_ratings']} ratings")
  methods=f['methods'];order=[r+':ce_map' for r in refs if r+':ce_map' in methods]+['CONST','SIMPLE:seqmatcher']+[k for k in methods if k not in [r+':ce_map' for r in refs]+['CONST','SIMPLE:seqmatcher']]
  w('| Forecast | RPS [95% CI] | CE [95% CI] | TVD [95% CI] | Spearman [95% CI], secondary | Pearson [95% CI], secondary |')
  w('|---|---|---|---|---|---|')
  for k in order:
   r=methods[k];w('| '+k+' | '+' | '.join(ci(r[m]) for m in ['rps','ce','tvd','spearman','pearson'])+' |')
  w('\n| Forecast − CONST | dRPS [95% CI] | dCE [95% CI] | dTVD [95% CI] |')
  w('|---|---|---|---|')
  for k in order:
   r=methods[k];w('| '+k+' | '+' | '.join(ci(r['d'+m]) for m in ['rps','ce','tvd'])+' |')
  w('\n| Frontier − SIMPLE | dRPS [95% CI] | dCE [95% CI] | dTVD [95% CI] |')
  w('|---|---|---|---|')
  for k,r in f['frontier_minus_simple'].items():w('| '+k+' | '+' | '.join(ci(r['d'+m]) for m in ['rps','ce','tvd'])+' |')
  w('\nSecondary absolute agreement diagnostics (0–5 scale):')
  w('| Forecast | Judge mean | Human mean | Bias | MAE |');w('|---|---|---|---|---|')
  for k in [r+':ce_map' for r in refs]+['CONST','SIMPLE:seqmatcher']:
   if k in methods:w('| '+k+' | '+' | '.join(fmt(methods[k][m]) for m in ['mean_judge','mean_human','bias','mae'])+' |')
 w('## Registered control decisions')
 w('Primary H1 requires negative dRPS CI, negative CE/TVD point differences, and real dRPS strictly below the fifth percentiles of both C1 and C3 with lower-tail p≤0.05. REFUTED requires positive dRPS CI; failure to reject is not equivalence. Corrected support additionally requires Holm-adjusted RPS bootstrap tail, C1 p, and C3 p≤0.05 over the three reference slots. Missing slots count as p=1. Bootstrap tail probabilities are percentile-tail diagnostics, not exact tests; C1/C3 are Monte Carlo permutation p-values. See PREREG for complete branch logic. Old/LOTO decisions below are descriptive extensions, not extra confirmatory hypotheses.')
 for name,f in d['frames'].items():
  w('### '+name)
  w('| Reference | Uncorrected verdict | Holm-corrected verdict | RPS tail p / Holm | C1 p / Holm | C3 p / Holm |');w('|---|---|---|---|---|---|')
  for ref,r in f['decisions'].items():w('| '+ref+' | '+r['uncorrected']+' | '+r['holm_corrected']+' | '+' | '.join(fmt(r['p_raw'][k])+' / '+fmt(r['p_holm'][k]) for k in ['rps','C1','C3'])+' |')
  w('\n| Reference / metric | Interval verdict | Holm verdict | Bootstrap tail p / Holm |');w('|---|---|---|---|')
  for ref,r in f['decisions'].items():
   for m,q in r.get('metrics',{}).items():w(f"| {ref} / {m.upper()} | {q['uncorrected']} | {q['holm_corrected']} | {fmt(r['p_raw'][m])} / {fmt(r['p_holm'][m])} |")
  w('\n| Reference / control | Observed dRPS | RPS null mean / 5th / 95th | RPS lower / upper p | CE lower / upper p | TVD lower / upper p |');w('|---|---|---|---|---|---|')
  for ref in refs:
   r=f['methods'].get(ref+':ce_map')
   if not r:continue
   for c,v in r['controls'].items():
    q=v['rps'];w('| '+ref+' / '+c+' | '+fmt(r['drps']['mean'])+' | '+fmt(q['null_mean'])+' / '+fmt(q['null_p05'])+' / '+fmt(q['null_p95'])+' | '+' | '.join(fmt(v[m]['p_one_sided'])+' / '+fmt(v[m]['p_upper']) for m in ['rps','ce','tvd'])+' |')
  w(f"Tasks with heterogeneous file histograms: {f['heterogeneous_tasks']}/{f['n_tasks']}. C1 shuffles whole distributions within tasks; C2 across tasks; C3 reassigns rating values within task while preserving file counts. C3 does not test rater identities. In the pooled diagnostic, C2 also moves histograms across rater pools. CONST is rescored under each null. C4’s tail fraction is a noise comparison, not an exchangeability test. Full RPS/CE/TVD null draws are saved in results/*_nulls.npz.")
 w('## Validation selector and rating snapshots')
 for s,v in d['selection'].items():w(s+': validation-only selection is `'+v['selected']+'`; its frozen test row is SELECTED:validation. No best-test model is selected.')
 w('The N251 versus N316 comparison refits each training map and CONST on that snapshot and changes test labels too. It is not a randomized rater-count intervention. LOTO maps refit on the other 24 tasks within each pool; pooled predictions concatenate these pool-specific out-of-fold predictions. Task/rater distribution shift remains confounded. The pools have disjoint task IDs but related algorithm families (including sorting, primality and medians); this is not a novel-domain evaluation.')
 w('## Harness, coverage, tokens and cost')
 w('| Reference / model | Harness | Native forecasts / 200 | Old forecasts / 150 | Calls incl retries | Input / output tokens | Cache-read / cache-write tokens | Reasoning tokens | Missing usage calls | Billed USD | CLI list-price estimate, not billed USD |');w('|---|---|---|---|---|---|---|---|---|---|---|')
 for ref,u in d['freeze']['usage'].items():
  c=d['freeze']['coverage'][ref];w(f"| {ref} / {u['model']} | {str(u['harness_counts'])} | {c['native_main']} | {c['old']} | {u['calls']} | {u['input_tokens']} / {u['output_tokens']} | {u['cached_input_tokens']} / {u['cache_creation_input_tokens']} | {u['reasoning_tokens']} | {u['usage_missing_calls']} | {u['billed_usd']:.2f} | {u['list_price_usd_not_billed']:.6f} |")
 for ref,u in d['freeze']['usage'].items():w(ref+' successful forecasts by harness: `'+json.dumps(u['successful_harness_counts'],sort_keys=True)+'`.')
 w('Input fields follow each CLI’s accounting semantics; cached tokens may be included in total input for one provider and reported separately for another. Reasoning counters unavailable from a provider are not evidence of zero thinking. Probe usage is recorded separately in logs/probe*.json and the gateway ledger. Fifteen canceled in-flight CLI requests have unavailable token counters and are excluded from measured token totals: seven Claude processes (Opus), five Antigravity processes (Carbon), and three processes recorded only as MainThread (model attribution not retained). Their count remains explicit; missing counters are not zero-token measurements. Only Stanford gateway calls use a pay-per-call key; their header costs, conservative budget charges, and failed-call reservations are retained in gateway_ledger.json. Subscription CLI list-price estimates are not charges. No Vals Claude, Llama 4, GPU inference, Sherlock, FarmShare, email, or external posting was used.')
 w('\n| Availability probe / model | Harness | Exit/status | Input / output tokens | Paid charge or reservation USD |');w('|---|---|---|---|---|')
 for q in d['freeze'].get('cli_probes',[]):
  u=q['usage'];w(f"| {q['model']} | {q['harness']} | {q['exit']} | {u.get('input_tokens','unavailable')} / {u.get('output_tokens','unavailable')} | 0 |")
 for q in d['freeze'].get('gateway_ledger',{}).get('probe_receipts',[]):
  u=q.get('usage',{});w(f"| {q['model']} | Stanford gateway | {q['status']} | {u.get('prompt_tokens','unavailable')} / {u.get('completion_tokens','unavailable')} | {q['cost_usd']:.6f} |")
 for q in d['freeze'].get('gateway_ledger',{}).get('calls',[]):
  if q['id']=='availability_probe':
   u=q.get('usage',{});w(f"| {q['model']} retry | Stanford gateway | {q['status']} | {u.get('prompt_tokens','unavailable')} / {u.get('completion_tokens','unavailable')} | {q['charge_usd']:.6f} |")
 w('Gateway total conservative charge/reservations (includes probes): `'+fmt(d['freeze'].get('gateway_ledger',{}).get('spent_or_reserved_unknown_usd',0))+'` USD; ceiling $25. Per-model header costs above exclude probes, which are itemized in the ledger.')
 w('Original Carbon R3 is INCONCLUSIVE / NOT_COMPUTABLE because complete forecasts are missing. This is an infrastructure result, not evidence for or against its distribution-tracking ability. Availability decisions and identities are frozen in REFERENCE_SELECTION.json. No Carbon distribution is replaced by a Sol distribution within one model row.')
 w('## Verification and limits')
 v=json.loads((E/'results/verification.json').read_text()) if (E/'results/verification.json').exists() else {'status':'PENDING'}
 w('Deterministic reproduction: `'+json.dumps(v,sort_keys=True)+'`. Eight synthetic unit checks cover parser invalid values, canonical loss parity, permutation conservation, Holm adjustment, decision branches and oracle behavior. The integration check verifies that pure between-task prediction fails the within-task control conjunction. Shared E80/E68 code reuse is not fully independent implementation validation. Forecast files and all input pins are checked before each scoring run.')
 w('Prior exposure: E69C/71/72/75–84 published test outcomes; E74/E82 fit on these tasks in other cross-validation folds. H3 contains task_12/task_13 demonstrations and is excluded. H4’s expert-derived conventions persist. Fresh sampling tests rerun stability under a fixed procedure; it cannot establish evaluation on never-inspected tasks. The complete leakage inventory is in E80 results.md (Prior exposure section), E74 PREREG.md and E82 PREREG.md. Fixed-map LOTO permutation controls are descriptive, not exact inference for a refitted learning pipeline. Small task counts and discrete within-task nulls limit power. CIs are conditional and no synthetic draws constitute new tasks or human ratings.')
 w('The per-provider system context is not identical: Claude has a no-tools wrapper and Codex/Antigravity carry their CLI contexts. Prompt seed is a fixed paraphrase identifier. Network isolation: host-level egress was not blocked or recorded. API inference necessarily reaches the Stanford gateway. Codex tool events are rejected, Claude tools are disabled, and gateway requests expose no tools; Antigravity CLI tool isolation is not independently verified. This is not an audited no-internet evaluation. Results concern these deployed model/harness combinations. Behavioral/proof correctness is not established by predicting human ratings, and predicting human ratings does not validate a judge-selection proxy.')
 w('## Comparison with E75–E84')
 same=[k for k,v in dec.items() if v['holm_corrected']=='INCONCLUSIVE'];different=[k+' '+v['holm_corrected'] for k,v in dec.items() if v['holm_corrected']!='INCONCLUSIVE']
 w('Relative to E80’s INCONCLUSIVE verdict: same verdict for '+(', '.join(same) or 'none')+'; different verdicts: '+(', '.join(different) or 'none')+'. These are different model references and a stricter control/multiplicity conjunction.')
 for frame_name in ['native_loto','old_loto']:
  q=d['frames'][frame_name]['methods'].get('R1:raw')
  if q:w('Fresh Astra raw, '+frame_name+': dRPS '+ci(q['drps'])+'; '+('a negative interval' if q['drps']['hi']<0 else 'a positive interval' if q['drps']['lo']>0 else 'an interval containing zero')+'. This directly accompanies the prior native-versus-old comparison without changing the mapped-reference primary verdict.')
 w('E80’s object was GPT-4.1 with a train-fit CE map, and its sealed result was INCONCLUSIVE. E85 changes the object to three freshly called frontier judges and adds multiplicity correction; compare the actual per-reference verdicts above, not a pooled claim about “the cert judge.” E75/E77 found frontier raw forecasts beat CONST within native_main but did not establish an old-pool win; E78’s transfer clause therefore failed. E85 reports both pools separately and pooled, with train-fit maps and fresh variants, so its numerical differences can reflect mapping, prompt variation, call variability, bootstrap seeds, and rater pools. E84 studied open-weight versus frontier and native versus verbalized formats; E85 has no open-weight inference or format causal comparison. E76/E81 concern gate-composition robustness, E79/E83 task/rater power, and E82 proxy selection; none is the E85 fixed-reference hypothesis. Those differences do not change E85’s registered verdicts.')
 w('## What failed last and handoff')
 w('Shared agents-config refresh repeatedly failed to write FETCH_HEAD because its /dfs filesystem was full; the existing local rules were read. E85 work and fresh clones reside on writable /lfs storage. Environment versions are pinned in ENVIRONMENT.json. See [HANDOFF.md](HANDOFF.md) for remaining independent QA after Dec 7, exact reproduction commands, and claims to attack. Any inference failures remain in their forecast attempt logs; no missing forecast is replaced by an invented distribution.')
 text=lines[0]
 for prev,line in zip(lines,lines[1:]):text+=('\n' if prev.startswith('|') and line.startswith('|') else '\n\n')+line
 (E/'results.md').write_text(text+'\n')
if __name__=='__main__':render()
