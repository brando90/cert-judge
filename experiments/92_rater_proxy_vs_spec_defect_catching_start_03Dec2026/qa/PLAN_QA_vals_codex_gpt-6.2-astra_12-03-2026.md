# 12-03-2026 — Exp 92 plan QA receipt (Vals Codex gpt-6.2-astra)

Reviewer: Vals Codex CLI, gpt-6.2-astra, reasoning xhigh, `-s read-only`. Read-only. Prompt: [plan_qa_prompt.txt](plan_qa_prompt.txt). Final answer only (tool-call log kept off-repo on the Mac).

**VERDICT — GO-AFTER-FIXES**

1. **MUST** — Frame Exp 92 as a retrospective test of a narrow implication: can a model that beats the human-rating proxy still miss a seeded defect family? The original question predates Exp 91, and neither score defines the other, but both outcomes were public when the amendment mapped the decision rules. One arm can supply a counterexample. Estimating how well the proxy predicts catching across judges requires more matched arms.

2. **MUST** — Count `gpt-6-astra` at high effort through Codex once. Its two rating runs are a primary estimate and a sensitivity check, and the rating and defect prompts elicit different judgments. Opus’s rating run mixed harnesses on 10/175 files, its Antigravity defect run covered two tasks, and baselines without rating forecasts cannot test the converse.

3. **MUST** — Freeze the eligible families before analysis and count distinct tasks **with returned forecasts** per arm, family and mode. The 15-task gate is defensible as a coverage floor: D1–D4 and D7 qualify on bank coverage, D4 only at complete deletion, while D5 is absent and D6/D8 have eight/four tasks. Preserve Exp 91’s missing-forecast bounds and report each denominator.

4. **MUST** — Apply the primary counterexample rule in gold-visible mode (M2), report gold-hidden mode (M1) separately, and name the condition that failed. Astra flagged 7/24 complete deletions at the **fixed** 0.5 threshold (catch-rate decision interval 0.125–0.500), despite an observed area under the receiver operating characteristic curve of 0.998. Reserve positive support for affirmative catching evidence from at least three proxy-good arms; three inconclusive verdicts would supply none.

5. **MUST** — Rename the secondary statistic “mean paired probability gap.” Average within task, resample tasks with both a defect forecast and its identity-control forecast, and report paired coverage and missingness sensitivity. An interval wholly above zero supports positive average separation, one wholly below supports reversal, and one spanning zero is inconclusive. A positive mean alone establishes neither consistent pairwise ordering nor discrimination against rewritten controls.

6. **MUST** — Put the label convention in the counterexample itself. All 17 below-threshold deletion rationales treated retained executable definitions as the contract, while the frozen labels treated named obligations as the contract. Limit the finding to that convention and the seeded bank; natural candidate correctness remains unresolved, and Lean/Python replay supplies label evidence only.

7. **MUST** — Define proxy success by the ranked probability score difference against the leave-one-task-out constant on `native_main`. Astra’s difference was −0.0354 (95% interval −0.0566 to −0.0174) on the same 25 source tasks used for the defect bank, and −0.0040 (−0.0735 to 0.0635) on `old`. Both tasks and raters changed on `old`, leaving the source of the difference unresolved.
