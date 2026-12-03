# 12-02-2026 — Experiment 79: rater-budget learning curve, tasks K vs ratings per file r

**Bottom line (scoped to the 316 + 195 ratings we have): within `native_main`, the width of the dRPS confidence interval shrinks mainly with the number of tasks, and extra ratings per file barely narrow it.** This is an empirical subsampling of the existing ratings. It cannot show that *new* raters, new files or new rater pools would not help.

Judges: gpt-6-astra via Codex CLI (H4 prompt, primary), gpt-5.4 verbalized via OpenAI chat API (best API arm), gpt-oss-20b verbalized via vLLM (best open-weight extra arm), gemini-4-carbon-high via Antigravity CLI (best frontier arm, `h4_agy_argon`), and a gpt-4.1 ce_map reference whose map is refit by leave-one-task-out inside every draw. Picks are by native LOTO RPS. 200 draws per cell, K up to 25 tasks, r in {1, 2, 3, all} ratings per file; cells report medians over draws.

- **H79a (tasks matter; slope of log width vs log K < -0.3): SUPPORTED for 3 of 5 arms, not for all.** Slope is -0.341 (gpt-6-astra Codex), -0.350 (gemini Antigravity) and -0.309 (gpt-5.4 API). It is -0.191 for gpt-oss-20b and -0.229 for the gpt-4.1 reference. For gpt-6-astra the RPS interval width falls from 0.0665 at 5 tasks to 0.0388 at 25.
- **H79b (raters do not matter; width ratio r=all over r=1 at K=25 is >= 0.85): NOT falsified.** The ratios are 0.954 (gpt-6-astra), 0.965 (gpt-5.4), 0.982 (gpt-oss-20b), 1.029 (gemini) and 0.920 (gpt-4.1 reference). Ratings per file from 1 to all moves the width by at most about 8% for every arm, and the 3 ratings per file (276 ratings) interval is within 4% of the all-ratings one for the three frontier/API arms.
- **H79c (at equal budget, more tasks beats more raters): SUPPORTED in 14 of 15 budget-matched comparisons.** Example for gpt-6-astra: 25 tasks with 1 rating per file (100 ratings) has RPS width 0.0407, against 0.0596 for 8 tasks with all ratings (101 ratings). The one exception is the gpt-4.1 reference at ~100 ratings (0.0114 vs 0.0110, a tie).
- **Effect size, not just width.** gpt-6-astra beats CONST at K=25 with dRPS -0.0359 and the interval excludes 0 in 100% of draws. At 5 tasks it excludes 0 in 89% of draws, so a 5-task study of this judge would often already detect it. gemini-4-carbon-high beats CONST in 100% of K=25 draws but only 59% of K=5 draws. gpt-5.4 (dRPS -0.0153) and gpt-oss-20b (+0.0727) never clear CONST at K=25. The gpt-4.1 reference loses to CONST (+0.0050).
- **Fresh old set (25 tasks, 195 ratings):** the interval excludes 0 in 0 to 4% of K=25 draws for every arm, matching Exp 75, 77 and 78: no judge beats CONST on task-disjoint old tasks.

**What this means for the recommendation** (with the ratings we have): to tighten a proper-score comparison against CONST, add tasks. Adding raters on the same 100 files is not the efficient lever. It leaves the width within 8% from 1 rater to all, and the 65-rating increment ub9sc studied in E83 is consistent with that. Whether a different, larger or more independent rater pool would help is not tested here.

**Comparison with ub9sc's E83** (N=251 vs N=316 increment, 25-task LOTO): E83's `C1` and `C3` (adding raters does not narrow the interval) agree with H79b here. E83's `C2` (exponent below -0.20 for both named configurations) passed for its frontier configuration and not for both, giving its inconclusive verdict. Here the slope is below -0.20 for the gpt-6-astra, gemini and gpt-5.4 arms and above it for gpt-oss-20b, so the task-count exponent also depends on the arm. E83 finds frontier raw judges reach 80% power at about 17 to 24 tasks. My draw fractions are consistent: gpt-6-astra reaches 96% at 10 tasks and 99% at 15, and gemini reaches 83% at 15.

Status: real full run on CPU, $0 spend, 200 draws per cell. Tables are rendered from `results/exp79_learning_curve.json`.

## Full tables (rendered from the JSON)

Picks: {"primary_h4_codex_astra": "h4_codex_astra", "best_api": "api_verbal_gpt_5_4", "best_open_weight_extra": "ow_verbal_gpt_oss_20b", "best_frontier": "h4_agy_argon"}. Draws per cell 200, inner bootstrap 400. Cells report medians over draws.

### native_main, primary_h4_codex_astra
| cell | ratings | judge RPS | dRPS | CI width RPS | width CE | width TVD | frac draws hi<0 |
|---|---|---|---|---|---|---|---|
| K5_r1 | 20 | 0.0362 | -0.0479 | 0.0668 | 0.811 | 0.220 | 0.81 |
| K5_r2 | 40 | 0.0374 | -0.0488 | 0.0612 | 0.640 | 0.215 | 0.88 |
| K5_r3 | 55 | 0.0369 | -0.0418 | 0.0627 | 0.539 | 0.194 | 0.86 |
| K5_rall | 63 | 0.0391 | -0.0436 | 0.0665 | 0.535 | 0.219 | 0.89 |
| K8_r1 | 32 | 0.0369 | -0.0358 | 0.0570 | 0.630 | 0.174 | 0.85 |
| K8_r2 | 64 | 0.0377 | -0.0385 | 0.0542 | 0.505 | 0.173 | 0.91 |
| K8_r3 | 89 | 0.0380 | -0.0384 | 0.0571 | 0.494 | 0.185 | 0.91 |
| K8_rall | 101 | 0.0382 | -0.0404 | 0.0596 | 0.515 | 0.185 | 0.89 |
| K10_r1 | 40 | 0.0367 | -0.0388 | 0.0582 | 0.604 | 0.169 | 0.95 |
| K10_r2 | 80 | 0.0381 | -0.0371 | 0.0519 | 0.474 | 0.159 | 0.95 |
| K10_r3 | 110 | 0.0384 | -0.0382 | 0.0553 | 0.492 | 0.171 | 0.94 |
| K10_rall | 126 | 0.0383 | -0.0398 | 0.0578 | 0.491 | 0.169 | 0.96 |
| K12_r1 | 48 | 0.0387 | -0.0388 | 0.0564 | 0.587 | 0.158 | 0.93 |
| K12_r2 | 96 | 0.0378 | -0.0383 | 0.0534 | 0.483 | 0.153 | 0.97 |
| K12_r3 | 133 | 0.0378 | -0.0390 | 0.0531 | 0.435 | 0.157 | 0.99 |
| K12_rall | 152 | 0.0380 | -0.0357 | 0.0537 | 0.433 | 0.156 | 0.99 |
| K15_r1 | 60 | 0.0385 | -0.0377 | 0.0523 | 0.548 | 0.149 | 0.98 |
| K15_r2 | 120 | 0.0384 | -0.0374 | 0.0471 | 0.416 | 0.132 | 1.00 |
| K15_r3 | 165 | 0.0376 | -0.0386 | 0.0478 | 0.397 | 0.140 | 0.99 |
| K15_rall | 191 | 0.0372 | -0.0371 | 0.0492 | 0.419 | 0.140 | 0.99 |
| K16_r1 | 64 | 0.0369 | -0.0389 | 0.0516 | 0.529 | 0.143 | 0.99 |
| K16_r2 | 128 | 0.0379 | -0.0378 | 0.0474 | 0.406 | 0.128 | 0.99 |
| K16_r3 | 177 | 0.0392 | -0.0379 | 0.0458 | 0.387 | 0.135 | 1.00 |
| K16_rall | 202 | 0.0380 | -0.0370 | 0.0468 | 0.389 | 0.135 | 0.99 |
| K20_r1 | 80 | 0.0378 | -0.0379 | 0.0471 | 0.450 | 0.127 | 1.00 |
| K20_r2 | 160 | 0.0389 | -0.0377 | 0.0431 | 0.369 | 0.115 | 1.00 |
| K20_r3 | 221 | 0.0381 | -0.0367 | 0.0417 | 0.347 | 0.120 | 1.00 |
| K20_rall | 253 | 0.0382 | -0.0364 | 0.0423 | 0.348 | 0.121 | 1.00 |
| K21_r1 | 84 | 0.0380 | -0.0365 | 0.0444 | 0.438 | 0.123 | 1.00 |
| K21_r2 | 168 | 0.0380 | -0.0369 | 0.0418 | 0.357 | 0.111 | 1.00 |
| K21_r3 | 232 | 0.0386 | -0.0361 | 0.0409 | 0.336 | 0.116 | 1.00 |
| K21_rall | 264 | 0.0385 | -0.0369 | 0.0415 | 0.334 | 0.117 | 1.00 |
| K22_r1 | 88 | 0.0373 | -0.0365 | 0.0444 | 0.452 | 0.120 | 1.00 |
| K22_r2 | 176 | 0.0388 | -0.0359 | 0.0403 | 0.342 | 0.109 | 1.00 |
| K22_r3 | 243 | 0.0382 | -0.0372 | 0.0400 | 0.323 | 0.113 | 1.00 |
| K22_rall | 279 | 0.0379 | -0.0365 | 0.0409 | 0.329 | 0.114 | 1.00 |
| K25_r1 | 100 | 0.0392 | -0.0349 | 0.0407 | 0.409 | 0.115 | 1.00 |
| K25_r2 | 200 | 0.0383 | -0.0360 | 0.0389 | 0.323 | 0.101 | 1.00 |
| K25_r3 | 276 | 0.0382 | -0.0359 | 0.0374 | 0.299 | 0.105 | 1.00 |
| K25_rall | 316 | 0.0381 | -0.0359 | 0.0388 | 0.300 | 0.105 | 1.00 |

### native_main, best_api
| cell | ratings | judge RPS | dRPS | CI width RPS | width CE | width TVD | frac draws hi<0 |
|---|---|---|---|---|---|---|---|
| K5_r1 | 20 | 0.0575 | -0.0250 | 0.0802 | 0.883 | 0.203 | 0.30 |
| K5_r2 | 40 | 0.0601 | -0.0275 | 0.0879 | 0.838 | 0.240 | 0.32 |
| K5_r3 | 55 | 0.0588 | -0.0172 | 0.0864 | 0.836 | 0.244 | 0.24 |
| K5_rall | 63 | 0.0616 | -0.0205 | 0.0867 | 0.807 | 0.242 | 0.28 |
| K8_r1 | 32 | 0.0578 | -0.0217 | 0.0783 | 0.776 | 0.195 | 0.23 |
| K8_r2 | 64 | 0.0574 | -0.0194 | 0.0818 | 0.760 | 0.214 | 0.17 |
| K8_r3 | 89 | 0.0587 | -0.0229 | 0.0847 | 0.736 | 0.230 | 0.23 |
| K8_rall | 101 | 0.0584 | -0.0216 | 0.0855 | 0.758 | 0.231 | 0.17 |
| K10_r1 | 40 | 0.0589 | -0.0200 | 0.0797 | 0.773 | 0.185 | 0.21 |
| K10_r2 | 80 | 0.0577 | -0.0178 | 0.0753 | 0.693 | 0.198 | 0.17 |
| K10_r3 | 111 | 0.0564 | -0.0180 | 0.0751 | 0.669 | 0.212 | 0.14 |
| K10_rall | 127 | 0.0587 | -0.0165 | 0.0795 | 0.697 | 0.215 | 0.14 |
| K12_r1 | 48 | 0.0584 | -0.0162 | 0.0701 | 0.668 | 0.163 | 0.18 |
| K12_r2 | 96 | 0.0591 | -0.0185 | 0.0715 | 0.625 | 0.186 | 0.15 |
| K12_r3 | 133 | 0.0589 | -0.0188 | 0.0714 | 0.632 | 0.197 | 0.13 |
| K12_rall | 152 | 0.0584 | -0.0165 | 0.0722 | 0.635 | 0.200 | 0.14 |
| K15_r1 | 60 | 0.0586 | -0.0184 | 0.0666 | 0.617 | 0.155 | 0.19 |
| K15_r2 | 120 | 0.0592 | -0.0181 | 0.0667 | 0.566 | 0.174 | 0.15 |
| K15_r3 | 166 | 0.0585 | -0.0177 | 0.0668 | 0.571 | 0.182 | 0.10 |
| K15_rall | 190 | 0.0592 | -0.0153 | 0.0668 | 0.569 | 0.184 | 0.14 |
| K16_r1 | 64 | 0.0591 | -0.0149 | 0.0655 | 0.612 | 0.153 | 0.14 |
| K16_r2 | 128 | 0.0586 | -0.0176 | 0.0648 | 0.551 | 0.167 | 0.09 |
| K16_r3 | 177 | 0.0590 | -0.0166 | 0.0634 | 0.546 | 0.176 | 0.10 |
| K16_rall | 204 | 0.0587 | -0.0156 | 0.0661 | 0.558 | 0.179 | 0.07 |
| K20_r1 | 80 | 0.0591 | -0.0148 | 0.0606 | 0.546 | 0.140 | 0.07 |
| K20_r2 | 160 | 0.0588 | -0.0156 | 0.0582 | 0.495 | 0.150 | 0.07 |
| K20_r3 | 221 | 0.0587 | -0.0171 | 0.0578 | 0.485 | 0.157 | 0.07 |
| K20_rall | 253 | 0.0591 | -0.0175 | 0.0591 | 0.485 | 0.161 | 0.04 |
| K21_r1 | 84 | 0.0587 | -0.0173 | 0.0579 | 0.523 | 0.138 | 0.12 |
| K21_r2 | 168 | 0.0589 | -0.0156 | 0.0565 | 0.484 | 0.150 | 0.05 |
| K21_r3 | 232 | 0.0592 | -0.0165 | 0.0563 | 0.476 | 0.155 | 0.03 |
| K21_rall | 266 | 0.0593 | -0.0152 | 0.0576 | 0.484 | 0.158 | 0.03 |
| K22_r1 | 88 | 0.0585 | -0.0152 | 0.0576 | 0.508 | 0.135 | 0.10 |
| K22_r2 | 176 | 0.0589 | -0.0152 | 0.0564 | 0.475 | 0.145 | 0.03 |
| K22_r3 | 243 | 0.0591 | -0.0161 | 0.0554 | 0.467 | 0.153 | 0.04 |
| K22_rall | 278 | 0.0587 | -0.0167 | 0.0561 | 0.474 | 0.156 | 0.01 |
| K25_r1 | 100 | 0.0587 | -0.0150 | 0.0549 | 0.481 | 0.128 | 0.04 |
| K25_r2 | 200 | 0.0589 | -0.0149 | 0.0532 | 0.441 | 0.135 | 0.00 |
| K25_r3 | 276 | 0.0588 | -0.0153 | 0.0523 | 0.434 | 0.144 | 0.00 |
| K25_rall | 316 | 0.0588 | -0.0153 | 0.0529 | 0.442 | 0.146 | 0.00 |

### native_main, best_open_weight_extra
| cell | ratings | judge RPS | dRPS | CI width RPS | width CE | width TVD | frac draws hi<0 |
|---|---|---|---|---|---|---|---|
| K5_r1 | 20 | 0.1354 | 0.0586 | 0.1702 | 4.358 | 0.378 | 0.04 |
| K5_r2 | 40 | 0.1387 | 0.0572 | 0.1703 | 2.803 | 0.392 | 0.01 |
| K5_r3 | 55 | 0.1452 | 0.0633 | 0.1912 | 3.724 | 0.413 | 0.01 |
| K5_rall | 64 | 0.1383 | 0.0584 | 0.1751 | 3.957 | 0.413 | 0.01 |
| K8_r1 | 32 | 0.1415 | 0.0616 | 0.1719 | 3.456 | 0.325 | 0.00 |
| K8_r2 | 64 | 0.1420 | 0.0637 | 0.1735 | 3.374 | 0.346 | 0.00 |
| K8_r3 | 89 | 0.1396 | 0.0660 | 0.1808 | 3.512 | 0.358 | 0.00 |
| K8_rall | 101 | 0.1422 | 0.0666 | 0.1705 | 3.476 | 0.349 | 0.00 |
| K10_r1 | 40 | 0.1456 | 0.0693 | 0.1658 | 3.331 | 0.305 | 0.00 |
| K10_r2 | 80 | 0.1416 | 0.0683 | 0.1538 | 3.117 | 0.313 | 0.00 |
| K10_r3 | 110 | 0.1539 | 0.0730 | 0.1931 | 3.201 | 0.329 | 0.00 |
| K10_rall | 127 | 0.1454 | 0.0672 | 0.1605 | 3.041 | 0.320 | 0.00 |
| K12_r1 | 48 | 0.1493 | 0.0752 | 0.1832 | 3.253 | 0.294 | 0.00 |
| K12_r2 | 96 | 0.1410 | 0.0638 | 0.1451 | 2.826 | 0.289 | 0.00 |
| K12_r3 | 133 | 0.1485 | 0.0714 | 0.1833 | 2.814 | 0.300 | 0.00 |
| K12_rall | 152 | 0.1410 | 0.0630 | 0.1419 | 2.764 | 0.297 | 0.00 |
| K15_r1 | 60 | 0.1505 | 0.0688 | 0.1647 | 2.865 | 0.257 | 0.00 |
| K15_r2 | 120 | 0.1499 | 0.0758 | 0.1684 | 2.734 | 0.264 | 0.00 |
| K15_r3 | 165 | 0.1489 | 0.0732 | 0.1672 | 2.604 | 0.266 | 0.00 |
| K15_rall | 190 | 0.1509 | 0.0730 | 0.1713 | 2.634 | 0.276 | 0.00 |
| K16_r1 | 64 | 0.1476 | 0.0693 | 0.1594 | 2.715 | 0.254 | 0.00 |
| K16_r2 | 128 | 0.1495 | 0.0747 | 0.1606 | 2.674 | 0.256 | 0.00 |
| K16_r3 | 177 | 0.1495 | 0.0737 | 0.1570 | 2.492 | 0.260 | 0.00 |
| K16_rall | 202 | 0.1464 | 0.0737 | 0.1621 | 2.415 | 0.263 | 0.00 |
| K20_r1 | 80 | 0.1483 | 0.0732 | 0.1427 | 2.444 | 0.227 | 0.00 |
| K20_r2 | 160 | 0.1497 | 0.0749 | 0.1416 | 2.357 | 0.236 | 0.00 |
| K20_r3 | 221 | 0.1499 | 0.0760 | 0.1417 | 2.317 | 0.240 | 0.00 |
| K20_rall | 252 | 0.1483 | 0.0723 | 0.1394 | 2.256 | 0.237 | 0.00 |
| K21_r1 | 84 | 0.1493 | 0.0722 | 0.1380 | 2.377 | 0.225 | 0.00 |
| K21_r2 | 168 | 0.1496 | 0.0753 | 0.1370 | 2.259 | 0.227 | 0.00 |
| K21_r3 | 231 | 0.1490 | 0.0751 | 0.1362 | 2.222 | 0.231 | 0.00 |
| K21_rall | 265 | 0.1486 | 0.0740 | 0.1381 | 2.240 | 0.236 | 0.00 |
| K22_r1 | 88 | 0.1473 | 0.0718 | 0.1355 | 2.315 | 0.221 | 0.00 |
| K22_r2 | 176 | 0.1489 | 0.0747 | 0.1325 | 2.228 | 0.222 | 0.00 |
| K22_r3 | 243 | 0.1489 | 0.0761 | 0.1322 | 2.150 | 0.227 | 0.00 |
| K22_rall | 278 | 0.1496 | 0.0750 | 0.1320 | 2.180 | 0.230 | 0.00 |
| K25_r1 | 100 | 0.1468 | 0.0733 | 0.1253 | 2.180 | 0.209 | 0.00 |
| K25_r2 | 200 | 0.1470 | 0.0727 | 0.1229 | 2.048 | 0.208 | 0.00 |
| K25_r3 | 276 | 0.1467 | 0.0725 | 0.1213 | 1.994 | 0.213 | 0.00 |
| K25_rall | 316 | 0.1468 | 0.0727 | 0.1230 | 2.004 | 0.217 | 0.00 |

### native_main, best_frontier
| cell | ratings | judge RPS | dRPS | CI width RPS | width CE | width TVD | frac draws hi<0 |
|---|---|---|---|---|---|---|---|
| K5_r1 | 20 | 0.0363 | -0.0434 | 0.0673 | 0.694 | 0.199 | 0.71 |
| K5_r2 | 40 | 0.0378 | -0.0402 | 0.0744 | 0.701 | 0.221 | 0.55 |
| K5_r3 | 55 | 0.0375 | -0.0455 | 0.0801 | 0.747 | 0.239 | 0.64 |
| K5_rall | 64 | 0.0357 | -0.0410 | 0.0825 | 0.744 | 0.235 | 0.59 |
| K8_r1 | 32 | 0.0378 | -0.0415 | 0.0677 | 0.646 | 0.172 | 0.71 |
| K8_r2 | 64 | 0.0388 | -0.0412 | 0.0756 | 0.664 | 0.197 | 0.69 |
| K8_r3 | 89 | 0.0373 | -0.0402 | 0.0707 | 0.636 | 0.203 | 0.61 |
| K8_rall | 102 | 0.0375 | -0.0400 | 0.0751 | 0.662 | 0.216 | 0.60 |
| K10_r1 | 40 | 0.0371 | -0.0425 | 0.0668 | 0.584 | 0.154 | 0.78 |
| K10_r2 | 80 | 0.0382 | -0.0382 | 0.0667 | 0.549 | 0.176 | 0.70 |
| K10_r3 | 111 | 0.0379 | -0.0370 | 0.0681 | 0.594 | 0.197 | 0.70 |
| K10_rall | 126 | 0.0369 | -0.0387 | 0.0685 | 0.611 | 0.195 | 0.67 |
| K12_r1 | 48 | 0.0386 | -0.0391 | 0.0601 | 0.537 | 0.145 | 0.81 |
| K12_r2 | 96 | 0.0383 | -0.0388 | 0.0628 | 0.525 | 0.160 | 0.78 |
| K12_r3 | 132 | 0.0381 | -0.0382 | 0.0620 | 0.526 | 0.180 | 0.71 |
| K12_rall | 152 | 0.0369 | -0.0378 | 0.0649 | 0.542 | 0.178 | 0.73 |
| K15_r1 | 60 | 0.0373 | -0.0384 | 0.0560 | 0.494 | 0.133 | 0.87 |
| K15_r2 | 120 | 0.0381 | -0.0380 | 0.0589 | 0.482 | 0.146 | 0.86 |
| K15_r3 | 166 | 0.0387 | -0.0391 | 0.0567 | 0.470 | 0.161 | 0.85 |
| K15_rall | 191 | 0.0374 | -0.0361 | 0.0585 | 0.488 | 0.162 | 0.83 |
| K16_r1 | 64 | 0.0374 | -0.0374 | 0.0546 | 0.477 | 0.127 | 0.88 |
| K16_r2 | 128 | 0.0376 | -0.0382 | 0.0557 | 0.465 | 0.143 | 0.92 |
| K16_r3 | 176 | 0.0387 | -0.0376 | 0.0569 | 0.458 | 0.157 | 0.93 |
| K16_rall | 202 | 0.0390 | -0.0382 | 0.0580 | 0.456 | 0.157 | 0.90 |
| K20_r1 | 80 | 0.0382 | -0.0371 | 0.0511 | 0.426 | 0.118 | 0.97 |
| K20_r2 | 160 | 0.0380 | -0.0371 | 0.0507 | 0.419 | 0.129 | 0.97 |
| K20_r3 | 221 | 0.0385 | -0.0376 | 0.0513 | 0.408 | 0.141 | 0.97 |
| K20_rall | 253 | 0.0378 | -0.0387 | 0.0517 | 0.414 | 0.142 | 0.98 |
| K21_r1 | 84 | 0.0381 | -0.0370 | 0.0488 | 0.414 | 0.114 | 0.99 |
| K21_r2 | 168 | 0.0381 | -0.0365 | 0.0491 | 0.407 | 0.125 | 0.98 |
| K21_r3 | 232 | 0.0382 | -0.0367 | 0.0496 | 0.399 | 0.137 | 1.00 |
| K21_rall | 266 | 0.0379 | -0.0372 | 0.0509 | 0.406 | 0.140 | 0.97 |
| K22_r1 | 88 | 0.0372 | -0.0371 | 0.0482 | 0.402 | 0.112 | 0.98 |
| K22_r2 | 176 | 0.0377 | -0.0369 | 0.0488 | 0.398 | 0.122 | 0.99 |
| K22_r3 | 243 | 0.0380 | -0.0366 | 0.0491 | 0.388 | 0.135 | 1.00 |
| K22_rall | 279 | 0.0379 | -0.0362 | 0.0501 | 0.402 | 0.137 | 1.00 |
| K25_r1 | 100 | 0.0380 | -0.0365 | 0.0458 | 0.381 | 0.106 | 1.00 |
| K25_r2 | 200 | 0.0379 | -0.0362 | 0.0464 | 0.372 | 0.115 | 1.00 |
| K25_r3 | 276 | 0.0378 | -0.0362 | 0.0462 | 0.366 | 0.127 | 1.00 |
| K25_rall | 316 | 0.0379 | -0.0362 | 0.0471 | 0.374 | 0.129 | 1.00 |

### native_main, ref_api_gpt_4_1_ce_map_refit_in_draw_loto
| cell | ratings | judge RPS | dRPS | CI width RPS | width CE | width TVD | frac draws hi<0 |
|---|---|---|---|---|---|---|---|
| K5_r1 | 20 | 0.0878 | 0.0009 | 0.0419 | 1.090 | 0.120 | 0.07 |
| K5_r2 | 40 | 0.0825 | 0.0019 | 0.0209 | 0.562 | 0.094 | 0.04 |
| K5_r3 | 55 | 0.0793 | 0.0017 | 0.0197 | 0.500 | 0.101 | 0.10 |
| K5_rall | 64 | 0.0773 | 0.0013 | 0.0181 | 0.507 | 0.097 | 0.07 |
| K8_r1 | 32 | 0.0782 | 0.0009 | 0.0203 | 0.494 | 0.082 | 0.03 |
| K8_r2 | 64 | 0.0825 | 0.0017 | 0.0172 | 0.371 | 0.081 | 0.01 |
| K8_r3 | 89 | 0.0807 | 0.0026 | 0.0169 | 0.323 | 0.087 | 0.01 |
| K8_rall | 100 | 0.0795 | 0.0020 | 0.0110 | 0.275 | 0.077 | 0.01 |
| K10_r1 | 40 | 0.0806 | 0.0022 | 0.0188 | 0.414 | 0.065 | 0.01 |
| K10_r2 | 80 | 0.0821 | 0.0017 | 0.0133 | 0.262 | 0.067 | 0.01 |
| K10_r3 | 110 | 0.0767 | 0.0018 | 0.0110 | 0.227 | 0.074 | 0.01 |
| K10_rall | 126 | 0.0780 | 0.0016 | 0.0104 | 0.206 | 0.074 | 0.01 |
| K12_r1 | 48 | 0.0794 | 0.0009 | 0.0158 | 0.303 | 0.060 | 0.01 |
| K12_r2 | 96 | 0.0794 | 0.0031 | 0.0168 | 0.248 | 0.056 | 0.00 |
| K12_r3 | 132 | 0.0815 | 0.0022 | 0.0147 | 0.200 | 0.064 | 0.00 |
| K12_rall | 152 | 0.0781 | 0.0019 | 0.0100 | 0.177 | 0.061 | 0.00 |
| K15_r1 | 60 | 0.0811 | 0.0043 | 0.0160 | 0.256 | 0.045 | 0.00 |
| K15_r2 | 120 | 0.0815 | 0.0063 | 0.0165 | 0.222 | 0.048 | 0.00 |
| K15_r3 | 166 | 0.0801 | 0.0060 | 0.0150 | 0.181 | 0.051 | 0.00 |
| K15_rall | 190 | 0.0800 | 0.0053 | 0.0144 | 0.164 | 0.053 | 0.00 |
| K16_r1 | 64 | 0.0830 | 0.0048 | 0.0164 | 0.231 | 0.049 | 0.01 |
| K16_r2 | 128 | 0.0807 | 0.0062 | 0.0157 | 0.218 | 0.041 | 0.00 |
| K16_r3 | 176 | 0.0801 | 0.0063 | 0.0148 | 0.181 | 0.052 | 0.00 |
| K16_rall | 203 | 0.0812 | 0.0065 | 0.0157 | 0.170 | 0.053 | 0.00 |
| K20_r1 | 80 | 0.0806 | 0.0044 | 0.0135 | 0.197 | 0.034 | 0.01 |
| K20_r2 | 160 | 0.0803 | 0.0049 | 0.0120 | 0.166 | 0.034 | 0.00 |
| K20_r3 | 221 | 0.0820 | 0.0054 | 0.0129 | 0.156 | 0.038 | 0.00 |
| K20_rall | 252 | 0.0806 | 0.0062 | 0.0135 | 0.142 | 0.046 | 0.00 |
| K21_r1 | 84 | 0.0808 | 0.0048 | 0.0132 | 0.175 | 0.032 | 0.00 |
| K21_r2 | 168 | 0.0809 | 0.0048 | 0.0120 | 0.164 | 0.031 | 0.00 |
| K21_r3 | 232 | 0.0811 | 0.0053 | 0.0122 | 0.151 | 0.038 | 0.00 |
| K21_rall | 266 | 0.0803 | 0.0060 | 0.0130 | 0.139 | 0.045 | 0.00 |
| K22_r1 | 88 | 0.0793 | 0.0044 | 0.0124 | 0.197 | 0.029 | 0.00 |
| K22_r2 | 176 | 0.0797 | 0.0045 | 0.0113 | 0.152 | 0.029 | 0.00 |
| K22_r3 | 243 | 0.0803 | 0.0050 | 0.0117 | 0.143 | 0.035 | 0.00 |
| K22_rall | 278 | 0.0806 | 0.0057 | 0.0122 | 0.131 | 0.043 | 0.00 |
| K25_r1 | 100 | 0.0784 | 0.0041 | 0.0114 | 0.165 | 0.026 | 0.00 |
| K25_r2 | 200 | 0.0786 | 0.0041 | 0.0103 | 0.142 | 0.024 | 0.00 |
| K25_r3 | 276 | 0.0784 | 0.0042 | 0.0101 | 0.128 | 0.028 | 0.00 |
| K25_rall | 316 | 0.0790 | 0.0050 | 0.0105 | 0.117 | 0.037 | 0.00 |

### old (fresh), primary_h4_codex_astra
| cell | ratings | judge RPS | dRPS | CI width RPS | width CE | width TVD | frac draws hi<0 |
|---|---|---|---|---|---|---|---|
| K5_rall | 39 | 0.1832 | -0.0077 | 0.2382 | 2.353 | 0.428 | 0.09 |
| K8_rall | 63 | 0.1746 | -0.0145 | 0.2124 | 2.043 | 0.385 | 0.05 |
| K10_rall | 78 | 0.1788 | -0.0039 | 0.1962 | 1.845 | 0.361 | 0.03 |
| K12_rall | 93 | 0.1842 | 0.0038 | 0.1880 | 1.735 | 0.341 | 0.00 |
| K15_rall | 117 | 0.1867 | -0.0007 | 0.1660 | 1.520 | 0.305 | 0.01 |
| K16_rall | 126 | 0.1852 | -0.0030 | 0.1583 | 1.459 | 0.292 | 0.01 |
| K20_rall | 156 | 0.1868 | 0.0020 | 0.1415 | 1.305 | 0.268 | 0.00 |
| K21_rall | 165 | 0.1863 | 0.0024 | 0.1411 | 1.278 | 0.262 | 0.00 |
| K22_rall | 171 | 0.1875 | 0.0033 | 0.1371 | 1.247 | 0.255 | 0.00 |
| K25_rall | 195 | 0.1848 | 0.0023 | 0.1281 | 1.161 | 0.240 | 0.00 |

### old (fresh), best_api
| cell | ratings | judge RPS | dRPS | CI width RPS | width CE | width TVD | frac draws hi<0 |
|---|---|---|---|---|---|---|---|
| K5_rall | 39 | 0.1487 | -0.0414 | 0.2196 | 1.929 | 0.409 | 0.17 |
| K8_rall | 63 | 0.1477 | -0.0428 | 0.1937 | 1.842 | 0.344 | 0.15 |
| K10_rall | 78 | 0.1509 | -0.0368 | 0.1660 | 1.575 | 0.304 | 0.14 |
| K12_rall | 93 | 0.1526 | -0.0375 | 0.1557 | 1.818 | 0.284 | 0.13 |
| K15_rall | 117 | 0.1526 | -0.0325 | 0.1422 | 1.898 | 0.265 | 0.06 |
| K16_rall | 123 | 0.1541 | -0.0315 | 0.1360 | 1.831 | 0.249 | 0.08 |
| K20_rall | 156 | 0.1537 | -0.0320 | 0.1225 | 1.590 | 0.227 | 0.05 |
| K21_rall | 165 | 0.1534 | -0.0300 | 0.1182 | 1.541 | 0.223 | 0.03 |
| K22_rall | 171 | 0.1533 | -0.0305 | 0.1167 | 1.488 | 0.217 | 0.00 |
| K25_rall | 195 | 0.1525 | -0.0299 | 0.1093 | 1.363 | 0.203 | 0.00 |

### old (fresh), best_open_weight_extra
| cell | ratings | judge RPS | dRPS | CI width RPS | width CE | width TVD | frac draws hi<0 |
|---|---|---|---|---|---|---|---|
| K5_rall | 39 | 0.1758 | -0.0254 | 0.2726 | 6.079 | 0.401 | 0.10 |
| K8_rall | 63 | 0.1838 | -0.0077 | 0.2226 | 7.079 | 0.337 | 0.05 |
| K10_rall | 78 | 0.1812 | -0.0075 | 0.2019 | 6.138 | 0.305 | 0.04 |
| K12_rall | 93 | 0.1874 | -0.0005 | 0.1918 | 5.744 | 0.284 | 0.01 |
| K15_rall | 117 | 0.1804 | -0.0046 | 0.1698 | 4.838 | 0.265 | 0.00 |
| K16_rall | 126 | 0.1795 | -0.0076 | 0.1692 | 4.756 | 0.257 | 0.01 |
| K20_rall | 156 | 0.1829 | -0.0001 | 0.1502 | 4.555 | 0.232 | 0.00 |
| K21_rall | 162 | 0.1828 | -0.0014 | 0.1449 | 4.408 | 0.227 | 0.00 |
| K22_rall | 171 | 0.1815 | -0.0031 | 0.1433 | 4.269 | 0.219 | 0.00 |
| K25_rall | 195 | 0.1818 | -0.0007 | 0.1335 | 3.949 | 0.207 | 0.00 |

### old (fresh), best_frontier
| cell | ratings | judge RPS | dRPS | CI width RPS | width CE | width TVD | frac draws hi<0 |
|---|---|---|---|---|---|---|---|
| K5_rall | 39 | 0.1307 | -0.0761 | 0.2123 | 1.781 | 0.399 | 0.33 |
| K8_rall | 63 | 0.1323 | -0.0551 | 0.1876 | 1.504 | 0.335 | 0.25 |
| K10_rall | 78 | 0.1282 | -0.0611 | 0.1728 | 1.342 | 0.310 | 0.28 |
| K12_rall | 93 | 0.1301 | -0.0556 | 0.1533 | 1.187 | 0.288 | 0.24 |
| K15_rall | 117 | 0.1341 | -0.0488 | 0.1426 | 1.088 | 0.265 | 0.24 |
| K16_rall | 126 | 0.1308 | -0.0535 | 0.1375 | 1.059 | 0.255 | 0.23 |
| K20_rall | 156 | 0.1323 | -0.0497 | 0.1235 | 0.945 | 0.233 | 0.25 |
| K21_rall | 165 | 0.1340 | -0.0511 | 0.1211 | 0.915 | 0.227 | 0.24 |
| K22_rall | 171 | 0.1323 | -0.0502 | 0.1187 | 0.895 | 0.222 | 0.24 |
| K25_rall | 195 | 0.1329 | -0.0496 | 0.1117 | 0.837 | 0.209 | 0.04 |

### Summary: slope and rater ratio
| judge | slope log width vs log K (r=all; PREREG K 5,10,15,20,25) | width ratio K25 all/r1 |
|---|---|---|
| primary_h4_codex_astra | -0.341 | 0.954 |
| best_api | -0.309 | 0.965 |
| best_open_weight_extra | -0.191 | 0.982 |
| best_frontier | -0.350 | 1.029 |
| ref_api_gpt_4_1_ce_map_refit_in_draw_loto | -0.229 | 0.920 |

### Summary: budget-matched allocations (25 tasks x r ratings per file vs fewer tasks with all ratings; closest rating count)
| judge | comparison | more-tasks ratings | width RPS / CE / TVD | more-raters ratings | width RPS / CE / TVD | more tasks narrower (RPS) |
|---|---|---|---|---|---|---|
| primary_h4_codex_astra | K25_r1_vs_K8_rall | 100 | 0.0407 / 0.409 / 0.115 | 101 | 0.0596 / 0.515 / 0.185 | True |
| primary_h4_codex_astra | K25_r2_vs_K16_rall | 200 | 0.0389 / 0.323 / 0.101 | 202 | 0.0468 / 0.389 / 0.135 | True |
| primary_h4_codex_astra | K25_r3_vs_K22_rall | 276 | 0.0374 / 0.299 / 0.105 | 279 | 0.0409 / 0.329 / 0.114 | True |
| best_api | K25_r1_vs_K8_rall | 100 | 0.0549 / 0.481 / 0.128 | 101 | 0.0855 / 0.758 / 0.231 | True |
| best_api | K25_r2_vs_K16_rall | 200 | 0.0532 / 0.441 / 0.135 | 204 | 0.0661 / 0.558 / 0.179 | True |
| best_api | K25_r3_vs_K22_rall | 276 | 0.0523 / 0.434 / 0.144 | 278 | 0.0561 / 0.474 / 0.156 | True |
| best_open_weight_extra | K25_r1_vs_K8_rall | 100 | 0.1253 / 2.180 / 0.209 | 101 | 0.1705 / 3.476 / 0.349 | True |
| best_open_weight_extra | K25_r2_vs_K16_rall | 200 | 0.1229 / 2.048 / 0.208 | 202 | 0.1621 / 2.415 / 0.263 | True |
| best_open_weight_extra | K25_r3_vs_K22_rall | 276 | 0.1213 / 1.994 / 0.213 | 278 | 0.1320 / 2.180 / 0.230 | True |
| best_frontier | K25_r1_vs_K8_rall | 100 | 0.0458 / 0.381 / 0.106 | 102 | 0.0751 / 0.662 / 0.216 | True |
| best_frontier | K25_r2_vs_K16_rall | 200 | 0.0464 / 0.372 / 0.115 | 202 | 0.0580 / 0.456 / 0.157 | True |
| best_frontier | K25_r3_vs_K22_rall | 276 | 0.0462 / 0.366 / 0.127 | 279 | 0.0501 / 0.402 / 0.137 | True |
| ref_api_gpt_4_1_ce_map_refit_in_draw_loto | K25_r1_vs_K8_rall | 100 | 0.0114 / 0.165 / 0.026 | 100 | 0.0110 / 0.275 / 0.077 | False |
| ref_api_gpt_4_1_ce_map_refit_in_draw_loto | K25_r2_vs_K16_rall | 200 | 0.0103 / 0.142 / 0.024 | 203 | 0.0157 / 0.170 / 0.053 | True |
| ref_api_gpt_4_1_ce_map_refit_in_draw_loto | K25_r3_vs_K22_rall | 276 | 0.0101 / 0.128 / 0.028 | 278 | 0.0122 / 0.131 / 0.043 | True |

## Caveats and deviations
- Only existing ratings are subsampled. Files stay fixed (100 on `native_main`) and the rater pool is the live VB-team pool, so "more raters" here means more ratings of the same files by the same pool.
- Draws within a cell are overlapping subsamples of the same 25 tasks, so the draw fractions are not independent replications. At K=25 and r=all every draw is the identical dataset.
- The K grid adds 8, 12, 16, 21 and 22 to the registered {5, 10, 15, 20, 25} for budget matching. The register's budget totals {100, 150, 200, 250, 316} are matched only to the closest rating count.
- QA fixes (consensus of Codex CLI gpt-6-astra xhigh and Antigravity gemini-4-carbon-high, reviews in `qa/`):
  - 200 draws in every cell, including K=25, where the v1 run had one;
  - the gpt-4.1 reference ce_map is refit inside each draw, because the v1 map was fitted on all tasks and leaked.
- Seeding: one stream per (arm, set, K, r, chunk of 20 draws) with seed 79 as the first element, so the numbers differ from v1 in the last digits. Medians are taken after merging chunks.
- The first mercury2 launch was killed and rerun with `OMP_NUM_THREADS=1`: BLAS thread oversubscription drove the load average to about 480. The smoke test and the full run in `logs/run.log` are the single-thread runs.
- Reproduce: from `scripts/`, `python3 exp79.py ../results` (`EXP79_PROCS` sets the process count; use `OMP_NUM_THREADS=1`).
