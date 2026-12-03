# Exp 75 PREREG: falsification suite for the cert judge (shuffled-label, within-task, permuted-rating controls; fresh-task test; task-clustered CIs)

Written 12-02-2026 ~22:35 PST, before any scoring of this suite. Owner: Grok Bot (Cert Judge executor); code is deterministic CPU Python on Brando's Mac (numpy 2.2.6, scipy 1.16.3), reusing `experiments/68_*/scripts/metrics.py` for RPS/CE/TVD.

## Claim under test ("the cert judge is correct")
A frontier LLM judge's 6-class forecast of the human rating distribution p*(y|x) is better than the constant forecast on tasks it was never selected or tuned on, and that advantage comes from the specific file (not from a better marginal shape).

Primary judge (fixed now, before scoring): `h4_codex_astra` (gpt-6-astra high, Codex CLI, TTJ Exp 28 zero-demo H4 prompt), the best dRPS arm in Exp 74. Secondary: every headline frontier/API arm of Exp 77 with 175/175 coverage, and the prior repo headline `api_gpt_4_1` `ce_map` (69C, `native_main` only; no `old`-set forecasts exist for that prompt).

## Data
- `native_main`: 100 files, 25 tasks, N=316 ratings (committed `experiments/72_*/results/ratings_item_hist_N_live.csv`).
- `old` (FRESH TASKS): 75 files, 25 different tasks, 195 expert ratings (TTJ Exp 28 `human_ratings_old_11-26-2026.csv`). No cert-judge proper-score selection (Exps 68-74) ever used these tasks; they are fresh for every raw-forecast arm and for any map fitted on `native_main`. Caveat stated up front: different rater pool (experts) and an older candidate set, so a pass here is transfer, and a failure could be shift rather than judge error; the LOTO-old CONST controls for the level shift.

## Tests (raw forecasts, no fitting, unless named)
T1 Task-clustered bootstrap CIs (B=2000, seed 75) for dRPS, dCE, dTVD vs CONST_LOTO on each set; Spearman/Pearson secondary.
T2 Global shuffled-label control: permute target histograms across all items of a set (P=2000, seed 751). Statistic: task-mean RPS. p_global = (1 + #{perm RPS <= real RPS}) / (1 + P).
T3 Within-task shuffled-label control: permute target histograms only among files of the same task (P=2000). p_within tests file-level signal.
T4 Permuted-rating control: pool the individual ratings of each task and redeal them to its files, keeping each file's rating count (P=2000). Rater identities are not in the committed de-identified data, so this is a rating-level permutation (named as such), not a by-rater-ID one.
T5 Fresh-task test on `old`: primary judge raw vs CONST_LOTO_old (fit on the other 24 old tasks) and vs CONST_transfer (fit on all `native_main` ratings). Also the frozen pipeline transfer: `ce_map` fitted on all 100 `native_main` files, applied unchanged to `old`.
T6 Oracle task-marginal baseline (descriptive): per-task leave-one-file-out mean histogram. A deployable judge cannot see it; beating it shows within-task information.

## Decision rules
- VERDICT NEGATIVE ("cert judge NOT correct as claimed") if, for the primary judge, (a) T5 dRPS vs CONST_LOTO_old has hi >= 0, or (b) T2 p_global >= 0.05 on either set.
- File-level claim SUPPORTED only if T3 p_within < 0.05 on both sets; otherwise we state that the judge tracks task-level difficulty, not the file.
- VERDICT POSITIVE only if neither (a) nor (b) fires. Secondary arms are reported with the same rules; they cannot rescue a failed primary verdict.
- Exp 76's leave-one-judge-out result is the other primary falsifier; the combined bottom line reports both.
