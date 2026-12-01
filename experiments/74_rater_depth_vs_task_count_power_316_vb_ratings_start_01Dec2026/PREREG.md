# PREREG: Experiment 74 — Rater-Depth vs Task-Count Variance Decomposition, Repeated-CV Formulation ③/④ Check, and Power Curve on `316` VeriBench Ratings

**Doc link:** <https://github.com/brando90/cert-judge/blob/main/experiments/74_rater_depth_vs_task_count_power_316_vb_ratings_start_01Dec2026/PREREG.md>

Date: 12-01-2026
**Written `12-01-2026` (`America/Los_Angeles`) before any Stage 2 analysis script ran and before inspecting the numeric score values (`0..5`) of the `65` post-`11-29` human ratings.**
**Orchestrator / Author:** `Gemini 4 Carbon (high effort)` in `Antigravity CLI` (`skampere1`).
**Cost:** `$0.00` (CPU only, zero Large Language Model [`LLM`], prover, or Differential Testing [`DT`] calls; `no DT applicable`; no Lean compilation).

## 1. Why This Experiment Exists (What Experiments 72, 73, and TTJ 30/34 Leave Open)

1. **`trustworthy-theorem-judges` Experiments 30 and 34 (`11-27` / `11-29-2026`) only simulated synthetic ratings on `N=250` for one pooled `F8` model under a one-stage task bootstrap**—which treats per-item histograms as fixed constants once observed and never decomposed **between-task variance** ($\sigma^2_{\text{task}} / K$) versus **within-item rater-sampling variance** ($\sigma^2_{\text{rater}} / (K \bar{n} \bar{m})$) on `cert-judge`'s native 6-class judges (`69B`/`71A`) or bridged `native_main` judges.
2. **`AGENTS.md` (line 73) explicitly flags an unrun design test for Formulations ③ vs ④:** in Experiment 69C, Formulation ③ (`select on validation`) conservatively picked `const` on all `5` judges because `validation` had only **`5` tasks (`20` files, `47` ratings at `N=250`)**. Running `Formulation ③ vs ④` and `RPS vs Pearson` selection across a **repeated `5`-fold task cross-validation (`5` repeats × `5` outer folds over the `25` tasks: `15` train / `5` validation / `5` test, plus `20` train+val vs `5` test)** on `N=250` vs `N=316` tests directly whether ③'s loss to ④ in `69C` was a `5`-validation-task small-sample artifact.

## 2. Research Question

On the `100` `native_main` files (`25` tasks) with `N=316` live human ratings:
1. What exact fraction of the uncertainty (`variance` and `95% CI width`) in `dRPS_vs_CONST`, `dCE_vs_CONST`, `dTVD_vs_CONST`, and `Spearman` comes from **finite tasks (`K=10` test / `K=25` total)** versus **finite raters per item (`m=3.16`)**—measured both along the **real empirical arrival trajectory** (`m=1` single rater → `200` [`T05+T08`] → `250` → `316`) and via a **two-stage (`task-then-rater`) bootstrap**?
2. How many additional **raters on the existing `25` tasks** (`m` up to `32` team raters, `3,200` non-`A1` cells) versus additional **tasks** (`K` in `{10, 15, 20, 25, 35, 50, 75}`) are required to halve `CI` widths (`width_ratio <= 0.50`) and achieve `80%` power for `CI hi < 0` on `cert-judge`'s representative judges?
3. Under repeated `5`-fold task cross-validation over all `25` tasks (`N=250` vs `N=316`), does Formulation ③ (`train` fit, `validation` selection) beat or tie Formulation ④ (`train` fit and selection), and does `RPS` selection beat `Pearson` selection?

## 3. Data, Representative Judges, and SHA-256 Pins

- **Repository commits pinned:**
  - `cert-judge` `HEAD`: `c44586a8706c19c4ab8a8f80bc362df3ee5a51ec`
  - `trustworthy-theorem-judges` `HEAD`: `0eacee05f3e0a707bb707d4dc01fe9617881b936`
- **Shared canonical code (reused verbatim):**
  - `experiments/69_proxy_target_proper_score/69b/scripts/common.py` (`SHA-256: 92e4e708ffae4c269f94a1d1e0fb1d40e0dbe43f21b1f95d44f135bbbe823c7b`)
  - `experiments/68_proper_scoring_expansion_e39_e63_and_vb_ratings_start_24Nov2026/scripts/metrics.py` (`SHA-256: e3b0e986cf8511e5f87f0d27f4fca7b324be581f20ca359b91a864b3dcbcfbb7`)
- **Human rating cohorts (`A1` excluded; rater IDs only, zero rater names or raw rows saved):**
  - Sub-cohorts along real collection stages on the `100` files: `N100_single` (random/paired single rater from `T05`/`T08`), `N200_complete2` (`T05 + T08` from `N250`), `N250` (`11-26-2026` committed CSVs), `N251` (`11-29-2026` committed CSVs, `RAW_MANIFEST.json` `26884c22...`), and **`N_live` (`12-01-2026` live public CSV readback, `316` ratings at `11:51:44 PST`)**.
- **Pre-selected representative frozen forecasts (spanning weak, moderate, ensemble, and strong frontier regimes; zero test-peeking):**
  1. `api_gpt_4_1` (`69B` direct native + `ce_map` + `pearson_map`; `forecasts_all_measured.jsonl` `679ca9e3...`),
  2. `api_gpt_5_4` (`69B` direct native + `ce_map` + `pearson_map`; high-Pearson / miscalibrated-native archetype),
  3. `snap_qwen3_8b` (`69B` open-weight native + `ce_map` + `pearson_map`),
  4. `api_gpt_4_1_cot` (`71B` reasoning-first native + `ce_map`; `forecasts_api_gpt_4_1_cot.jsonl` `774bcd51...`),
  5. `ens_logit_avg_cemap` (`71A` 5-judge logarithmic pool of train-fit `ce_map` vectors),
  6. `H3_astra_native_probs` (`TTJ Exp 27` native 6-class frontier forecast; `2f2e6c5a...`, `50ae8b64...`) and `h4_codex_astra` (`TTJ Exp 28` zero-demo native 6-class forecast; `90a9a790...`).

## 4. Methods, Resampling, and Exact Decision Rules

- **Metric order:** `RPS` (primary), `CE` (secondary), `TVD` (secondary), `Spearman` and `Pearson` (diagnostic secondary columns only).
- **Resampling unit & seeds:** `task` (`B = 2,000` bootstrap draws, `seed = 69`).
  - **One-stage task bootstrap:** resample `K` tasks with replacement, holding observed item rating lists fixed (`eval_69b` / `eval_69c` convention).
  - **Two-stage (`task-then-rater`) bootstrap & ANOVA variance components:** resample `K` tasks with replacement AND resample `m_i` ratings with replacement within each selected item (`B = 2,000`, `seed = 69`), alongside exact law-of-total-variance decomposition $\widehat{\mathrm{Var}}_{\text{total}}(\bar{d}) = \widehat{\mathrm{Var}}_{\text{between-task}} + \widehat{\mathrm{Var}}_{\text{within-rater}}$ on `N_live` (`25`-task `LOTO` and `10`-task sealed `test`).
- **Repeated `5`-fold task CV for Formulation ③ vs ④ (`AGENTS.md` § Formulations):**
  - `R = 5` seeded permutations (`numpy.random.default_rng(69 + r)`, `r = 0..4`) partitioning the `25` tasks into `5` disjoint folds of `5` tasks each. For each outer test fold (`5` tasks), the remaining `20` tasks split `15` `train` + `5` `validation`: Formulation ④ fits and selects on the `15` `train` tasks (and in a matched-budget check `④_20`, fits and selects on all `20` non-test tasks); Formulation ③ fits on the `15` `train` tasks and selects on the `5` `validation` tasks. Aggregate out-of-fold task losses across all `25` tasks (averaged over the `5` repeats) and test paired `25`-task bootstrap differences (`B = 2,000`, `seed = 69`).
- **Exact rules for `"improves"`, `"tighter"`, and `"supports"`:**
  - **Gain / `"beats"`:** Mean paired task difference `< 0` AND `95% CI hi < 0` (ties or intervals covering `0` in ③ vs ④ go to ④ per `AGENTS.md` line 73).
  - **`"Tighter"` CI:** `width_ratio <= 0.85` (**materially tighter**), `0.85 < width_ratio < 0.95` (**modestly tighter**), `> 0.95` (**task-limited / unchanged**).
  - **Exact meaning of `"supports"`:** Experiment 74 **SUPPORTS** the **task-count bottleneck claim** (that widening beyond `25` tasks—not merely collecting the remaining `~2,984` rater cells on the same `25` tasks—is required to shrink `cert-judge` CIs) if **(C1)** between-task variance accounts for **`>= 70%`** of total variance of `dRPS_vs_CONST` across the representative `ce_map` / frontier judges at `N_live`, **(C2)** extrapolating rater count `m` from `3.16` to `32` on fixed `K=10` / `K=25` tasks yields `predicted_width_ratio > 0.85`, **AND (C3)** task-subsample curves (`K in {5, 10, 15, 20, 25}`) follow `width ~ K^beta` with `beta in [-0.65, -0.35]`. Conversely, if within-item rater variance exceeds `30%` and `m -> 32` yields `predicted_width_ratio <= 0.85`, the result **REFUTES** the task-only bottleneck and **SUPPORTS** prioritizing more raters on the existing `100` files!
- **Required figure rule:** Save `results/fig_variance_and_power_316.png` (`matplotlib`, **`ax.grid(True)` on every axis**) plotting (Panel 1) empirical CI width across `N=100 -> 200 -> 250 -> 316` vs projected `m=10, 32` raters, and (Panel 2) CI width and `80%` power across task count `K = 5..60`.

## 5. Pre-Registered Hypotheses (`H1`–`H4`)

- **`H1` (Between-task variance dominates `dRPS_vs_CONST` at `N=316`):** Between-task variance accounts for `>= 75%` of total estimator variance for calibrated `api_gpt_4_1:ce_map`, `ens_logit_avg_cemap`, and `H3_astra_native_probs`, explaining why `+66` ratings on the same `25` tasks barely move task-bootstrap CI widths.
- **`H2` (Diminishing returns past `m ≈ 3–4` raters/item on fixed tasks):** Moving from `m=1` to `m=2` (`N=200`) and `m=3.16` (`N=316`) reduces item-mean noise noticeably, but going from `m=3.16` (`316` ratings) to `m=32` (`3,200` ratings on the same `100` files) shrinks `25`-task `dRPS` two-stage CI width by `< 15%` (`width_ratio > 0.85`).
- **`H3` (Task-count `1/sqrt(K)` scaling & concrete `K*` target):** Across `K = 5, 10, 15, 20, 25` tasks (`200` random task subsets each), `RPS` and `Spearman` interval widths scale as `K^{-0.5 +- 0.15}`, requiring `K* ≈ 30–50` test tasks to halve `10`-task test CI widths (`width_ratio <= 0.50`) and give `>= 80%` power on modest `ce_map` gains (`|dRPS| ≈ 0.0025–0.005`), whereas strong frontier `H3`/`h4` gains (`|dRPS| ≈ 0.025`) clear `80%` power by `K* <= 15` tasks.
- **`H4` (Repeated `5`-fold CV resolves `69C`'s `5`-task validation conservatism):** Across `5x5` task CV on `N=316`, `RPS` selection beats `Pearson` selection (`dRPS < 0, hi < 0`) under Formulation ③, while Formulation ③ and Formulation ④ are statistically tied (`95%` CI on `rps_3 - rps_4` covers `0`, so ties go to ④ under `AGENTS.md`).
