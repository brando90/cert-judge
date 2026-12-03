# PREREG 12-02-2026: Experiment 80, sealed-task falsification test of the cert judge with shuffled-label and permuted-rater controls

**Doc link:** <https://github.com/brando90/cert-judge/blob/main/experiments/80_sealed_falsification_with_shuffle_controls_start_02Dec2026/PREREG.md>

Date: 12-02-2026 (America/Los_Angeles). Written 12-02-2026 about 21:35 PST, before any script of this experiment scored a forecast against a human rating.
Author: experiment agent E80 for ub9sc, Claude Code, claude-opus-5-5 via the Stanford Claude plan, on skampere1. Scoring will be deterministic CPU code, no model call. Cost: $0 (no API key is read).
Handoff note: the orchestrator said a draft of this experiment existed in `at3859_handoff/e80_partial.tgz`; that path does not exist on this host (`/afs/cs.stanford.edu/u/brando9/at3859_handoff/` is absent), so this design is written from scratch and nothing from the earlier draft is used.

## 0. What I have seen before writing this (disclosure)

- I read the committed write-ups of Exps 69/69C, 71 and 72 (and the headers of 73/74). **The primary point estimate and interval are therefore not blind**: Exp 72 already reports `ref_gpt41_cemap` minus CONST on the sealed 10 test tasks at N=316 as dRPS -0.0029 [-0.0089, +0.0018] (B=2000, seed 69), and at N=250 as -0.0025 [-0.0056, -0.0003]. The test is not fresh in that sense. What is new here and not yet computed by anyone: the shuffled-label (C1, C2), permuted-rater (C3) and noise / oracle (C4) controls, the decision rule that combines them, the leak audit, and the same rule at N=251 and on the 25-task leave-one-task-out (LOTO) set.
- I have not read any folder of Exps 75 to 79 or 81 to 84 (Grok Bot and other ub9sc jobs). I saw only the folder names `82_...` and `83_...` in `ls`.
- I have not looked at any rating value collected after the Exp 72 snapshot (12-01-2026 11:47 PST).

## 1. Question

Can the cert judge be shown NOT to track human judgment on tasks that were never used to fit it? "Tracking" is tested against controls: a judge whose advantage over the constant forecast survives when the human labels are shuffled among files of the same task is not tracking which file humans rated higher; it is only calibrating the task-level or global level.

**Object under test ("the cert judge").** The frozen calibrated forecast `ref_gpt41_cemap`: the 69B native 6-class digit-logprob forecast of OpenAI `gpt-4.1` (committed in `forecasts_all_measured.jsonl`) passed through the cumulative-logit `ce_map` (`metrics.fit_ce_ordinal`, expected score as input) fit on the 10 sealed TRAIN tasks only. It is the pre-registered single-judge reference of Exp 71A (chosen by Formulation 4 on train in 69C) and the headline of the Dec 1 Doc. The label-free trust index (`C_ms_gold`, Exp 39/66) produces no per-file rating distribution on these 100 files, so it cannot be scored with RPS here; it is out of scope and listed as such.

## 2. Data, splits, frozen inputs (SHA-256)

Repositories at the time of writing: `cert-judge` `43198d731dadb6e8f8764b66b8be2d9abb56abc9`, `trustworthy-theorem-judges` (ttj) `a2b171b02536d8cff57d3b27430c70c35db3c2db`.

**Ratings (per-file histograms only, no rater names, A1 excluded), from Exp 72:**

| Snapshot | File | SHA-256 |
|---|---|---|
| N=316 (primary; read 12-01-2026 11:47 PST) | `experiments/72_.../results/ratings_item_hist_N_live.csv` | `c018516428bb471b7fa462435d9e5841938fc2d0a0c69ad52c839b797c5afcea` |
| N=251 (11-29-2026 ttj sync) | `experiments/72_.../results/ratings_item_hist_N251.csv` | `df9cfa6ae0dbab218b3c7f792cfa54355cc86287ca01cfc2f948a82f4702d6d1` |
| N=250 (context only) | `experiments/72_.../results/ratings_item_hist_N250.csv` | `169b5abecde72622238e6510e6e5d86b6b191c9d5b4fe7a4b65aa89cbafd8cf4` |

The C3 control reassigns individual ratings; a histogram is the multiset of a file's individual ratings, so no rater identity is needed.

**Split.** The sealed 10/5/10 task split of Exp 69C (`69b/scripts/common.py` `SPLIT`, sha256 `92e4e708ffae4c269f94a1d1e0fb1d40e0dbe43f21b1f95d44f135bbbe823c7b`). Test tasks: task_03, 04, 08, 09, 11, 12, 13, 18, 20, 24 (40 files, 124 ratings at N=316).

**Forecast files to be scored (frozen; the script verifies every hash and stops on mismatch):**

| Judge(s) | File | SHA-256 |
|---|---|---|
| 69B `api_gpt_4_1`, `api_gpt_4_1_mini`, `api_gpt_5_4`, `api_gpt_5_4_mini`, `snap_qwen3_8b` | cert-judge `experiments/69_proxy_target_proper_score/69b/results/forecasts_all_measured.jsonl` | `679ca9e31632d83baead5c41a7f01790b9bbadfa043daf8f50e77fd990612b79` |
| 71B `api_gpt_4_1_cot` | cert-judge `experiments/71_reasoning_and_ensemble_proper_score/results/forecasts_api_gpt_4_1_cot.jsonl` | `774bcd5164467d6c0065d90f2d7fd18ec9de2a779a11ea6c6a52417a27faef99` |
| 71B `api_gpt_5_4_cot` | cert-judge `experiments/71_reasoning_and_ensemble_proper_score/results/forecasts_api_gpt_5_4_cot.jsonl` | `3d89afd660643106a2999361df15762fa73927c81162c82911f538b67f4b979c` |
| `H2_astra`, `H2_opus` | ttj `experiments/27_.../data_11-24-2026/judge_scores_h2_11-24-2026.csv` | `f659f35e6347b0eb589eb6f2c4b26b8be0d2d9032b1f242861659d481d8b8d03` |
| `H3_astra_native_probs` | ttj `experiments/27_.../results/h3_features_trainval_11-24-2026.csv` | `2f2e6c5a2483e2328a30401baa550a3f6129093092a6a0b35012f3ce6455cd53` |
| `H3_astra_native_probs` | ttj `experiments/27_.../results/h3_features_test_11-24-2026.csv` | `50ae8b642c8920ca0c2ceabb5d1db7abc23024f9b4f8357c06916b476b46104e` |
| `h4_codex_astra` | ttj `experiments/28_.../results/h4_codex_astra_11-26-2026.jsonl` | `90a9a79074e142ff07d29005ec92e798291ab0900a740a7cac20c5c7f47c7fa8` |
| `h4_agy_opus` | ttj `experiments/28_.../results/h4_agy_opus_11-26-2026.jsonl` | `9bdaa6471befdcafb46fc09fe3c9685a8cf071a11f9efa52e742a2beb6b497d3` |
| `h4_agy_argon` | ttj `experiments/28_.../results/h4_agy_argon_11-26-2026.jsonl` | `3d7a096c4aeaa09ee6208cb25086ee0db8192f1641313cb9318521b6bae9dd49` |

Reused code (imported, not edited): `experiments/68_.../scripts/metrics.py` (sha256 `e3b0e986cf8511e5f87f0d27f4fca7b324be581f20ca359b91a864b3dcbcfbb7`: `rps_item`, `ce_item`, `tvd_item`, `fit_const`, `fit_ce_ordinal`, `binned_repeats_to_probs`, `spearman_corr`, `pearson_corr`) and `common.py` above. Forecast loading follows Exp 72 `load_panel_a` / `load_panel_b` (H2: 3 repeats binned alpha 0.5; H3/H4: native-heavy rows, verbalized probabilities) but is re-implemented in my script (no `Levenshtein` on this host).

**The 13 gate judges** are the 13 judges with complete 100/100-file forecasts in Exp 72: the 7 above from cert-judge (Panel A) and the 6 frontier judges `H2_astra`, `H2_opus`, `H3_astra_native_probs`, `h4_codex_astra`, `h4_agy_opus`, `h4_agy_argon` (Panel B). Each is scored raw and through a train-fit `ce_map`. (The Oct 31 "13-judge gate" of the trust-index work is a different panel whose per-file outputs are not committed, Exp 72 `NOT_RECOMPUTABLE_WITHOUT_NEW_CALLS`; I do not claim to re-score it.)

**Forecasts outside the 25 rated tasks.** The three `h4_*` files (and the ttj Exp 27 H2 file) also hold forecasts for 75 artifacts of the 25 old VeriBench tasks (ids like `0_bisect_right__agent0`). They will be listed in results.md and not scored here: their ratings are the old exp 100/21 pool under a different rubric and rater set, not the 316 ratings this test is about.

## 3. Leak audit (to be completed and reported; what I already know)

The script will report, for each judge, whether any sealed test task's ratings entered its forecast, map, or selection:
- `ref_gpt41_cemap`: forecast prompt contains no ratings (69B `score_native6.py`); map fit on the 10 train tasks only. **Selection leak (soft):** the 10 test tasks' N=250 ratings were scored in 69C, 71A and 72 before this test, and `ref_gpt41_cemap` was named the 71A reference after the 69C test numbers were public. Nothing was fitted on test ratings.
- `H3_astra_native_probs`: Exp 27 (ttj) used its own task split (`default_rng(20261124)`). Four of the ten sealed test tasks are in Exp 27 train (task_12, task_13) or validation (task_11, task_24); H3 demonstrations and its base-rate sentence came from Exp 27 train ratings. **H3 is leaked on the sealed test set** and is not eligible as "best frontier judge"; it is still reported, flagged.
- `h4_*`: zero-demonstration prompt (ttj Exp 28 PREREG section 3); no rating in the prompt. `H2_*`: Exp 25 prompt without rated examples (to be confirmed in results.md from the ttj files).
- Exp 72 LOTO fits use all 25 tasks; that is evaluation, not a fit used by the sealed forecast.

## 4. Metrics

Per file: normalized individual-rating RPS (`metrics.rps_item`, primary), CE in nats (`ce_item`, floor 1e-12), TVD (`tvd_item`). Per task: mean over its files. Headline: mean over tasks of the task-level difference judge minus CONST (dRPS, dCE, dTVD; negative = judge better). CONST = `fit_const` (Laplace alpha 0.5) on the pooled train-task ratings. Spearman and Pearson of the judge's expected score against the file's mean human rating are secondary columns only.

Intervals: task-cluster percentile bootstrap over the test tasks, **B = 10,000, seed 80** (`numpy.random.default_rng(80)`, resample the 10 task differences). For reconciliation with Exp 72 I also report the primary dRPS with B=2,000 seed 69.

## 5. Hypotheses, controls and the decision rule

**H1 (primary).** On the 10 sealed test tasks at N=316, `ref_gpt41_cemap` beats CONST on RPS: the B=10,000 task-bootstrap 95% CI of dRPS lies entirely below 0, the point estimates of dCE and dTVD are below 0, and its real dRPS is below the 5th percentile of both the C1 and the C3 null distributions.

**Same rule per metric (reported for CE and TVD too):** CI hi < 0 -> "beats CONST"; CI contains 0 -> "inconclusive"; CI lo > 0 -> "worse than CONST".

**Controls** (all on the 40 test files; the forecasts and the train-fit map are held fixed; only the test human labels move; each null has 10,000 draws):
- **C1 within-task shuffled labels** (seed 801): inside each test task, permute the four files' rating multisets among the files; recompute dRPS (judge minus CONST under the same shuffled labels). One-sided p1 = (1 + #{null <= real}) / 10,001. The C1 null keeps every task's ratings, so it isolates file-level signal inside a task. CONST's task means are invariant under C1 (a check in the tests).
- **C2 cross-task shuffled labels** (seed 802): permute the 40 files' rating multisets across all test files ignoring task. p2 as above. Reported, not part of the rule.
- **C3 permuted raters** (seed 803): inside each test task, pool the task's individual ratings, shuffle them, and deal them back to the files keeping each file's number of ratings; rebuild histograms; recompute dRPS (CONST rescored too, its RPS is not invariant here). p3 as above.
- **C4 noise judge and oracle**: (a) noise judge, an independent Dirichlet(1,...,1) forecast per file, 10,000 draws (seed 804); report the mean dRPS of the noise judge and where the real judge falls; (b) per-task-mean oracle: each test file gets the pooled rating distribution of its own task's test files (Laplace alpha 0.5), an upper bound that uses test labels and shows how much of any gain is task-level; reported with its B=10,000 CI.
- **Strong simple baseline**: judge-free `edit_similarity_seqmatcher` (difflib ratio of gold vs candidate Lean text from the ttj Exp 09 packet), through the same train-fit `ce_map`. Reported with CI next to the judge; also the judge minus this baseline.

**Decision rule for H1 (applied in this order, stated literally in results.md):**
1. **REFUTED** if the dRPS CI lo > 0 (judge worse than CONST), or if the real dRPS is above the 95th percentile of the C1 null (one-sided upper p1u = (1 + #{null >= real}) / 10,001 <= 0.05: the judge orders files inside tasks worse than random).
2. **SUPPORTED** if dRPS CI hi < 0 AND dCE < 0 AND dTVD < 0 (points) AND p1 <= 0.05 AND p3 <= 0.05.
3. **NOT SUPPORTED** if dRPS CI hi < 0 but any other condition of step 2 fails.
4. **INCONCLUSIVE** otherwise (the dRPS CI contains 0 and step 1 does not apply).

**Sentences fixed now for results.md (one per branch):**
- SUPPORTED: "On the 10 sealed test tasks the cert judge beats the constant forecast on RPS, CE and TVD, and its RPS gain is larger than 95% of within-task shuffled-label and permuted-rater nulls; this falsification test did not show that the cert judge is not correct."
- NOT SUPPORTED: "The cert judge beats the constant forecast on RPS on the sealed tasks, but [the failing condition] fails, so the gain is not shown to come from file-level agreement with the human ratings; this test does not show the cert judge is correct."
- INCONCLUSIVE: "On the sealed tasks the cert judge cannot be told apart from the constant forecast (the dRPS interval contains 0); this test shows neither that it is correct nor that it is not."
- REFUTED: "On the sealed tasks the cert judge is not correct: [it forecasts the human ratings worse than the constant training marginal | it orders files inside a task worse than a random assignment of the human labels]."

Outcomes that mean "the cert judge is not correct": REFUTED. NOT SUPPORTED means "a win over CONST that is not about which file humans rated higher". INCONCLUSIVE means "not shown correct".

**H2 (secondary, best frontier judge).** Same rule and controls for the best frontier judge, selected without the test tasks: among the 10 candidates {raw, ce_map} x {`H2_astra`, `H2_opus`, `h4_codex_astra`, `h4_agy_opus`, `h4_agy_argon`} (H3 excluded, leaked), the one with the lowest mean RPS on the 5 sealed validation tasks at N=316 (ties: lower validation CE).

**Secondary reports (same metrics and intervals, no extra decision):**
- S1: all 13 gate judges, raw and ce_map, on the sealed test: RPS/CE/TVD, dRPS/dCE/dTVD vs CONST with CIs, p1 and p3, Spearman/Pearson. 26 rows, no multiplicity correction; read as descriptive.
- S2: 25-task LOTO for `api_gpt_4_1` ce_map and for the best frontier candidate (ce_map refit on the other 24 tasks; CONST refit on the other 24), with C1 and C3 nulls on all 25 tasks (maps held fixed from real labels), B=10,000 seed 80. LOTO is not sealed: the test tasks also serve as training folds.
- S3: the full H1 rule and controls at N=251; verdict at N=251 and at N=316 side by side.
- S4: fresh-ratings check. After this PREREG is pushed, read the 33 public rating Sheets once (read-only, as Exp 72 `fetch_live`), count non-A1 numeric ratings; if there are ratings beyond the 316, write de-identified histograms (N_fresh) and run the H1 rule on them as a secondary; the new ratings only (those not in N=316) are summarized descriptively. If the fetch fails, say so.

## 6. Power note

From the Exp 72 numbers (seen, section 0) the primary dRPS SE over 10 tasks is about 0.0027 against a point near -0.003, so the chance that the CI clears 0 is low (rough power 20 to 30%). INCONCLUSIVE is the most likely primary outcome before running the controls. The permutation controls condition on the observed task-level ratings and can be more sensitive to file-level signal than the CONST comparison; with 4 files per task, C1 has 24^10 possible relabelings, so 10,000 draws give a p-value resolution of 1e-4 (Monte Carlo SE about 0.002 at p = 0.05). Between-task variance is 94-96% of the dRPS variance (Exp 74), so more raters per file would not change this; more tasks would.

## 7. Scripts and outputs

- `scripts/run_exp80.py` (all stages; verifies the SHA-256 pins above before scoring; writes `results/*.json`, `results/tables.md`, one figure with grid on) and `scripts/fetch_fresh.py` (S4, de-identified counts and histograms only).
- `tests/test_exp80.py` (synthetic checks: CONST invariance under C1, p-value formula, C3 keeps per-task rating multisets and per-file counts, rule branches).
- Logs: `logs/*.log` for every run. Seeds: 80 (bootstrap), 801, 802, 803, 804 (controls), 69 (Exp 72 reconciliation).

## AMENDMENTS

(none yet; later changes go here with time and reason, this text above is not edited)

### Amendment 12-02-2026 22:12 PST, before scoring or preregistration push

Continuation by Codex (runtime model identity not independently exposed), personal-codex lane, skampere1. The original uncommitted PREREG above is preserved. The tarball was found at `/lfs/skampere1/0/brando9/at3859/e80_partial.tgz`; its implementation is recovered, contradicting the earlier missing-tarball note. No human outcome has been scored by E80. Prior published results are known.

Implementation reconciled to this written protocol: seeds 801–804; REFUTED on positive dRPS interval or C1 upper-tail p <= .05 (not the draft code's invalid p>=.5 condition); SUPPORTED requires both strict 5th-percentile tests and p<=.05; fixed SequenceMatcher baseline; validation RPS then CE then name tie-breaking; task oracle uses pooled counts plus Laplace .5. The task oracle is a label-informed comparator, NOT a mathematical upper bound on file discrimination. TVD is a distributional distance, not a proper scoring rule for an individual categorical outcome; RPS and CE are proper scores.

Reuse Exp72 forecast loaders and Exp68 fitters unchanged, with python-Levenshtein installed locally. Independent code implements losses, task bootstrap and permutation controls. This is partial code independence, not a wholly independent replication. Omit unrelated Exp71 ensemble recomputation. Include absolute score intervals as well as paired intervals. Correlation intervals use B=2000 seed69, primary scores B=10000 seed80. Secondary LOTO controls hold maps fixed and are descriptive: overlapping training folds prevent an exact full-pipeline permutation test.

S4 fresh-sheet fetch is removed before scoring: the assigned comparison is the frozen 251/316 snapshots; avoid expanding the data collection scope. No new human ratings or external posts. Requested historical 13-judge gate cannot be substituted with Exp72's 13-forecast panel: report its missing forecast coverage separately. The trust index itself is not `ref_gpt41_cemap`; verdicts apply to that calibrated reference only. No claim of a never-inspected fresh-task test is permitted, because published test results and cross-validation already used these tasks.

Exact commands from work_E80: `.venv/bin/python -m pytest cert-judge/experiments/80_sealed_falsification_with_shuffle_controls_start_02Dec2026/tests`; then `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python cert-judge/experiments/80_sealed_falsification_with_shuffle_controls_start_02Dec2026/scripts/run_exp80.py --run`. Repeat from scratch and compare numeric outputs before publishing. Bounded job timeout 3 hours each; overall stop 12-03-2026 06:09 PST.

Complete verified input manifest (including code and packet text) follows; the script fails closed if any pinned bytes change:

```json
{
  "69B forecasts_all_measured.jsonl": {
    "path": "cert-judge/experiments/69_proxy_target_proper_score/69b/results/forecasts_all_measured.jsonl",
    "sha256": "679ca9e31632d83baead5c41a7f01790b9bbadfa043daf8f50e77fd990612b79"
  },
  "71B forecasts_api_gpt_4_1_cot.jsonl": {
    "path": "cert-judge/experiments/71_reasoning_and_ensemble_proper_score/results/forecasts_api_gpt_4_1_cot.jsonl",
    "sha256": "774bcd5164467d6c0065d90f2d7fd18ec9de2a779a11ea6c6a52417a27faef99"
  },
  "71B forecasts_api_gpt_5_4_cot.jsonl": {
    "path": "cert-judge/experiments/71_reasoning_and_ensemble_proper_score/results/forecasts_api_gpt_5_4_cot.jsonl",
    "sha256": "3d89afd660643106a2999361df15762fa73927c81162c82911f538b67f4b979c"
  },
  "TTJ 27 judge_scores_h2_11-24-2026.csv": {
    "path": "trustworthy-theorem-judges/experiments/27_build_a_judge_that_beats_the_constant_forecast_on_held_out_tasks_old_new_ratings_start_24Nov2026/data_11-24-2026/judge_scores_h2_11-24-2026.csv",
    "sha256": "f659f35e6347b0eb589eb6f2c4b26b8be0d2d9032b1f242861659d481d8b8d03"
  },
  "TTJ 27 h3_features_trainval_11-24-2026.csv": {
    "path": "trustworthy-theorem-judges/experiments/27_build_a_judge_that_beats_the_constant_forecast_on_held_out_tasks_old_new_ratings_start_24Nov2026/results/h3_features_trainval_11-24-2026.csv",
    "sha256": "2f2e6c5a2483e2328a30401baa550a3f6129093092a6a0b35012f3ce6455cd53"
  },
  "TTJ 27 h3_features_test_11-24-2026.csv": {
    "path": "trustworthy-theorem-judges/experiments/27_build_a_judge_that_beats_the_constant_forecast_on_held_out_tasks_old_new_ratings_start_24Nov2026/results/h3_features_test_11-24-2026.csv",
    "sha256": "50ae8b642c8920ca0c2ceabb5d1db7abc23024f9b4f8357c06916b476b46104e"
  },
  "TTJ 28 h4_codex_astra": {
    "path": "trustworthy-theorem-judges/experiments/28_multi_family_distributional_judge_and_open_weight_lora_on_new_ratings_start_26Nov2026/results/h4_codex_astra_11-26-2026.jsonl",
    "sha256": "90a9a79074e142ff07d29005ec92e798291ab0900a740a7cac20c5c7f47c7fa8"
  },
  "TTJ 28 h4_agy_opus": {
    "path": "trustworthy-theorem-judges/experiments/28_multi_family_distributional_judge_and_open_weight_lora_on_new_ratings_start_26Nov2026/results/h4_agy_opus_11-26-2026.jsonl",
    "sha256": "9bdaa6471befdcafb46fc09fe3c9685a8cf071a11f9efa52e742a2beb6b497d3"
  },
  "TTJ 28 h4_agy_argon": {
    "path": "trustworthy-theorem-judges/experiments/28_multi_family_distributional_judge_and_open_weight_lora_on_new_ratings_start_26Nov2026/results/h4_agy_argon_11-26-2026.jsonl",
    "sha256": "3d7a096c4aeaa09ee6208cb25086ee0db8192f1641313cb9318521b6bae9dd49"
  },
  "ratings hist N250": {
    "path": "cert-judge/experiments/72_rescore_frozen_forecasts_316_vb_ratings_start_01Dec2026/results/ratings_item_hist_N250.csv",
    "sha256": "169b5abecde72622238e6510e6e5d86b6b191c9d5b4fe7a4b65aa89cbafd8cf4"
  },
  "ratings hist N251": {
    "path": "cert-judge/experiments/72_rescore_frozen_forecasts_316_vb_ratings_start_01Dec2026/results/ratings_item_hist_N251.csv",
    "sha256": "df9cfa6ae0dbab218b3c7f792cfa54355cc86287ca01cfc2f948a82f4702d6d1"
  },
  "ratings hist N_live": {
    "path": "cert-judge/experiments/72_rescore_frozen_forecasts_316_vb_ratings_start_01Dec2026/results/ratings_item_hist_N_live.csv",
    "sha256": "c018516428bb471b7fa462435d9e5841938fc2d0a0c69ad52c839b797c5afcea"
  },
  "code Exp68 metrics.py": {
    "path": "cert-judge/experiments/68_proper_scoring_expansion_e39_e63_and_vb_ratings_start_24Nov2026/scripts/metrics.py",
    "sha256": "e3b0e986cf8511e5f87f0d27f4fca7b324be581f20ca359b91a864b3dcbcfbb7"
  },
  "code Exp69B common.py": {
    "path": "cert-judge/experiments/69_proxy_target_proper_score/69b/scripts/common.py",
    "sha256": "92e4e708ffae4c269f94a1d1e0fb1d40e0dbe43f21b1f95d44f135bbbe823c7b"
  },
  "code Exp71 eval_71a.py": {
    "path": "cert-judge/experiments/71_reasoning_and_ensemble_proper_score/scripts/eval_71a.py",
    "sha256": "f037f734e8a8f558ed6be0efb72cf04a60ed2602815ac23d9bde82ab3e8380db"
  },
  "code Exp72 run_exp72.py": {
    "path": "cert-judge/experiments/72_rescore_frozen_forecasts_316_vb_ratings_start_01Dec2026/scripts/run_exp72.py",
    "sha256": "04d12493d4c6a97d2edba0ff10cce738fd6f1d199dd7f109588e0cdff188d363"
  },
  "TTJ 09 packet main_rating_task *.lean manifest": {
    "path": "experiments/09_prepare_packets_and_collect_human_ratings_start_28Sep2026/rating_task_packet/main_rating_task",
    "sha256": "2b353bd97cd3d2252ff8a33ff077d798e0306aa781599163a0c93fe364cbeff2",
    "n_files": 127
  }
}
```
