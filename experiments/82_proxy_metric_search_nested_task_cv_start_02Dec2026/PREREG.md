# PREREG: Experiment 82 — proxy-metric search with task-level nested selection (12-02-2026)

**Doc link:** <https://github.com/brando90/cert-judge/blob/main/experiments/82_proxy_metric_search_nested_task_cv_start_02Dec2026/PREREG.md>

Date: 12-02-2026 (America/Los_Angeles). Written 12-02-2026 about 21:30 PST, before any script in this folder scored a forecast against a human rating.
Author and harness: Claude Code, model `claude-opus-5-5`, lane `s2-personal-claude`, host skampere2 (snap), for ub9sc (attempt 1).
Compute: deterministic CPU code; one label-free Lean v4.22.0 elaboration pass over the 100 rated candidate files (CPU) to measure visible-test pass fractions. Planned model calls: 0 (all judge forecasts already exist). Planned API spend: $0 (cap 60 USD; any call would be counted in results.md).
Independence: written before reading Grok Bot's cert-judge Experiments 75 to 79 (none was on `main` at `f61a626`, and I have not opened any of their folders).

## 1. What I saw before writing this

- Read: `AGENTS.md`, `experiments/README.md`, Exp 72 `PREREG.md`, `README.md`, `results.md` (its published tables, including the N=316 LOTO and sealed-split numbers for the 69B, 71B, H2, H3, h4 judges and the deterministic baselines), Exp 69 README and `common.py`, Exp 68 `metrics.py`, Exp 70 README and `study4_native_main_bridge.csv`, Exp 71 RESULTS headlines, and the launch brief's summary of Exps 73 and 74.
- So I know the published aggregate numbers (for example: on 25-task LOTO the h4 frontier judges have RPS about 0.038 to 0.042 against CONST 0.074; 69B single-token judges after ce_map do not beat CONST). I have not run any scoring of my own, and I have not looked at per-item human histograms against any proxy.
- Inventory (read-only, no scoring) of the label-free per-file inputs listed in section 3.

## 2. Question

Brando: "hopefully cert judge works and we can find a good proxy metric". A proxy metric is a cheap automatic score (no human in the loop at prediction time) that, after a mapping fitted only on training tasks, gives a forecast of the human 0 to 5 rating distribution of a VeriBench (VBV1) Lean file on unseen tasks.

Q1: When the proxy and its mapping are chosen by a procedure that never sees the test tasks, does the chosen proxy beat (a) the constant marginal forecast CONST and (b) a strong simple tests baseline, on RPS, with CE and TVD agreeing?
Q2: Which proxies rank best, with intervals corrected for the number of candidates tried?
Q3: Does the label-free certified-property index (`C_ms_gold` and the Exp 70 proper-score indices), used as a judge selector, pick a good proxy?

## 3. Data, splits and pinned inputs

Repos: `cert-judge` at `f61a6261ca734e52c1263b3117e2f2fb74eceaff`; `trustworthy-theorem-judges` (TTJ) at `1fc20aa203491319aa1df048ce2cf4318421d95b` (fresh clones under `/lfs/skampere2/0/brando9/at3859/work_E82/`).

Human ratings (target): `experiments/72_rescore_frozen_forecasts_316_vb_ratings_start_01Dec2026/results/ratings_item_hist_N_live.csv` (sha256 `c018516428bb471b7fa462435d9e5841938fc2d0a0c69ad52c839b797c5afcea`): per-item histograms of 316 non-A1 ratings on 100 files, 25 tasks, read 12-01-2026 11:47 PST. No raw rating rows and no rater names are used or written.

Splits: Exp 69C sealed split from `69b/scripts/common.py` (sha256 `92e4e708...`): 10 train / 5 validation / 10 test tasks.

Metrics code reused verbatim: Exp 68 `metrics.py` (sha256 `e3b0e986...`): `rps_item`, `ce_item` (floor 1e-12), `tvd_item`, `fit_const`, `fit_ce_ordinal`, `fit_pearson_gauss`, `binned_repeats_to_probs`, `spearman_corr`, `pearson_corr`.

Per-file proxy inputs (all cover 100/100 files unless the run log says otherwise; a missing input is logged, never filled):

| Input | Path (sha256 prefix) | Produced by | Uses human ratings? |
|---|---|---|---|
| 69B native 6-class judges `api_gpt_4_1`, `api_gpt_4_1_mini`, `api_gpt_5_4`, `api_gpt_5_4_mini`, `snap_qwen3_8b` | CJ 69b `forecasts_all_measured.jsonl` (`679ca9e3`) | OpenAI API digit logprobs; vLLM Qwen3-8B | no |
| 71B two-stage judges `api_gpt_4_1_cot`, `api_gpt_5_4_cot` | CJ 71 `forecasts_*_cot.jsonl` (`774bcd51`, `3d89afd6`) | OpenAI API | no |
| H2 `H2_astra`, `H2_opus` (3 repeats each) | TTJ 27 `judge_scores_h2_11-24-2026.csv` (`f659f35e`) | gpt-6-astra (Codex CLI), claude-opus-5-5 (Claude Code) | no |
| h4 `h4_codex_astra`, `h4_agy_opus`, `h4_agy_argon` (verbalized 6-class) | TTJ 28 `h4_*_11-26-2026.jsonl` (`90a9a790`, `9bdaa647`, `3d7a096c`) | gpt-6-astra (Codex), claude-opus-5-5 (agy), gemini-4-argon-high (agy) | no ratings in context; the prompt carries 4 general rating conventions written from rater practice (mild leak risk, disclosed) |
| Qwen zero-shot digit logits `qwen3_4b_zs`, `qwen3_8b_zs` | TTJ 28 `qwen3_{4b,8b}_logit_6144.json` (`df50531c`, `64663b3b`) | Qwen3-4B-Instruct-2507, Qwen3-8B (open weights, H4 user message) | no |
| H3 `H3_astra_native_probs` | TTJ 27 `h3_features_{trainval,test}` (`2f2e6c5a`, `50ae8b64`) | gpt-6-astra with 4 rated demos from other tasks plus a rating base rate | **yes (in context)**: LEAK-RISK |
| Structural features (`n_gold_theorems`, `n_cand_theorems`, `thm_ratio`, `excess_thm_log`, `cand_sorry_count`, `cand_lines`, `gold_lines`, `ident_jaccard`, `stmt_seq_sim`, `edit_similarity`) | TTJ 28 `structural_features_11-26-2026.csv` (`d5592f66`) | deterministic code | no |
| Lean compile pass/fail | TTJ 09 `support/LEAN_COMPILE_STATUS_MAIN_PACKET.json` (`b7bab389`) | Lean v4.22.0 | no |
| Visible-test pass fraction (new, section 4.1) | computed here | Lean v4.22.0 + Mathlib `79e94a09` on CPU | no |
| Judge-level label-free indices `C_ms_gold`, `P_e42_fullcov_brier`, `P_dsti_proper` | CJ 70 `study4_native_main_bridge.csv` (`2e48443a`) | Exp 39/42/70 | no (per judge, not per file) |

Known excluded inputs (logged as not usable): Exp 29 `candidate-fsc-v1`, Exp 34 nested-CV forecasts and Exp 28 LoRA cv5 predictions (fitted on human ratings with other fold assignments, so their training folds contain my test tasks; used only in a labelled sensitivity row if at all, never in the selection pool); Exp 67 `P8_STRICT_B` per-file outputs (never committed); per-file values of the certified trust index / `C_ms_gold` / Exp 66 behavioral index / Exp 06-10 and 58-61 cert indices (these are judge-level quantities; no per-file value exists for these 100 files).

## 4. Candidates

### 4.1 Base scalar proxies (one number per file)

- Judge expected scores (0 to 5): the 7 Panel A judges, `H2_astra`, `H2_opus` (median of 3 repeats), the 3 h4 judges (`final_score_0_5`, as in Exp 72), `qwen3_4b_zs`, `qwen3_8b_zs` (`expected_score`), and `H3_astra_native_probs` (LEAK-RISK pool only).
- Aggregates: `AGG13` = mean of the 13 Exp 72 judge expected scores (7 Panel A + H2 x2 + H3 + h4 x3; LEAK-RISK pool because of H3); `AGG12` = the same without H3 (primary); `AGG_FRONTIER5` = mean of `H2_astra`, `H2_opus` and the 3 h4 judges.
- Heuristics: each structural feature above; `edit_similarity_seqmatcher`, `edit_similarity_levenshtein`, `length_ratio_capped` (Exp 72 definitions); `n_examples` (count of `example` declarations in the candidate); `compile_ok` (0/1).
- Tests baseline: `test_pass_frac` = among the candidate's `example` declarations, the fraction with no Lean error reported inside the declaration's line range, from one `lake env lean <file>` run per file in `/lfs/skampere2/0/brando9/vb107_lean/lean_project` (same toolchain v4.22.0 and Mathlib rev `79e94a09` as the packet), 900 s timeout. A file with zero examples gets `test_pass_frac = compile_ok`; a timeout or a file-level error before any example (for example a failed import) gets 0 and is logged. This is label-free; it is computed after this PREREG is pushed.
- Control: `seeded_random_uniform` (seed 69, Exp 72 definition).

### 4.2 Maps (each fitted on training tasks only)

For each base scalar `s`: `ce_map` (cumulative-logit, `fit_ce_ordinal`), `pearson_map` (`fit_pearson_gauss`), `iso_map` (isotonic regression of the individual ratings on `s`, increasing, then a discretized Gaussian with the training residual SD floored at 0.3, same discretization as `fit_pearson_gauss`; if the training Spearman of `s` with ratings is negative the isotonic fit is decreasing).
For judges with native 6-class probabilities (Panel A, h4, H3, Qwen zero-shot; H2 via `binned_repeats_to_probs(alpha=0.5)`): also `raw` (no fit) and `temp_map` (p proportional to p_native^(1/T), then mixed with the training CONST with weight w in [0,1]; T in [0.05, 20] and w fitted by minimizing training cross-entropy, L-BFGS-B).
Multi-feature candidates: `MULTI_JUDGE5` = multivariate cumulative-logit on standardized `H2_astra`, `H2_opus`, 3 h4 expected scores (L2 1e-2) — a within-fold refit of the Exp 29 idea; `MULTI_HEUR` = the same model on standardized `thm_ratio`, `cand_sorry_count`, `compile_ok`, `test_pass_frac`, `edit_similarity`, `cand_lines/gold_lines`.
Ensembles: `ENS_UNIFORM_F5` = uniform mixture of the `ce_map` forecasts of the 5 frontier judges; `ENS_SIMPLEX_F5` = mixture weights on the simplex minimizing the RPS of inner out-of-fold `ce_map` forecasts (on training tasks only).

Primary pool = every candidate above except anything built from H3. LEAK-RISK pool = primary + H3 candidates + `AGG13` (reported separately). The exact candidate count is written by the script to `results/candidates.json` and reported in results.md.

### 4.3 Baselines and controls (in every comparison)

- `CONST`: training-set marginal (`fit_const`, Laplace 0.5), refit on each training set.
- `UNIFORM`: 1/6 on each score.
- Strong simple baseline `STRONG_TESTS` = `test_pass_frac` with `ce_map`. If `test_pass_frac` cannot be computed for at least 95 of the 100 files, `STRONG_TESTS` falls back to `compile_ok` with `ce_map` and results.md says so.
- Second strong simple baseline `STRONG_HEUR` = the judge-free heuristic candidate (sections 4.1 heuristics, `MULTI_HEUR` included) chosen by the same inner loop restricted to judge-free candidates.
- Pipeline controls: `seeded_random_uniform` (all maps), and a permutation control: the best fixed candidate's scalar permuted across files (20 permutations, seeds 8200 to 8219), scored by the same 20x5 CV.

## 5. Procedures

### 5.1 Nested task-level cross-validation (primary)
Outer: 25 tasks split into 5 folds of 5 tasks, repeated R=20 times; repeat r uses `numpy.random.default_rng(8200 + r).permutation(sorted tasks)`. Inner (on the 20 outer-train tasks): 5 folds of 4 tasks, one partition per outer fold, `default_rng(9000 + 100*r + k)` for outer fold k. Inner criterion: mean over inner-test tasks of per-task mean RPS (equal task weight), pooled over inner folds. `P*` = argmin of the inner criterion over the primary pool; it is refit on all 20 outer-train tasks and scored on the 5 outer-test tasks. CONST, `STRONG_TESTS` and every fixed candidate are fitted and scored on the same outer folds. Ties broken by candidate name order.
Per-task loss = mean over the 20 repeats of that task's per-item mean loss (each task is in the outer test exactly once per repeat). A difference `A - B` is the 25-vector of per-task differences.

### 5.2 Sealed split
The same inner selection runs on the 15 non-test tasks (train plus validation; 5 folds of 3 tasks, 20 inner partitions `default_rng(8300 + r)`, criterion averaged). The chosen candidate and all baselines are refit on those 15 tasks and scored on the 10 sealed test tasks. (Exp 72 fitted on the 10 train tasks only; I fit on 15 because my selection is internal; results.md also reports CONST fitted on the 10 train tasks for comparison.)

### 5.3 Intervals
Task-cluster bootstrap over tasks (25 in nested CV, 10 on the sealed split) of the mean per-task difference, B = 10,000, `default_rng(82)`, percentile 95% intervals. RPS, CE, TVD differences use the same draws. Spearman and Pearson (secondary) of the forecast expected score with the item mean human rating, pooled over outer-test predictions of one repeat-average (each item's expected score averaged over repeats), with the same task bootstrap; within-task (task-demeaned) Pearson as a diagnostic.

### 5.4 Multiplicity
For the ranked list of fixed candidates (primary pool, each scored by the 20x5 CV, no selection), simultaneous 95% intervals for dRPS versus CONST by the max-|t| bootstrap: t_c* = (mean_c* - mean_c) / se_c over the same 10,000 task draws, q = 0.95 quantile of max_c |t_c*|, interval mean_c ± q se_c. Also Holm-adjusted one-sided bootstrap p-values, p_c = (1 + #{b : mean_c*_b - mean_c <= mean_c}) / (B + 1) (centred bootstrap null; small when mean_c is clearly negative), reported as a column. The nested `P*` result needs no extra correction (selection is inside the loop) and is the primary test.

### 5.5 Selection regret
Regret = nested-CV RPS of `P*` minus the 20x5-CV RPS of the best fixed primary candidate in hindsight (same outer folds), with a task-bootstrap interval (the hindsight winner fixed, so the interval is optimistic and labelled as such). Also reported: which candidates `P*` chose across the 100 outer folds (counts), and for the sealed split the single chosen candidate and its rank among all candidates on the sealed test.

## 6. Hypotheses, falsifiers and the decision rule

H1 (a good proxy exists and is found without touching test tasks): all of
- (N1) nested CV: `P*` minus CONST dRPS mean < 0 and 95% CI hi < 0; mean dCE < 0 and mean dTVD < 0;
- (N2) nested CV: `P*` minus `STRONG_TESTS` dRPS mean < 0 and CI hi < 0; mean dCE < 0 and mean dTVD < 0;
- (S1) sealed split: the chosen candidate minus CONST: dRPS mean < 0 and CI hi < 0; mean dCE < 0 and mean dTVD < 0;
- (S2) sealed split: the chosen candidate minus `STRONG_TESTS`: same as S1.

F1 (no good proxy at this data size): `P*` dRPS vs CONST has CI hi >= 0 in nested CV AND no primary-pool fixed candidate has a max-|t| simultaneous dRPS-vs-CONST interval with hi < 0.

Verdict (literal):
- **SUPPORTED** if N1, N2, S1, S2 all hold.
- **REFUTED** (F1 holds) if F1 holds.
- **NOT SUPPORTED** otherwise, naming the failed clause(s).
- **INCONCLUSIVE** only if a required input is missing so that N1 or S1 cannot be computed.

H2 (certified-property index as a label-free selector; this is the "does the cert judge pick a good proxy" test): `CERT_PICK` = among judges with a `C_ms_gold` value in Exp 70 Study 4, the LLM judge with the largest value (expected: `H2_opus`, 0.994), mapped with `ce_map` (fixed, not selected). H2 holds if `CERT_PICK` beats CONST in nested CV (dRPS CI hi < 0, CE and TVD means < 0) AND is not worse than `P*` by more than 0.003 RPS (CI hi of `CERT_PICK - P*` < 0.003). F2 (the index is fooled): `CERT_PICK_WITH_CONTROLS` (the same rule over LLM judges plus the Exp 70 deterministic controls; ties at the maximum broken by name) picks a deterministic control, and that pick does not beat CONST (dRPS CI hi >= 0). Also reported: the picks by `P_e42_fullcov_brier` and `P_dsti_proper`.

Sensitivities (reported, do not change the verdict): LEAK-RISK pool; pool without h4 (strictly no rater-practice text in prompts); maps restricted to `ce_map`; `STRONG_HEUR` in place of `STRONG_TESTS`; CONST fitted on the 10 train tasks on the sealed split.

## 7. Power note

From Exp 72 (N=316): frontier `ce_map` dRPS vs CONST on 25-task LOTO is about -0.03 with 95% width about 0.035 to 0.040 (SE about 0.009 to 0.010), so the minimum detectable effect at 80% power and two-sided 0.05 is about 2.8 SE, 0.025 to 0.028: a frontier-level effect sits near that limit for one comparison, and a max-|t| correction over about 100 to 150 candidates (critical value likely 3 to 3.5) needs about 0.035 to 0.04. 69B-level effects (about 0.002 to 0.005) are far below detectability. On the 10-task sealed split frontier widths were about 0.018 (SE about 0.0046, MDE about 0.013). Ninety-four to 96% of the dRPS variance is between tasks (Exp 74), so these limits are set by 25 tasks, not by raters. The bootstrap over tasks of repeat-averaged CV losses ignores training-set variability and is somewhat optimistic; results.md says so.

## 8. Scripts (all in this folder)

- `scripts/lean_tests.py`: label-free Lean pass over the 100 files, writes `results/lean_test_pass.csv` and `logs/lean_tests.log`.
- `scripts/build_candidates.py`: joins all inputs on `item_id`, writes `results/features.csv` (no human data) and `results/candidates.json`.
- `scripts/run_e82.py`: nested CV, sealed split, max-|t|, H1/H2 decision, tables `results/tables.md`, JSON `results/e82_results.json`, figure `results/forest_e82.png` (matplotlib, `ax.grid(True)`).
- `tests/test_e82.py`: small unit tests (fold construction, no test-task leakage in fitting, decision-rule logic, max-|t| on synthetic data).
Run: `python scripts/lean_tests.py && python scripts/build_candidates.py && python scripts/run_e82.py` (Python 3.12, numpy 2.5.5, scipy 1.18.1, scikit-learn for isotonic regression). Long steps run under `setsid nohup` with transcripts in `logs/`.

## 9. Amendments

None yet. Any later change goes here with the time and the reason; this file is otherwise not edited after it is pushed.
