# PREREG: Experiment 72 — `$0` CPU Re-Score of Frozen Judge Forecasts and Ensembles on Refreshed VeriBench Human Ratings (`N=316`)

**Doc link:** <https://github.com/brando90/cert-judge/blob/main/experiments/72_rescore_frozen_forecasts_316_vb_ratings_start_01Dec2026/PREREG.md>

Date: 12-01-2026
**Written `12-01-2026` (`America/Los_Angeles`) before any Stage 2 evaluation script ran and before inspecting the numeric score values (`0..5`) of the `65` post-`11-29` human ratings.**
**Orchestrator / Author:** `Gemini 4 Carbon (high effort)` in `Antigravity CLI` (`skampere1`).
**Cost:** `$0.00` (CPU only, zero Large Language Model [`LLM`], prover, or Differential Testing [`DT`] calls; `no DT applicable`; no Lean compilation).

## 1. What Was Seen Before Writing This Pre-Registration

- Published `N=247` / `N=250` / `N=251` outputs in `experiments/67_new_vb_team_ratings_rps_ce_tvd_rerun_of_the_certjudge_panel/`, `experiments/68_proper_scoring_expansion_e39_e63_and_vb_ratings_start_24Nov2026/`, `experiments/69_proxy_target_proper_score/` (`69B`/`69C`), `experiments/70_proper_scoring_proxy_target_alignment_and_selection_start_26Nov2026/`, `experiments/71_reasoning_and_ensemble_proper_score/`, and `../trustworthy-theorem-judges/experiments/{22,25,26,27,28,29,30,34}_*`.
- An outcome-blind inventory read of the `33` public Google Sheets on `12-01-2026 11:51:44 PST` (`2026-12-01T19:51:44Z`) verifying `316` non-`A1` numeric ratings across `100` files / `25` tasks (`T05:100, T08:100, T10:53, T12:30, T06:16, V04:16, V02:1`; `T30` `HTTP 401`; `0` score edits since `11-26-2026`). None of the `65` newly added rating values was read or scored against any judge prior to freezing this document.

## 2. Research Question

When `66` new VeriBench team human ratings (`N=250` → `N=316`, or `+65` vs `N=251`) are incorporated on the `100` `native_main` Lean files (`25` tasks):
1. Do calibrated single-judge forecasts, proper-score selectors (`Formulation ③` vs `Formulation ④`), and convex/logarithmic ensembles improve or maintain their advantage over the constant marginal forecast (`CONST`) and over `Pearson`-selected judges on normalized Ranked Probability Score (`RPS`, primary), Cross-Entropy (`CE`), and Total Variation Distance (`TVD`)?
2. Do the `95%` task-cluster bootstrap Confidence Intervals (`CIs`) become materially tighter (`width_ratio <= 0.85`), and does the erratic split-to-split `"0.6 / 0.8 / 0.8"` correlation jump (`train` / `validation` / `test` Spearman and Pearson) stabilize?

## 3. Data, Forecast Panels, and SHA-256 Pins

- **Repository commits pinned:**
  - `cert-judge` `HEAD`: `c44586a8706c19c4ab8a8f80bc362df3ee5a51ec`
  - `trustworthy-theorem-judges` `HEAD`: `0eacee05f3e0a707bb707d4dc01fe9617881b936` (ratings last synced at `10b4535`, `11-29-2026`)
- **Shared canonical code (reused verbatim, never rewritten):**
  - `experiments/69_proxy_target_proper_score/69b/scripts/common.py` (`SHA-256: 92e4e708ffae4c269f94a1d1e0fb1d40e0dbe43f21b1f95d44f135bbbe823c7b`) — sealed `10 / 5 / 10` (`train / validation / test`) task split (`SPLIT`), item join on `item_id`, and `T06` `item020` path repair (`task_16_certificate_hostname/agent_lean/agent_2.lean`).
  - `experiments/68_proper_scoring_expansion_e39_e63_and_vb_ratings_start_24Nov2026/scripts/metrics.py` (`SHA-256: e3b0e986cf8511e5f87f0d27f4fca7b324be581f20ca359b91a864b3dcbcfbb7`) — `rps_item`, `ce_item`, `tvd_item`, `binned_repeats_to_probs`, `fit_const`, `fit_ce_ordinal`, `fit_pearson_gauss`, `spearman_corr`, `pearson_corr`, `scalar_agreement_summary`, `paired_task_signflip_p`.
- **Three human-rating snapshots compared side by side (`A1` excluded; `source_label=main`, integer `final_score_0_5` in `{0..5}`):**
  1. **`N250` (`11-26-2026` committed baseline):** `experiments/69_proxy_target_proper_score/data/cert-judge-data/ttj-exp09-live-sync-2026-11-26/ratings/` (`250` ratings; reproduces `eval_69b_all_measured.json` `a8d07e84...`, `eval_69c_all_measured.json` `7f3676aa...`, `eval_71a.json` `89b85a52...` to `<= 1e-12` as Gate G0).
  2. **`N251` (`11-29-2026` committed `trustworthy-theorem-judges` sync):** `../trustworthy-theorem-judges/experiments/09_prepare_packets_and_collect_human_ratings_start_28Sep2026/ratings/` (`RAW_MANIFEST.json` `SHA-256: 26884c226e5edf73842fdf61271ff7f80136c65b99fc4366749fa82c0eb7b7b0`; `251` ratings).
  3. **`N_live` (`12-01-2026` live public CSV readback, `316` ratings at `11:51:44 PST`):** fetched read-only from the `33` `native_main` `spreadsheet_id`s in `RAW_MANIFEST.json` (`docs.google.com` only; `T30` `HTTP 401` logged as unverified). Exact fetch timestamp (`America/Los_Angeles` and UTC) and per-rater ID counts are recorded in `results/`; zero raw rows and zero rater names are written to disk.
- **Frozen forecast panels evaluated (`$0` CPU, `100/100` files required per complete judge):**
  - **Panel A (`cert-judge` native 6-class panel, `7` judges):**
    - `5` `69B` direct digit-logprob judges in `experiments/69_proxy_target_proper_score/69b/results/forecasts_all_measured.jsonl` (`SHA-256: 679ca9e31632d83baead5c41a7f01790b9bbadfa043daf8f50e77fd990612b79`): `api_gpt_4_1`, `api_gpt_4_1_mini`, `api_gpt_5_4`, `api_gpt_5_4_mini`, `snap_qwen3_8b`.
    - `2` `71B` two-stage critique→digit judges: `experiments/71_reasoning_and_ensemble_proper_score/results/forecasts_api_gpt_4_1_cot.jsonl` (`SHA-256: 774bcd5164467d6c0065d90f2d7fd18ec9de2a779a11ea6c6a52417a27faef99`) and `forecasts_api_gpt_5_4_cot.jsonl` (`SHA-256: 3d89afd660643106a2999361df15762fa73927c81162c82911f538b67f4b979c`). (`snap_qwen3_8b_cot` remains explicitly logged as `UNMEASURED_OFFLINE_WEIGHTS_MISSING`, never silently dropped.)
    - Evaluated under: (i) **`25`-task Leave-One-Task-Out (`LOTO`)** (`69B` raw + `LOTO ce_map` + `LOTO pearson_map` vs `LOTO CONST`), (ii) **`69C` Formulations ③ vs ④** on the sealed `10/5/10` split, and (iii) **`71A` (`5`-judge) & `71A+71B` (`7`-judge) cross-judge selectors and ensembles** (`const`, `ref_gpt41_cemap`, `xjudge_{native,cemap}_val_{rps,ce,pearson}`, `ens_uniform_raw`, `ens_uniform_cemap`, `ens_val_rps_simplex_cemap`, `ens_logit_avg_cemap`).
  - **Panel B (Bridged frontier judges & Experiment 67/68D/70 deterministic baselines on the same `100` files):**
    - Because Experiment 67's `P8_STRICT_B` per-item outputs (`out_gpt.jsonl`, `out_opus.jsonl`, `out_qwen.jsonl`) were never committed to Git (explicitly logged as `NOT_RECOMPUTABLE_WITHOUT_NEW_CALLS`), Panel B evaluates all committed `100`-file frontier forecasts bridged in Experiment 70 Study 4 plus `H4`:
      - `H2_astra` and `H2_opus` (`3` repeats binned with `alpha=0.5`, `judge_scores_h2_11-24-2026.csv`, `SHA-256: f659f35e6347b0eb589eb6f2c4b26b8be0d2d9032b1f242861659d481d8b8d03`),
      - `H3_astra_native_probs` (`h3_features_trainval_11-24-2026.csv` `2f2e6c5a...` + `h3_features_test_11-24-2026.csv` `50ae8b64...`),
      - `h4_codex_astra` (`90a9a790...`), `h4_agy_opus` (`9bdaa647...`), `h4_agy_argon` (`3d7a096c...`) from `../trustworthy-theorem-judges/experiments/28_.../results/`,
      - Judge-free deterministic baselines from `main_rating_task/` Lean files: `edit_similarity` (`SequenceMatcher` and `Levenshtein`), `length_ratio_capped`, and `seeded_random_uniform` (`seed=69`).

## 4. Metrics, Resampling, and Exact Decision Rules

- **Metric order in every judge comparison table:** `RPS` (primary, `[0, 1]`, lower better), `CE` (secondary, nats, floor `1e-12`, lower better), `TVD` (secondary, `[0, 1]`, lower better), `MAE` and signed `bias` (`judge_mean_05 - human_mean_05`, positive = lenient), followed in the rightmost columns by diagnostic `Spearman` and `Pearson` (each with task-bootstrap `95%` CIs).
- **Resampling unit & paired bootstrap:** `task` (`10` test tasks on sealed `69C`/`71A`, `25` tasks on `LOTO`). `B = 2,000` draws, `seed = 69` (`numpy.random.default_rng(69)`), identical to `eval_69b.py` / `eval_69c.py` / `eval_71a.py`. Paired comparisons resample the task-level difference vector `d_t = L_{A,t} - L_{B,t}`. Correlation CIs resample task clusters (all `4` files of each drawn task) and record the count of finite draws (`finite_draws / 2000`).
- **Exact rule for `"improves"` / `"beats"` (gain):** Method `A` beats baseline `B` (`CONST`, `ref_gpt41_cemap`, or `Pearson` selector) if and only if **`mean(dRPS) < 0` AND `95% CI hi < 0`**. When comparing a judge's relative skill on `N_live` vs `N250`, skill improves only if the paired task difference of `(RPS_judge - RPS_CONST)` between `N_live` and `N250` has **`mean < 0` AND `95% CI hi < 0`**.
- **Exact rule for `"tighter"` CIs:** Let `width_ratio = width(N_live) / width(N250)` (and secondarily `width(N_live) / width(N251)`). Classify **`width_ratio <= 0.85`** as **materially tighter** (`>=15%` narrower), `0.85 < width_ratio < 0.95` as **modestly tighter**, `0.95 <= width_ratio <= 1.05` as **unchanged (task-limited)**, and `> 1.05` as **wider**.
- **Exact rule for `"0.6/0.8/0.8"` split-jump improvement:** Report `Spearman` and `Pearson` with `95%` task-bootstrap CIs separately on `train` (`10` tasks), `validation` (`5` tasks), and `test` (`10` tasks). The split profile improves only if `Delta_split_rho = max(rho_train, rho_val, rho_test) - min(rho_train, rho_val, rho_test)` decreases from `N250` to `N_live` **AND** `width(rho_test, N_live) / width(rho_test, N250) <= 0.85` with `rho_test > 0`.
- **Exact meaning of `"supports"`:** The `N_live` rating wave **SUPPORTS** making `cert-judge` evaluations more trustworthy if **(C1)** `ref_gpt41_cemap` and `xjudge_cemap_val_rps` (plus bridged `H3_astra_native_probs` / `h4_*` under `LOTO ce_map`) beat `CONST` on `RPS` (`mean < 0, hi < 0`), **(C2)** proper-score selection (`rps_3` / `rps_4` / `xjudge_cemap_val_rps`) beats or ties `Pearson` selection with zero reversals, **AND (C3)** median `width_ratio` (`N_live / N250`) across the primary `ce_map` / ensemble `vs CONST RPS` CIs is `<= 0.85`. If `(C1)` and `(C2)` hold while `(C3)` fails (`median width_ratio > 0.85`), verdict is **PARTIALLY SUPPORTS (proper-score wins hold, but CIs remain bottlenecked by `10` test / `25` total tasks rather than rater depth)**. If `(C1)` fails (e.g., `ref_gpt41_cemap` no longer clears `hi < 0`), verdict **GOES AGAINST / REFUTES** the claim and must be stated up front.

## 5. Pre-Registered Hypotheses (`H1`–`H5`)

- **`H1` (`69C` & `71A` headline stability):** `ref_gpt41_cemap` (`api_gpt_4_1:ce_map`) and `xjudge_cemap_val_rps` continue to beat `CONST` (`mean dRPS < 0, hi < 0`) on `N_live`, and proper-score selection beats `Pearson` selection on `5/5` judges in Formulation ③ (`rps3 - pearson3` `hi < 0`).
- **`H2` (`71A` ensemble boundary):** `ens_logit_avg_cemap` and `ens_uniform_cemap` (which missed `hi < 0` vs `CONST` by `+0.0007` and `+0.0008` at `N=250`) either cross `hi < 0` or move closer to `0` as `22` new test-split ratings reduce item-histogram noise.
- **`H3` (CI width ratio is task-limited, `> 0.85`):** Because `N_live` adds ratings within the **same** `10` test tasks (`25` total tasks), median `width_ratio` (`N_live / N250`) on `vs CONST RPS` CIs will sit in `[0.86, 1.05]` (**not** `<= 0.85`), falsifying the naive expectation that `+26%` more ratings alone makes `10`-task CIs narrow.
- **`H4` (`"0.6/0.8/0.8"` correlation instability persists on `5`–`10` task splits):** Across `train` (`10` tasks), `validation` (`5` tasks), and `test` (`10` tasks), `Spearman` CIs remain wide (`width >= 0.35` on `10` tasks) and split-to-split jumps remain large (`Delta_split_rho >= 0.20` on most `69B` judges) despite `N=316`, whereas `H3`/`H4` frontier judges show higher rank correlation (`>= 0.50` on `25` tasks) alongside superior `RPS`/`CE`/`TVD`.
- **`H5` (Bridged frontier judges beat `69B` single-token judges on `N_live`):** On `25`-task `LOTO` and sealed `test`, `H3_astra_native_probs` and `h4_codex_astra` / `h4_agy_opus` (`ce_map` and raw) achieve lower `RPS`, `CE`, and `TVD` than `69B` raw judges and beat `CONST` (`hi < 0`).
