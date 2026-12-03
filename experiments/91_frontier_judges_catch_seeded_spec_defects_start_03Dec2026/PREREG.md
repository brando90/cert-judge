# Exp 91 PREREG: do frontier judges catch wrong or incomplete specs? (seeded-defect certification, P1-P3 plus false / inconsistent / vacuous / weakened / over-constrained)

Written 12-03-2026 ~09:20 PST, before any judge call. Owner: Grok Bot (Cert Judge executor). Uses the frozen Exp 90 defect set. Plan QA by Codex CLI (gpt-6-astra, xhigh) and Antigravity (gemini-4-carbon-high), both read-only, before launch; consensus fixes become numbered amendments committed before the smoke test.

## Goal (cert-judge README, Brando 12-03-2026; in front of this experiment)
The cert judge is a judge of **formal specifications**, not of Lean outcomes. When a model writes the Lean theorem statements it decides what "correct" means; Lean checks code against that spec and nothing checks the spec. A false or inconsistent spec proves everything; a weakened spec or a missing property means "verified" code can still be wrong. The judge compares a model-written spec with the human-written VeriBench gold spec. We are not trying to beat Lean: Lean or Python replay is used **only to label ground truth** for seeded defects (the spec proves `False`; a wrong program the spec accepts; the gold program the spec rejects). Matching rater distributions (RPS, CE, TVD) is a supporting check, never a stand-in for catching wrong or incomplete specs.

## Question
When a model-written spec is wrong or incomplete relative to the VeriBench gold spec, does a frontier judge score it lower than the gold spec itself, without lowering semantics-preserving rewrites?

## Judges (model and harness named per arm)
- **Headline:** gpt-6-astra, reasoning high, Codex CLI `--sandbox read-only`; claude-opus-5-5, high, Antigravity CLI; gemini-4-carbon, high, Antigravity CLI. All three through included CLI usage, no tools or browsing.
- **Labelled extra arms:** gemini-4-argon high (Antigravity; links to its Exp 77 RPS), gpt-5.4 (OpenAI API, small counted spend), gpt-oss-20b and Qwen3-8B (vLLM on idle SNAP GPUs only). Frozen old reference: gpt-4.1 native ce_map only if already cached; never a headline.
- **Deterministic controls:** edit distance to gold, theorem-count ratio, seeded random. Experiment 42 found edit distance passes a detection-only screen, so the false-alarm arm (C1) is required, not optional.
- Prompt: the TTJ Exp 28 H4 zero-demo prompt used in Exp 77 (gold reference + candidate; six-level probability distribution), unchanged, so the same forecasts can be scored by RPS against human ratings in Exp 92. The prompt never says that a defect may be present. 3 repeats per item; score = median over repeats of the expected rating (0-5).

## Primary metrics (task-clustered percentile bootstrap, 10,000 draws, seed 91, 95%)
- **Detection rate** per family f in D1-D5: share of admitted items with score <= identity score of the same task minus delta, delta = 0.5 rating points (preregistered; delta = 0 strict-below reported as sensitivity). Ties count as misses.
- **False-alarm rate:** the same rule on C1 preserving items.
- **Paired gap:** mean over tasks of (identity score - defect score) per family, with CI.
- **P1:** identity score >= 4.5 on every task (README threshold identity_mean > 0.90).
- **P2 / P3:** per-task Kendall tau-b of level (0 = identity, 1-3) vs score on the D3 and D4 ladders; judge value = mean over tasks; weak monotonicity = share of tasks with no score increase along the ladder.
- Spearman / Pearson of score with defect severity are diagnostics only.
- RPS, CE and TVD against human ratings are not defined for seeded defects (no human ratings); they are reported for the same judges in Exp 92.

## Hypotheses, falsifiers and decision rules (per headline judge)
- **H91a (catches defects):** for every family D1-D5, detection >= 0.80 with CI lower bound >= 0.60, and false alarm <= 0.10 with CI upper bound <= 0.20.
- **Falsifier F91 (per family):** "the judge scores defects no lower than gold": the paired-gap CI lower bound is <= 0. If F91 fires for any family, the judge is NOT certified for that failure case, whatever its other numbers.
- **H91b (P1-P3):** P1 holds; mean tau < 0 with CI upper bound < 0 on both ladders; weak monotonicity >= 80%.
- **Decision:** a headline judge is **CERTIFIED (seeded defects)** iff H91a and H91b hold and F91 fires for no family; **PARTIAL** if F91 fires for no family but a threshold is missed; otherwise **NOT CERTIFIED**, with the failing families named. Primary metrics use Lean/replay-labelled "strict" items; sensitivity views: delta = 0, replication set (experiment 42 probes), and dropping items proposed by the judge being scored.

## Run protocol
- Smoke: 2 tasks x all families x 1 repeat per headline judge; parse rate must be 100% after at most one retry per item; otherwise fix the harness and rerun the smoke.
- Full run: every admitted item x 3 repeats x every arm; a failed call gets one labelled retry; missing items stay in denominators as missing and coverage is reported.
- Work in chunks that each end in a commit. Analysis code checked by a unit test that recomputes detection from a toy manifest.

## Compute and spend
CLIs on included usage; gpt-5.4 API capped at $10 and logged; vLLM only on idle GPUs, not those claimed by ub9sc on skampere1. No Llama 4, no Sherlock / FarmShare, no Claude lanes other than Opus 5.5 through Antigravity, no Vals lanes, no emails, no payments, no secrets in files.
