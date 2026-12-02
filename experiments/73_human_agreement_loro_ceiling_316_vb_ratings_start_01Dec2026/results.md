**Verdict: SUPPORTS (PREREG section 4: C1, C2 and C3 all hold; H1, H2, H4 hold; H3 does not hold).** With 316 ratings the human floor on the 100 `native_main` files (25 tasks) is reliable and its smoothing gap shrank, but it did not become materially tighter overall: empirical LORO RPS 0.0524 (N=250: 0.0580, paired change not significant), CI width ratio 0.896 (modestly tighter), and C3 passes by only 0.0004.

# Experiment 73: human-human agreement, LORO ceiling and item-noise decomposition on 316 VeriBench ratings

**Date:** 12-01-2026 (America/Los_Angeles). **Harness:** Claude Code subagent for ub9sc, **model:** claude-sonnet-5-5. All statistics are deterministic CPU code, no model call produced any score; cost $0.00; no internet during the analysis (the live snapshot was fetched earlier by the orchestrator through read-only public Google Sheets CSV export); no Lean check, no DT applicable. VeriBench version: VBV2-style `native_main` set (100 Lean files, 25 tasks, splits train 10 / validation 5 / test 10 tasks). Pre-registration: [PREREG.md](PREREG.md), unedited. Rater ids only, no rater names, no per-rater item rows in this folder.

## 1. Bottom line

- **Human-human agreement is high for the two new raters.** On live data, T10 vs T05 / T08 (n=53 items each) has RPS 0.0679 / 0.0679 and within-1 0.962 / 0.906; V04 vs T05 / T08 (n=16) has RPS 0.0625 / 0.0375 and within-1 1.000 / 1.000. All four are below the 0.12 / 0.85 thresholds (C1). RPS here is the point-mass RPS (= MAE / 5), see deviation 5.
- **The LORO ceiling moved down on every proper score, the empirical one not significantly.** Empirical LORO RPS 0.0580 -> 0.0524 (paired change -0.0056 [-0.0178, 0.0072], not significant). Laplace-smoothed LORO RPS 0.1412 -> 0.1194 (-0.0218 [-0.0296, -0.0138], significant decrease); smoothed CE 1.2114 -> 1.0941; smoothed TVD 0.6603 -> 0.6143.
- **LOTO CONST did not move significantly:** RPS 0.0698 -> 0.0740 (0.0042 [-0.0006, 0.0103]); CE 0.8716 -> 0.9038; TVD 0.3636 -> 0.3614. The human floor (empirical LORO RPS 0.0524) stays below CONST (0.0740), but their CIs overlap.
- **Smoothing gap (smoothed minus empirical LORO RPS) shrank 0.0832 -> 0.0670** (ratio 0.805, paired change -0.0162 [-0.0278, -0.0043]). This is what carries C2.
- **CI widths (live / N=250):** empirical LORO RPS 0.896 (modestly tighter), smoothed LORO RPS 1.369 (wider), LOTO CONST RPS 1.053 (wider). Depth cannot shrink the 25-task sampling width much (H3 second clause holds).
- **Per-item noise did not fall.** Within-item standard error of the human mean 0.1608 -> 0.1604 (paired -0.0004 [-0.0290, 0.0352], no significant decrease), so H3 does not hold as written. Empirical disagreement floor 0.0184 -> 0.0213 (not significant).
- **Score-5 ceiling persists:** 74.0% (N=250) -> 73.1% (live; 231/316); on the 57 updated files 71.4%, new ratings alone 69.7%.
- **Blank attestations (85 of 316 rows) barely move LOTO CONST** (RPS change -0.0034) **but do move the empirical LORO RPS by 0.0146**, just under the 0.015 limit; the paired CI for that change excludes zero ([0.0021, 0.0289]). Dropping the blank rows raises the empirical LORO RPS, so those rows were predicted slightly better by the other raters; this is confounded with items having fewer raters after the drop.

## 2. Pre-registered verdicts

| Hypothesis or clause | Result | Evidence |
|---|---|---|
| C1 (T10, V04 vs T05, T08: RPS <= 0.12 and within-1 >= 0.85) | holds | 4/4 pairs pass; all four RPS between 0.0375 and 0.0679; within-1 between 0.906 and 1.000. Fails if RPS is read as Laplace-smoothed (deviation 5). |
| C2 (gap ratio <= 0.85 with paired CI hi < 0, OR empirical LORO RPS width_ratio <= 0.85) | holds | gap clause holds (ratio 0.805, CI hi -0.0043); width clause does not (ratio 0.896). |
| C3 (attestation drop changes LOTO CONST RPS and empirical LORO RPS by < 0.015) | holds | |-0.0034| and |0.0146| (n=231 after dropping). |
| **Overall (C1 and C2 and C3)** | **SUPPORTS** | all three clauses hold. |
| H1 (T10, V04 agree with T05/T08/T12: RPS <= 0.12, within-1 >= 0.85, QWK >= 0.55) | holds | 5 evaluable pairs, all pass strictly (QWK 0.633 to 0.925); V04-T12 has only 2 shared items, not evaluable. |
| H2 (smoothing gap shrinks >= 15% with CI hi < 0; empirical LORO RPS in [0.045, 0.080]) | holds | gap ratio 0.805; empirical LORO RPS 0.0524. |
| H3 (within-item SE falls on average AND empirical LORO RPS width_ratio > 0.80) | does NOT hold | SE does not fall significantly (paired -0.0004 [-0.0290, 0.0352]); width_ratio 0.896 > 0.80 holds. |
| H4 (score-5 share >= 65%; blank-attestation drop changes LOTO CONST RPS by < 0.015) | holds | share 73.1%; change -0.0034. |

What goes against the pre-registered expectation: H3 (more raters per item did not lower the average within-item standard error or the empirical disagreement floor; the new ratings come from raters who agree with the old ones about as much as the old ones agree with each other, so the per-item spread is unchanged), the empirical LORO ceiling is not significantly lower than at N=250 (only the smoothed one is), the smoothed-LORO and CONST CIs are not tighter, and the validation split (5 tasks) got wider, not tighter (section 4).

## 3. Human ceiling and CONST, RPS / CE / TVD first (task-bootstrap 95% CI, B=2000, seed 69, 25 tasks)

| Snapshot | ratings | LORO empirical RPS | LORO empirical CE | LORO empirical TVD | LORO smoothed RPS | LORO smoothed CE | LORO smoothed TVD | LOTO CONST RPS | LOTO CONST CE | LOTO CONST TVD |
|---|---|---|---|---|---|---|---|---|---|---|
| N=250 (11-26-2026) | 250 | 0.0580 [0.0350, 0.0810] | undefined | 0.3100 [0.1833, 0.4367] | 0.1412 [0.1328, 0.1498] | 1.2114 [1.0538, 1.3670] | 0.6603 [0.6172, 0.7025] | 0.0698 [0.0425, 0.0989] | 0.8716 [0.6186, 1.1442] | 0.3636 [0.3098, 0.4307] |
| N=251 (11-29-2026) | 251 | 0.0580 [0.0350, 0.0810] | undefined | 0.3100 [0.1833, 0.4367] | 0.1408 [0.1323, 0.1496] | 1.2098 [1.0522, 1.3644] | 0.6595 [0.6163, 0.7008] | 0.0698 [0.0424, 0.0990] | 0.8715 [0.6178, 1.1449] | 0.3632 [0.3092, 0.4306] |
| live N=316 (12-01-2026) | 316 | 0.0524 [0.0322, 0.0734] | undefined | 0.2983 [0.1833, 0.4100] | 0.1194 [0.1079, 0.1313] | 1.0941 [0.9373, 1.2564] | 0.6143 [0.5647, 0.6639] | 0.0740 [0.0457, 0.1051] | 0.9038 [0.6388, 1.1910] | 0.3614 [0.3047, 0.4295] |

Empirical (unsmoothed) LORO CE is undefined because the held-out forecast has zero mass on some held-out scores. Secondary scores:

| Snapshot | LORO emp. Brier | LORO emp. MAE_05 | LORO smoothed Brier | LORO smoothed MAE_05 | CONST Brier | CONST MAE_05 | LORO single-draw Spearman (mean, 2.5-97.5% of 500 draws) |
|---|---|---|---|---|---|---|---|
| N=250 (11-26-2026) | 0.5550 | 0.3200 | 0.5695 | 1.4615 | 0.4424 | 0.6363 | 0.5098 [0.4605, 0.5524] |
| N=251 (11-29-2026) | 0.5550 | 0.3200 | 0.5686 | 1.4590 | 0.4424 | 0.6355 | 0.5098 [0.4605, 0.5524] |
| live N=316 (12-01-2026) | 0.4728 | 0.3217 | 0.5132 | 1.2955 | 0.4541 | 0.6723 | 0.5324 [0.4572, 0.5954] |

Rater depth: N=250 52 two-rater and 48 >=3-rater items (mean 2.50 raters/item); N=251 52 / 48; live 24 / 76 (mean 3.16). Items by number of raters, live: 2: 24, 3: 42, 4: 28, 5: 6. All 100 items have at least 2 ratings in every snapshot, so all 100 enter LORO and LOTO CONST.

### Stratified by split (train 10 / validation 5 / test 10 tasks)

| split | tasks | Snapshot | ratings | LORO emp. RPS | LORO smoothed RPS | LORO smoothed CE | LORO smoothed TVD | CONST RPS | CONST CE | CONST TVD |
|---|---|---|---|---|---|---|---|---|---|---|
| train | 10 | N=250 (11-26-2026) | 101 | 0.0700 [0.0325, 0.1076] | 0.1361 [0.1219, 0.1484] | 1.2996 [1.0324, 1.5589] | 0.6833 [0.6067, 0.7550] | 0.0733 [0.0384, 0.1127] | 1.0134 [0.6253, 1.4535] | 0.3963 [0.2975, 0.5127] |
| train | 10 | N=251 (11-29-2026) | 101 | 0.0700 [0.0325, 0.1076] | 0.1361 [0.1219, 0.1484] | 1.2996 [1.0324, 1.5589] | 0.6833 [0.6067, 0.7550] | 0.0733 [0.0383, 0.1128] | 1.0139 [0.6248, 1.4547] | 0.3962 [0.2970, 0.5125] |
| train | 10 | live N=316 (12-01-2026) | 129 | 0.0592 [0.0303, 0.0886] | 0.1163 [0.0979, 0.1335] | 1.1552 [0.9239, 1.3547] | 0.6381 [0.5576, 0.7027] | 0.0779 [0.0421, 0.1192] | 1.0249 [0.6322, 1.4500] | 0.3845 [0.2792, 0.5005] |
| validation | 5 | N=250 (11-26-2026) | 47 | 0.1000 [0.0500, 0.1350] | 0.1582 [0.1483, 0.1714] | 1.4656 [1.1614, 1.7443] | 0.7296 [0.6579, 0.7958] | 0.1083 [0.0361, 0.1829] | 1.1192 [0.5801, 1.6944] | 0.3785 [0.2845, 0.4877] |
| validation | 5 | N=251 (11-29-2026) | 48 | 0.1000 [0.0500, 0.1350] | 0.1565 [0.1466, 0.1697] | 1.4579 [1.1614, 1.7366] | 0.7254 [0.6579, 0.7917] | 0.1083 [0.0360, 0.1831] | 1.1196 [0.5793, 1.6962] | 0.3783 [0.2839, 0.4880] |
| validation | 5 | live N=316 (12-01-2026) | 63 | 0.0922 [0.0444, 0.1356] | 0.1320 [0.1093, 0.1547] | 1.3459 [0.9713, 1.7235] | 0.6808 [0.5704, 0.7837] | 0.1179 [0.0358, 0.2134] | 1.2176 [0.5675, 1.9157] | 0.3865 [0.2767, 0.5142] |
| test | 10 | N=250 (11-26-2026) | 102 | 0.0250 [0.0000, 0.0550] | 0.1378 [0.1245, 0.1503] | 0.9960 [0.8261, 1.2057] | 0.6027 [0.5508, 0.6596] | 0.0471 [0.0182, 0.0932] | 0.6059 [0.3272, 0.9971] | 0.3234 [0.2717, 0.3989] |
| test | 10 | N=251 (11-29-2026) | 102 | 0.0250 [0.0000, 0.0550] | 0.1378 [0.1245, 0.1503] | 0.9960 [0.8261, 1.2057] | 0.6027 [0.5508, 0.6596] | 0.0470 [0.0181, 0.0932] | 0.6052 [0.3256, 0.9973] | 0.3227 [0.2706, 0.3989] |
| test | 10 | live N=316 (12-01-2026) | 124 | 0.0258 [0.0033, 0.0567] | 0.1162 [0.0955, 0.1370] | 0.9072 [0.7000, 1.1504] | 0.5572 [0.4828, 0.6366] | 0.0483 [0.0208, 0.0930] | 0.6257 [0.3534, 1.0212] | 0.3257 [0.2693, 0.4042] |

## 4. CI widths side by side and width_ratio (live / base; <= 0.85 materially tighter, 0.85-0.95 modestly, 0.95-1.05 unchanged, > 1.05 wider)

| scope | tasks | statistic | width N250 | width N251 | width live | width_ratio vs N250 | class | width_ratio vs N251 | class |
|---|---|---|---|---|---|---|---|---|---|
| overall | 25 | LORO empirical RPS | 0.0460 | 0.0460 | 0.0412 | 0.896 | modestly tighter | 0.896 | modestly tighter |
| overall | 25 | LORO smoothed RPS | 0.0171 | 0.0173 | 0.0233 | 1.369 | wider | 1.349 | wider |
| overall | 25 | LORO smoothed CE | 0.3133 | 0.3122 | 0.3191 | 1.019 | unchanged | 1.022 | unchanged |
| overall | 25 | LORO smoothed TVD | 0.0853 | 0.0845 | 0.0992 | 1.162 | wider | 1.173 | wider |
| overall | 25 | LOTO CONST RPS | 0.0564 | 0.0565 | 0.0594 | 1.053 | wider | 1.051 | wider |
| overall | 25 | LOTO CONST CE | 0.5257 | 0.5271 | 0.5522 | 1.051 | wider | 1.048 | unchanged |
| overall | 25 | LOTO CONST TVD | 0.1209 | 0.1214 | 0.1247 | 1.032 | unchanged | 1.027 | unchanged |
| overall | 25 | LORO gap (smoothed - empirical RPS) | 0.0457 | 0.0457 | 0.0373 | 0.817 | materially tighter | 0.817 | materially tighter |
| train | 10 | LORO empirical RPS | 0.0751 | 0.0751 | 0.0583 | 0.777 | materially tighter | 0.777 | materially tighter |
| train | 10 | LORO smoothed RPS | 0.0265 | 0.0265 | 0.0356 | 1.343 | wider | 1.343 | wider |
| train | 10 | LORO smoothed CE | 0.5265 | 0.5265 | 0.4308 | 0.818 | materially tighter | 0.818 | materially tighter |
| train | 10 | LORO smoothed TVD | 0.1483 | 0.1483 | 0.1451 | 0.978 | unchanged | 0.978 | unchanged |
| train | 10 | LOTO CONST RPS | 0.0743 | 0.0745 | 0.0771 | 1.037 | unchanged | 1.035 | unchanged |
| train | 10 | LOTO CONST CE | 0.8281 | 0.8299 | 0.8178 | 0.988 | unchanged | 0.985 | unchanged |
| train | 10 | LOTO CONST TVD | 0.2151 | 0.2155 | 0.2213 | 1.029 | unchanged | 1.027 | unchanged |
| train | 10 | LORO gap (smoothed - empirical RPS) | 0.0669 | 0.0669 | 0.0542 | 0.810 | materially tighter | 0.810 | materially tighter |
| validation | 5 | LORO empirical RPS | 0.0850 | 0.0850 | 0.0911 | 1.072 | wider | 1.072 | wider |
| validation | 5 | LORO smoothed RPS | 0.0231 | 0.0231 | 0.0454 | 1.969 | wider | 1.969 | wider |
| validation | 5 | LORO smoothed CE | 0.5829 | 0.5752 | 0.7522 | 1.290 | wider | 1.308 | wider |
| validation | 5 | LORO smoothed TVD | 0.1379 | 0.1338 | 0.2133 | 1.546 | wider | 1.595 | wider |
| validation | 5 | LOTO CONST RPS | 0.1468 | 0.1470 | 0.1775 | 1.210 | wider | 1.208 | wider |
| validation | 5 | LOTO CONST CE | 1.1143 | 1.1168 | 1.3482 | 1.210 | wider | 1.207 | wider |
| validation | 5 | LOTO CONST TVD | 0.2032 | 0.2040 | 0.2374 | 1.168 | wider | 1.164 | wider |
| validation | 5 | LORO gap (smoothed - empirical RPS) | 0.0964 | 0.0981 | 0.0655 | 0.679 | materially tighter | 0.668 | materially tighter |
| test | 10 | LORO empirical RPS | 0.0550 | 0.0550 | 0.0533 | 0.970 | unchanged | 0.970 | unchanged |
| test | 10 | LORO smoothed RPS | 0.0259 | 0.0259 | 0.0415 | 1.605 | wider | 1.605 | wider |
| test | 10 | LORO smoothed CE | 0.3795 | 0.3795 | 0.4503 | 1.187 | wider | 1.187 | wider |
| test | 10 | LORO smoothed TVD | 0.1088 | 0.1088 | 0.1538 | 1.414 | wider | 1.414 | wider |
| test | 10 | LOTO CONST RPS | 0.0750 | 0.0751 | 0.0722 | 0.963 | unchanged | 0.961 | unchanged |
| test | 10 | LOTO CONST CE | 0.6699 | 0.6717 | 0.6679 | 0.997 | unchanged | 0.994 | unchanged |
| test | 10 | LOTO CONST TVD | 0.1273 | 0.1283 | 0.1349 | 1.059 | wider | 1.051 | wider |
| test | 10 | LORO gap (smoothed - empirical RPS) | 0.0636 | 0.0636 | 0.0597 | 0.940 | modestly tighter | 0.940 | modestly tighter |

Widths are bootstrapped separately per snapshot, but with the same seed and the same 25 tasks, so the task resamples are identical across snapshots.

## 5. Paired cross-snapshot differences (live minus N=250; same task resamples; decrease or increase only if the CI excludes 0)

| statistic | scope | N=250 | live | difference | 95% CI | verdict |
|---|---|---|---|---|---|---|
| LORO empirical RPS | overall | 0.0580 | 0.0524 | -0.0056 | [-0.0178, 0.0072] | no significant shift |
| LORO empirical RPS | train | 0.0700 | 0.0592 | -0.0108 | [-0.0389, 0.0189] | no significant shift |
| LORO empirical RPS | validation | 0.1000 | 0.0922 | -0.0078 | [-0.0317, 0.0083] | no significant shift |
| LORO empirical RPS | test | 0.0250 | 0.0258 | 0.0008 | [-0.0025, 0.0050] | no significant shift |
| LORO smoothed RPS | overall | 0.1412 | 0.1194 | -0.0218 | [-0.0296, -0.0138] | decrease |
| LORO smoothed RPS | train | 0.1361 | 0.1163 | -0.0198 | [-0.0317, -0.0081] | decrease |
| LORO smoothed RPS | validation | 0.1582 | 0.1320 | -0.0262 | [-0.0457, -0.0074] | decrease |
| LORO smoothed RPS | test | 0.1378 | 0.1162 | -0.0216 | [-0.0355, -0.0087] | decrease |
| LORO smoothed CE | overall | 1.2114 | 1.0941 | -0.1173 | [-0.1849, -0.0509] | decrease |
| LORO smoothed CE | train | 1.2996 | 1.1552 | -0.1444 | [-0.2715, -0.0108] | decrease |
| LORO smoothed CE | validation | 1.4656 | 1.3459 | -0.1197 | [-0.2769, 0.0375] | no significant shift |
| LORO smoothed CE | test | 0.9960 | 0.9072 | -0.0889 | [-0.1639, -0.0188] | decrease |
| LORO smoothed TVD | overall | 0.6603 | 0.6143 | -0.0461 | [-0.0678, -0.0244] | decrease |
| LORO smoothed TVD | train | 0.6833 | 0.6381 | -0.0453 | [-0.0802, -0.0094] | decrease |
| LORO smoothed TVD | validation | 0.7296 | 0.6808 | -0.0488 | [-0.0980, 0.0004] | no significant shift |
| LORO smoothed TVD | test | 0.6027 | 0.5572 | -0.0455 | [-0.0793, -0.0128] | decrease |
| LORO gap (smoothed - empirical RPS) | overall | 0.0832 | 0.0670 | -0.0162 | [-0.0278, -0.0043] | decrease |
| LORO gap (smoothed - empirical RPS) | train | 0.0661 | 0.0571 | -0.0089 | [-0.0332, 0.0137] | no significant shift |
| LORO gap (smoothed - empirical RPS) | validation | 0.0582 | 0.0398 | -0.0184 | [-0.0429, 0.0019] | no significant shift |
| LORO gap (smoothed - empirical RPS) | test | 0.1128 | 0.0904 | -0.0224 | [-0.0358, -0.0095] | decrease |
| LOTO CONST RPS | overall | 0.0698 | 0.0740 | 0.0042 | [-0.0006, 0.0103] | no significant shift |
| LOTO CONST RPS | train | 0.0733 | 0.0779 | 0.0046 | [-0.0036, 0.0156] | no significant shift |
| LOTO CONST RPS | validation | 0.1083 | 0.1179 | 0.0096 | [-0.0023, 0.0306] | no significant shift |
| LOTO CONST RPS | test | 0.0471 | 0.0483 | 0.0012 | [-0.0003, 0.0029] | no significant shift |
| LOTO CONST CE | overall | 0.8716 | 0.9038 | 0.0322 | [-0.0122, 0.0886] | no significant shift |
| LOTO CONST CE | train | 1.0134 | 1.0249 | 0.0116 | [-0.0583, 0.1146] | no significant shift |
| LOTO CONST CE | validation | 1.1192 | 1.2176 | 0.0984 | [-0.0219, 0.2917] | no significant shift |
| LOTO CONST CE | test | 0.6059 | 0.6257 | 0.0198 | [0.0056, 0.0409] | increase |
| LOTO CONST TVD | overall | 0.3636 | 0.3614 | -0.0022 | [-0.0117, 0.0065] | no significant shift |
| LOTO CONST TVD | train | 0.3963 | 0.3845 | -0.0119 | [-0.0292, 0.0025] | no significant shift |
| LOTO CONST TVD | validation | 0.3785 | 0.3865 | 0.0080 | [-0.0140, 0.0321] | no significant shift |
| LOTO CONST TVD | test | 0.3234 | 0.3257 | 0.0023 | [-0.0070, 0.0082] | no significant shift |
| empirical disagreement floor (rps_decomp) | overall | 0.0184 | 0.0213 | 0.0029 | [-0.0005, 0.0074] | no significant shift |
| empirical disagreement floor (rps_decomp) | train | 0.0224 | 0.0263 | 0.0040 | [-0.0025, 0.0138] | no significant shift |
| empirical disagreement floor (rps_decomp) | validation | 0.0308 | 0.0358 | 0.0050 | [-0.0008, 0.0158] | no significant shift |
| empirical disagreement floor (rps_decomp) | test | 0.0082 | 0.0090 | 0.0008 | [-0.0005, 0.0028] | no significant shift |
| unbiased m/(m-1) disagreement floor | overall | 0.0323 | 0.0330 | 0.0007 | [-0.0052, 0.0078] | no significant shift |
| unbiased m/(m-1) disagreement floor | train | 0.0392 | 0.0392 | -0.0000 | [-0.0133, 0.0167] | no significant shift |
| unbiased m/(m-1) disagreement floor | validation | 0.0550 | 0.0567 | 0.0017 | [-0.0100, 0.0150] | no significant shift |
| unbiased m/(m-1) disagreement floor | test | 0.0142 | 0.0150 | 0.0008 | [-0.0013, 0.0037] | no significant shift |
| within-item standard error s_i/sqrt(m_i) | overall | 0.1608 | 0.1604 | -0.0004 | [-0.0290, 0.0352] | no significant shift |
| within-item standard error s_i/sqrt(m_i) | train | 0.1958 | 0.1925 | -0.0033 | [-0.0699, 0.0789] | no significant shift |
| within-item standard error s_i/sqrt(m_i) | validation | 0.2705 | 0.2668 | -0.0037 | [-0.0567, 0.0455] | no significant shift |
| within-item standard error s_i/sqrt(m_i) | test | 0.0708 | 0.0750 | 0.0042 | [-0.0062, 0.0188] | no significant shift |

Contrast against N=251 is in `results/paired_differences.csv` (it is nearly identical because only 1 rating separates N=250 from N=251).

## 6. Pairwise human-human agreement (every pair with >= 8 shared items; RPS, CE, TVD first; Spearman and Pearson secondary)

RPS and TVD: point-mass forecast of one rater scored against the other (symmetric). CE: Laplace alpha=0.5 smoothed point mass, averaged over both directions (finite by construction). `RPS_L`: Laplace-smoothed RPS (reported because the PREREG wording allows it, see deviation 5). bias_05 = first rater minus second rater. UNDEFINED_CONST marks a correlation that does not exist because a rater is constant on the shared items; nothing is dropped.

**N=250 (11-26-2026)**

| rater A | rater B | n items | tasks | RPS [95% CI] | CE | TVD | RPS_L | MAE_05 | bias_05 | ICC(A,1) | QWK | within-1 | Spearman | Pearson |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T05 | T06 | 16 | 5 | 0.0125 [0.0000, 0.0547] | 1.0495 | 0.0625 | 0.1727 | 0.0625 | -0.0625 | 0.0000 | 0.0000 | 1.000 | UNDEFINED_CONST | UNDEFINED_CONST |
| T05 | T08 | 100 | 25 | 0.0700 [0.0420, 0.0960] | 1.3544 | 0.3400 | 0.1667 | 0.3500 | -0.3300 | 0.7589 | 0.7571 | 0.990 | 0.6351 | 0.8263 |
| T05 | T12 | 30 | 20 | 0.0667 [0.0333, 0.1000] | 1.3470 | 0.3333 | 0.1567 | 0.3333 | -0.2667 | 0.8505 | 0.8462 | 1.000 | 0.7021 | 0.8818 |
| T06 | T08 | 16 | 5 | 0.0000 [0.0000, 0.0000] | 0.9808 | 0.0000 | 0.1719 | 0.0000 | 0.0000 | UNDEFINED_CONST | UNDEFINED_CONST | 1.000 | UNDEFINED_CONST | UNDEFINED_CONST |
| T08 | T12 | 30 | 20 | 0.0467 [0.0158, 0.0857] | 1.2372 | 0.2333 | 0.1635 | 0.2333 | 0.1000 | 0.8849 | 0.8814 | 1.000 | 0.6653 | 0.8876 |

**N=251 (11-29-2026)**

| rater A | rater B | n items | tasks | RPS [95% CI] | CE | TVD | RPS_L | MAE_05 | bias_05 | ICC(A,1) | QWK | within-1 | Spearman | Pearson |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T05 | T06 | 16 | 5 | 0.0125 [0.0000, 0.0547] | 1.0495 | 0.0625 | 0.1727 | 0.0625 | -0.0625 | 0.0000 | 0.0000 | 1.000 | UNDEFINED_CONST | UNDEFINED_CONST |
| T05 | T08 | 100 | 25 | 0.0700 [0.0420, 0.0960] | 1.3544 | 0.3400 | 0.1667 | 0.3500 | -0.3300 | 0.7589 | 0.7571 | 0.990 | 0.6351 | 0.8263 |
| T05 | T12 | 30 | 20 | 0.0667 [0.0333, 0.1000] | 1.3470 | 0.3333 | 0.1567 | 0.3333 | -0.2667 | 0.8505 | 0.8462 | 1.000 | 0.7021 | 0.8818 |
| T06 | T08 | 16 | 5 | 0.0000 [0.0000, 0.0000] | 0.9808 | 0.0000 | 0.1719 | 0.0000 | 0.0000 | UNDEFINED_CONST | UNDEFINED_CONST | 1.000 | UNDEFINED_CONST | UNDEFINED_CONST |
| T08 | T12 | 30 | 20 | 0.0467 [0.0158, 0.0857] | 1.2372 | 0.2333 | 0.1635 | 0.2333 | 0.1000 | 0.8849 | 0.8814 | 1.000 | 0.6653 | 0.8876 |

**live N=316 (12-01-2026)**

| rater A | rater B | n items | tasks | RPS [95% CI] | CE | TVD | RPS_L | MAE_05 | bias_05 | ICC(A,1) | QWK | within-1 | Spearman | Pearson |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T05 | T06 | 16 | 5 | 0.0125 [0.0000, 0.0547] | 1.0495 | 0.0625 | 0.1727 | 0.0625 | -0.0625 | 0.0000 | 0.0000 | 1.000 | UNDEFINED_CONST | UNDEFINED_CONST |
| T05 | T08 | 100 | 25 | 0.0700 [0.0420, 0.0960] | 1.3544 | 0.3400 | 0.1667 | 0.3500 | -0.3300 | 0.7589 | 0.7571 | 0.990 | 0.6351 | 0.8263 |
| T05 | T10 | 53 | 14 | 0.0679 [0.0296, 0.1137] | 1.3125 | 0.3019 | 0.1567 | 0.3396 | 0.0000 | 0.7419 | 0.7382 | 0.962 | 0.5971 | 0.7435 |
| T05 | T12 | 30 | 20 | 0.0667 [0.0333, 0.1000] | 1.3470 | 0.3333 | 0.1567 | 0.3333 | -0.2667 | 0.8505 | 0.8462 | 1.000 | 0.7021 | 0.8818 |
| T05 | V04 | 16 | 12 | 0.0625 [0.0125, 0.1200] | 1.3241 | 0.3125 | 0.1641 | 0.3125 | -0.0625 | 0.8921 | 0.8857 | 1.000 | 0.7765 | 0.8911 |
| T06 | T08 | 16 | 5 | 0.0000 [0.0000, 0.0000] | 0.9808 | 0.0000 | 0.1719 | 0.0000 | 0.0000 | UNDEFINED_CONST | UNDEFINED_CONST | 1.000 | UNDEFINED_CONST | UNDEFINED_CONST |
| T06 | T10 | 9 | 3 | 0.0000 [0.0000, 0.0000] | 0.9808 | 0.0000 | 0.1719 | 0.0000 | 0.0000 | UNDEFINED_CONST | UNDEFINED_CONST | 1.000 | UNDEFINED_CONST | UNDEFINED_CONST |
| T08 | T10 | 53 | 14 | 0.0679 [0.0185, 0.1265] | 1.2503 | 0.2453 | 0.1680 | 0.3396 | 0.3396 | 0.6473 | 0.6429 | 0.906 | 0.6607 | 0.7311 |
| T08 | T12 | 30 | 20 | 0.0467 [0.0158, 0.0857] | 1.2372 | 0.2333 | 0.1635 | 0.2333 | 0.1000 | 0.8849 | 0.8814 | 1.000 | 0.6653 | 0.8876 |
| T08 | V04 | 16 | 12 | 0.0375 [0.0000, 0.0857] | 1.1868 | 0.1875 | 0.1648 | 0.1875 | 0.1875 | 0.9298 | 0.9255 | 1.000 | 0.7570 | 0.9592 |
| T10 | T12 | 17 | 12 | 0.0706 [0.0222, 0.1250] | 1.3686 | 0.3529 | 0.1631 | 0.3529 | -0.1176 | 0.6471 | 0.6331 | 1.000 | 0.5569 | 0.6671 |
| T10 | V04 | 11 | 8 | 0.0545 [0.0133, 0.1333] | 1.2805 | 0.2727 | 0.1753 | 0.2727 | 0.2727 | 0.9275 | 0.9209 | 1.000 | 0.6383 | 0.9639 |

### Completeness: sheets, raters, and pairs below 8 shared items

- Sheets in the live snapshot (2026-12-01T19:47:42Z = 12-01-2026 11:47:42 PST): 33 of 34 read (T30 `HTTP 401`, unverified, no scores readable). Scored rows by rater: T05=100, T06=16, T08=100, T10=53, T12=30, V02=1, V04=16; total 316 non-A1 ratings, equal to the 316 ratings used (316/316 rows enter the item join, LORO and LOTO CONST). All other sheets read with 0 scored rows. A1 is excluded.
- T10 `item004` (partial, unscored row per the PREREG outcome-blind check) is absent from the snapshot's scored rows, consistent with it being unscored; the snapshot holds scored rows only, so the partial state itself is not re-checked here (deviation 3).
- Rater counts and attestation counts per snapshot: `results/rater_counts.csv`.

Pairs with fewer than 8 shared items (n_shared 0 means the two raters share no item; nothing here is used for a verdict):

| snapshot | rater A | rater B | n shared | RPS | MAE_05 | within-1 | Spearman | Pearson |
|---|---|---|---|---|---|---|---|---|
| N250 | T05 | V02 | 1 | 0.2000 | 1.0000 | 1.000 | UNDEFINED_N<3 | UNDEFINED_N<3 |
| N250 | T05 | V04 | 3 | 0.1333 | 0.6667 | 1.000 | -0.5 | -0.5 |
| N250 | T06 | T12 | 2 | 0.0000 | 0.0000 | 1.000 | UNDEFINED_N<3 | UNDEFINED_N<3 |
| N250 | T06 | V02 | 0 | n/a | n/a | n/a | n/a | n/a |
| N250 | T06 | V04 | 0 | n/a | n/a | n/a | n/a | n/a |
| N250 | T08 | V02 | 1 | 0.4000 | 2.0000 | 0.000 | UNDEFINED_N<3 | UNDEFINED_N<3 |
| N250 | T08 | V04 | 3 | 0.0667 | 0.3333 | 1.000 | UNDEFINED_CONST | UNDEFINED_CONST |
| N250 | T12 | V02 | 0 | n/a | n/a | n/a | n/a | n/a |
| N250 | T12 | V04 | 0 | n/a | n/a | n/a | n/a | n/a |
| N250 | V02 | V04 | 0 | n/a | n/a | n/a | n/a | n/a |
| N251 | T05 | T10 | 1 | 0.0000 | 0.0000 | 1.000 | UNDEFINED_N<3 | UNDEFINED_N<3 |
| N251 | T05 | V02 | 1 | 0.2000 | 1.0000 | 1.000 | UNDEFINED_N<3 | UNDEFINED_N<3 |
| N251 | T05 | V04 | 3 | 0.1333 | 0.6667 | 1.000 | -0.5 | -0.5 |
| N251 | T06 | T10 | 0 | n/a | n/a | n/a | n/a | n/a |
| N251 | T06 | T12 | 2 | 0.0000 | 0.0000 | 1.000 | UNDEFINED_N<3 | UNDEFINED_N<3 |
| N251 | T06 | V02 | 0 | n/a | n/a | n/a | n/a | n/a |
| N251 | T06 | V04 | 0 | n/a | n/a | n/a | n/a | n/a |
| N251 | T08 | T10 | 1 | 0.0000 | 0.0000 | 1.000 | UNDEFINED_N<3 | UNDEFINED_N<3 |
| N251 | T08 | V02 | 1 | 0.4000 | 2.0000 | 0.000 | UNDEFINED_N<3 | UNDEFINED_N<3 |
| N251 | T08 | V04 | 3 | 0.0667 | 0.3333 | 1.000 | UNDEFINED_CONST | UNDEFINED_CONST |
| N251 | T10 | T12 | 1 | 0.0000 | 0.0000 | 1.000 | UNDEFINED_N<3 | UNDEFINED_N<3 |
| N251 | T10 | V02 | 0 | n/a | n/a | n/a | n/a | n/a |
| N251 | T10 | V04 | 0 | n/a | n/a | n/a | n/a | n/a |
| N251 | T12 | V02 | 0 | n/a | n/a | n/a | n/a | n/a |
| N251 | T12 | V04 | 0 | n/a | n/a | n/a | n/a | n/a |
| N251 | V02 | V04 | 0 | n/a | n/a | n/a | n/a | n/a |
| N_live | T05 | V02 | 1 | 0.2000 | 1.0000 | 1.000 | UNDEFINED_N<3 | UNDEFINED_N<3 |
| N_live | T06 | T12 | 2 | 0.0000 | 0.0000 | 1.000 | UNDEFINED_N<3 | UNDEFINED_N<3 |
| N_live | T06 | V02 | 0 | n/a | n/a | n/a | n/a | n/a |
| N_live | T06 | V04 | 4 | 0.0000 | 0.0000 | 1.000 | UNDEFINED_CONST | UNDEFINED_CONST |
| N_live | T08 | V02 | 1 | 0.4000 | 2.0000 | 0.000 | UNDEFINED_N<3 | UNDEFINED_N<3 |
| N_live | T10 | V02 | 1 | 0.0000 | 0.0000 | 1.000 | UNDEFINED_N<3 | UNDEFINED_N<3 |
| N_live | T12 | V02 | 0 | n/a | n/a | n/a | n/a | n/a |
| N_live | T12 | V04 | 2 | 0.0000 | 0.0000 | 1.000 | UNDEFINED_N<3 | UNDEFINED_N<3 |
| N_live | V02 | V04 | 0 | n/a | n/a | n/a | n/a | n/a |

## 7. Per-item noise decomposition (`metrics.py:rps_decomp`) and score-5 share

| Snapshot | mean raters/item | empirical disagreement floor | unbiased m/(m-1) floor | within-item SE s_i/sqrt(m_i) | share of score 5 |
|---|---|---|---|---|---|
| N=250 (11-26-2026) | 2.50 | 0.0184 | 0.0323 | 0.1608 | 74.0% |
| N=251 (11-29-2026) | 2.51 | 0.0184 | 0.0323 | 0.1608 | 74.1% |
| live N=316 (12-01-2026) | 3.16 | 0.0213 | 0.0330 | 0.1604 | 73.1% |

Newly updated files: 57 items gained ratings relative to N=250 (66 new ratings) and the same 57 relative to N=251 (65 new ratings), matching the PREREG's 57. On these files: mean raters 2.53 -> 3.68; empirical disagreement floor 0.0189 -> 0.0240; unbiased floor 0.0327 -> 0.0339; within-item SE 0.1622 -> 0.1614. Score-5 share on those files: 72.2% (N=250 ratings) -> 71.4% (all live ratings); the new ratings alone 69.7%; the 43 untouched files 76.4%.

| statistic | items | N=250 | live | difference (live minus N=250) | 95% CI | verdict |
|---|---|---|---|---|---|---|
| empirical disagreement floor (rps_decomp) | all 100 items | 0.0184 | 0.0213 | 0.0029 | [-0.0005, 0.0074] | no significant shift |
| empirical disagreement floor (rps_decomp) | 57 updated items | 0.0189 | 0.0240 | 0.0051 | [-0.0008, 0.0135] | no significant shift |
| unbiased m/(m-1) disagreement floor | all 100 items | 0.0323 | 0.0330 | 0.0007 | [-0.0052, 0.0078] | no significant shift |
| unbiased m/(m-1) disagreement floor | 57 updated items | 0.0327 | 0.0339 | 0.0012 | [-0.0091, 0.0144] | no significant shift |
| within-item standard error s_i/sqrt(m_i) | all 100 items | 0.1608 | 0.1604 | -0.0004 | [-0.0290, 0.0352] | no significant shift |
| within-item standard error s_i/sqrt(m_i) | 57 updated items | 0.1622 | 0.1614 | -0.0007 | [-0.0512, 0.0632] | no significant shift |

## 8. Blank-attestation sensitivity (all vs drop blank attestations)

| Snapshot | variant | ratings | LORO emp. RPS | LORO smoothed RPS | CONST RPS | CONST CE | CONST TVD |
|---|---|---|---|---|---|---|---|
| N=250 (11-26-2026) | all | 250 | 0.0580 [0.0350, 0.0810] | 0.1412 [0.1328, 0.1498] | 0.0698 [0.0425, 0.0989] | 0.8716 [0.6186, 1.1442] | 0.3636 [0.3098, 0.4307] |
| N=250 (11-26-2026) | drop blank | 218 | 0.0690 [0.0420, 0.0960] | 0.1563 [0.1472, 0.1650] | 0.0703 [0.0432, 0.0997] | 0.8633 [0.6157, 1.1337] | 0.3675 [0.3154, 0.4295] |
| N=250 (11-26-2026) | change (drop - all) | 32 blank rows | 0.0110 | 0.0151 | 0.0005 | -0.0083 | 0.0039 |
| N=251 (11-29-2026) | all | 251 | 0.0580 [0.0350, 0.0810] | 0.1408 [0.1323, 0.1496] | 0.0698 [0.0424, 0.0990] | 0.8715 [0.6178, 1.1449] | 0.3632 [0.3092, 0.4306] |
| N=251 (11-29-2026) | drop blank | 218 | 0.0690 [0.0420, 0.0960] | 0.1563 [0.1472, 0.1650] | 0.0703 [0.0432, 0.0997] | 0.8633 [0.6157, 1.1337] | 0.3675 [0.3154, 0.4295] |
| N=251 (11-29-2026) | change (drop - all) | 33 blank rows | 0.0110 | 0.0154 | 0.0005 | -0.0082 | 0.0043 |
| live N=316 (12-01-2026) | all | 316 | 0.0524 [0.0322, 0.0734] | 0.1194 [0.1079, 0.1313] | 0.0740 [0.0457, 0.1051] | 0.9038 [0.6388, 1.1910] | 0.3614 [0.3047, 0.4295] |
| live N=316 (12-01-2026) | drop blank | 231 | 0.0670 [0.0400, 0.0930] | 0.1507 [0.1408, 0.1599] | 0.0706 [0.0435, 0.1005] | 0.8738 [0.6246, 1.1497] | 0.3700 [0.3179, 0.4322] |
| live N=316 (12-01-2026) | change (drop - all) | 85 blank rows | 0.0146 | 0.0313 | -0.0034 | -0.0300 | 0.0086 |

Live: 85 blank rows (T10 53, T12 30, T06 1, V02 1), 231 remain after dropping; all 100 items keep >= 2 ratings. Score-5 share all 73.1% vs drop blank 74.5%. Paired change on common items: empirical LORO RPS 0.0146 [0.0021, 0.0289], smoothed LORO RPS 0.0313 [0.0226, 0.0401], CONST RPS -0.0034 [-0.0095, 0.0019]. The C3 rule only tests the first and the last; both are under 0.015, but the LORO shift is statistically distinguishable from zero.

## 9. Gate G0 and pins

Gate G0 on N=250 against Experiment 70 Study 1: **PASS**.

| check | measured | Exp 70 JSON | Exp 70 published (4 dp) | abs diff | <= 1e-6 |
|---|---|---|---|---|---|
| LORO_empirical_RPS | 0.058000 | 0.058000 | 0.0580 | 0.0e+00 | PASS |
| LORO_smoothed_RPS | 0.141183 | 0.141183 | n/a | 0.0e+00 | PASS |
| LOTO_CONST_RPS | 0.069811 | 0.069811 | 0.0698 | 0.0e+00 | PASS |
| LOTO_CONST_CE | 0.871567 | 0.871567 | n/a | 0.0e+00 | PASS |
| T05_T08_QWK | 0.757090 | 0.757090 | 0.7571 | 0.0e+00 | PASS |
| LORO_single_draw_Spearman | 0.509792 | 0.509792 | 0.5098 | 0.0e+00 | PASS |
| LORO_empirical_RPS_CI_lo | 0.034975 | 0.034975 | n/a | 0.0e+00 | PASS |
| LORO_empirical_RPS_CI_hi | 0.081000 | 0.081000 | n/a | 0.0e+00 | PASS |

SHA-256 pins (PREREG section 3), all match: `common.py` 92e4e708ffae4c26..., `metrics.py` e3b0e986cf8511e5..., N251 `RAW_MANIFEST.json` 26884c226e5edf73... `trustworthy-theorem-judges` HEAD 0eacee0 (pinned 0eacee0, match). cert-judge HEAD in this checkout is c267c02 (the PREREG commit); the pinned cert-judge commit c44586a is an ancestor of this HEAD: True. Live snapshot file SHA-256 d36e497a73f4927f... (file kept outside the repo), manifest SHA-256 e6be4fd00357ea57...

## 10. Deviations from the PREREG and things not checked

1. **Live data = one frozen snapshot, not a new fetch.** Fetched 2026-12-01T19:47:42Z = 12-01-2026 11:47:42 PST (the PREREG's outcome-blind count was at 11:51:44 PST; both give 316 non-A1 ratings with identical per-rater counts). The snapshot is shared by experiments 72, 73 and 74. `--fetch-live` (read-only public CSV export from `RAW_MANIFEST.json`) is implemented but was not run; the sheets may have changed since 11:47 PST.
2. **Attestations of the live rows are reconstructed, not read.** The frozen snapshot has no attestation column. Rows already in N=251 take their committed attestation (251 rows, all with identical scores, 0 N=251 rows missing in live); the 65 newer rows are set by rater as the PREREG records (T10 blank, V04 yes). This gives 85 blank rows and n=231 after dropping, exactly the PREREG's numbers, but the 65 newer attestations were not read from the live sheets.
3. **Partial and unscored rows.** The snapshot contains scored rows only, so the T10 `item004` partial row cannot be inspected; it is reported as absent from the scored rows. T30 returned `HTTP 401` (unverified, no id stored).
4. **N=251 already contains one T10 rating**, used as committed. The 65 ratings after 11-29 (316 minus 251) are therefore 52 T10 and 13 V04 ratings; relative to N=250 there are 66 new ratings.
5. **What 'pairwise RPS' means.** The PREREG says 'point-mass / Laplace(0.5)'. Primary RPS and TVD use the point-mass forecast (RPS = MAE / 5). CE needs the Laplace(0.5) version to be finite. The Laplace RPS (`RPS_L`) is also reported, but it cannot be used for the 0.12 threshold: two raters in perfect agreement on a 5 already give RPS_L about 0.17, so no pair can pass, and C1 would fail for any data. C1 is therefore judged on the point-mass RPS; under the Laplace reading C1 would fail (4/4 pairs above 0.15). Pairwise Brier (listed in PREREG section 4) is omitted from section 6, where RPS_L is shown instead; Brier is reported for LORO and LOTO CONST in section 3.
6. **Rules the PREREG leaves open, fixed before reading live scores.** 'Range-restricted at 5' for H1 = either rater has >= 70% score 5 on the shared items (not needed in the end: every evaluable pair passes the QWK >= 0.55 test strictly). 'PARTIALLY SUPPORTS vs REFUTES' = none of C1, C2, C3 holds gives REFUTES, otherwise PARTIALLY SUPPORTS (not needed). H2 is judged against N=250 (gap 0.0832); the PREREG's quoted 0.080 is N=247. 'Mean paired task difference' is the paired difference of item means; every task has exactly 4 items, so it equals the mean of the 25 task differences. H3's 'decreases on average' is judged by the section 4 significant-decrease rule (mean < 0 and 95% CI hi < 0), failing on all 100 items (-0.0004 [-0.0290, 0.0352]) and on the 57 updated items (-0.0007 [-0.0512, 0.0632]).
7. **H1 scope.** The PREREG names T05/T08/T12. T12 is judged for T10 (n=17, passes); V04-T12 has 2 shared items and is not evaluable. V04 and T10 share 11 items (reported, not part of C1/H1).
8. **Single-draw LORO Spearman** is the mean of 500 random held-out-rater draws with its 2.5-97.5% draw band (as Experiment 70 reports it), not a task-bootstrap CI.
9. **Caveats on reading.** Only 25 tasks and 100 files; validation has 5 tasks, so its CIs are wide and it is the one split where widths grew (section 4). 7 raters, two of them with 1 or 16 items. Score 5 dominates (73.1%), which compresses QWK, Spearman and Pearson (see the secondary columns); that is why RPS, CE and TVD lead. The statements 'continuing to compress rank correlations' in H4 is descriptive and was not tested. T10's 53 and T12's 30 ratings cover different file subsets than T05/T08's full 100, so differences between snapshots mix new raters and new items; this experiment cannot separate them. No Lean check or DT was used; ratings are taken as submitted.

## 11. Files, harness and versions

- Harness: Claude Code subagent for ub9sc, model claude-sonnet-5-5. Python 3.12.3, numpy 2.5.5, scipy 1.18.1, matplotlib 3.11.2. Run at 12-01-2026 14:15:44 PST (2026-12-01T22:15:44Z). Bootstrap: task clusters, B=2000, seed 69.
- Runner: `scripts/run_exp73.py` (reuses `experiments/69_proxy_target_proper_score/69b/scripts/common.py` and `experiments/68_*/scripts/metrics.py` unchanged); this file is written by `scripts/render_results_md.py` from `results/`.
- Reproduce: `python scripts/run_exp73.py --live-csv <snapshot.csv> --live-manifest <manifest.json>`, or without the snapshot `python scripts/run_exp73.py --histogram-only --hist-dir results --out <other_dir>` (reproduces every non-pairwise live number from the committed de-identified histograms; pairwise live needs the snapshot). Tests: `python -m pytest experiments/73_*/tests -q`.
- Results: `results/summary.json`, `verdicts.json`, `gate_g0.json`, `pairwise_{N250,N251,N_live}.csv`, `pairwise_completeness_lt8_shared.csv`, `rater_counts.csv`, `loro_const_by_snapshot_and_split.csv`, `width_ratios.csv`, `paired_differences.csv`, `noise_decomposition.csv`, `attestation_sensitivity.csv`, `item_score_histograms_*.csv` (per-item counts of scores 0..5, no rater column), figure `results/fig_exp73_rater_depth_item_disagreement_loro_ci.png`.

![rater depth, per-item disagreement, LORO CIs](results/fig_exp73_rater_depth_item_disagreement_loro_ci.png)

