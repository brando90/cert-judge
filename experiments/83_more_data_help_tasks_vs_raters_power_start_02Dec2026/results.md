# Experiment 83 Results (12-02-2026): Does More Rater Data Help, and How Many More Tasks Are Needed?

**Date:** 12-02-2026 (America/Los_Angeles).
**Doc link:** <https://github.com/brando90/cert-judge/blob/main/experiments/83_more_data_help_tasks_vs_raters_power_start_02Dec2026/results.md>
**Pre-registration:** [PREREG.md](PREREG.md) (committed at `6b9e088`, with pre-run Amendment 1 at `d38195b` before any scoring ran; never edited after scoring).
**Lane, harness, and model:**
- **Stage 1 pre-registration & initial library draft (21:28–21:35 PST, 12-02-2026):** `Claude Code`, `claude-opus-5-5` via the Stanford plan lane on `skampere1`.
- **Stage 2 completion, verification, execution, figures, and report (22:09–23:15 PST, 12-02-2026):** `agy-gemini` lane (`Antigravity CLI`, `Gemini 4 Carbon (high effort)`) on `skampere1`.
- **Scoring & statistical computation:** Deterministic CPU code (`Python 3.12.3`, `numpy 2.2.6`, `scipy 1.17.1`, `matplotlib 3.10.8`), **zero model calls, zero API tokens, $0.00 spend**, `no internet` during evaluation, **no Lean compilation** (model readings and de-identified human rating histograms only), **`no DT` (differential testing not applicable)**.
- **Dataset:** VeriBench `VBV2`-style `native_main` shared collection (`100` Lean candidate files across `25` tasks, `4` files per task; sealed `10 / 5 / 10` `train / validation / test` task split from Experiment 69C), comparing the committed `N=251` (`11-29-2026`) and `N=316` (`12-01-2026 11:47:42 PST`) non-`A1` human rating histograms.

---

## 1. Bottom Line

1. **Pre-registered verdict on `H1` ("more raters on the same files do not help, while more tasks do"):** **`INCONCLUSIVE (NOT SUPPORTED)`** under the literal `PREREG.md` Section 5 rule (`Gate G0 = PASS`, `C1 = PASS`, `C2 = FAIL`, `C3 = PASS`, `F1 = does not fire`).
   - **Why `H1` is `INCONCLUSIVE (NOT SUPPORTED)` rather than `SUPPORTED`:** Adding raters on the existing `100` files genuinely does **not** narrow the Ranked Probability Score difference (`dRPS`) confidence intervals (`C1` passes at `97.6%` and `97.3%` non-rater variance share; `C3` passes with `3 -> all` width ratios `1.0034` and `1.0205`). However, `C2` requires the task-count learning-curve exponent `b` (`width ~ a K^b` across `K = 5..25` tasks) to have its entire 95% outer-bootstrap interval below `-0.20` for **both** named configurations. `best_frontier` (`h4_agy_argon:raw`) passes (`b = -0.3606 [-0.4214, -0.2634]`), whereas `ref_gpt41_cemap` (`api_gpt_4_1:ce_map`) has a shallower curve (`b = -0.2322 [-0.4100, -0.1518]`, upper bound `-0.1518 >= -0.20`, **FAIL**). Because `-0.1518 < 0` and rater ratios exceed `0.85`, falsifier `F1` does **not** fire either.
2. **Plain answer on the 65-rating increment (`N=251` -> `N=316`, `PREREG.md` Section 5):** **`no measurable help`**. Across the named configurations in both evaluation frames (`25`-task leave-one-task-out `LOTO25` and `10`-task sealed `TEST10`), **0 of 12** proper-score comparisons (`0 of 18` including `lev_cemap`) simultaneously achieved a favourable paired `Delta` 95% confidence interval (CI) excluding `0` and a `dRPS` CI width ratio `<= 0.95`.
3. **Plain statement on `cert-judge` correctness and whether "hundreds of tasks" are needed:**
   - **The data do not support `ref_gpt41_cemap` (or any single-token `69B`/`71B` judge) as a valid semantic judge.** On `25`-task `LOTO25`, `ref_gpt41_cemap` is statistically **worse** than the training-set constant marginal forecast `CONST` (`dRPS = +0.0050 [+0.0004, +0.0109]`, losing at both `N=251` and `N=316`, with secondary Spearman `-0.644`), so adding tasks can never make it beat `CONST` at its `LOTO25` effect (`K80 = infinity`). On the `10`-task sealed `TEST10` split, `ref_gpt41_cemap` flipped from `beats` at `N=251` (`-0.0025 [-0.0056, -0.0004]`) to `tie` at `N=316` (`-0.0029 [-0.0090, +0.0014]`, width ratio `1.996`), while two judge-free lexical baselines (`lev_cemap` at `-0.0030 [-0.0060, -0.0003]` and `length_ratio_capped:ce_map` at `-0.0041 [-0.0060, -0.0020]`) **do** beat `CONST` on `TEST10`. A `-0.0029` `ce_map` gain on `TEST10` is indistinguishable from judge-free string-length / edit-distance calibration.
   - **How many tasks are needed to detect `|dRPS| = 0.0029` (`f=4` files/task, `r=3` ratings/file):** Under `ref_gpt41_cemap`'s `LOTO25` variance components (`sd1 = 0.01391`), 80% power requires **`K80 = 181` tasks** (`K50 = 89` tasks for an expected 95% CI that barely excludes `0`)—and **hundreds of tasks (`up to 366 tasks`)** at the upper 95% confidence bound of `sigma2_T`, or **`1,207 to 3,594` tasks ("hundreds to thousands of tasks")** at frontier-judge variance levels (`sd1 = 0.036–0.062`). Even under the optimistic `TEST10` variance estimate (`sd1 = 0.00927`), `ref_gpt41_cemap` requires **`K80 = 81` test tasks** (`K50 = 40` test tasks), i.e., ~`160–200` total tasks once training and validation tasks are included.
   - **By contrast, frontier distributional judges (`best_frontier = h4_agy_argon:raw`, `h4_codex_astra:raw`, `H3_astra_native_probs:raw`) already work cleanly without hundreds of tasks:** they beat `CONST` by `-0.0337` to `-0.0362` `dRPS` on `LOTO25` and `-0.0252` to `-0.0338` on `TEST10` (10x the `ref_gpt41_cemap` effect), reaching 80% power in just **`K80 = 17 to 24` tasks on `LOTO25` (`11 to 19` test tasks on `TEST10`)**.
4. **New structural finding from the three-level variance split (`Task` vs `File-within-task` vs `Rater-within-file`):** Experiment 74's two-level split (`94–98%` non-rater variance) pooled task-level and file-within-task variance together. Separating all three levels reveals two distinct regimes on `LOTO25` (`N=316`): for compressed `ce_map` forecasts (`ref_gpt41_cemap`), **`93.5%` of task-mean variance is pure between-task (`sigma2_T`)** and `3.7%` is between-file (`sigma2_F / 4`); for frontier raw forecasts (`best_frontier`, `h4_codex_astra:raw`, `H3_astra_native_probs:raw`), **`69.5% to 82.7%` is between candidate files within a task (`sigma2_F / 4`)**, `0.0% to 27.6%` is between tasks (`sigma2_T`), and only `2.9% to 17.3%` is within-file rater noise. Consequently, adding **new tasks** (`K`) helps **both** regimes (`1/K`), adding **more candidate files per task** (`f = 8` vs `4`) substantially sharpens frontier-judge comparisons (`MDE80` drops ~`20–29%`), and adding **more raters per file** (`r > 3`) barely moves either.

| Named configuration (`LOTO25`, `N=316`) | C1: Non-rater `dRPS` variance share (`>= 70%`) | C2: K-curve exponent `b` [outer-boot 95% CI] (`b_hi < -0.20`) | C3: Rater width `Ratio(3 -> all)` (`> 0.90`) | F1 falsifier fires? (`Ratio <= 0.85` or `0 in b CI`) | Configuration passes all of C1–C3? |
|---|---|---|---:|:---:|:---:|
| `ref_gpt41_cemap` (`api_gpt_4_1:ce_map`) | `97.6%` (`PASS`) | `-0.2322 [-0.4100, -0.1518]` (**`FAIL`**) | `1.0034` (`PASS`) | no | **NO** |
| `best_frontier` (`h4_agy_argon:raw`) | `97.3%` (`PASS`) | `-0.3606 [-0.4214, -0.2634]` (`PASS`) | `1.0205` (`PASS`) | no | yes |
| **Combined `H1` Rule Verdict** | **`C1 = PASS`** | **`C2 = FAIL`** | **`C3 = PASS`** | **`F1 = FALSE`** | **`INCONCLUSIVE (NOT SUPPORTED)`** |

---

## 2. Gate G0 (Exact Reproduction Check Before Scoring Verdict)

Gate G0 (`scripts/run_exp83.py --stage g0`, output [`results/g0.json`](results/g0.json)) passed `16 / 16` checks before any downstream verdict was evaluated:

| Check | Snapshot | Expected (`Exp 72 results.md`) | Observed (`Exp 83` code) | Max float diff vs `Exp 72` evaluator | Status |
|---|---|---|---:|---:|:---:|
| `ref_gpt41_cemap` sealed `TEST10` `dRPS` (`eval_71a` `seed=70`, Table 4) | `N=251` | `-0.0025 [-0.0056, -0.0003]` | `-0.0025 [-0.0056, -0.0003]` | — | `PASS` |
| `ref_gpt41_cemap` sealed `TEST10` `dRPS` (`eval_71a` `seed=70`, Table 4) | `N=316` | `-0.0029 [-0.0089, +0.0018]` | `-0.0029 [-0.0089, +0.0018]` | — | `PASS` |
| `api_gpt_4_1:ce_map` sealed `TEST10` `dRPS` (`sealed_eval` `seed=69`, Table 2) | `N=316` | `-0.0029 [-0.0091, +0.0017]` | `-0.0029 [-0.0091, +0.0017]` | `1.08e-18` | `PASS` |
| `api_gpt_4_1:ce_map` sealed `TEST10` `dRPS` (`sealed_eval` `seed=69`) | `N=251` | exact `sealed_eval` parity | `-0.0025 [-0.0056, -0.0003]` | `2.39e-18` | `PASS` |
| `h4_agy_argon:raw` `LOTO25` `RPS` (Table 6a) | `N=316` | `0.0379` | `0.037876` (`0.0379`) | `0.0` | `PASS` |
| Per-item loss parity (`RPS`, `CE`, `TVD` vs `Exp 68 metrics.py`) | `N=251`, `N=316` | `< 1e-10` | `<= 8.88e-16` | `8.88e-16` | `PASS` |

Input histogram SHA-256 hashes verified: `ratings_item_hist_N251.csv` = `df9cfa6ae0dbab21...` (`251` non-`A1` ratings), `ratings_item_hist_N_live.csv` = `c018516428bb471b...` (`316` non-`A1` ratings).

---

## 3. Study (a): Paired Old (`N=251`) vs New (`N=316`) Across All 51 Configurations

All proper scores (`RPS` in `[0, 1]`, `CE` in nats with `1e-12` floor, `TVD` in `[0, 1]`; lower is better) are evaluated first with `2,000`-draw task-clustered percentile 95% CIs (`seed = 83`, identical task resamples across `N=251` and `N=316`). `dX` denotes `judge - CONST` (negative favors the judge). Spearman and Pearson of expected judge score against mean human score appear only as secondary diagnostic columns on the right. Full `51`-configuration tables for both frames are in [`results/a_paired_251_vs_316.csv`](results/a_paired_251_vs_316.csv) and [`results/a_paired_251_vs_316.json`](results/a_paired_251_vs_316.json).

### Table 1A: 25-Task Leave-One-Task-Out (`LOTO25`, `100` files / `25` tasks, `B = 2,000`, `seed = 83`)

| Judge configuration | `RPS` (`N=316`) | `CE` (`N=316`) | `TVD` (`N=316`) | `dRPS` `N=251` [95% CI] | `dRPS` `N=316` [95% CI] | Paired `Delta dRPS` (`316 - 251`) [95% CI] | `dRPS` width ratio | Verdict (`251 -> 316`) | `dCE` `N=316` [95% CI] | `dTVD` `N=316` [95% CI] | Spearman `N=316` (sec.) | Pearson `N=316` (sec.) |
|---|---:|---:|---:|---|---|---|---:|---|---|---|---|---|
| `CONST` (24-task Laplace marginal) | `0.0740 [0.0474, 0.1053]` | `0.904 [0.650, 1.174]` | `0.361 [0.307, 0.423]` | reference | reference | `+0.0042 [-0.0006, +0.0106]` (abs) | `1.066` | — | reference | reference | n/a | n/a |
| `lev_cemap` (`edit_similarity_levenshtein:ce_map`, simple baseline) | `0.0740` | `0.904` | `0.358` | `-0.0001 [-0.0007, +0.0007]` | `-0.0001 [-0.0008, +0.0007]` | `-0.0000 [-0.0001, +0.0001]` | `1.072` | `tie -> tie` | `-0.000 [-0.009, +0.010]` | `-0.004 [-0.007, -0.000]` | `-0.531 [-0.706, -0.233]` | `-0.478 [-0.570, -0.306]` |
| `length_ratio_capped:ce_map` (judge-free baseline) | `0.0694` | `0.873` | `0.346` | `-0.0046 [-0.0090, -0.0010]` | `-0.0046 [-0.0089, -0.0011]` | `+0.0000 [-0.0004, +0.0005]` | `0.982` | `beats -> beats` | `-0.030 [-0.054, -0.006]` | `-0.016 [-0.021, -0.010]` | `-0.381 [-0.650, -0.076]` | `+0.320 [-0.279, +0.539]` |
| `ref_gpt41_cemap` (`api_gpt_4_1:ce_map`) | `0.0790` | `0.958` | `0.371` | `+0.0032 [+0.0001, +0.0073]` | `+0.0050 [+0.0004, +0.0109]` | `+0.0018 [+0.0002, +0.0039]` | `1.456` | `loses -> loses` | `+0.054 [+0.006, +0.124]` | `+0.010 [-0.005, +0.032]` | `-0.644 [-0.800, -0.316]` | `-0.407 [-0.632, -0.243]` |
| `api_gpt_4_1_cot:ce_map` | `0.0732` | `0.903` | `0.353` | `-0.0003 [-0.0036, +0.0033]` | `-0.0009 [-0.0053, +0.0036]` | `-0.0006 [-0.0019, +0.0007]` | `1.307` | `tie -> tie` | `-0.001 [-0.038, +0.044]` | `-0.009 [-0.023, +0.007]` | `-0.341 [-0.567, -0.084]` | `+0.084 [-0.159, +0.318]` |
| `api_gpt_5_4:ce_map` | `0.0760` | `0.925` | `0.365` | `+0.0015 [+0.0000, +0.0032]` | `+0.0019 [-0.0003, +0.0045]` | `+0.0004 [-0.0005, +0.0014]` | `1.526` | **`loses -> tie`** | `+0.021 [-0.001, +0.049]` | `+0.004 [-0.005, +0.013]` | `-0.417 [-0.628, -0.141]` | `-0.340 [-0.539, -0.108]` |
| `snap_qwen3_8b:ce_map` | `0.0759` | `0.924` | `0.365` | `+0.0017 [+0.0006, +0.0032]` | `+0.0019 [+0.0005, +0.0037]` | `+0.0002 [-0.0002, +0.0007]` | `1.219` | `loses -> loses` | `+0.021 [+0.005, +0.041]` | `+0.004 [+0.000, +0.009]` | `-0.777 [-0.834, -0.613]` | `-0.578 [-0.725, -0.474]` |
| `best_frontier` (`h4_agy_argon:raw`) | `0.0379` | `0.580` | `0.232` | `-0.0356 [-0.0594, -0.0142]` | `-0.0362 [-0.0615, -0.0141]` | `-0.0006 [-0.0034, +0.0021]` | `1.050` | `beats -> beats` | `-0.324 [-0.518, -0.141]` | `-0.129 [-0.194, -0.064]` | `+0.571 [+0.280, +0.770]` | `+0.904 [+0.754, +0.958]` |
| `h4_codex_astra:raw` | `0.0381` | `0.614` | `0.205` | `-0.0301 [-0.0488, -0.0147]` | `-0.0359 [-0.0574, -0.0179]` | `-0.0058 [-0.0132, -0.0006]` | `1.158` | `beats -> beats` | `-0.290 [-0.455, -0.154]` | `-0.156 [-0.212, -0.103]` | `+0.664 [+0.355, +0.834]` | `+0.910 [+0.829, +0.943]` |
| `H3_astra_native_probs:raw` | `0.0404` | `0.753` | `0.211` | `-0.0284 [-0.0484, -0.0113]` | `-0.0337 [-0.0570, -0.0140]` | `-0.0052 [-0.0121, -0.0004]` | `1.156` | `beats -> beats` | `-0.151 [-0.412, +0.188]` | `-0.150 [-0.213, -0.084]` | `+0.578 [+0.277, +0.775]` | `+0.895 [+0.772, +0.940]` |
| `h4_agy_opus:raw` | `0.0417` | `0.646` | `0.295` | `-0.0304 [-0.0553, -0.0082]` | `-0.0323 [-0.0591, -0.0090]` | `-0.0019 [-0.0047, +0.0003]` | `1.064` | `beats -> beats` | `-0.258 [-0.462, -0.075]` | `-0.066 [-0.129, -0.006]` | `+0.536 [+0.258, +0.736]` | `+0.919 [+0.790, +0.959]` |

### Table 1B: 10-Task Sealed Test (`TEST10`, `40` test files / `10` test tasks, maps fit on `10` train tasks, `B = 2,000`, `seed = 83`)

| Judge configuration | `RPS` (`N=316`) | `CE` (`N=316`) | `TVD` (`N=316`) | `dRPS` `N=251` [95% CI] | `dRPS` `N=316` [95% CI] | Paired `Delta dRPS` (`316 - 251`) [95% CI] | `dRPS` width ratio | Verdict (`251 -> 316`) | `dCE` `N=316` [95% CI] | `dTVD` `N=316` [95% CI] | Spearman `N=316` (sec.) | Pearson `N=316` (sec.) |
|---|---:|---:|---:|---|---|---|---:|---|---|---|---|---|
| `CONST` (10-train-task Laplace marginal) | `0.0558 [0.0340, 0.0875]` | `0.734 [0.477, 1.061]` | `0.385 [0.354, 0.424]` | reference | reference | `+0.0038 [+0.0014, +0.0058]` (abs) | `0.939` | — | reference | reference | n/a | n/a |
| `lev_cemap` (`edit_similarity_levenshtein:ce_map`, simple baseline) | `0.0528` | `0.738` | `0.364` | `-0.0029 [-0.0060, +0.0002]` | `-0.0030 [-0.0060, -0.0003]` | `-0.0001 [-0.0007, +0.0003]` | `0.922` | **`tie -> beats`** | `+0.004 [-0.049, +0.082]` | `-0.020 [-0.036, -0.007]` | `+0.153 [-0.301, +0.530]` | `+0.103 [-0.365, +0.269]` |
| `length_ratio_capped:ce_map` (judge-free baseline) | `0.0517` | `0.742` | `0.369` | `-0.0038 [-0.0055, -0.0018]` | `-0.0041 [-0.0060, -0.0020]` | `-0.0003 [-0.0006, -0.0001]` | `1.060` | `beats -> beats` | `+0.008 [-0.034, +0.082]` | `-0.016 [-0.022, -0.008]` | `+0.427 [+0.271, +0.687]` | `+0.718 [+0.606, +0.809]` |
| `ref_gpt41_cemap` (`api_gpt_4_1:ce_map`) | `0.0529` | `0.736` | `0.362` | `-0.0025 [-0.0056, -0.0004]` | `-0.0029 [-0.0090, +0.0014]` | `-0.0004 [-0.0036, +0.0023]` | `1.996` | **`beats -> tie`** | `+0.002 [-0.085, +0.091]` | `-0.022 [-0.067, +0.008]` | `+0.250 [-0.098, +0.448]` | `+0.194 [-0.059, +0.362]` |
| `api_gpt_4_1_cot:ce_map` | `0.0548` | `0.757` | `0.378` | `-0.0003 [-0.0023, +0.0020]` | `-0.0010 [-0.0019, +0.0001]` | `-0.0007 [-0.0021, +0.0006]` | `0.450` | `tie -> tie` | `+0.023 [-0.014, +0.092]` | `-0.007 [-0.009, -0.004]` | `-0.007 [-0.257, +0.157]` | `+0.003 [-0.272, +0.133]` |
| `api_gpt_5_4:ce_map` | `0.0561` | `0.756` | `0.373` | `-0.0003 [-0.0065, +0.0059]` | `+0.0002 [-0.0072, +0.0079]` | `+0.0005 [-0.0009, +0.0021]` | `1.224` | `tie -> tie` | `+0.022 [-0.065, +0.116]` | `-0.011 [-0.049, +0.028]` | `+0.265 [-0.050, +0.545]` | `+0.010 [-0.213, +0.354]` |
| `snap_qwen3_8b:ce_map` | `0.0532` | `0.728` | `0.357` | `-0.0022 [-0.0080, +0.0038]` | `-0.0027 [-0.0089, +0.0037]` | `-0.0004 [-0.0012, +0.0004]` | `1.070` | `tie -> tie` | `-0.006 [-0.083, +0.085]` | `-0.027 [-0.061, +0.006]` | `+0.026 [-0.427, +0.511]` | `-0.064 [-0.270, +0.341]` |
| `best_frontier` (`h4_agy_argon:raw`) | `0.0220` | `0.382` | `0.202` | `-0.0306 [-0.0528, -0.0171]` | `-0.0338 [-0.0550, -0.0206]` | `-0.0032 [-0.0054, -0.0008]` | `0.965` | `beats -> beats` | `-0.352 [-0.517, -0.236]` | `-0.182 [-0.235, -0.129]` | `+0.439 [-0.004, +0.751]` | `+0.926 [-0.033, +0.979]` |
| `h4_codex_astra:raw` | `0.0241` | `0.400` | `0.164` | `-0.0289 [-0.0485, -0.0147]` | `-0.0318 [-0.0507, -0.0171]` | `-0.0029 [-0.0054, -0.0003]` | `0.997` | `beats -> beats` | `-0.334 [-0.440, -0.223]` | `-0.220 [-0.286, -0.145]` | `+0.540 [-0.136, +0.784]` | `+0.898 [-0.059, +0.986]` |
| `H3_astra_native_probs:raw` | `0.0306` | `0.765` | `0.201` | `-0.0226 [-0.0462, -0.0039]` | `-0.0252 [-0.0477, -0.0051]` | `-0.0026 [-0.0046, -0.0001]` | `1.005` | `beats -> beats` | `+0.031 [-0.437, +0.771]` | `-0.183 [-0.282, -0.076]` | `+0.359 [+0.000, +0.615]` | `+0.837 [+0.034, +0.974]` |
| `h4_agy_opus:raw` | `0.0339` | `0.539` | `0.325` | `-0.0185 [-0.0479, -0.0006]` | `-0.0219 [-0.0502, -0.0053]` | `-0.0034 [-0.0052, -0.0011]` | `0.949` | `beats -> beats` | `-0.195 [-0.443, -0.036]` | `-0.060 [-0.090, -0.028]` | `+0.261 [-0.131, +0.526]` | `+0.893 [-0.092, +0.971]` |

*(Note: Correlation CIs on `LOTO25` have `2000/2000` finite bootstrap draws; on `TEST10` they have `1994/2000` finite draws except `length_ratio_capped:ce_map`, which has `1317/2000` due to ties at `1.0`.)*

### Ranking Stability (Kendall `tau-b`) and Verdict Flips (`N=251` -> `N=316`)

| Frame | Metric | Verdict flips (`of 51`) | Configurations that flipped (`251 -> 316`) | Kendall `tau-b` (`251` vs `316`, all `51`) | Task-bootstrap ref `tau-b` (`316` vs `316*` median [95% CI]) | Diagnostic `ce_map`-17 `tau-b` (ref 95% CI) | Diagnostic `raw`-17 `tau-b` (ref 95% CI) |
|---|---|---:|---|---:|---|---|---|
| `LOTO25` | `dRPS` | `3 / 51` | `api_gpt_5_4:ce_map` (`loses->tie`), `api_gpt_5_4:pearson_map` (`tie->loses`), `api_gpt_5_4_mini:pearson_map` (`tie->loses`) | `0.9514` | `0.9059 [0.7270, 0.9529]` | `0.9412 [0.6765, 0.9706]` | `0.9706 [0.8824, 0.9853]` |
| `LOTO25` | `dCE` | `4 / 51` | `api_gpt_5_4:ce_map` (`loses->tie`), `H2_astra:pearson_map` (`tie->beats`), `h4_codex_astra:pearson_map` (`tie->beats`), `length_ratio_capped:pearson_map` (`tie->loses`) | `0.9514` | `0.9043 [0.7898, 0.9498]` | `0.8971 [0.7059, 0.9559]` | `0.9706 [0.8971, 0.9853]` |
| `LOTO25` | `dTVD` | `8 / 51` | `snap_qwen3_8b:ce_map` (`tie->loses`), `api_gpt_4_1:raw` (`tie->loses`), `H2_opus:pearson_map` (`beats->tie`), + 5 `pearson_map` (`tie->loses`) | `0.9404` | `0.9012 [0.8149, 0.9482]` | `0.9412 [0.6618, 0.9559]` | `0.9706 [0.8382, 0.9706]` |
| `TEST10` | `dRPS` | `6 / 51` | **`api_gpt_4_1:ce_map` (`beats->tie`)**, **`edit_similarity_levenshtein:ce_map` (`tie->beats`)**, `edit_similarity_seqmatcher:ce_map` (`tie->beats`), `seeded_random_uniform:ce_map` (`beats->tie`), `api_gpt_4_1:pearson_map` (`loses->tie`), `snap_qwen3_8b:pearson_map` (`tie->loses`) | `0.9812` | `0.8902 [0.8086, 0.9529]` | `0.9265 [0.5441, 0.8676]` | `1.0000 [0.8382, 0.9853]` |
| `TEST10` | `dCE` | `6 / 51` | `H2_astra:ce_map` (`tie->beats`), `h4_agy_argon:ce_map` (`tie->beats`), `h4_codex_astra:ce_map` (`tie->beats`), + 3 `pearson_map` | `0.9482` | `0.8619 [0.7551, 0.9419]` | `0.8676 [0.5147, 0.8676]` | `1.0000 [0.8667, 1.0000]` |
| `TEST10` | `dTVD` | `6 / 51` | `api_gpt_4_1:ce_map` (`beats->tie`), `api_gpt_4_1_cot:ce_map` (`tie->beats`), `api_gpt_5_4_cot:ce_map` (`beats->tie`), + 3 `pearson_map` | `0.9403` | `0.8917 [0.7284, 0.9494]` | `0.9118 [0.5000, 0.8971]` | `1.0000 [0.8519, 0.9852]` |

**Key takeaway from Study (a):** In every frame and metric, the ranking change from adding `65` human ratings (`tau-b = 0.940–0.981` across all `51` configurations; `0.868–0.941` within the `17` `ce_map` configurations) is **much smaller** than the ranking instability induced by resampling the `25` or `10` tasks (`task-bootstrap ref median tau-b = 0.862–0.906`, with `ce_map` `TEST10` task-bootstrap `tau-b` dropping to `[0.544, 0.868]`). Every `dRPS` verdict flip occurred among boundary configurations sitting within `±0.003` of `CONST`; **zero** frontier raw judges (`H3`, `h4_*`) flipped in either frame. Median `dRPS` CI width ratios (`N=316 / N=251`) were `1.072` (`LOTO25` all `51`), `1.133` (`LOTO25` `ce_map`-17), `1.005` (`TEST10` all `51`), and `1.060` (`TEST10` `ce_map`-17).

![Paired N=251 vs N=316 dRPS and 3-Level Variance Hierarchy](results/fig_exp83_paired_251_vs_316.png)

---

## 4. Study (b): Task Learning Curve (`K = 5, 10, 15, 20, 25` Tasks, `LOTO25`, `N=316`)

For each `K` in `{5, 10, 15, 20, 25}`, `2,000` subsets of `K` tasks were drawn without replacement from the `25` tasks (`1,000` inner task-bootstrap draws per subset; `seed = 83`), fitting `log width = log a + b log K` by ordinary least squares (`OLS`), with a `400`-replicate outer task bootstrap (`200` subsets × `500` inner draws per replicate) for the 95% percentile CI on `b` ([`results/b_k_curve.json`](results/b_k_curve.json)).

| Configuration | Metric | `K=5` width | `K=10` width | `K=15` width | `K=20` width | `K=25` width | Fitted `b` | Outer-bootstrap 95% CI on `b` | Outer-boot median `b` | `b_hi < -0.20` (`C2`)? |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|:---:|
| `ref_gpt41_cemap` | `dRPS` | `0.01533` | `0.01399` | `0.01241` | `0.01154` | `0.01048` | `-0.2322` | `[-0.4100, -0.1518]` | `-0.2682` | **NO** |
| `ref_gpt41_cemap` | `dCE` | `0.16430` | `0.15104` | `0.13594` | `0.12836` | `0.11786` | `-0.2023` | `[-0.4087, -0.1257]` | `-0.2540` | NO |
| `ref_gpt41_cemap` | `dTVD` | `0.05172` | `0.04715` | `0.04210` | `0.04003` | `0.03694` | `-0.2066` | `[-0.4268, -0.1155]` | `-0.2753` | NO |
| `best_frontier` (`h4_agy_argon:raw`) | `dRPS` | `0.08416` | `0.07097` | `0.05912` | `0.05274` | `0.04718` | `-0.3606` | `[-0.4214, -0.2634]` | `-0.3708` | **yes** |
| `best_frontier` (`h4_agy_argon:raw`) | `dCE` | `0.69433` | `0.56987` | `0.47156` | `0.41881` | `0.37530` | `-0.3839` | `[-0.4287, -0.3215]` | `-0.3912` | yes |
| `best_frontier` (`h4_agy_argon:raw`) | `dTVD` | `0.24331` | `0.19733` | `0.16258` | `0.14413` | `0.12926` | `-0.3952` | `[-0.4364, -0.3535]` | `-0.4034` | yes |
| `lev_cemap` (simple baseline) | `dRPS` | `0.00267` | `0.00219` | `0.00180` | `0.00161` | `0.00144` | `-0.3854` | `[-0.4329, -0.3520]` | `-0.4017` | yes |
| `lev_cemap` (simple baseline) | `dCE` | `0.03217` | `0.02702` | `0.02262` | `0.02045` | `0.01833` | `-0.3494` | `[-0.4173, -0.2968]` | `-0.3723` | yes |
| `lev_cemap` (simple baseline) | `dTVD` | `0.01320` | `0.01084` | `0.00890` | `0.00793` | `0.00711` | `-0.3868` | `[-0.4323, -0.3372]` | `-0.4036` | yes |
| `h4_codex_astra:raw` (secondary) | `dRPS` | `0.06576` | `0.05711` | `0.04832` | `0.04326` | `0.03883` | `-0.3276` | `[-0.4082, -0.2227]` | `-0.3423` | yes |
| `H3_astra_native_probs:raw` (secondary) | `dRPS` | `0.07177` | `0.06176` | `0.05191` | `0.04648` | `0.04169` | `-0.3383` | `[-0.4150, -0.2545]` | `-0.3602` | yes |

**Why `b` is shallower than `-0.50`, especially on `ref_gpt41_cemap` (`-0.2322`):** Because `73.1%` (`231 / 316`) of all human ratings are `5`, per-task `dRPS` values are heavily skewed: most tasks sit near `0` (all-`5` ceiling), while a handful of non-ceiling tasks carry large `dRPS` deviations. At `K = 5`, many random `5`-task subsets omit the rare high-leverage non-ceiling tasks entirely, biasing the `5`-task bootstrap percentile width **downward** (note the wide `p10–p90` band at `K = 5` in Figure 1A: `[0.0033, 0.0319]` for `ref_gpt41_cemap`) and flattening the empirical slope between `K = 5` and `K = 25`. For genuinely independent new tasks drawn from the same population, the variance of the sample mean still scales exactly as `1 / K` (`SE ~ K^-0.5`), though normal-percentile coverage at small `K` remains poor whenever `73%` of tasks are at the score-`5` ceiling.

---

## 5. Study (c): Empirical Rater Learning Curve Inside Fixed Tasks (`LOTO25`, `N=316`)

Inside each of `200` subsampling draws (`seed = 83`), every file retained `min(r, m_i)` ratings sampled without replacement for `r in {1, 2, 3}`, refitting `CONST` and `ce_map` in every `LOTO25` fold (`15,000` `ce_map` refits per calibrated configuration) and evaluating the `2,000`-draw task-bootstrap 95% CI width ([`results/c_rater_curve.json`](results/c_rater_curve.json)).

| Configuration | Metric | `r=1` width (`100` ratings) | `r=2` width (`200` ratings) | `r=3` width (`276` ratings) | `all` width (`316` ratings) | `Ratio(1 -> all)` | `Ratio(2 -> all)` | `Ratio(3 -> all)` (`C3 > 0.90`) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `ref_gpt41_cemap` | `dRPS` | `0.01141` (`[0.0044, 0.0189]`) | `0.01007` (`[0.0061, 0.0144]`) | `0.01039` (`[0.0084, 0.0124]`) | `0.01042` | `0.9134` | `1.0350` | **`1.0034`** |
| `ref_gpt41_cemap` | `dCE` | `0.17477` | `0.14297` | `0.13403` | `0.11809` | `0.6757` | `0.8260` | `0.8810` |
| `ref_gpt41_cemap` | `dTVD` | `0.02491` | `0.02409` | `0.02915` | `0.03675` | `1.4752` | `1.5259` | `1.2608` |
| `best_frontier` (`h4_agy_argon:raw`) | `dRPS` | `0.04644` (`[0.0389, 0.0548]`) | `0.04676` (`[0.0430, 0.0507]`) | `0.04647` (`[0.0445, 0.0484]`) | `0.04742` | `1.0211` | `1.0142` | **`1.0205`** |
| `best_frontier` (`h4_agy_argon:raw`) | `dCE` | `0.38521` | `0.37525` | `0.36947` | `0.37739` | `0.9797` | `1.0057` | `1.0214` |
| `best_frontier` (`h4_agy_argon:raw`) | `dTVD` | `0.10743` | `0.11743` | `0.12734` | `0.12972` | `1.2076` | `1.1047` | `1.0188` |
| `lev_cemap` (simple baseline) | `dRPS` | `0.00320` (`[0.0025, 0.0040]`) | `0.00192` (`[0.0015, 0.0023]`) | `0.00174` (`[0.0015, 0.0021]`) | `0.00150` | `0.4669` | `0.7793` | `0.8581` |
| `lev_cemap` (simple baseline) | `dCE` | `0.04808` | `0.02838` | `0.02158` | `0.01830` | `0.3806` | `0.6447` | `0.8481` |
| `lev_cemap` (simple baseline) | `dTVD` | `0.00953` | `0.00820` | `0.00810` | `0.00742` | `0.7782` | `0.9048` | `0.9164` |

*(Parentheses in the `dRPS` columns show `[p2.5, p97.5]` of the CI width across the `200` rater subsamples.)*

**Key takeaway from Study (c):** Even going all the way from **`r = 1` single rater per file (`100` ratings)** to **all `316` ratings (`m = 3.16`/file)** barely narrows `dRPS` CI width for `ref_gpt41_cemap` (`Ratio(1 -> all) = 0.9134`, `Ratio(2 -> all) = 1.0350`) and does not narrow `best_frontier` at all (`Ratio(1 -> all) = 1.0211`). The only configuration where going from `r = 1` to `r = 2..3` materially shrinks `dRPS` CI width is `lev_cemap` (`Ratio(1 -> all) = 0.4669`), because `lev_cemap` predicts almost identically to `CONST`, leaving tiny absolute variance (`~1e-6`) where `ce_map` training-fit noise from `100` ratings is visible. Notice also that `dTVD` width **increases** with `r` (`Ratio > 1.0`) because at `r = 1` empirical item distributions `p_hat` are point masses (`73%` at score `5`), whereas at `r = 3..5` fractional histograms emerge on disputed items.

![Task Learning Curve, Rater Depth Curve, and Minimum Detectable Effect](results/fig_exp83_learning_curves_and_power.png)

---

## 6. Study (d): Three-Level Variance Components, Minimum Detectable Effect, and Tasks Needed

Per-rating `RPS` differences `D[i, y] = RPS(judge_i, y) - RPS(CONST_i, y)` were decomposed by unbiased method-of-moments into within-file rater variance `sigma2_R`, between-file-within-task variance `sigma2_F`, and between-task variance `sigma2_T` (truncated at `0` for design projections, with raw untruncated estimates preserved in [`results/d_variance_components_mde.json`](results/d_variance_components_mde.json)).

### Table 4A: Three-Level Variance Components of Per-Rating `dRPS` (`N=316`, `2,000` task-bootstrap CIs)

| Frame | Configuration | Mean `dRPS` | `sigma2_T` (between-task) [95% CI] | `sigma2_F` (file-within-task) [95% CI] | `sigma2_R` (rater-within-file) [95% CI] | 3-Level share of task-mean var (`Task / File / Rater`) | Exp-74 non-rater share [95% CI] |
|---|---|---:|---|---|---|---|---|
| `LOTO25` | `ref_gpt41_cemap` | `+0.00497` | `1.81e-4 [9.46e-6, 3.78e-4]` | `2.88e-5 [6.70e-6, 5.85e-5]` | `6.30e-5 [9.98e-6, 1.56e-4]` | **`93.5% / 3.7% / 2.8%`** | `97.6% [86.2%, 99.4%]` |
| `LOTO25` | `best_frontier` (`h4_agy_argon:raw`) | `-0.03617` | `1.07e-3 [0.00, 2.60e-3]` | `1.07e-2 [1.62e-3, 2.22e-2]` | `1.30e-3 [4.74e-4, 2.33e-3]` | **`27.6% / 69.5% / 2.9%`** | `97.3% [94.1%, 98.6%]` |
| `LOTO25` | `lev_cemap` (simple baseline) | `-0.00007` | `2.59e-6 [7.72e-7, 4.45e-6]` | `2.88e-6 [1.18e-6, 4.93e-6]` | `3.06e-6 [1.32e-6, 5.31e-6]` | `72.6% / 20.1% / 7.3%` | `92.9% [84.9%, 96.1%]` |
| `LOTO25` | `h4_codex_astra:raw` | `-0.03593` | `0.00 [0.00, 1.74e-3]` | `9.05e-3 [1.56e-3, 1.91e-2]` | `5.54e-3 [1.76e-3, 1.07e-2]` | `0.0% / 82.7% / 17.3%` | `81.8% [57.7%, 91.7%]` |
| `LOTO25` | `H3_astra_native_probs:raw` | `-0.03366` | `2.38e-4 [0.00, 1.99e-3]` | `9.48e-3 [2.15e-3, 1.93e-2]` | `4.76e-3 [1.53e-3, 9.38e-3]` | `7.9% / 78.6% / 13.5%` | `86.6% [70.8%, 93.8%]` |
| `TEST10` | `ref_gpt41_cemap` | `-0.00293` | `7.01e-5 [0.00, 1.76e-4]` | `5.84e-5 [1.88e-5, 1.04e-4]` | `1.48e-5 [4.10e-6, 2.85e-5]` | `81.5% / 17.0% / 1.5%` | `98.5% [79.9%, 99.8%]` |
| `TEST10` | `best_frontier` (`h4_agy_argon:raw`) | `-0.03381` | `0.00 [0.00, 3.21e-5]` | `6.91e-3 [7.57e-6, 2.04e-2]` | `3.83e-4 [2.93e-5, 9.65e-4]` | `0.0% / 98.1% / 1.9%` | `96.2% [65.2%, 96.9%]` |
| `TEST10` | `lev_cemap` (simple baseline) | `-0.00305` | `2.04e-5 [4.03e-6, 3.69e-5]` | `8.84e-6 [3.38e-6, 1.43e-5]` | `1.12e-5 [1.24e-7, 2.77e-5]` | `86.5% / 9.4% / 4.2%` | `96.5% [93.2%, 99.9%]` |

*(Sensitivity at `N=251`: Exp-74 non-rater share on `LOTO25` is `95.7%` for `ref_gpt41_cemap`, `95.0%` for `best_frontier`, and `90.3%` for `lev_cemap`; analytic rater-width floor at `r -> infinity` on `LOTO25` `N=316` is `0.9860` of current width for `ref_gpt41_cemap` and `0.9855` for `best_frontier`.)*

### Table 4B: Minimum Detectable `|dRPS vs CONST|` at 80% Power (`two-sided alpha = 0.05`) and Tasks Needed (`N=316`)

Design variance for `K` tasks, `f` candidate files per task, and `r` ratings per file: `Var = (sigma2_T + sigma2_F / f + sigma2_R / (f r)) / K`, `MDE80 = (1.9600 + 0.8416) * sqrt(Var)`. `K80` is tasks needed for 80% power; `K50` is tasks needed for expected 95% CI half-width `< |effect|` ([`results/d_mde_table.csv`](results/d_mde_table.csv)).

| Frame | Configuration | `f` | `r` | `MDE80` `K=25` | `MDE80` `K=40` | `MDE80` `K=60` | `MDE80` `K=100` | `K80` at `|dRPS|=0.0029` | `K50` at `|dRPS|=0.0029` | `K80` at own observed `dRPS` | `K50` at own observed `dRPS` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `LOTO25` | `ref_gpt41_cemap` | `4` | `3` | `0.00779` | `0.00616` | `0.00503` | `0.00390` | **`181`** | **`89`** | `never (d=+0.0050)` | `never (d=+0.0050)` |
| `LOTO25` | `ref_gpt41_cemap` | `4` | `5` | `0.00775` | `0.00613` | `0.00500` | `0.00388` | **`179`** | **`88`** | `never (d=+0.0050)` | `never (d=+0.0050)` |
| `LOTO25` | `ref_gpt41_cemap` (sec. `f=8`) | `8` | `3` | `0.00767` | `0.00606` | `0.00495` | `0.00383` | `175` | `86` | `never (d=+0.0050)` | `never (d=+0.0050)` |
| `LOTO25` | `best_frontier` (`h4_agy_argon:raw`) | `4` | `3` | `0.03477` | `0.02749` | `0.02244` | `0.01738` | **`3,594`** (hundreds+) | `1,759` | **`24`** | **`12`** |
| `LOTO25` | `best_frontier` (`h4_agy_argon:raw`) | `4` | `5` | `0.03457` | `0.02733` | `0.02232` | `0.01729` | `3,554` (hundreds+) | `1,740` | **`23`** | **`12`** |
| `LOTO25` | `best_frontier` (sec. `f=8`) | `8` | `3` | `0.02778` | `0.02196` | `0.01793` | `0.01389` | `2,294` (hundreds+) | `1,123` | **`15`** | **`8`** |
| `LOTO25` | `h4_codex_astra:raw` | `4` | `3` | `0.02925` | `0.02312` | `0.01888` | `0.01462` | `2,543` (hundreds+) | `1,245` | **`17`** | **`9`** |
| `LOTO25` | `H3_astra_native_probs:raw` | `4` | `3` | `0.03071` | `0.02428` | `0.01982` | `0.01535` | `2,803` (hundreds+) | `1,372` | **`21`** | **`11`** |
| `LOTO25` | `lev_cemap` (simple baseline) | `4` | `3` | `0.00106` | `0.00084` | `0.00068` | `0.00053` | `4` | `2` | `5,661` (`d=-0.00007`) | `2,771` |
| `TEST10` | `ref_gpt41_cemap` | `4` | `3` | `0.00519` | `0.00411` | `0.00335` | `0.00260` | **`81` test** | **`40` test** | `79` test | `39` test |
| `TEST10` | `ref_gpt41_cemap` | `4` | `5` | `0.00518` | `0.00409` | `0.00334` | `0.00259` | **`80` test** | **`40` test** | `79` test | `39` test |
| `TEST10` | `best_frontier` (`h4_agy_argon:raw`) | `4` | `3` | `0.02350` | `0.01858` | `0.01517` | `0.01175` | `1,643` test | `804` test | **`13` test** | **`6` test** |

**Plain reading of Table 4B:**
- Raising rater depth from `r = 3` to `r = 5` ratings per file changes `K80` by **at most 1 to 2 tasks** (`181 -> 179` on `LOTO25` `ref_gpt41_cemap`; `24 -> 23` on `best_frontier`; `81 -> 80` on `TEST10` `ref_gpt41_cemap`), wasting `67%` more human rater hours for ~`0.5%` smaller MDE.
- Chasing a tiny `-0.0029` `ce_map` effect requires **`181` tasks on `LOTO25` (up to `366` tasks—hundreds of tasks—at the upper 95% CI of `sigma2_T`)** or **`81` held-out test tasks (`~160–200` total tasks in a 10/5/10 split) on `TEST10`**, and still would not distinguish a semantic judge from `lev_cemap` (`-0.0030` on `TEST10`).
- Evaluating **frontier distributional judges** (`|dRPS| ≈ 0.025–0.036`) or **inter-judge gaps of `|dRPS| ≈ 0.010–0.015`** is well-powered at **`K = 40 to 60` evaluation tasks**.

---

## 7. Study (e): Concrete Recommendation for the Next Rating Wave, Rater Hours, and Lean-Checked Outcomes

### Observed Rater Time (`TTJ Exp 09` Committed `native_main` Sheets, De-Identified Aggregate)

Across the `251` committed non-`A1` scored main rows (`results/e_rater_minutes.json`), `103` rows recorded `minutes_spent` (`148` blank, `0` unparseable):
- **Median:** `4.0` minutes per rating (`IQR`: `p25 = 4.0`, `p75 = 4.0` min; **mean:** `4.24` min; range `3.0` to `20.0` min).

| Design (`f = 4` files/task) | New tasks `K` | Ratings/file `r` | Total new ratings | Rater hours (`median 4.0 min`) | Rater hours (`mean 4.24 min`) | What this wave buys (`MDE80` when pooled with existing `25` tasks -> `25 + K` tasks) |
|---|---:|---:|---:|---:|---:|---|
| Stop adding depth to current `25` tasks | `0` | `+2` (`-> 5`) | `~200` | `13.3 h` | `14.1 h` | **Not recommended:** shrinks `dRPS` CI width by `< 1%` (`ratio 0.994`). |
| Minimum frontier-comparison expansion | `+25` (`50` total) | `2` | `200` | **`13.3 h`** | `14.1 h` | Doubles `K` (`25 -> 50`); cuts `MDE80` by `29%` (`best_frontier` `0.0246`, `ce_map` `0.0055`). |
| **Recommended balanced wave** | **`+35` (`60` total)** | **`2` to `3`** | **`280`–`420`** | **`18.7`–`28.0 h`** | **`19.8`–`29.7 h`** | Reaches `60` total tasks (`30` train+val / `30` sealed test); `MDE80 = 0.0050` (`ce_map`) and `0.0224` (`frontier`), resolving inter-frontier differences of `~0.012–0.015` `dRPS`. |
| Large confirmatory wave | `+75` (`100` total) | `2` to `3` | `600`–`900` | `40.0`–`60.0 h` | `42.4`–`63.6 h` | Reaches `100` total tasks (`MDE80 = 0.0039` `ce_map`, `0.0174` `frontier`). |
| Chasing `-0.0029` `ce_map` at 80% power | `+156` (`181` total) | `3` | `1,872` | **`124.8 h`** | `132.4 h` | **Not recommended:** spends `>120` rater hours chasing an effect smaller than `length_ratio_capped:ce_map`. |

### Concrete Wave Design Recommendations

1. **Freeze rater collection on the existing `100` files immediately.** Do not collect the remaining `~2,884` open cells on the same `25` tasks: `Ratio(3 -> all) = 1.003–1.021`, and even `r -> infinity` leaves `98.6%` of current `dRPS` CI width intact.
2. **Collect `+35` new tasks (reaching `60` total tasks) at `r = 2` independent raters per file (`3` only as a tie-breaker when the first two raters differ by `>= 2` points), `f = 4` (or `f = 6` diverse solver outputs) per task (`~19–28` total rater hours).** Going from `r = 2` to `r = 3` changes analytic width by `< 1%` (`1.0064 -> 0.9996`), so spending the budget on **more tasks at `r = 2`** strictly dominates `r = 3–5`.
3. **Target non-ceiling tasks (`human score 1–4`) rather than saturated `score = 5` tasks.** In `native_main`, `73.1%` (`231/316`) of ratings are `5` (Experiment 73), which makes `CONST` artificially strong (`RPS 0.0558–0.0740`), lets `length_ratio_capped:ce_map` beat `CONST`, and flattens the `K`-curve (`b = -0.23`). Select harder `VBV1` (`RealCodeSet`, `SecuritySet`, `IndustrySet`), `VBV2.1`, and `VBV3` tasks where solver agents produce partial specifications, subtle weakenings, or incomplete proofs rather than near-perfect translations.

### Can Lean-Checked Outcomes (Formal Ground Truth) Add Tasks Cheaply?

Committed repository evidence (Experiments 39, 42, 55, and 66; zero new runs) separates where Lean checking **can** and **cannot** substitute for human ratings:
- **Cannot directly replace human 6-class ratings on natural solver outputs (Experiment 39 & Experiment 66 R2):**
  1. *Elaboration bottleneck:* In Experiment 39, only `3 / 75` rated natural candidate files elaborated cleanly under Lean 4.22 without repair.
  2. *Prover incompleteness and prover-ranking reversal:* In Experiment 66 R2 (`99` natural VeriBench Experiment 106 v5 outputs across `50` tasks), two automated Lean entailment provers (main prover vs Gemini prover) disagreed on `15 / 36` shared Tiny-256 files and ranked judges with Spearman **`-0.126`** (`mean AUC 0.689` vs `0.782`). An unproved entailment means "prover timed out or failed", not "specification is wrong."
- **Can cheaply expand non-ceiling task coverage in two targeted ways (`$0` human rater hours):**
  1. *Kernel-checked refutations, differential testing (`DT`), and `VBV3` (`VeriBench-Infinity`) counterexamples:* Unlike entailment success (which suffers prover false negatives), a **Lean-compiled counterexample proof or failed `DT` input** objectively certifies that an implementation or formal specification is defective (ground-truth score `0–2`). Sampling natural candidates with `DT` failures breaks the `73.1%` score-`5` ceiling before spending human hours.
  2. *Constructed Lean-validated semantic probe ladders (Experiment 42, `194` probes across `24` references; Experiment 66 R1):* Across `56` language-model configurations, `G_P` (`1 - Brier` against Lean-checked probe validity) correlated at Spearman `0.779` with Experiment 39's held-out human criterion—provided deterministic lexical/count controls (`ctl|count_ratio`, `ctl|editdist`, which hijack monotone deletion indices in Experiment 66 R1 and Experiment 70) are explicitly included and rejected via strict semantic weakening probes.

---

## 8. Upstream Judge Harnesses and Provenance (Rule 7)

All `17` evaluated judge series come from committed frozen forecast artifacts (reused via `experiments/72_.../scripts/run_exp72.py`, zero new inference):
- **Panel A (`cert-judge` native 6-class forecasts, `no internet`, `no DT`):**
  - `api_gpt_4_1`, `api_gpt_4_1_mini`, `api_gpt_5_4`, `api_gpt_5_4_mini`: single-call OpenAI API native digit-logprob forecasts (`Experiment 69B`, `forecasts_all_measured.jsonl`).
  - `snap_qwen3_8b`: single-call local vLLM `Qwen/Qwen3-8B` native digit-logprob forecast on SNAP (`Experiment 69B`). (`snap_qwen3_8b_cot` was unmeasured offline in Experiment 71B and excluded by the complete-coverage gate.)
  - `api_gpt_4_1_cot`, `api_gpt_5_4_cot`: two-stage single-LLM critique-then-digit-logprob OpenAI API forecasts (`Experiment 71B`, `reasoning_effort="low"` stage 1 -> `"none"` stage 2).
- **Panel B (`trustworthy-theorem-judges` bridged frontier forecasts & judge-free baselines, `no internet`, `no DT`):**
  - `H2_astra` (`Codex CLI`, `gpt-6-astra`), `H2_opus` (`Claude Code`, `claude-opus-5-5`): 3-repeat agentic rubric scores binned with Laplace `alpha = 0.5` (`TTJ Experiment 27`).
  - `H3_astra_native_probs`: `Codex CLI` (`gpt-6-astra`) native 6-class probability forecast with train-split demonstrations (`TTJ Experiment 27`).
  - `h4_codex_astra` (`Codex CLI`, `gpt-6-astra`), `h4_agy_opus` (`Antigravity CLI`, `claude-opus-4-6/5-5` lane), `h4_agy_argon` (`Antigravity CLI`, `Gemini 4 Argon (high effort)`): zero-demonstration verbalized 6-class probability forecasts (`TTJ Experiment 28`).
  - Judge-free deterministic CPU baselines (`no model call`): `edit_similarity_seqmatcher`, `edit_similarity_levenshtein` (`lev_cemap`), `length_ratio_capped`, `seeded_random_uniform` (`seed = 69`).

---

## 9. Controls, Caveats, and What Failed

1. **`C2` failed on `ref_gpt41_cemap` (`b = -0.2322 [-0.4100, -0.1518]`):** This is a genuine failure of the `H1` decision rule, not a bug. Because `73.1%` of ratings are `5` and `ce_map` compresses predictions toward `CONST`, `K = 5` task-bootstrap intervals miss the few non-`5` outlier tasks and understate small-`K` uncertainty, flattening the empirical `K`-curve.
2. **Judge-free controls match or beat `ref_gpt41_cemap`:** On `LOTO25`, `length_ratio_capped:ce_map` (`dRPS -0.0046 [-0.0089, -0.0011]`) beats `CONST` while `ref_gpt41_cemap` loses (`+0.0050 [+0.0004, +0.0109]`). On `TEST10`, both `lev_cemap` (`-0.0030 [-0.0060, -0.0003]`) and `length_ratio_capped:ce_map` (`-0.0041 [-0.0060, -0.0020]`) beat `CONST` while `ref_gpt41_cemap` ties (`-0.0029 [-0.0090, +0.0014]`).
3. **`C3` (`Ratio(3 -> all) > 0.90`) has low leverage by design** (noted in `PREREG.md` Section 6 before running): only `34 / 100` files have `4` or `5` ratings at `N=316`, so `r = 3` retains `276 / 316` ratings. The stronger evidence that rater depth does not help is `Ratio(1 -> all) = 0.9134` (`ref_gpt41_cemap`) and `1.0211` (`best_frontier`), plus the three-level variance split (`2.8%–2.9%` rater share).
4. **Wide uncertainty on `sigma2_T` from `25` tasks:** Because `sigma2_T` is estimated from `25` task means (`10` in `TEST10`), its 95% task-bootstrap interval spans an order of magnitude (`[9.46e-6, 3.78e-4]` for `ref_gpt41_cemap`), and `sigma2_T_raw` truncates at `0` for `h4_codex_astra:raw` (`-1.42e-4` raw on `LOTO25`) where within-task file variance `sigma2_F / 4` already accounts for the full dispersion of task means. All `K > 25` MDE and `K80` rows are parametric planning projections under `1 / sqrt(K)`, not direct measurements beyond `25` tasks.
5. **Fixed `LOTO25` forecasts in Study (b):** As pre-registered (`PREREG.md` Section 6), Study (b) subsampled `K` tasks from the `25`-task `LOTO` difference vectors without refitting `ce_map` on `K - 1` tasks; refitting `ce_map` at `K = 5` would make small-`K` widths even wider (steepening `b`, not flattening it).

---

## 10. Comparison with Grok Bot's Experiment 79 (`12-02-2026` Check on `origin/main`)

Checked `origin/main` at commit `30fe0b6` after locking Experiment 83's results and verdict above:
- Grok Bot's parallel folder [`experiments/79_rater_budget_learning_curve_tasks_vs_raters_start_02Dec2026/`](../79_rater_budget_learning_curve_tasks_vs_raters_start_02Dec2026/PREREG.md) currently contains **`PREREG.md` only** (`results.md` has not yet landed on `main`, as Experiment 79 awaits Experiment 77's newly scored API and open-weight forecasts).
- **Design differences (recorded without modifying Experiment 83's verdict):**
  1. Experiment 79 uses point-estimate thresholds (`H79a: b < -0.30`, `H79b: Ratio(1 -> all) >= 0.85` at `K = 25`, `B = 400` inner draws, `seed = 79`) and evaluates `h4_codex_astra` plus Experiment 77 forecasts, whereas Experiment 83 requires an outer-bootstrap 95% CI `b_hi < -0.20` (`R = 400` outer populations, `S = 2,000` primary subsets, `inner = 1,000`, `seed = 83`) on both `ref_gpt41_cemap` and `best_frontier` (`h4_agy_argon:raw`), plus a three-level (`Task / File / Rater`) method-of-moments variance decomposition and paired `N=251` vs `N=316` stability across all `51` configurations.
  2. On the shared configurations, Experiment 83's measurements anticipate a split outcome under Experiment 79's point rules as well: `h4_codex_astra:raw` has point slope `b = -0.3276` (`< -0.30`), whereas `api_gpt_4_1:ce_map` has `b = -0.2322` (`>= -0.30`), while both satisfy `Ratio(1 -> all) >= 0.85` (`0.9134` for `api_gpt_4_1:ce_map`, `1.0211` for `h4_agy_argon:raw`). Once Experiment 79's `results.md` lands, post-Dec-7 independent QA should cross-check both folders directly.
