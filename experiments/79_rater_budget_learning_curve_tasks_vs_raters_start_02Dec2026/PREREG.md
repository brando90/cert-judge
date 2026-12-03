# Exp 79 PREREG: rater-budget learning curve, tasks vs raters per file (empirical subsampling)

Written 12-02-2026 ~22:40 PST, before running. Owner: Grok Bot (Cert Judge executor); deterministic CPU Python. Complements Exp 74 (analytic variance decomposition) and ub9sc Exp 83.

## Design
`native_main` N=316 (25 tasks, 100 files, 2 to 5 ratings per file). For K in {5, 10, 15, 20, 25} tasks (sampled without replacement) and r in {1, 2, 3, all} ratings per file (sampled without replacement within file; files with fewer keep all), 200 draws per cell (seed 79). In each draw: CONST_LOTO fit inside the draw, raw judge forecasts scored, dRPS/dCE/dTVD vs CONST, and the 95% task-bootstrap CI width (B=400). Judges: `h4_codex_astra` (primary), the best Exp 77 API arm and best open-weight EXTRA arm (by `native_main` LOTO RPS), and `api_gpt_4_1` `ce_map` (LOTO map). Budget-matched view: total ratings in {100, 150, 200, 250, 316} spent as more tasks with fewer ratings per file vs fewer tasks with all ratings. The 25-task `old` set (3 expert ratings per file) gives a second K curve.

## Hypotheses and falsifiers
- H79a (tasks matter): median CI width falls with K; fitted slope of log width vs log K < -0.3.
- H79b (raters do not): at K = 25, width ratio (r = all) / (r = 1) >= 0.85. FALSIFIER: ratio < 0.85 (more raters per file materially narrow the CI).
- H79c: at equal total budget, the more-tasks allocation gives a narrower CI than the more-raters allocation.
Report RPS/CE/TVD first, Spearman/Pearson secondary.
