# 12-03-2026 — Exp 88 checkpoint
Date: 12-03-2026. As of 2026-12-03T09:24:41.454885-08:00.

## Current state
Personal-codex, skampere1, alone. PREREG pushed 8abdbe0f; latest analysis/report implementation pushed 6405de0d. No human outcomes scored. No final freeze.json or results.md exists. Hard stop 14:50:42 PST; all inference cutoff 14:10:42.

Astra and Sol each complete: 875 valid fresh samples, 175 complete-five files, all 25 tasks in both pools. All paid calls and probes settled at $24.783411/$25. No further paid calls planned. Their immutable completion SHA snapshot is results/completed_arms_sha256.json.

Opus: 453 valid samples, 90 complete-five files, nine failed samples. Needs 422 more valid samples. Personal and two other existing Claude credentials hit the Dec 7 weekly limit. Carbon included lane failed repeatedly; uncached API input-only estimate $36.80446 exceeded cap, so fixed preregistered fallback Sol occupies the third model slot. Carbon partial responses retained, not scored as a fourth arm.

## Remaining live job
Recovery scheduler PID 3770749, scripts/resume88.py, logs/resume_scheduler.log. Astra first pass and three-worker retry both finished; Sol full batch and one-worker tail both finished. Scheduler is waiting for Opus availability probes at 12:42, 13:05, 13:30, 14:00: Stanford Claude first, same-model Antigravity also after 13:00. It launches five workers only after an OK response; continues the bounded schedule if incomplete, preserving four-attempt ceiling. Check useful output in logs/opus_after_reset.log. Do not create a second cache writer.

## Next steps
[10/10] Monitor scheduled recovery. Do not score while forecasts are mutable. If an eligible route fails, inspect receipts and recover within deadline/budget without changing scientific pins. No subagents or messages.
[10/10] After writers stop, rerun scripts/audit_forecasts88.py, verify completed-arm hashes, then scripts/freeze88.py exactly once. All analysis implementations must be committed before scoring. Run analyze88.py --out results/scored and again --out results/reproduced, with OPENBLAS_NUM_THREADS=1. Then report88.py, verify88.py, inspect plots, and handoff88.py. Eight synthetic tests now pass, including full nested outer-label perturbation invariance.
[10/10] Check report numbers and credential/rater privacy; force-add new sanitized logs (root gitignore excludes them). Register only own README/layout rows. Pull --rebase before every push and retry rejection. Commit results.md only in final commit, then finish required push and DONE status. No new experiments after that commit.

## Scientific details to preserve
Seven predictor families, three requested slots (Sol fallback), two rater pools, Holm42; missing comparisons p=1. Five outer task folds x20 repeats, five inner folds; alpha .1/1/10; training median cutoff; 2,000 task bootstraps. The per-file certified-property index is unavailable, so global negative H1 is INCONCLUSIVE under immutable PREREG, unless a measured comparison passes SUPPORTED. Report every per-comparison verdict literally.
Shared complete-task support must retain >=20 tasks per pool. The sealed supplement requires the exact original 10/5/10 support, otherwise unavailable. Reports include proper scores first, paired CONST/strong-baseline differences, random/oracle/shuffled controls, risk-coverage grids and descriptive empirical-noise decomposition. No new Lean checks, no DT.
Input hashes cover E72 labels, E82 compile features, E68 metrics, E77 helpers and TTJ old labels. Read-only input clone ../ttj commit 00a001f3503dbeb66496c51f64c5336b48dc7bb0. All 525 source/reference/candidate hashes matched; 175 distinct base prompts; all structural features finite. See input_audit.json and feature_inventory.json.

## Publication constraints
Only own experiment folder plus own registry rows. No email, external message, Google Doc, PR, issue, Sherlock or FarmShare. Independent review is after Dec 7; HANDOFF lists attacks and suggested models/harnesses. Preserve this designated checkout and input/session evidence for review; do not touch dirty canonical cert-judge.

## Brando to-do
None.

## 12-03-2026 — final analysis preparation before outcomes
The registered task-block shuffled control remains unchanged. A documented supplemental control also permutes within-block file positions, seed 880091, reported alongside it without changing H1. Aggregate within-task pair error and baseline secondary correlations are now reported, preserving the registered tie convention. Eight synthetic checks pass, including ordering/tie behavior and full nested outer-label isolation. Completed forecast/transcript checkpoint pushed 54f844cd. No scoring yet.

## 12-03-2026 10:06 PST — guarded recovery checkpoint
Current idle scheduler PID805970; prior3770749 terminated after verifying no children. Per-launch meter88.py admitted neither Stanford nor Antigravity in two live tests (expected exhausted short windows); no forecast dispatched. Both completed875 arms immutable. Stanford12:40 reset, Antigravity12:53:45 reset; schedule12:42/13:05/13:30/14:00, cutoff14:10:42. Personal weekly exhausted. No human outcome scoring. Local job manifest and native meter transcripts retained. Updated reporter counts stream-json meter usage; forecasts unchanged.

## 2026-12-03T11:46:27.584106-08:00 — final recovery schedule
Current scheduler PID 1480306 replaces idle PID 805970, with eight workers for remaining Opus calls. Both included-plan routes are checked before every launch. Access probes remain 12:42, 13:05, 13:30 and 14:00; inference cutoff remains 14:10:42. Astra and Sol remain complete; Opus remains 453 valid samples. No freeze or human scoring yet. The outcome report now explicitly distinguishes within-old-pool cross-validation from native-to-old transfer.

## 2026-12-03T12:50:44.962427-08:00 — Stanford recovery exhausted, Antigravity next
Opus now has 688 valid forecasts; Stanford added 235 before its shared short-window limit stopped calls, with overage rejected. Its next reset is 17:40. Current idle scheduler PID 2768854 will probe the existing Antigravity same-model route at 12:55, 13:05, 13:30 and 14:00; eight workers, per-call weekly quota guard, inference cutoff 14:10:42. Antigravity reports 50% weekly remaining and reset 12:53:45. Both GPT arms remain complete, all 1,750 original cache hashes unchanged. No outcomes scored and no freeze/results.md yet.

## 2026-12-03T13:03:24.218029-08:00 — collection closed, before first outcome scoring
All model jobs and scheduler are stopped. Final valid samples: Astra875, Sol875, Opus752; Carbon4 partial and excluded. Opus complete support is six native tasks/78 files and24 old tasks/72 files, so native Opus and native three-judge disagreement are unavailable under the unchanged minimum20-task gate. Native GPT comparisons retain25 tasks; old common support is24 tasks. Paid total remains $24.783411. Preparing a committed forecast freeze, then scored/reproduced runs. No freeze/results.md yet at this checkpoint.

## 2026-12-03T13:22:40.245830-08:00 — outcome analysis reproduced
Forecast freeze pushed b01f624b, SHA256 5b6d4be1a418beb459f2192862150ec49ac2800e6c79ac9c508d9a8535a79ccf. Both from-scratch CPU runs completed and match exactly: 8,499 numerical leaves and all arrays. Literal global H1 SUPPORTED: two Sol/native comparisons (entropy and confidence); 26 NOT SUPPORTED and14 INCONCLUSIVE. No old-pool predictor passes. Analysis code still matches its pre-scoring freeze hash. Completing report figures, handoff, registry and final publication; results.md has not been committed.

## 2026-12-03T13:39:58.717167-08:00 — ready for final publication
Results, HANDOFF and five risk-coverage figures are complete. Exact numerical reproduction,962 reported interval occurrences,42 verdict rows, accounting and secret/hash checks passed. The original PREREG is byte-identical to8abdbe0f. The global layout checker flags only sibling E89/E92; no sibling files were changed. All model and analysis jobs have ended. Final commit/push is the remaining publication step; the external STATUS_E88.txt records its final commit. Independent QA remains deferred until after12-07-2026.
