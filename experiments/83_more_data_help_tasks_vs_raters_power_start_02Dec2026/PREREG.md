# PREREG 12-02-2026: Experiment 83, does more rater data help, and how many more TASKS are needed

**Doc link:** <https://github.com/brando90/cert-judge/blob/main/experiments/83_more_data_help_tasks_vs_raters_power_start_02Dec2026/PREREG.md>

Date: 12-02-2026 (America/Los_Angeles). Written before any script of this experiment scored a forecast against a human rating.
Author: experiment agent E83 for ub9sc (Claude Code, claude-opus-5-5 via the Stanford Claude plan lane), host skampere1.
Compute: CPU only, deterministic code, zero model calls, zero API spend, no Lean run.

## 1. Question

Brando (12-02-2026): "does the new data we got from my raters help at all?". Experiments 72 to 74 showed that the 251 to 316
step did not tighten the dRPS-vs-CONST intervals (median width ratio 1.25) and that 94 to 96% of the variance of dRPS is
between tasks. This experiment does not repeat those numbers. It extends them with (a) a paired old-versus-new comparison of
every judge arm with ranking stability and verdict flips, (b) a task learning curve with an interval on its exponent, (c) an
empirical rater learning curve that subsamples ratings inside each file, (d) a minimum-detectable-effect and power table from
fitted variance components, and (e) a recommendation for the next rating wave with its cost in rater hours.

Prior knowledge (read from the repo before writing this file, not re-derived): Exp 72 results.md and Exp 74 results.md. In
particular the sealed-test `ref_gpt41_cemap` dRPS is -0.0029 [-0.0089, +0.0018] at N=316 (Exp 72), and the Exp 74 K-curve
exponents for dRPS were -0.21 to -0.37 (point estimates, no interval). I have not looked at Grok Bot's Exps 75 to 79 or at
Exp 82's results, and will not until this file is pushed.

## 2. Data, splits and forecasts (all reused, nothing rebuilt)

- Ratings: the de-identified per-item histograms committed by Exp 72:
  `experiments/72_rescore_frozen_forecasts_316_vb_ratings_start_01Dec2026/results/ratings_item_hist_N251.csv` (251 non-A1
  ratings) and `.../ratings_item_hist_N_live.csv` (316 non-A1 ratings, frozen snapshot fetched 12-01-2026 11:47:42 PST, raw
  sha256 d36e497a...). 100 files, 25 tasks, 4 files per task. These are the exact data of Exps 72 to 74. Per-item rating
  multisets are rebuilt from the histograms (rater identity is not needed and is not used). Ratings per file at N=316:
  2 (24 files), 3 (42), 4 (28), 5 (6).
- Splits: the sealed 10/5/10 train/validation/test task split of Exp 69C (`69b/scripts/common.py`, `SPLIT`).
- Forecasts: the frozen committed forecast files loaded by Exp 72's own loaders (`run_exp72.load_panel_a`, `load_panel_b`),
  imported, not rewritten: Panel A (69B gpt-4.1, gpt-4.1-mini, gpt-5.4, gpt-5.4-mini, Qwen3-8B; 71B gpt-4.1 and gpt-5.4 CoT),
  Panel B frontier (H2_astra, H2_opus, H3_astra_native_probs, h4_codex_astra, h4_agy_opus, h4_agy_argon) and Panel B
  judge-free baselines (edit similarity SequenceMatcher and Levenshtein, length ratio, seeded random). The TTJ repo is a fresh
  clone of `brando90/trustworthy-theorem-judges` main beside the cert-judge clone. Metrics from Exp 68 `metrics.py`.
- Frames: (i) LOTO25 = 25-task leave-one-task-out (ce_map, pearson_map and CONST fitted on the other 24 tasks), the frame of
  the K-curve, rater curve and variance components; (ii) TEST10 = sealed 10 test tasks (maps and CONST fitted on the 10 train
  tasks), the frame of the Exp 72 cert-judge headline. Arms per judge: raw, ce_map, pearson_map (as Exp 72).
- Named arms for the decision rule:
  - `ref_gpt41_cemap` = api_gpt_4_1 ce_map (the Exp 71A/72 reference cert-judge arm).
  - `best_frontier` = h4_agy_argon raw (Gemini 4 Argon high via agy, Exp 28 H4), the frontier judge with the lowest LOTO RPS
    at N=316 in Exp 72 (0.0379); fixed by name here so the choice cannot follow this experiment's numbers.
  - Strong simple baseline reported beside them everywhere: `lev_cemap` = edit_similarity_levenshtein ce_map (judge-free).
  - CONST (Laplace-smoothed training marginal) is the reference of every dX.

## 3. Gate G0 (reproduction, run first)

My code must reproduce from the committed histograms and forecasts: (1) Exp 72 sealed `ref_gpt41_cemap` dRPS vs CONST at
N=316 (-0.0029 [-0.0089, 0.0018]) and at N=251 using Exp 72's `E69B.boot_mean` (seed 69); (2) Exp 72 LOTO raw RPS of
h4_agy_argon at N=316 (0.0379). Tolerance 5e-5 on point values and bounds as printed to 4 decimals. If G0 fails I stop the
decision rule, report the mismatch, and report everything else as unverified.

## 4. Analyses (seed 83 everywhere unless stated; task-cluster bootstrap B = 2,000, percentile 95% intervals)

Per-item differences: for RPS and CE the item loss is the mean per-rating loss, so the item difference vs CONST is linear in
the rating histogram; TVD is against the item's empirical distribution. Task value = mean of its 4 file values.

(a) Paired old versus new (N=251 vs N=316), every arm in both frames (17 judges x 3 variants = 51 arms per frame):
  - dRPS, dCE, dTVD vs CONST at each snapshot with task-bootstrap CIs, and the paired change Delta = d(316) - d(251) with a
    paired task-bootstrap CI (same task draws for both snapshots).
  - Verdict per arm and metric: beats (hi < 0), loses (lo > 0), tie. Count flips between 251 and 316.
  - Ranking stability: Kendall tau-b between the arm rankings by dRPS at 251 and at 316 (per frame), against the reference
    distribution of tau between the N=316 ranking and the ranking on a task-bootstrap resample of N=316 (2,000 draws; report
    median and 2.5/97.5%). Secondary: same for dCE, dTVD.
  - Spearman and Pearson of the expected judge score vs the human mean, both snapshots, as secondary columns only.
(b) Task learning curve (LOTO25 frame, forecasts held fixed): for K in {5, 10, 15, 20, 25}, 2,000 random subsets of K of the 25
  tasks without replacement (K = 25 is the full set); within each subset a task bootstrap (1,000 inner draws) gives the 95% CI
  width of mean dRPS; width(K) = mean over subsets (median also reported). Fit log width = log a + b log K (OLS on the 5
  points). Interval on b: outer bootstrap of the 25 tasks (400 replicate populations drawn with replacement; in each the curve
  is rebuilt with 200 subsets x 500 inner draws) and percentile 95% interval of b. Arms: ref_gpt41_cemap, best_frontier,
  lev_cemap (secondary also: h4_codex_astra raw, H3_astra_native_probs raw). dCE and dTVD curves reported as secondary.
(c) Rater learning curve inside tasks (LOTO25 frame): for r in {1, 2, 3}, 200 draws; in each draw every file keeps min(r, m_i)
  of its ratings sampled without replacement; CONST and ce_map are refitted (LOTO) on the subsampled ratings (raw forecasts
  are fixed); the 95% task-bootstrap width of dRPS is computed (2,000 task draws, common across r). width(r) = mean over
  draws; width(all) = observed data. Ratio(r -> all) = width(all) / width(r). Same for dCE and dTVD (secondary).
(d) Variance components and MDE (LOTO25 primary, TEST10 sensitivity): per-rating differences D[i, y] (judge minus CONST)
  for RPS; method-of-moments three-level split: sigma2_R (within file, between ratings: pooled unbiased within-file variance),
  sigma2_F (between files within a task: variance of file means minus the rater part), sigma2_T (between tasks: variance of
  task means minus the file and rater parts), each truncated at 0, with task-bootstrap 95% intervals. Exp-74-definition
  share: between-task share = 1 - V_within_rater / V_total where V_total = var(task means)/K and V_within_rater the analytic
  rater-sampling variance of the mean (as Exp 74 section 4); the three-level shares are reported beside it.
  Design variance for a new study with K tasks, f = 4 files per task, r ratings per file:
  Var = (sigma2_T + sigma2_F / f + sigma2_R / (f r)) / K.
  MDE at 80% power, two-sided alpha 0.05: MDE = (1.95996 + 0.84162) sqrt(Var). Table for K in {25, 40, 60, 100}, r in {3, 5}
  (secondary f = 8). Tasks needed: K80 = ceil(((1.96 + 0.8416) sd1 / 0.0029)^2) for 80% power at |dRPS| = 0.0029, and
  K50 = ceil((1.96 sd1 / 0.0029)^2) for the expected CI to just exclude 0, sd1^2 = sigma2_T + sigma2_F/f + sigma2_R/(f r),
  with the components of ref_gpt41_cemap (and the same for the other named arms at their own observed effect and at 0.0029).
  The plain statement "hundreds of tasks" is made if K80 >= 200.
(e) Recommendation: new tasks, ratings per file, which kinds of tasks; rater hours = K x f x r x median minutes per rating,
  where the median minutes come from the non-blank `minutes_spent` cells of the committed non-A1 main rating CSVs in TTJ
  Exp 09 (aggregate only, no names). Lean-checked outcomes: discussed from committed sources (Exp 66, Exp 42), no new runs.

Optional receipt: if the public sheets are reachable read-only, record today's total non-A1 count only (not analysed).

## 5. Hypothesis, falsifier and decision rule (numeric, fixed now)

H1 (Brando's hope): more raters on the same files do not help but more tasks do.

Conditions, each required for BOTH named arms (ref_gpt41_cemap and best_frontier) in the LOTO25 frame at N=316:
- C1: between-task share of dRPS variance (Exp 74 definition) >= 70%.
- C2: the K-curve exponent b has a 95% interval entirely below -0.2 (upper bound < -0.2).
- C3: rater-curve width ratio Ratio(3 -> all) > 0.9.

F1 (falsifier): for EITHER named arm, Ratio(3 -> all) <= 0.85 (raters would help) OR the b interval includes 0 (K curve flat).

Verdict: SUPPORTED if C1, C2 and C3 all hold for both arms; REFUTED if F1 fires; otherwise INCONCLUSIVE (NOT SUPPORTED).
If G0 fails the verdict is INCONCLUSIVE by rule.

Separate plain answer required in results.md (not part of the rule): does the 65-rating increment help? "Helps" means at least
one arm-metric in TEST10 or LOTO25 among the named arms whose paired Delta CI excludes 0 in the favourable direction AND whose
dRPS CI width shrinks (ratio <= 0.95). Otherwise the answer is "no measurable help".

## 6. Power note (written before running)

- 25 tasks: every variance component is estimated from 25 task values, so sigma2_T has a wide interval; the MDE table
  inherits it and is a planning number, not a measurement beyond K = 25.
- C3 has little leverage by construction: at N=316 only 34 of 100 files have more than 3 ratings (28 with 4, 6 with 5), so
  going from "3 per file" to "all" changes few files and a ratio near 1 is expected almost mechanically. The informative rater
  evidence is the 1 -> all and 2 -> all ratios and the analytic r projection from sigma2_R; I report them beside C3 and do not
  let them change the verdict.
- The K-curve subsamples the same 25 tasks, so the outer bootstrap of b understates between-population uncertainty; widths
  at small K are bootstrap widths from 5 tasks and are biased low (missed outlier tasks), which flattens b. Both are stated as
  caveats, not corrected.
- LOTO forecasts are held fixed in (b); a real K-task study would refit ce_map on fewer tasks.

## 7. Scripts (to be committed in this folder)

- `scripts/run_exp83.py` (all stages: G0, a, b, c, d, e; writes `results/*.json|csv`, `results/fig_exp83_*.png`,
  matplotlib with grid on), `scripts/render_results.py` (writes the number tables used in results.md),
  `tests/test_exp83.py` (small checks: variance-component estimator on synthetic data with known components; subsample keeps
  min(r, m) ratings; K-curve fit recovers b = -0.5 on an exact law). Logs in `logs/`.

## AMENDMENTS

- **Amendment 1 (12-02-2026 22:16 PST, before any Exp 83 script ran or scored any rating):** Continuation picked up on `agy-gemini` (`Gemini 4 Carbon (high effort)` in Antigravity CLI, `skampere1`) after the earlier Claude Code session ended at 21:35 PST without running `run_exp83.py`. Code inspection of `experiments/71_reasoning_and_ensemble_proper_score/scripts/eval_71a.py` (line 280: `SEED + i` where `const` is `i=0` and `ref_gpt41_cemap` is `i=1`, so `seed=70`) versus `experiments/72_.../scripts/run_exp72.py` (line 546: `E69B.boot_mean(..., SEED)` with `seed=69`) shows why Exp 72 Table 4 (`eval_71a`) prints `-0.0029 [-0.0089, 0.0018]` at N=316 (`-0.0025 [-0.0056, -0.0003]` at N=250/251) while Exp 72 Table 2 (`sealed_eval`, `seed=69`) prints `-0.0029 [-0.0091, 0.0017]` at N=316 on the identical 10-task difference vector. Gate G0 therefore checks both exact paths on the same 10-task vector: `seed=70` against Exp 72 Table 4 (`-0.0029 [-0.0089, 0.0018]` at N=316; `-0.0025 [-0.0056, -0.0003]` at N=251) and `seed=69` against `run_exp72.sealed_eval` (exact float parity `< 1e-12` and Table 2 `-0.0029 [-0.0091, 0.0017]` at N=316), plus `h4_agy_argon` LOTO raw RPS `0.0379` at N=316. All analyses in Section 4 and decision rules in Section 5 remain unchanged.
