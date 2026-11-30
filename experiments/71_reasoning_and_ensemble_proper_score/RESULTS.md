# RESULTS: experiment 71, reasoning-first native 6-class scores and proper-score ensembles

Primary metric is **RPS** (lower better). **CE** and **TVD** are secondary. Spearman and Pearson are diagnostic only. All 95% CIs are task-level bootstraps with B=2,000 and seed 69, matching `eval_69b.py` / `eval_69c.py`. A method beats a baseline only when the mean paired RPS difference is negative and the interval has `hi < 0`.

PREREG was written before any Experiment 71 evaluation or model call. See `PREREG.md`.

## Headlines

- **71A reproduces the 69C sealed-test numbers:** train-fit CONST test RPS is **0.0520**; the pre-registered reference `api_gpt_4_1` + train-fit `ce_map` is **0.0495** and significantly beats CONST (`−0.0025 [−0.0056, −0.0003]`).
- **Proper-score cross-judge selection of `ce_map` works; Pearson selection of `ce_map` does not significantly beat CONST.** Validation RPS and validation CE both pick `api_gpt_4_1` `ce_map` (0.0495, beats CONST). Validation Pearson picks `snap_qwen3_8b` `ce_map` (0.0498, CI vs CONST covers 0). All three raw-native selectors lose badly to CONST (test RPS 0.139–0.368).
- **The val-RPS simplex on `ce_map` collapses to ~100% weight on `api_gpt_4_1` and therefore also beats CONST, but does not beat the single-judge reference.** Uniform raw averaging is harmful (0.2064). Uniform and logit-averaged `ce_map` pools have good point estimates (0.0496 and **0.0494**, the best 71A point estimate) but their 95% CIs vs CONST include 0, so they are not pre-registered wins.
- **71B reasoning-first scores improve raw LOTO RPS versus the same model's 69B direct forecast, but still lose to LOTO CONST (0.0698).** `api_gpt_4_1_cot` goes 0.1379 → **0.1190** (Pearson +0.261, a corr-vs-CE pattern: better rank correlation, still miscalibrated). `api_gpt_5_4_cot` goes 0.3819 → **0.3508**. After a train-fit `ce_map`, CoT `gpt-4.1` test RPS is 0.0517 (slightly worse than direct 0.0495; CI vs CONST covers 0) and CoT `gpt-5.4` is 0.0507 (slightly better than direct 0.0518; CI vs CONST covers 0).
- **Adding the two CoT judges to the 71A ensembles does not beat the 71A reference.** Combined val selectors and the val-RPS simplex put their mass on `api_gpt_5_4_cot` `ce_map` (0.0507), which does not significantly beat CONST or `api_gpt_4_1` `ce_map`. The 71A reference remains the only pre-registered method that significantly beats CONST.
- **`snap_qwen3_8b_cot` was skipped** because `Qwen/Qwen3-8B` was not loadable with `HF_HUB_OFFLINE=1` on `mercury2` (locks remained; the snapshot and weight blobs were gone). Existing GPUs/jobs were not disturbed. **API spend was $6.43 of the $40 cap** (400 calls: `gpt-4.1` $2.92, `gpt-5.4` $3.51).

## Protocol deviations

1. `snap_qwen3_8b_cot` was not scored, as pre-registered when offline weights are missing. No download was attempted.
2. `gpt-5.4` rejects `temperature=0` (API error: only the default 1 is supported). Stage 1 used `reasoning_effort="low"` and `max_completion_tokens=400`; Stage 2 used `reasoning_effort="none"` and `max_completion_tokens=16`, as pre-registered, with the model default temperature.

## Direct comparison to Exp 69B / 69C

| Judge | 69B direct LOTO RPS | 71B CoT LOTO RPS | LOTO CONST | 69C `ce_map` test RPS | 71B CoT `ce_map` test RPS |
|---|---:|---:|---:|---:|---:|
| `api_gpt_4_1` | 0.1379 | **0.1190** | 0.0698 | **0.0495** (beats CONST) | 0.0517 (CI vs CONST covers 0) |
| `api_gpt_5_4` | 0.3819 | **0.3508** | 0.0698 | 0.0518 | **0.0507** (CI vs CONST covers 0) |


## Experiment 71A ($0, offline, five measured 69B judges)

Complete judges: `api_gpt_4_1`, `api_gpt_4_1_mini`, `api_gpt_5_4`, `api_gpt_5_4_mini`, `snap_qwen3_8b`. Train-fit CONST test RPS = **0.0520**. `api_gpt_4_1` `ce_map` test RPS = **0.0495**.

### Pre-registered selectors and ensembles

| Method | Test RPS (↓) | vs CONST RPS [95% CI] | Beats CONST? | vs `api_gpt_4_1` `ce_map` RPS [95% CI] | Beats ref? | Test CE | Test TVD | Spearman | Pearson |
|---|---:|---|:---:|---|:---:|---:|---:|---:|---:|
| `const` | 0.0520 | +0.0000 [+0.0000, +0.0000] | No | +0.0025 [+0.0003, +0.0056] | No | 0.6904 | 0.3686 | n/a | n/a |
| `ref_gpt41_cemap` | 0.0495 | -0.0025 [-0.0056, -0.0003] | Yes | +0.0000 [+0.0000, +0.0000] | No | 0.7018 | 0.3509 | 0.1767 | 0.1822 |
| `xjudge_native_val_rps (api_gpt_4_1:native)` | 0.1393 | +0.0873 [+0.0202, +0.1852] | No | +0.0899 [+0.0200, +0.1914] | No | 4.8117 | 0.4190 | -0.1767 | -0.1793 |
| `xjudge_native_val_ce (snap_qwen3_8b:native)` | 0.3125 | +0.2605 [+0.1836, +0.3292] | No | +0.2630 [+0.1848, +0.3344] | No | 5.8120 | 0.9188 | -0.0193 | 0.0504 |
| `xjudge_native_val_pearson (api_gpt_5_4_mini:native)` | 0.3681 | +0.3161 [+0.2137, +0.4194] | No | +0.3186 [+0.2125, +0.4254] | No | 15.1147 | 0.9095 | -0.2172 | 0.0051 |
| `xjudge_cemap_val_rps (api_gpt_4_1:ce_map)` | 0.0495 | -0.0025 [-0.0056, -0.0003] | Yes | +0.0000 [+0.0000, +0.0000] | No | 0.7018 | 0.3509 | 0.1767 | 0.1822 |
| `xjudge_cemap_val_ce (api_gpt_4_1:ce_map)` | 0.0495 | -0.0025 [-0.0058, -0.0003] | Yes | +0.0000 [+0.0000, +0.0000] | No | 0.7018 | 0.3509 | 0.1767 | 0.1822 |
| `xjudge_cemap_val_pearson (snap_qwen3_8b:ce_map)` | 0.0498 | -0.0023 [-0.0079, +0.0037] | No | +0.0003 [-0.0042, +0.0049] | No | 0.6898 | 0.3417 | 0.0193 | -0.0656 |
| `ens_uniform_raw` | 0.2064 | +0.1544 [+0.0818, +0.2325] | No | +0.1569 [+0.0850, +0.2370] | No | 2.6557 | 0.7530 | -0.2609 | -0.0859 |
| `ens_uniform_cemap` | 0.0496 | -0.0024 [-0.0059, +0.0008] | No | +0.0001 [-0.0017, +0.0018] | No | 0.6982 | 0.3476 | 0.1896 | 0.0379 |
| `ens_val_rps_simplex_cemap` | 0.0495 | -0.0025 [-0.0057, -0.0004] | Yes | +0.0000 [-0.0000, +0.0000] | No | 0.7018 | 0.3509 | 0.1767 | 0.1822 |
| `ens_logit_avg_cemap` | 0.0494 | -0.0026 [-0.0062, +0.0007] | No | -0.0001 [-0.0019, +0.0017] | No | 0.6961 | 0.3463 | 0.1883 | 0.0427 |

### Single-judge context (not used for test-time selection)

| Judge / form | Test RPS (↓) | vs CONST RPS [95% CI] | Test CE | Test TVD | Spearman | Pearson |
|---|---:|---|---:|---:|---:|---:|
| `api_gpt_4_1_native` | 0.1393 | +0.0873 [+0.0207, +0.1887] | 4.8117 | 0.4190 | -0.1767 | -0.1793 |
| `api_gpt_4_1_ce_map` | 0.0495 | -0.0025 [-0.0058, -0.0003] | 0.7018 | 0.3509 | 0.1767 | 0.1822 |
| `api_gpt_4_1_pearson_map` | 0.0617 | +0.0097 [+0.0001, +0.0177] | 0.8326 | 0.4281 | 0.1767 | 0.1822 |
| `api_gpt_4_1_mini_native` | 0.1717 | +0.1197 [+0.0608, +0.1757] | 6.4054 | 0.6881 | -0.2757 | -0.1297 |
| `api_gpt_4_1_mini_ce_map` | 0.0498 | -0.0023 [-0.0056, +0.0015] | 0.7021 | 0.3508 | 0.2757 | 0.1221 |
| `api_gpt_4_1_mini_pearson_map` | 0.0623 | +0.0103 [+0.0010, +0.0190] | 0.8359 | 0.4331 | 0.2757 | 0.1242 |
| `api_gpt_5_4_native` | 0.4157 | +0.3637 [+0.2524, +0.4729] | 26.0658 | 0.9499 | -0.2083 | -0.0100 |
| `api_gpt_5_4_ce_map` | 0.0518 | -0.0003 [-0.0064, +0.0061] | 0.7136 | 0.3552 | 0.2150 | -0.0043 |
| `api_gpt_5_4_pearson_map` | 0.0647 | +0.0127 [+0.0022, +0.0230] | 0.8561 | 0.4387 | 0.2150 | 0.0015 |
| `api_gpt_5_4_mini_native` | 0.3681 | +0.3161 [+0.2129, +0.4293] | 15.1147 | 0.9095 | -0.2172 | 0.0051 |
| `api_gpt_5_4_mini_ce_map` | 0.0495 | -0.0025 [-0.0058, +0.0006] | 0.6970 | 0.3458 | 0.2172 | -0.0119 |
| `api_gpt_5_4_mini_pearson_map` | 0.0617 | +0.0097 [+0.0021, +0.0157] | 0.8305 | 0.4268 | 0.2172 | -0.0100 |
| `snap_qwen3_8b_native` | 0.3125 | +0.2605 [+0.1889, +0.3312] | 5.8120 | 0.9188 | -0.0193 | 0.0504 |
| `snap_qwen3_8b_ce_map` | 0.0498 | -0.0023 [-0.0081, +0.0040] | 0.6898 | 0.3417 | 0.0193 | -0.0656 |
| `snap_qwen3_8b_pearson_map` | 0.0610 | +0.0089 [+0.0001, +0.0181] | 0.8135 | 0.4139 | 0.0193 | -0.0603 |

## Experiment 71B — 69B harness (all 100 items vs LOTO CONST)

| Judge | Status | RPS (↓) | CONST RPS | vs CONST RPS [95% CI] | Beats CONST? | vs CONST CE [95% CI] | vs CONST TVD [95% CI] | Spearman | Pearson |
|---|---|---:|---:|---|:---:|---|---|---:|---:|
| `api_gpt_4_1_cot` | MEASURED | 0.1190 | 0.0698 | +0.0492 [+0.0279, +0.0720] | No | +9.3033 [+6.3552, +12.3867] | +0.0643 [-0.0325, +0.1525] | 0.1716 | 0.2612 |
| `api_gpt_5_4_cot` | MEASURED | 0.3508 | 0.0698 | +0.2810 [+0.2143, +0.3400] | No | +23.8056 [+21.7716, +25.4953] | +0.5389 [+0.4192, +0.6400] | 0.0983 | 0.1357 |

## Experiment 71B — 69C sealed 10/5/10 harness

| Judge | Formulation ③ (`rps_3`) | Formulation ④ (`rps_4`) | `rps3 − rps4` [95% CI] | `rps3 − pearson3` [95% CI] | `rps4 − pearson4` [95% CI] |
|---|---|---|---|---|---|
| `api_gpt_4_1_cot` | `const` (0.0520) | `ce_map` (0.0517) | +0.0003 [-0.0021, +0.0022] | -0.0348 [-0.0609, -0.0080] | +0.0000 [+0.0000, +0.0000] |
| `api_gpt_5_4_cot` | `ce_map` (0.0507) | `const` (0.0520) | -0.0013 [-0.0035, +0.0011] | +0.0000 [+0.0000, +0.0000] | -0.3077 [-0.3962, -0.2116] |

## Combined 71A+71B ensembles (all complete measured judges)

Complete judges: `api_gpt_4_1`, `api_gpt_4_1_cot`, `api_gpt_4_1_mini`, `api_gpt_5_4`, `api_gpt_5_4_cot`, `api_gpt_5_4_mini`, `snap_qwen3_8b`. CONST test RPS = **0.0520**. `api_gpt_4_1` `ce_map` test RPS = **0.0495**.

| Method | Test RPS (↓) | vs CONST RPS [95% CI] | Beats CONST? | vs `api_gpt_4_1` `ce_map` RPS [95% CI] | Beats ref? | Test CE | Test TVD | Spearman | Pearson |
|---|---:|---|:---:|---|:---:|---:|---:|---:|---:|
| `const` | 0.0520 | +0.0000 [+0.0000, +0.0000] | No | +0.0025 [+0.0003, +0.0056] | No | 0.6904 | 0.3686 | n/a | n/a |
| `ref_gpt41_cemap` | 0.0495 | -0.0025 [-0.0056, -0.0003] | Yes | +0.0000 [+0.0000, +0.0000] | No | 0.7018 | 0.3509 | 0.1767 | 0.1822 |
| `xjudge_native_val_rps (api_gpt_4_1_cot:native)` | 0.0868 | +0.0348 [+0.0080, +0.0609] | No | +0.0374 [+0.0113, +0.0623] | No | 7.4534 | 0.3000 | 0.0460 | 0.0061 |
| `xjudge_native_val_ce (snap_qwen3_8b:native)` | 0.3125 | +0.2605 [+0.1836, +0.3292] | No | +0.2630 [+0.1848, +0.3344] | No | 5.8120 | 0.9188 | -0.0193 | 0.0504 |
| `xjudge_native_val_pearson (api_gpt_4_1_cot:native)` | 0.0868 | +0.0348 [+0.0060, +0.0602] | No | +0.0374 [+0.0105, +0.0625] | No | 7.4534 | 0.3000 | 0.0460 | 0.0061 |
| `xjudge_cemap_val_rps (api_gpt_5_4_cot:ce_map)` | 0.0507 | -0.0013 [-0.0035, +0.0011] | No | +0.0013 [-0.0020, +0.0047] | No | 0.7133 | 0.3572 | -0.3197 | -0.1268 |
| `xjudge_cemap_val_ce (api_gpt_5_4_cot:ce_map)` | 0.0507 | -0.0013 [-0.0034, +0.0010] | No | +0.0013 [-0.0019, +0.0046] | No | 0.7133 | 0.3572 | -0.3197 | -0.1268 |
| `xjudge_cemap_val_pearson (api_gpt_5_4_cot:ce_map)` | 0.0507 | -0.0013 [-0.0034, +0.0011] | No | +0.0013 [-0.0019, +0.0045] | No | 0.7133 | 0.3572 | -0.3197 | -0.1268 |
| `ens_uniform_raw` | 0.1763 | +0.1243 [+0.0682, +0.1796] | No | +0.1269 [+0.0703, +0.1836] | No | 1.6116 | 0.6993 | -0.2813 | -0.1038 |
| `ens_uniform_cemap` | 0.0499 | -0.0021 [-0.0048, +0.0004] | No | +0.0004 [-0.0012, +0.0021] | No | 0.7034 | 0.3510 | 0.1174 | 0.0245 |
| `ens_val_rps_simplex_cemap` | 0.0507 | -0.0013 [-0.0034, +0.0011] | No | +0.0013 [-0.0017, +0.0046] | No | 0.7133 | 0.3572 | -0.3197 | -0.1268 |
| `ens_logit_avg_cemap` | 0.0497 | -0.0023 [-0.0050, +0.0003] | No | +0.0002 [-0.0014, +0.0018] | No | 0.7013 | 0.3495 | 0.1195 | 0.0312 |

## 71B token usage and estimated API spend

```json
{
  "cap_usd": 40.0,
  "models": {
    "api_gpt_4_1_cot": {
      "n_items": 100,
      "measured": 100,
      "cost_usd": 2.919378,
      "stage1_prompt_tokens": 736861,
      "stage1_completion_tokens": 25000,
      "stage1_cached_tokens": 75776,
      "stage2_prompt_tokens": 763548,
      "stage2_completion_tokens": 100,
      "stage2_cached_tokens": 112384,
      "total_prompt_tokens": 1500409,
      "total_completion_tokens": 25100
    },
    "api_gpt_5_4_cot": {
      "n_items": 100,
      "measured": 100,
      "cost_usd": 3.5102794999999998,
      "stage1_prompt_tokens": 736761,
      "stage1_completion_tokens": 34418,
      "stage1_cached_tokens": 172032,
      "stage2_prompt_tokens": 765566,
      "stage2_completion_tokens": 400,
      "stage2_cached_tokens": 169216,
      "total_prompt_tokens": 1502327,
      "total_completion_tokens": 34818
    }
  },
  "notes": [
    "snap_qwen3_8b_cot skipped: Qwen/Qwen3-8B weights were not available under HF_HUB_OFFLINE=1 on mercury2 (hub locks existed but the snapshot and blobs were gone; blobs dir was only 2.7M).",
    "gpt-5.4 rejects temperature=0; Stage 1/2 used the model default temperature (1) with reasoning_effort low/none as pre-registered."
  ],
  "ledger": {
    "spent_usd": 6.429657499999995,
    "calls": 400,
    "by_model": {
      "gpt-4.1": {
        "cost_usd": 2.919377999999998,
        "calls": 200
      },
      "gpt-5.4": {
        "cost_usd": 3.5102794999999993,
        "calls": 200
      }
    }
  },
  "total_cost_usd": 6.429657499999995
}
```

See `results/` for the raw JSON receipts.
