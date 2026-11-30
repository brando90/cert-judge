# PREREG: experiment 71, reasoning-first native 6-class scores and proper-score ensembles

**Written 11-29-2026, America/Los_Angeles, before any Experiment 71 evaluation or model call.** This document is the pre-registration. Primary metric is Ranked Probability Score (RPS, lower better). Cross-entropy (CE) and total variation distance (TVD) are secondary. Spearman and Pearson of the forecast expected score against the item-mean human rating are diagnostic only.

No Gemini, no Antigravity (`agy`). Experiment 71A is $0 (offline reuse of already-measured 69B forecasts). Experiment 71B may spend at most **$40** of remaining approved OpenAI budget, tracked from actual token usage. SNAP GPU scoring is $0 and runs only on completely idle GPUs (0% utilization and <100 MiB used at launch). Existing jobs are not killed or disturbed.

## Shared data and split

- Frozen TTJ Exp 09 human rating packet: `/dfs/scratch0/brando9/cert-judge-exp69b/trustworthy-theorem-judges/experiments/09_prepare_packets_and_collect_human_ratings_start_28Sep2026/rating_task_packet/main_rating_task` (100 files, 25 tasks, 250 main ratings). Item join, path repair for T06 `item020`, and the rater rubric follow `experiments/69_proxy_target_proper_score/69b/scripts/common.py`.
- Forecasts for 71A: `experiments/69_proxy_target_proper_score/69b/results/forecasts_all_measured.jsonl` (500 rows; judges `snap_qwen3_8b`, `api_gpt_4_1_mini`, `api_gpt_4_1`, `api_gpt_5_4_mini`, `api_gpt_5_4`).
- **Exact sealed 10/5/10 task split from experiment 69C** (`sha256("exp69c|" + task_folder)` order already frozen in `69b/scripts/common.py` and `69c/PREREG.md`):

| Split | Tasks |
|---|---|
| Train (10) | `task_16_certificate_hostname`, `task_05_factorial`, `task_25_maximum_list_element`, `task_14_statistical_quantiles`, `task_10_lower_median`, `task_22_shell_quoting`, `task_15_prime_fibonacci_search`, `task_06_counting_sort`, `task_21_tor_hidden_service`, `task_02_edit_distance` |
| Validation (5) | `task_07_transport_layer_security_downgrade`, `task_01_heap_sort`, `task_17_heapsort_algorithm`, `task_19_string_prefixes`, `task_23_duplicate_characters` |
| Test (10) | `task_09_sum_of_digits`, `task_03_application_entitlements`, `task_11_html_escaping`, `task_12_mean_absolute_deviation`, `task_13_primality_testing`, `task_08_base32_encoding`, `task_20_integer_exponentiation`, `task_24_trusted_platform_module_hash_safe`, `task_04_integer_string_sequence`, `task_18_topological_sorting` |

Maps and the constant forecast are **fit on train tasks only**. Hyperparameters and selector/ensemble choices are **made on validation tasks only**. The 10 test tasks are touched once, after all choices are frozen. Item order is `item_id` ascending, matching 69C. Per-task means use unique test-task order `dict.fromkeys` over that item sequence, matching `eval_69c.py`.

Calibration maps and CONST are the experiment 68 fitters already used in 69C: `fit_ce_ordinal` (cumulative-logit CE map of expected score), `fit_pearson_gauss` (discretized-Gaussian Pearson map), and `fit_const` (Laplace-smoothed train-task marginal, `alpha=0.5`).

## Uncertainty

Task-level bootstrap, **B = 2,000** draws, **seed = 69**, identical to `eval_69b.py` / `eval_69c.py`: resample the 10 test-task (or, for 71B LOTO, 25-task) paired differences with `numpy.random.default_rng(seed)` and `integers`, then 2.5/97.5 percentiles. A method **beats** a baseline when the mean paired difference `RPS_method − RPS_baseline` is negative **and** the 95% interval has `hi < 0`. A tie, or an interval that covers 0, is not a win. p-val = n/a. Dry-run or incomplete forecasts are labeled and do not decide a win.

## Experiment 71A ($0, offline)

**Question.** On the sealed 10-task test split (CONST test RPS is the 69C train-marginal forecast, previously 0.0520), do (i) cross-judge selection by a proper score and (ii) convex probability ensembles beat CONST and/or the pre-registered single-judge reference `api_gpt_4_1` + train-fit `ce_map` (previously 0.0495 test RPS under 69C Formulation ④)?

### 71A methods (frozen before looking at test)

**References (not chosen on test):**

- `const`: train-task `fit_const`.
- `ref_gpt41_cemap`: `api_gpt_4_1` probabilities passed through a `ce_map` fit on train only. This is the 69C headline single-judge reference.

Single-judge `native`, `ce_map`, and `pearson_map` test numbers for all five 69B judges are reported as context. They are not additional selectors.

**Cross-judge selection.** Among the five 69B judges, pick exactly one judge on validation, then evaluate that judge once on test.

- `xjudge_native_val_rps` / `xjudge_native_val_ce` / `xjudge_native_val_pearson`: selection over **raw native** 6-class vectors, by validation task-mean RPS (lower), validation task-mean CE (lower), or validation Pearson of expected score vs item-mean rating (higher; NaN treated as −999, ties broken by lexicographically smaller judge name).
- `xjudge_cemap_val_rps` / `xjudge_cemap_val_ce` / `xjudge_cemap_val_pearson`: the same three selectors, but each judge is first passed through its own train-fit `ce_map`.

**Convex ensembles** of the five judges (or of their train-fit `ce_map` forecasts). Mixed vectors are renormalized to the simplex if needed.

- `ens_uniform_raw`: uniform arithmetic mean of the five raw native vectors.
- `ens_uniform_cemap`: uniform arithmetic mean of the five train-fit `ce_map` vectors.
- `ens_val_rps_simplex_cemap`: nonnegative weights summing to 1, applied to the five `ce_map` vectors, chosen to minimize validation task-mean RPS. Optimizer: SLSQP, starts at the uniform vector, the five one-hot vectors, and eight `Dirichlet(1,1,1,1,1)` draws from `numpy.random.default_rng(71)`; bounds `[0,1]`, equality constraint `sum(w)=1`, `maxiter=200`, `ftol=1e-12`. The start with the lowest validation RPS is kept; ties break by higher weight entropy, then lexicographically smaller weight tuple. Weights are frozen before test.
- `ens_logit_avg_cemap`: uniform logarithmic opinion pool of the five `ce_map` vectors: clip at `1e-12`, average `log p`, softmax. No validation weights (the pooling rule is pre-registered).

Every method is compared to `const` and to `ref_gpt41_cemap` with paired task-level bootstrap 95% CIs on test RPS (and secondarily CE, TVD). Diagnostic Spearman/Pearson are computed on **test items only**.

## Experiment 71B ($0 SNAP GPU + ≤ $40 OpenAI)

**Question.** Does a two-stage reasoning-first → native 6-class digit-logprob forecast beat the same model's 69B direct (no-critique) native forecast, and does adding these forecasts to the 71A ensembles improve sealed-test RPS vs CONST and vs `ref_gpt41_cemap`?

### Scorer

`scripts/score_reasoning_native6.py` runs two stages on each of the 100 items, `temperature=0`.

- **Stage 1.** The model writes a concise, rubric-grounded critique (no numeric score). It must check (1) semantic faithfulness to the source problem, (2) missing hypotheses or omitted gold guarantees, (3) trivialization, and (4) Lean formalization quality of the theorem statements (not proof style). Context is the source problem ` {task}/python_source/source.py ` when present, the gold Lean, and the agent Lean, each truncated at 12,000 characters (same cap as 69B). `gpt-4.1` and `Qwen/Qwen3-8B` use `max_tokens=250`. `gpt-5.4` uses `max_completion_tokens=400` and `reasoning_effort="low"`.
- **Stage 2.** The same item plus the model's own Stage 1 critique are fed back. The model answers with a single digit `0..5`. Parsing is the whitespace-safe single-digit logprob normalizer `digit_probs_from_top` from `69b/scripts/common.py`. Stage 2 uses `max_tokens=1` (or `max_completion_tokens=16` for `gpt-5.*`), `top_logprobs=10` for `gpt-4.1`, `top_logprobs=5` for `gpt-5.4`, `top_logprobs=20` for vLLM, and `reasoning_effort="none"` for `gpt-5.*`. A response with no digit mass is left unmeasured (not filled with 1/6).

The Stage 2 system prompt is the 69B rubric (statement coverage, 0–5, tie-break toward the lower score, “Answer with ONLY one digit, 0 to 5.”). Qwen thinking mode is disabled so all three models share the same explicit two-stage protocol.

### Judges

1. `snap_qwen3_8b_cot` — `Qwen/Qwen3-8B` on free `mercury2` GPUs, $0, `HF_HUB_OFFLINE=1`. Runs only if at least two GPUs are completely idle and the weights load offline. If the snapshot is missing, this judge is skipped and the skip is reported; weights are not downloaded.
2. `api_gpt_4_1_cot` — OpenAI `gpt-4.1`.
3. `api_gpt_5_4_cot` — OpenAI `gpt-5.4`.

### Spend cap

Hard cap **$40** across all 71B OpenAI calls, using official standard short-context prices (USD / 1M tokens): `gpt-4.1` input $2.00, cached input $0.50, output $8.00; `gpt-5.4` input $2.50, cached input $0.25, output $15.00. Cost is computed from each response's usage, including cached and reasoning tokens (reasoning tokens are billed as output). Before every call, a conservative token-cost estimate must fit under the remaining cap; otherwise the process stops. A 2-item probe is logged for projection, but the hard gate is per-call. Incomplete judges are unmeasured. The API key is read from a file and is never printed or committed.

### 71B evaluation

- **69B harness** on all 100 items vs leave-one-task-out CONST (previously 0.0698): `eval_69b.py` machinery, seed 69, B=2000. Compare each CoT judge to LOTO CONST and, descriptively, to the same model's 69B direct native RPS.
- **69C harness** on the sealed split: train-fit `ce_map`, `pearson_map`, `const`; Formulation ③ (select on val) and ④ (select on train). Same scripts/seeds as 69C.
- **Combined 71A+71B ensemble:** re-run the 71A selectors and ensembles on the union of all measured 69B judges and all 71B judges that completed all 100 items. Maps still fit on train; selection and simplex weights still use validation only. The same two baselines (`const`, `ref_gpt41_cemap`) are used.

## Stops and verification

Stops: missing packet or key; a Gemini/`agy` model id; a call that would exceed $40; SNAP GPUs that are not completely free; missing offline Qwen weights; a Stage 2 response with no digit logprobs (item unmeasured). Verification before commit: 100/100 rows per completed judge, probability vectors are finite and sum to 1, no NaNs in measured `probs`, and no API key material in the tree.
