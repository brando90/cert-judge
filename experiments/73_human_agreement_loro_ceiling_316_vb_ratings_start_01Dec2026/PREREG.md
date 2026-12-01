# PREREG: Experiment 73 — Human-Human Agreement, Leave-One-Rater-Out (`LORO`) Proper-Score Ceiling, and Item-Noise Decomposition on `316` VeriBench Ratings

**Doc link:** <https://github.com/brando90/cert-judge/blob/main/experiments/73_human_agreement_loro_ceiling_316_vb_ratings_start_01Dec2026/PREREG.md>

Date: 12-01-2026
**Written `12-01-2026` (`America/Los_Angeles`) before any Stage 2 analysis script ran and before inspecting the numeric score values (`0..5`) of the `65` post-`11-29` human ratings.**
**Orchestrator / Author:** `Gemini 4 Carbon (high effort)` in `Antigravity CLI` (`skampere1`).
**Cost:** `$0.00` (CPU only, zero Large Language Model [`LLM`], prover, or Differential Testing [`DT`] calls; `no DT applicable`; no Lean compilation).

## 1. What Was Seen Before Writing This Pre-Registration

- Published `N=247` (`11-24-2026`) and `N=250` (`11-26-2026`) human agreement and `LORO` ceiling summaries in `experiments/67_new_vb_team_ratings_rps_ce_tvd_rerun_of_the_certjudge_panel/RESULTS.md`, `experiments/68_proper_scoring_expansion_e39_e63_and_vb_ratings_start_24Nov2026/RESULTS_proper_scoring_expansion_11-24-2026.md` (Study D), `experiments/69_proxy_target_proper_score/RESULTS.md`, and `experiments/70_proper_scoring_proxy_target_alignment_and_selection_start_26Nov2026/results.md` (Study 1).
- Outcome-blind count check on `12-01-2026 11:51:44 PST` (`2026-12-01T19:51:44Z`): `316` non-`A1` numeric ratings across `100` files / `25` tasks (`T05:100, T08:100, T10:53, T12:30, T06:16, V04:16, V02:1`; `2`-rater files dropped from `52` to `24`; `>=3`-rater files rose from `48` to `76`; `T10` has `53` blank attestations and `1` unscored partial row `item004`; `V04` has `16` `yes` attestations). The `0..5` scores of the `65` post-`11-29` rows were not inspected.

## 2. Research Question

With two additional multi-item VeriBench raters (`T10` at `53` items, `V04` at `16` items) raising total coverage from `250`/`251` to `316` (`mean 3.16` raters/file across `100` files / `25` tasks):
1. How well do the newly active raters (`T10`, `V04`) agree with `T05`, `T08`, `T12`, and `T06` on proper distributional losses (`RPS`, `CE`, `TVD` first) and scalar agreement (`ICC(A,1)`, `QWK`, `MAE`, signed `bias`, `Spearman`, `Pearson` secondary)?
2. How do the Leave-One-Rater-Out (`LORO`) human proper-scoring ceiling (unsmoothed empirical and `Laplace alpha=0.5` smoothed), the `25`-task `LOTO CONST` baseline, the per-item empirical rater-disagreement floor (`rps_decomp`), and the `74.0%` score-`5` ceiling shift from `N=250` and `N=251` to `N=316`?
3. Does excluding blank-attestation rows (`85/316` rows, including `T10`'s `53` and `T12`'s `30`) materially alter the human floor or `LOTO CONST`?

## 3. Data, Shared Code, and SHA-256 Pins

- **Repository commits pinned:**
  - `cert-judge` `HEAD`: `c44586a8706c19c4ab8a8f80bc362df3ee5a51ec`
  - `trustworthy-theorem-judges` `HEAD`: `0eacee05f3e0a707bb707d4dc01fe9617881b936`
- **Shared canonical code (reused verbatim):**
  - `experiments/69_proxy_target_proper_score/69b/scripts/common.py` (`SHA-256: 92e4e708ffae4c269f94a1d1e0fb1d40e0dbe43f21b1f95d44f135bbbe823c7b`)
  - `experiments/68_proper_scoring_expansion_e39_e63_and_vb_ratings_start_24Nov2026/scripts/metrics.py` (`SHA-256: e3b0e986cf8511e5f87f0d27f4fca7b324be581f20ca359b91a864b3dcbcfbb7`) — `leave_one_rater_out_ceiling`, `rps_decomp`, `rps_item`, `ce_item`, `tvd_item`, `brier_item`, `icc_two_way_both`, `quadratic_weighted_kappa`, `fit_const`, `task_cluster_bootstrap`, `paired_task_signflip_p`.
- **Snapshots compared (`A1` excluded; `T30` `HTTP 401` logged as unverified; rater IDs only, zero rater names or raw per-rater tables saved):**
  1. **`N250` (`11-26-2026` committed snapshot):** `experiments/69_proxy_target_proper_score/data/cert-judge-data/ttj-exp09-live-sync-2026-11-26/ratings/` (`Gate G0`: reproduce Exp 70 Study 1 `LORO RPS = 0.0580`, `LOTO CONST RPS = 0.0698`, `T05–T08 QWK = 0.7571` within `<= 1e-6`).
  2. **`N251` (`11-29-2026` committed sync):** `../trustworthy-theorem-judges/experiments/09_prepare_packets_and_collect_human_ratings_start_28Sep2026/ratings/` (`RAW_MANIFEST.json` `SHA-256: 26884c226e5edf73842fdf61271ff7f80136c65b99fc4366749fa82c0eb7b7b0`).
  3. **`N_live` (`12-01-2026` live public CSV readback, `316` ratings at `11:51:44 PST`):** fetched read-only from `docs.google.com`.

## 4. Metrics, Resampling, and Exact Decision Rules

- **Primary metric:** Normalized individual-rating `RPS` (`[0, 1]`, lower better), decomposed on every artifact via `metrics.py:rps_decomp` into `CDF_dist_error + empirical_rater_disagreement` (plus unbiased finite-rater noise adjustment $\frac{m_i}{m_i - 1}\text{disag}_i$ across `m_i >= 2` items).
- **Secondary metrics (leading columns right after `RPS`):** `CE` (`Laplace alpha=0.5` for single/held-out raters so `CE` is finite), `TVD`, `Brier`, `MAE_05`, signed `bias_05` (`rater_A - rater_B`), `ICC(A,1)`, `QWK`. **Diagnostic columns (rightmost only):** `Spearman` and `Pearson` (marked `UNDEFINED_CONST` if either rater is constant on the shared subset, never silently dropped).
- **Pairwise human-human table rule:** Report **every** rater pair `(A, B)` with `>= 8` shared scored items (and summarize all remaining non-empty pairs `< 8` items in a completeness appendix so full denominators `316/316` are preserved). Treat rater `A` predicting rater `B` symmmetrically via point-mass / `Laplace(0.5)` `RPS`, `CE`, and `TVD`.
- **Resampling unit & paired tests:** `task` (`25` tasks overall, plus split-stratified summaries on `train` `10` / `validation` `5` / `test` `10` tasks from `69C`). `B = 2,000` task-cluster bootstrap draws, `seed = 69`. Paired cross-snapshot differences (`LORO_RPS(N_live) - LORO_RPS(N250)`, `disag(N_live) - disag(N250)`, `CONST_RPS(N_live) - CONST_RPS(N250)`) use paired task-level differences over the `25` tasks:
  - **Rule for `"improves"` / `"shifts significantly"`:** Mean paired task difference `< 0` and `95%` task-bootstrap `CI hi < 0` (for a decrease) or `mean > 0` and `CI lo > 0` (for an increase).
  - **Rule for `"tighter"` CIs:** `width_ratio = width(N_live) / width(N250) <= 0.85` (**materially tighter**), `0.85 < width_ratio < 0.95` (**modestly tighter**), `0.95 <= width_ratio <= 1.05` (**unchanged**), `> 1.05` (**wider**).
- **Exact meaning of `"supports"`:** `N_live` **SUPPORTS** a reliable, tighter human benchmark floor if **(C1)** every newly active rater (`T10`, `V04`) has pairwise `RPS <= 0.12` (on `[0,1]`) and `within-1` agreement `>= 0.85` with both complete raters (`T05`, `T08`), **(C2)** the smoothing dilution gap `LORO_smoothed_RPS - LORO_empirical_RPS` shrinks by **`>= 15%`** (`gap_ratio <= 0.85`, paired `95% CI hi < 0` on the gap change) OR empirical `LORO RPS` `width_ratio <= 0.85`, **AND (C3)** attestation sensitivity (`all N_live` vs `drop blank attestations` [`n=231`]) shifts `LOTO CONST RPS` and empirical `LORO RPS` by `< 0.015` in absolute value. Any violated clause downgrades the verdict to **PARTIALLY SUPPORTS** or **REFUTES**, stated plainly in line 1 of `results.md`.

## 5. Pre-Registered Hypotheses (`H1`–`H4`)

- **`H1` (High ordinal agreement of `T10` and `V04` with `T05`/`T08`/`T12`):** On shared items (`n=53` for `T10` vs `T05`/`T08`, `n=16` for `V04` vs `T05`/`T08`), pairwise `RPS <= 0.12`, `within-1 >= 0.85`, and `QWK >= 0.55` (unless range-restricted at `5`, in which case `RPS` and `MAE` stay low while `Spearman`/`QWK` degrade—demonstrating why `RPS` beats correlation on human-human checks too).
- **`H2` (`LORO` smoothing-gap shrinkage):** Because `2`-rater items fall from `52/100` (`N=250`) to `24/100` (`N=316`), `LORO_smoothed_RPS - LORO_empirical_RPS` (`0.1420 - 0.0620 = 0.080` at `N=247`) shrinks by `>= 15%` (`paired d_gap < 0, CI hi < 0`), while empirical `LORO RPS` stays in `[0.045, 0.080]`.
- **`H3` (Per-item human mean noise shrinks on the `57` updated items, while `25`-task `LORO` CI width changes modestly):** Within-item standard error of the human mean $s_i / \sqrt{m_i}$ decreases on average across the `100` items, whereas the `25`-task bootstrap CI width on empirical `LORO RPS` has `width_ratio > 0.80` because `K=25` tasks is fixed.
- **`H4` (Score-`5` ceiling & attestation robustness):** Overall share of score-`5` ratings remains high (`>= 65%`, compared to `74.0%` at `N=250`), continuing to compress scalar rank correlations, and dropping the `85` blank-attestation rows changes `LOTO CONST RPS` by `< 0.015`.
