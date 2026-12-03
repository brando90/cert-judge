"""12-03-2026 Write E88 handoff from measured artifacts, no model calls."""
from pathlib import Path
import json,datetime
E=Path(__file__).resolve().parents[1]
s=json.loads((E/'results/scored/summary.json').read_text());u=json.loads((E/'results/usage.json').read_text())
passing='; '.join(h['model']+' / '+h['predictor']+' / '+h['pool'] for h in s['planned_hypotheses'] if h['verdict']=='SUPPORTED') or 'none'
spent=sum(v['paid_usd'] for v in u.values())
text=f'''# 12-03-2026 — Exp 88 handoff
Date: 12-03-2026. As of {datetime.datetime.now().astimezone().isoformat()}.

Verdict: **{s['verdict']}**, under immutable PREREG.md (8abdbe0f). No result overrides a failed or unavailable gate.

Passing comparisons: {passing}. No old-pool predictor passes. The scope is one forecaster and one rater pool; general correctness certification remains unestablished. See [results.md](results.md) for all 42 literal verdicts and the control caveats.

## What ran
Host skampere1, user brando9, lane personal-codex. Implementation: Codex, gpt-6-astra configured ultra. Forecasts: Codex CLI gpt-6-astra high; Claude Code claude-opus-5-5 high through Stanford then personal included plans (same-model Antigravity fallback on plan failure); Antigravity gemini-4-carbon-high (incomplete, replaced on availability/budget grounds); Stanford gateway gpt-6.1-sol high (4,096 output-token cap). Analysis: deterministic CPU Python, no model call. Model readings, no new Lean checks, no DT. Prior native compile/test features are E82 measured elaboration records.

Coverage: `{json.dumps(s['coverage'])}`.
Counted API spend: **${spent:.6f} / $25**. Tokens and accounting receipts: results/usage.json, results/gateway_probes.json and results/sol_ledger.json. Included-plan counts are lower bounds: initial probe logs were overwritten, and at most 24 in-flight requests were interrupted during two infrastructure restarts. Gateway probes and Sol forecasts are counted in gateway_probes.json and sol_ledger.json; no Vals Claude. No credits bought or extra plan usage enabled.

## Reproduce
From this folder, with the read-only trustworthy-theorem-judges input clone at ../../../ttj, pinned to commit 00a001f3503dbeb66496c51f64c5336b48dc7bb0 (verified in input_audit.json):
```
OPENBLAS_NUM_THREADS=1 python3 scripts/test88.py
OPENBLAS_NUM_THREADS=1 python3 scripts/analyze88.py --out results/scored
OPENBLAS_NUM_THREADS=1 python3 scripts/analyze88.py --out results/reproduced
python3 scripts/report88.py
python3 scripts/verify88.py
```
The frozen requests/cache/logs and feature manifest are checked before scoring. Do not rerun freeze88.py or regenerate model responses into the frozen cache. A new experiment/amendment is needed for new forecasts. The original old-packet reconstruction also used the existing read-only veribench_vb100_phase7 input files, all matched to E28 SHA-256; full rendered requests retain the exact payloads used.

## Unfinished and limitations
- File-level certified-property index unavailable for these exact fresh judge/file pairs; historical judge-level constants do not replace it.
- Opus stopped at 752/875 valid forecasts because the remaining included-plan routes exceeded their applicable allowance gates. Native Opus has only six complete tasks and is excluded by the registered minimum; old Opus has 24. Native three-judge disagreement is unavailable; old comparisons use shared support. Any failed/missing forecasts remain unmeasured, reported in coverage. Native and old use different rater pools and earlier H4 convention development saw human information.
- Task-bootstrap intervals are conditional on fitted overlapping cross-validation models and fixed observed rating distributions; they do not reproduce all training uncertainty or represent unseen rater pools.
- The repository-wide layout check at 13:33 PST flags unregistered sibling E89/E92 directories; E88 is not flagged. See results/layout_check_final.json. Do not repair another experiment from this checkout.
- The Grok 4.7 high-requested connectivity probe answered OK, but no Grok forecast arm was selected; Opus was retained where its complete-task support was available.
- No outside-repository report, email, Google Doc, message, pull request or issue was created. Only E88 files and its registry entries were edited in cert-judge.

## Independent review after 12-07-2026
Not run in this attempt. Suggested reviewers: Gemini Carbon high via Antigravity; Claude Opus 5.5 high via Claude Code included plan; Codex gpt-6-astra xhigh via Codex CLI; Grok 4.7 high via existing Grok CLI. Keep the scientific model pins and $25 total cap; no paid overflow.
Claims to attack:
1. Verify all 525 source/reference/candidate hashes, task joins, prompt reconstruction difference from E77, and five independent fresh calls rather than reused responses.
2. Check model/account identities, actual tool use in transcripts, response parsing, missingness exclusions and all complete-five support counts.
3. Recompute individual-rating RPS, CE floor and TVD; distinguish noise-floor loss from avoidable judge error.
4. Check that standardisation, ridge-alpha choice and coverage cutoff never see outer-task labels; all files of a task stay together, and 20 repeats are not independent observations.
5. Recompute the selective risk ratio including fully abstained tasks, paired task bootstraps, Spearman >0.2 gate, centered-bootstrap joint p, and Holm over all 42 comparisons including unavailable entries.
6. Attack conditional-CI coverage under overlapping fits, the Monte Carlo stability of the two approximately 0.042 Holm p-values from 2,000 draws, historical prompt-development exposure, cutoff instability, selection on output availability, and any inference from one rater pool to another.
7. Recheck shuffled task-block controls, random abstention and the explicitly label-informed task oracle. A predictor passing H1 is not proof of semantic correctness or general certification.
8. Reconcile every report number with summary.json and the separate reproduction, plus lower-bound token accounting and conservative gateway probe charges.
9. Audit the fixed random-abstention RPS interval just below zero and the negative shuffled-target associations for the passing Sol features. These controls are descriptive and do not override the registered H1 gate; determine whether they reveal limitations in conditional inference.

Retain this checkout until unique local included-plan session records and raw attempts are safely preserved; E88 owner is responsible for cleanup. Do not touch the dirty canonical cert-judge checkout or sibling experiments.
'''
(E/'HANDOFF.md').write_text(text)
