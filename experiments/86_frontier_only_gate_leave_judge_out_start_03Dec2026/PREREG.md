# 12-03-2026 — Exp 86 PREREG: the 13-judge gate rebuilt from frontier judges only, with leave-one-judge-out

Date: 12-03-2026 (America/Los_Angeles). Author: Claude Code experiment agent for ub9sc (ultimate_brando9), model claude-opus-5-5, lane stanford-claude, host skampere1 (user brando9). Attempt 1 of 3.
Written before any Exp 86 forecast is scored against human ratings. This file is never edited after it is pushed; later changes go to `AMENDMENTS.md` with time and reason.

## Question

The old 13-judge gate (Exp 58: Spearman of the label-free proxy `C_ms_gold` with a held-out human criterion across 114 configurations of 13 open-weight judges, bar rho >= 0.45 and permutation p < 0.05) passes narrowly (0.460) and is not stable: in E76/E81, 4 of 13 single-model drops and 36 of 78 pair drops fall below 0.45. It is built from older and open-weight judges. Does a gate built ONLY from frontier judges pass a preregistered, proper-score-first gate on the VeriBench human ratings, and is it stable when judges or whole models are left out?

## Prior outcomes are public (F2 disclosure)

Earlier results on these frontier judges and these 100 files are public and were read before this PREREG: E75/E77/E78/E84 (gpt-6-astra beats CONST on native_main, RPS about -0.036 vs CONST on 25 tasks; no win on the 25 task-disjoint `old` tasks, dRPS +0.0023 [-0.0618, +0.0663]); E76 B2 and E84 (validation-selected `h4_agy_opus` sealed-test dRPS vs CONST -0.0219 [-0.0507, -0.0055]); E81 (historical gate robustness REFUTED; native ensemble7 of older API judges worse than CONST). The sealed 10 test tasks of Exp 69C have therefore been looked at in earlier experiments; they are "sealed" in the sense that nothing in Exp 86 (panel, styles, aggregation, maps, selection) is chosen with them. No reference or hyperparameter of Exp 86 is chosen on test tasks: the panel and the aggregation rule are fixed below; the only fitted objects (CONST and the scalar-to-distribution maps of the RS/PW styles) are fit on train tasks only (sealed frame) or on the other 24 tasks (LOTO frame); the "best single frontier judge" comparator is selected by lowest RPS on the 5 validation tasks (sealed frame) or on the other 24 tasks (LOTO frame).

All Exp 86 forecasts are FRESH calls: every system prompt begins with a new line `[Exp 86 independent assessment, prompt-variant seed 86. Judge this item on its own.]`, so no request is byte-identical to E28/E77/E84 requests, and three of the four prompt styles are new. Old E28 H4 frontier outputs are used only as a labelled comparison arm.

## Data and splits (reused, not rebuilt)

- Ratings: 316 non-A1 VB-team human ratings on 100 files / 25 VeriBench VBV1 tasks (native_main), the frozen item histogram `experiments/72_rescore_frozen_forecasts_316_vb_ratings_start_01Dec2026/results/ratings_item_hist_N_live.csv` (as in E84; asserted n=100 files, 316 ratings, 25 tasks). No new ratings. Ratings are not read by the forecast runner.
- Files and prompts: the original VeriBench human-rating packet in trustworthy-theorem-judges Exp 09 (`rating_task_packet/main_rating_task`), the TTJ Exp 28 H4 zero-demo rubric builder `build_h4_bundle.py` (same full Python source, gold Lean file and agent Lean file the raters saw, no truncation).
- Split: the sealed Exp 69C task split (`experiments/69_proxy_target_proper_score/69b/scripts/common.py: SPLIT`): 10 train / 5 validation / 10 test tasks. Test tasks: task_03, 04, 08, 09, 11, 12, 13, 18, 20, 24.
- Frames: (S) sealed: fit on 10 train tasks, select on 5 validation tasks, score on 10 test tasks (40 files). (L) 25-task leave-one-task-out (LOTO): for each task, CONST, maps and selections are fit on the other 24 tasks and the held-out task is scored; 100 files.

## The frontier-only panel (13 judge configurations, frozen here)

Probes on 12-03-2026 (one-token, `probe/` logs, outside the repo): gpt-6-astra answers through Codex CLI; claude-opus-5-5 through Claude Code CLI with the Stanford (su) subscription and through agy; gemini-4-carbon-high, gemini-4-neon-high and claude-sonnet-5-5-high through agy; grok-4.7 high through the Grok CLI; gpt-6.1-sol and claude-fable-5-1 only through the pay-per-call Stanford gateway (gpt-6.1-sol: "not supported when using Codex with a ChatGPT account"; claude-fable-5-1 on the Claude CLI: "Usage credits are required" — not used, since that would trigger paid overflow). gemini-4-argon is NOT available: agy no longer lists it and the gateway returns 403. Next frontier Gemini models used instead: gemini-4-carbon-high and gemini-4-neon-high.

| id | model | harness | style |
|---|---|---|---|
| C01_astra_PF | gpt-6-astra, reasoning high | Codex CLI `codex exec`, ChatGPT plan (`~/.codex-stanford`) | PF |
| C02_astra_RS | gpt-6-astra, reasoning high | Codex CLI | RS |
| C03_astra_COT | gpt-6-astra, reasoning high | Codex CLI | COT |
| C04_opus_PF | claude-opus-5-5, effort high | Claude Code CLI `claude -p --tools ''`, Stanford subscription | PF |
| C05_opus_RS | claude-opus-5-5, effort high | Claude Code CLI | RS |
| C06_opus_PW | claude-opus-5-5, effort high | Claude Code CLI | PW |
| C07_carbon_PF | gemini-4-carbon-high | Antigravity CLI `agy -p` | PF |
| C08_carbon_COT | gemini-4-carbon-high | Antigravity CLI | COT |
| C09_neon_PF | gemini-4-neon-high | Antigravity CLI | PF |
| C10_neon_PW | gemini-4-neon-high | Antigravity CLI | PW |
| C11_sonnet_PF | claude-sonnet-5-5-high | Antigravity CLI | PF |
| C12_grok_PF | grok-4.7, effort high | Grok CLI `grok -p --tools ''` | PF |
| C13_sonnet_RS | claude-sonnet-5-5-high | Antigravity CLI | RS |

6 distinct frontier models (astra 3 configs, opus 3, carbon 2, neon 2, sonnet 2, grok 1).
claude-fable-5-1 and gpt-6.1-sol are NOT in the gate panel. Both are reachable only through the pay-per-call Stanford gateway. A one-file pilot of claude-fable-5-1 PF (train-task file item062, 9,350 prompt + 891 completion tokens, 0.138 USD at the Anthropic list price 10 / 50 USD per million tokens) gives an estimated 23.2 USD for 100 files (4.40 M prompt characters at 2.35 characters per token), above the 20 USD per-run cap inside the 25 USD experiment cap shared with four sibling experiments. gpt-6.1-sol has no price card on the host, so its cost cannot be bounded beforehand. Instead, claude-fable-5-1 PF runs as an EXTRA single-judge comparison arm on the 40 sealed-test files only (`X_fable_PF`, gateway, counted, runner cap 12 USD estimated); it never enters the gate, the selection or any drop. It is compared with the panel aggregate and CONST on the sealed frame only.
Preregistered missing-configuration rule: see "Calls" below (incomplete configurations are excluded, never imputed).

Prompt styles (`scripts/prompts86.py`; same rubric, conventions and three files in every style):
- PF probability forecast: TTJ E28 H4 verbatim (JSON with `score_distribution` over 0..5). Forecast = the stated distribution.
- RS rubric score: the distribution request removed; JSON with integer `final_score_0_5`. Forecast = cumulative-logit ordinal map (`fit_ce_ordinal`, E68 metrics) of score/5, fit on training ratings of the frame.
- PW pairwise-to-rating: agent-vs-gold comparison; JSON with `p_mostly` = P(score >= 4) and `p_partial` = P(score >= 2) (monotone repair if inverted). Scalar = (p_mostly + p_partial)/2; forecast = the same train-fit ordinal map.
- COT chain of thought then forecast: free-text ANALYSIS first, then the PF JSON. Forecast = the stated distribution.
Parsers: `scripts/parse86.py` (last valid JSON object; TTJ E28 acceptance rule |sum-1| <= 0.05, renormalized). Internet: evaluation type "no internet" is NOT enforced at the network level on these CLIs; tools are disabled where the CLI allows (`claude --tools ''`, `grok --tools ''`, Codex read-only sandbox in an empty directory, agy in an empty directory, gateway: plain chat completion). Results will say "internet not blocked at network level; tools disabled (claude, grok), read-only sandbox (codex), agy default tools in an empty directory".

Calls: up to 13 x 100 = 1,300 calls, 8 parallel per configuration, up to 2 retries, response cache on disk keyed by (config, item_id, prompt sha256, seed 86); a restart resumes. A configuration is COMPLETE if it has a valid parsed forecast for all 100 files. If a configuration has fewer than 100 valid files after its retries, it is excluded from the panel (never imputed) and the exclusion is reported; the gate is then computed on the complete configurations, and if fewer than 5 distinct models remain complete the verdict is INCONCLUSIVE.

Freeze: before scoring, every forecast file's SHA-256 is written to `results/frozen_forecasts.json` and committed (AMENDMENTS.md records the freeze time and commit). Scoring asserts these hashes.

## Aggregate forecast (the gate's forecast)

Primary: equal-weight linear pool (arithmetic mean) of the 13 configuration distributions on each file (RS/PW configs enter through their frame-specific train-fit maps). Sensitivity (not verdict-bearing): equal-weight logit (geometric) pool, and pool of PF/COT configs only (no fitted maps).

## Metrics (proper-score first)

Per file: normalized expected individual-rating RPS, CE in nats (E68 floor), TVD against the item histogram (`experiments/68_*/scripts/metrics.py: per_item_losses`, via E72 `run_exp72.py`). Equal file weights within task, equal task weights. Intervals: 95% task-cluster percentile bootstrap, 10,000 draws, seed 86; paired differences use the same task draws. Secondary columns only: file-level Spearman and Pearson of the forecast expected score with the human mean rating (task-cluster CIs), and the old gate bar 0.45 applied to that Spearman.

Baselines in every comparison: CONST = training-set marginal (alpha 0.5 smoothing, `fit_const`) of the frame; strong simple baseline = `length_ratio_baseline` (train-fit ordinal map of the capped length-ratio feature, E72/E84); extra arm = `ref_gpt41_cemap` (GPT-4.1 with train-fit CE map, EXTRA ARM, not frontier).

## The new gate (G86), primary decision

PASS(frame) iff dRPS = RPS(aggregate) - RPS(CONST) has 95% CI upper bound < 0, AND the dCE point estimate < 0, AND the dTVD point estimate < 0 ("CE and TVD agree").
G86 PASS iff PASS(sealed 10 test tasks) AND PASS(25-task LOTO).

## Stability analyses (each recomputes the whole pipeline with the dropped configurations removed; same bootstrap draws)

- Leave-one-judge-out: 13 single-configuration drops.
- Leave-one-MODEL-out: 6 drops (all configurations of a model removed).
- Leave-two-out: all 78 configuration pairs (sensitivity, not 78 independent tests).
- Random subsets of sizes 3, 5, 8: 2,000 uniformly sampled subsets each (seed 86); report the fraction passing G86 and the distribution of sealed dRPS.
- Influence table: change in sealed and LOTO dRPS when each configuration is dropped.
- Floor: a drop "keeps the pass" iff it passes G86 in both frames; the preregistered floor is the pass condition itself (dRPS CI upper bound below 0 in both frames, CE and TVD point estimates below 0).

## Hypotheses and numeric decision rule

H1 (frontier-only gate is correct and robust): G86 passes on the full panel AND at least 12 of 13 single drops keep the pass AND all 6 leave-one-model-out versions keep the pass.
F1 (not robust): two or more single drops lose the pass, or any leave-one-model-out version loses the pass.
Verdict (literal):
- SUPPORTED: H1 holds.
- REFUTED: G86 passes on the full panel but F1 fires; OR G86 fails and in at least one frame the aggregate is significantly WORSE than CONST (dRPS CI lower bound > 0).
- NOT SUPPORTED: G86 fails on the full panel without significant harm (some dRPS CI includes 0, or CE/TVD disagree).
- INCONCLUSIVE: fewer than 5 distinct models have complete configurations, or the forecasts cannot be frozen before scoring.
(With 13 configurations, "exactly one single drop loses the pass and all model drops keep it" is still SUPPORTED, as H1 says.)

Branch sentences (to be written in results.md according to the branch that occurs):
- SUPPORTED: "A frontier-only panel beats the constant forecast on proper scores on both the sealed 10 tasks and 25-task LOTO, and keeps that under every single-judge and every whole-model removal; unlike the old open-weight gate, this gate is not carried by one judge. This is evidence about agreement of judge forecasts with these 316 ratings on these 25 tasks, not about task-disjoint transfer (E75/E77) or about the label-free proxy."
- REFUTED (fragile): "The frontier-only panel passes, but its pass depends on which judges are in it: <n> single drops / model <m> lose it. Like the old gate, it should not be cited as robust evidence that the judge proxy is correct."
- REFUTED (harmful) / NOT SUPPORTED: "A frontier-only panel does not beat the constant forecast on proper scores in <frame>. A gate built from frontier judges does not certify the judge on these ratings."
- INCONCLUSIVE: "Too few frontier models answered to build the panel; no gate verdict."

## Secondary and comparison analyses (not verdict-bearing)

1. Old-gate statistic, secondary: file-level Spearman of aggregate expected score vs human mean, with the 0.45 bar, for full panel and every drop. E58's `C_ms_gold` meta-correlation cannot be computed for new frontier configurations without missing-specification probe ladders (E81: NOT_COMPUTABLE); as a label-free analogue we report, across the 13 configurations, Spearman of a label-free proxy (leave-self-out peer agreement: Spearman of the configuration's expected scores with the mean expected score of the other 12 configurations over all 100 files; uses no ratings) with the criterion (minus sealed-test RPS of that configuration), with a configuration-permutation p (10,000 permutations) and the 0.45 bar. Exploratory; 13 units only.
2. Old 13-judge gate on the same tasks: the E58 forecasts do not exist on these 100 files (E81), so a paired comparison with the old gate's forecasts is NOT COMPUTABLE. Paired comparisons instead against (a) an older-judge ensemble on the same 100 files: equal-weight linear pool of the seven E72 panel-A forecasts (GPT-4.1, GPT-4.1-mini, GPT-5.4, GPT-5.4-mini, Qwen3-8B, GPT-4.1 CoT, GPT-5.4 CoT; EXTRA ARMS, the E81 ensemble7 inputs; arithmetic pool reconstruction), (b) the old frozen frontier H4 outputs (E28 h4_codex_astra, h4_agy_opus, h4_agy_argon; equal pool; labelled old-output comparison arm), (c) the best single frontier configuration (selection rule above), (d) CONST, length_ratio_baseline, ref_gpt41_cemap.
3. Logit pool and PF/COT-only pool sensitivities.
4. Per-configuration table (RPS/CE/TVD, dRPS vs CONST) for all 13 configurations.

## Scripts (exact)

- `scripts/prompts86.py --write` (prompt manifest), `scripts/run86.py --configs <ids>` (forecast calls), `scripts/parse86.py`.
- `scripts/freeze86.py` (writes `results/frozen_forecasts.json`, SHA-256 of each forecast file, coverage).
- `scripts/score86.py` (all scoring; asserts frozen hashes; writes `results/summary86.json`, `results/drops.csv`, `results/pairs.csv`, `results/subsets.json`, figures with grid), `scripts/render86.py` (tables for results.md), `tests/test86.py` (parser and metric unit tests).
Seeds: bootstrap 86 (10,000 draws), subsets 86, permutations 86.

## Power note

From E84/E76, single frontier judges have sealed dRPS vs CONST about -0.02 with 95% CI half-width about 0.02 on 10 test tasks (e.g. -0.0219 [-0.0507, -0.0055]); E74 shows 94-96% of variance is between tasks, so 10 test tasks is the binding limit. If the pool's true effect is about -0.02, the sealed CI upper bound is expected near -0.005, so a pass is plausible but not assured (roughly 50-75% power); a fail with dRPS point < 0 would be NOT SUPPORTED, not evidence of no effect. LOTO uses 25 tasks and has more power, but its fits overlap. Drops of one configuration out of 13 change the pool by about 1/13, so robustness failures would indicate a gate sitting at its boundary. Rating counts (316) are not independent task counts.

## Budget and stop

Plan usage first (Codex, Claude CLI on the Stanford subscription, agy, grok). Pay-per-call: Stanford gateway, claude-fable-5-1 only (extra arm, 40 sealed-test files + the 1-file pilot), estimated with the Anthropic list price (10 / 50 USD per million input / output tokens), runner cap 12 USD estimated, experiment cap 25 USD; tokens and cost counted per model in results.md. No Vals Claude, no usage credits, no overage. Stop when results.md is committed or at 7 hours wall clock (start 07:50 PST, hard stop 14:50 PST), whichever is first.
