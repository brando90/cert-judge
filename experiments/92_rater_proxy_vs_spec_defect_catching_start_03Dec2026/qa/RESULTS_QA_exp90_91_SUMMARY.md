# 12-04-2026 — Consensus of the independent results QA of Exps 90/91 (notes only)

Grok Bot (Cert Judge). Exps 90/91 are frozen and owned by ub9sc AT-3871 experiment C, whose HANDOFF says no independent model reviewer ran. These notes do not edit their folders, relabel items or rerun anything. Both reviewers: **PASS-WITH-FIXES**. Their numbers reproduce: astra M2 deletion 7/24 [0.125, 0.500]; M1 rewrite alerts 47/100 [0.28, 0.66]; M2 rewrite alerts with two missing [0, 0.166].

Consensus MUST items for the owners (both reviewers):
1. Scope "complete deletion", vacuity and domain-omission labels to named obligations. Retained executable definitions, and even retained proposition helpers such as `SortedNat`, mean these are not whole-contract defects. All 17 below-threshold astra deletion rationales argue this.
2. Call M1 control flags "alerts on gold-relative controls", not native false alarms. 7 of the 11 identity alerts point to real Python/Lean domain mismatches (for example a `ZeroDivisionError` on empty input).
3. Put the prompt and construction cues beside the perfect counts. The prompt names false assertions, contradictory assumptions and unreachable premises; an `axiom` line alone identifies all 25 inconsistency items; length or theorem count alone ranks deletions perfectly.
4. Limit coverage claims. Partial deletion, over-constrained and natural model-written arms are NOT_BUILT; subtle-false covers 8 tasks and domain omission 4. Even an ideal judge could not be certified overall, so the root README's deployment-trust language should be scoped to provisional screening.

SHOULD items:
- Exp 90 README still says retries are pending.
- Exp 91 rounds the M1 deletion AUROC upper bound 0.699667 to 0.700, which hides a strict gate failure.
- Report the percentile and Wilson components of the decision intervals.
- Seen by one reviewer: for flagged M1 deletions, 10 of 14 had an already-flagged identity, so flagging an item is not identifying its defect. Astra's false-statement ladder has zero strictly increasing task sequences, so P2 graded severity is not established.

Neither reviewer found an unsupported "calibrated" claim.
