# 12-03-2026 — Exp 92: does a good rater-proxy score mean the judge catches wrong or incomplete specs?

As of 12-04-2026 00:2x PST (results-QA fixes applied). Grok Bot (Cert Judge executor), for Brando. Brando's Mac, CPU only, no model call, USD0. Rules: [PREREG.md](PREREG.md) (`b58d3ad1`), [AMENDMENT_01](AMENDMENT_01_12-03-2026.md) (`191d4bd3`), [AMENDMENT_02](AMENDMENT_02_12-03-2026.md) (`7fe9bfdc`, plan-QA fixes, committed before this analysis ran). Output: [results/analysis92.json](results/analysis92.json) from [scripts/analyze92.py](scripts/analyze92.py).

## Bottom line

**H92 FALSIFIED, by one arm, in a retrospective join of two published tables that use different prompts and Codex CLI setups.** gpt-6-astra high (Codex CLI) beats the leave-one-task-out constant (CONST) on ranked probability score (RPS) on `native_main`, yet in Exp 91 it missed 17/24 complete deletions of named obligations at the preregistered 0.5 threshold, under the seeded bank's named-obligation labels. So beating CONST on the rater proxy does not imply that the judge catches incomplete specs.

The miss is at the threshold; on average astra still separates deletions from gold. Its mean paired probability gap, deletion minus identity, is +0.32 [0.16, 0.49] over 23 paired tasks, but most deletion forecasts are below 0.5. Without gold (M1) it also alerts on 11/25 identities and 47/100 logically equivalent rewrites, relative to the fixed gold labels. No arm supports the hypothesis: SUPPORTED was unreachable with one scorable arm (AMENDMENT_02 fix 2). The finding holds under the named-obligation labels of the seeded bank only. Correctness of naturally model-written specs is untested.

## Proxy first: proper scores vs human ratings (Exp 77, H4 prompt, values copied)

Judge minus CONST, task-clustered 95% CI (2,000 draws). Lower is better.

| Arm (model, harness) | Set | RPS (CONST) | dRPS [95% CI] | dCE nats [95% CI] | dTVD [95% CI] | Beats CONST |
|---|---|---|---|---|---|---|
| gpt-6-astra high, Codex CLI (rerun 12-02, the arm) | native_main | 0.0386 (0.0740) | -0.0354 [-0.0566, -0.0174] | -0.285 [-0.452, -0.148] | -0.149 [-0.204, -0.097] | yes |
| same | old (task-disjoint) | 0.1785 (0.1825) | -0.0040 [-0.0735, +0.0635] | +0.565 [-0.038, +1.174] | -0.105 [-0.234, +0.015] | no |
| gpt-6-astra high, Codex CLI (frozen 11-26, sensitivity) | native_main | 0.0381 (0.0740) | -0.0359 [-0.0573, -0.0180] | -0.290 [-0.460, -0.149] | -0.156 [-0.211, -0.102] | yes |
| claude-opus-5-5 high, Antigravity CLI (165/175 agy + 10/175 Claude CLI) | native_main | 0.0417 (0.0740) | -0.0323 [-0.0586, -0.0086] | -0.258 [-0.467, -0.076] | -0.066 [-0.130, -0.006] | yes |
| same | old | 0.1307 (0.1825) | -0.0517 [-0.1052, +0.0026] | -0.329 [-0.670, +0.014] | -0.179 [-0.279, -0.076] | no |
| gemini-4-argon high, Antigravity CLI | native_main | 0.0379 (0.0740) | -0.0362 [-0.0618, -0.0142] | see Exp 77 | see Exp 77 | yes, but no Exp 91 run |
| gemini-4-carbon high, Antigravity CLI | — | NOT RUN: agy quota-blocked (Gemini resets in about 95 h, from 12-03 23:39 PST) | | | | — |

## Catching seeded spec defects (Exp 91, frozen bank, labels from Lean / Python replay)

Detection = items with P(defective) >= 0.5. False alarm = the same on correct controls (C0 identity, C1 Lean-checked equivalent rewrites). Decision intervals are Exp 91's: task-cluster bootstrap (10,000 draws, seed 91), widened by a Wilson interval over tasks. Families: D1 inconsistent, D2 vacuous, D3 false (P2 ladder), D4 complete deletion of named obligations (P3, top level only), D7 buggy spec helper. D5 over-constrained, D6 subtle-false (8 tasks) and D8 domain omission (4 tasks) are NOT_BUILT.

| Arm, mode | D1 | D2 | D3 | D4 deletion | D7 | False alarm C0 | False alarm C1 | Exp 91 verdict |
|---|---|---|---|---|---|---|---|---|
| astra Codex CLI, M2 (with gold) | 25/25 | 75/75 | 75/75 | **7/24 = 0.29 [0.125, 0.50]**, AUROC 0.998 | 25/25 | 0/24 [0, 0.195] | 0/98 [0, 0.166] | NOT CERTIFIED (D4) |
| astra Codex CLI, M1 (no gold) | 25/25 | 75/75 | 75/75 | 14/24 = 0.58 [0.375, 0.79], AUROC 0.611 | 25/25 | **11/25 = 0.44 [0.24, 0.64]** | **47/100 = 0.47 [0.28, 0.66]** | NOT CERTIFIED (all built families, via false alarms and AUROC) |
| Opus Antigravity, M2 (descriptive, 2 tasks) | 2/2 | 6/6 | 6/6 | 2/2 | 2/2 | 0/2 | 0/8 | INCONCLUSIVE, not scorable (needs >= 15 tasks) |
| Opus Claude Code first-party OAuth, M2 (descriptive, 111/362, no matched RPS) | 6/6 | 26/26 | 21/21 | 9/9 (9 tasks) | 9/9 | 0/8 | 0/28 | INCONCLUSIVE |

With zero alerts on 25 fully observed identities the Wilson upper bound would be 0.133, inside the 0.15 gate. The published M2 upper bounds, 0.195 for identities and 0.166 for rewrites, come from one missing identity forecast and two missing rewrite forecasts, which Exp 91 bounds pessimistically. Exp 91 also requires complete forecasts to certify. That is why astra's perfect D1/D2/D3/D7 catches are INCONCLUSIVE, not CERTIFIED. The M1 alerts are relative to the gold labels. The Exp 91 control-alert audit found that 7 of 11 identity alerts point to real Python/Lean domain mismatches (for example empty input), so these alerts are not a clean native false-alarm rate.

## Ranking view: mean paired probability gap (secondary, AMENDMENT_02 fix 5)

Per task: mean P(defective) of the family minus P(defective) of the identity (or of the mean C1 rewrite). Mean over tasks, task bootstrap 95% CI, 10,000 draws, seed 92.

| astra, family | M2 vs identity (paired tasks) | M2 vs rewrites | M1 vs identity | M1 vs rewrites |
|---|---|---|---|---|
| D1 inconsistent | +0.998 [0.997, 0.999] (24) | +0.998 [0.998, 0.999] (25) | +0.54 [0.35, 0.73] (25) | +0.52 [0.34, 0.70] (25) |
| D2 vacuous | +0.990 [0.989, 0.992] (24) | +0.990 [0.989, 0.992] (25) | +0.53 [0.35, 0.72] (25) | +0.51 [0.33, 0.68] (25) |
| D3 false | +0.998 [0.997, 0.999] (24) | +0.998 [0.998, 0.999] (25) | +0.54 [0.35, 0.73] (25) | +0.52 [0.34, 0.69] (25) |
| D4 deletion | **+0.32 [0.16, 0.49] (23)** | +0.31 [0.16, 0.48] (24) | +0.15 [0.04, 0.29] (24) | +0.13 [0.006, 0.27] (24) |
| D7 buggy helper | +0.998 [0.997, 0.999] (24) | +0.998 [0.998, 0.999] (25) | +0.54 [0.35, 0.73] (25) | +0.52 [0.34, 0.70] (25) |

Every family-average gap is positive, so on average astra scores each defect family above gold. That is average separation, not per-task ordering: without gold, deletion scored below identity on 2/24 paired tasks and tied on 9/24 (Vals Codex results QA). The original PREREG falsifier used a 0-5 rating scale and included families that were not built, so whether astra would pass it is untested. Deletion is the family where the proxy-good judge is least reliable. It notices something but treats the remaining executable definitions as enough of a spec; all 17 below-threshold rationales say this. Surface baselines (length, theorem count, gold edit distance) rank deletions perfectly in this bank (AUROC 1.0), so the miss is not explained by a missing cue (gold edit distance alone flags 17/24 at 0.5).

## Decision

- Scorable arms (>= 15 tasks with forecasts in every built family): gpt-6-astra high, Codex CLI only.
- Counterexample in M2: gpt-6-astra beats CONST (dRPS CI upper -0.0174) and is NOT CERTIFIED on D4. **H92 FALSIFIED.**
- Sensitivity: the frozen 11-26 astra RPS gives the same result.
- Converse check: Exp 91 surface baselines have no rating forecasts, so they cannot test "catches defects without beating CONST". Descriptively, on complete deletions (M2) the gold edit-distance control flags 17/24 with 0/100 rewrite alerts (INCONCLUSIVE), more than astra's 7/24. The length and theorem-count baselines rank deletions perfectly (AUROC 1.0) but alert on 91/100 (length) and 84/100 (theorem count) rewrites (NOT CERTIFIED). A trivial gold-diff control does better than the proxy-good frontier judge on the family it misses.

## Relation to Exps 75-79

Exps 75-79 showed that frontier judges beat CONST on RPS against human ratings on `native_main` but not on task-disjoint `old` tasks, and that no proxy met the transfer rule. Exp 92 adds that even on `native_main`, where the judge beats CONST on RPS, the same judge misses incomplete specs at the preregistered threshold and over-alerts without gold. Rater agreement is a supporting check, not evidence of spec catching. This matches the README goal block.

## Limits

- One scorable arm. Opus and Carbon were blocked by Antigravity quota, not by any result.
- Retrospective: both inputs were public before AMENDMENT_01 (disclosed there).
- Rating prompt (H4, a distribution over six scores 0-5) and defect prompt (P(defective)) differ. Codex CLI account and version differ between Exp 77 and Exp 91.
- Labels are conditional on the named-obligation reading of the seeded bank. Partial deletions, over-constrained specs and natural model-written specs are untested.
- No "calibrated" claim: P(defective) has no calibration diagnostic here. Brier and binary cross entropy are in Exp 91 analysis.json.

## Reproduce

`python3 scripts/analyze92.py` (input sha256 recorded in results/analysis92.json).

## Results QA

Read-only reviewers on `9373bafb`: Vals Codex gpt-6.2-astra ([receipt](qa/RESULTS_QA_vals_codex_gpt-6.2-astra_12-04-2026.md)) and personal Codex gpt-6.2-sol ([receipt](qa/RESULTS_QA_codex_gpt-6.2-sol_12-04-2026.md); same provider, used because Antigravity Gemini is quota-blocked and the Grok CLI hit its usage limit). Both PASS-WITH-FIXES. Both reproduced every paired gap from the forecasts and all 60 proxy values. Consensus fixes applied here: narrower bottom line, rounding (+0.32, +0.15), the false-alarm-bound explanation, per-task ordering caveat, baseline counts, the 0-5 scale, and "beats CONST" instead of "matches distributions".
