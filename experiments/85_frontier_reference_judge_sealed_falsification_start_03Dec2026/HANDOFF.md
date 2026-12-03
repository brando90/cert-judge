# 12-03-2026 — E85 handoff for ub9sc
Date: 12-03-2026, America/Los_Angeles. Host skampere1; lane vals-codex; experiment agent for ub9sc / ultimate_brando9. Computational run complete; independent QA after Dec 7 remains pending.

**Primary verdict: NOT SUPPORTED for gpt-6-astra, claude-opus-5-5 and gpt-6.1-sol.** All three train-fit CE-mapped references beat CONST on RPS, with negative CE/TVD point differences, but fail the required within-task whole-file label shuffle C1. Uncorrected C1 RPS p-values are 0.078992, 0.146785 and 0.084492, respectively. C3 passes after Holm correction. This does not establish that the frontier judges are worse than CONST or that within-task discrimination is zero. Only four of the ten test tasks have heterogeneous file histograms. The never-inspected-task claim is INCONCLUSIVE because the historical tasks were exposed in earlier experiments.

[results.md](results.md) has all RPS, CE and TVD intervals, secondary correlations, controls, snapshot comparisons, cost and limitations. The same primary verdict holds at N251 and N316. Native-main and old-pool 25-task mapped LOTO comparisons pass the descriptive rule; old-pool maps train on the other 24 old tasks. All three raw old-pool dRPS intervals contain zero. Target-pool adaptation is not zero-shot transfer.

## What ran and provenance

Fresh clones are in `/lfs/skampere1/0/brando9/at3866/work_E85/`: cert-judge and trustworthy-theorem-judges. The dirty cert-judge checkout was not used. No GPU inference, Sherlock or FarmShare access, email, external messages, branches, pull requests or issues. Commits go straight to main. No Llama 4. Judge outputs are model readings: no Lean replay and no DT. Analysis is deterministic CPU Python with one BLAS/OpenMP thread, no model call; versions are in ENVIRONMENT.json. Authoring harness is Codex on vals-codex, GPT-6-based runtime; exact author model suffix/effort was not exposed.

Preregistration was pushed as `8834c8e0` before fresh file forecasts or human scoring. Availability/infrastructure amendments were pushed before scoring. Original R3 Carbon reached its included-plan quota; standalone Argon was not recognized by the installed CLI. The registered availability-only fallback chose R4 Sol before human scoring, leaving exactly three Holm slots R1/R2/R4. Partial Carbon is retained separately, not merged into Sol. All 100 native and 75 old source/reference/candidate sets match the historical TTJ28 audit hashes.

FORECAST_FREEZE.json was pushed as `eeabaa7ff7917f0d8cd8a52f681cb1dc619768de`; SHA-256 `615bf046819acca7e04817fa1c703322d647589cb186764cbf775efff3b10735`. First human scoring started at 09:19:53 PST, after that push. FORECAST_PUSHED.json and STATUS_E85.txt record the receipt. The original PREREG and frozen forecast/scoring files remain unchanged. Post-scoring scripts report_notes85.py, plot_primary85.py and audit_report85.py only explain/plot/audit already-computed results; they do not alter statistics or decisions.

## Models, harnesses, attempts and spend

| Reference / model | Effort and harness | Valid forecasts native / old | Recorded forecast attempts | Recorded input / output tokens | Known forecast API USD |
|---|---|---|---|---|---|
| R1 gpt-6-astra | high; Codex CLI, included Vals ChatGPT plan | 200 / 150 | 433 | 9,053,202 / 135,659 | 0 |
| R2 claude-opus-5-5 | high; 33 valid Claude Code Stanford subscription forecasts, 317 Stanford gateway forecasts | 200 / 150 | 357 | 4,883,879 / 207,224 | 10.716391 |
| R4 gpt-6.1-sol | high; Stanford gateway | 200 / 150 | 350 | 3,428,843 / 269,576 | 9.902610 |
| R3 gemini-4-carbon-high, unavailable original reference | high; Antigravity CLI, included plan | 102 / 0 | 139 | 1,722,732 / 2,471,460 | 0 |

Known gateway headers including probes total **$20.619139**. Including the uncertain initial Opus probe reservation, the conservative ledger is **$20.639139**, below the experiment-wide **$25** cap. All recorded paid charges stayed within their pre-call reservations. Cache-creation charges can exceed the simple model/info input rate; the ledger charges the maximum of response-header cost and the usage-based estimate. All paid calls finished. No credits, extra usage, recharge or auto top-up were enabled; no Vals Claude route was used.

Counts are driver invocations/API requests, not separately observed internal CLI retries. Token totals follow provider conventions; cache-read/write and reasoning counts are in results.md and FORECAST_FREEZE.json. Missing usage: R1 83 attempts, R2 7, R3 37. Fifteen additional canceled in-flight CLI requests have unavailable usage: seven Claude, five Antigravity, three recorded only as MainThread. Probe counters and receipts are separate. Do not turn missing counters into zeros.

## Reproduction and checks

Two fresh fit/rescore processes agree on all **35,000** numeric leaves, maximum absolute difference **0**, tolerance 1e-12; fitted per-file forecast hashes also agree. Analysis SHA-256: `154c501537392df7471546617d14f6ea1d630e88eb081ecdc0613434483cde95`. Eight synthetic unit tests and a five-frame synthetic end-to-end fit/control/report smoke test passed. All 485 report table lines match the frozen JSON renderer; 251 score/difference rows have a separate explicit check. Credential scan passed; no roster columns enter the anonymized outcome histograms. Both matplotlib figures use grids and were visually inspected. These checks are same-code reproduction, not independent statistical implementation QA.

From the fresh cert-judge clone, with the sibling trustworthy-theorem-judges clone present:

```bash
python3 experiments/85_frontier_reference_judge_sealed_falsification_start_03Dec2026/scripts/run_analysis85.py --out reproduction
python3 experiments/85_frontier_reference_judge_sealed_falsification_start_03Dec2026/scripts/verify85.py
python3 experiments/85_frontier_reference_judge_sealed_falsification_start_03Dec2026/scripts/render85.py
python3 experiments/85_frontier_reference_judge_sealed_falsification_start_03Dec2026/scripts/report_notes85.py
python3 experiments/85_frontier_reference_judge_sealed_falsification_start_03Dec2026/scripts/audit85.py
python3 experiments/85_frontier_reference_judge_sealed_falsification_start_03Dec2026/scripts/audit_report85.py
```

The wrapper enforces the pushed-freeze receipt, one analysis thread and a 30-minute timeout. For a long rerun use setsid/nohup and a transcript as in logs/analysis_reproduction_12-03-2026.log. No API key or new inference is needed to reproduce statistics. Do not rerun inference or overwrite frozen forecasts. STOP_R3 intentionally remains after Carbon’s quota failure.

## Independent QA after Dec 7: claims to attack

Suggested reviewers, not dispatched: Gemini 4 Carbon high via Antigravity; Claude Opus 5.5 high via the Stanford Claude Code lane; gpt-6-astra xhigh via Codex CLI; Grok 4.7 high only through an already verified available lane. All should read the original PREREG, amendments, freeze and raw data provenance before the favorable LOTO results.

- Check the primary NOT SUPPORTED branch, strict C1 fifth-percentile condition, ties, all permutation p-values and three-slot Holm correction. Bootstrap tail probabilities are diagnostics, not exact tests.
- Independently implement losses and controls. Existing parity checks share E68/E80 code. C3 reallocates rating values, not rater identities; C4 is a noise comparison. Fixed-map LOTO nulls are descriptive, not permutation inference for a refitted training pipeline.
- Verify train-only CE fits and validation-only selection. N316 selects Sol; N251 selects Opus. No best-test reference or variant is selected. Audit saved fitted forecasts, split membership and prediction hashes.
- Challenge historical test exposure, H4 expert-derived conventions, related algorithm families across task IDs, and conditional bootstrap intervals that omit training-fit/rater-sampling uncertainty. These results do not certify unseen-task correctness or the certified-property index.
- Check the availability-only fallback and mixed Opus harness: CLI versus gateway, different system context, quota/cancellation missingness, and prompt-variant averaging. Host-level network isolation was not audited; no tools were exposed through gateway requests, Claude tools were disabled and Codex tool events were rejected.
- Preserve the distinction between raw old-pool failure to establish a win and old-pool CE-map adaptation using target-pool training labels. Different rater pools remain confounded with task shift.
- Audit the per-model token/cost ledger, censored requests and probe reserve; confirm the cap and secret/name hygiene.

## Unfinished and repository limits

No E85 numerical work or paid request remains running. Original Carbon is NOT_COMPUTABLE at complete coverage; no verdict is manufactured from its partial outputs. A future completed Carbon comparison would need a prospectively specified follow-up, not retroactive selection after seeing E85 outcomes. Independent mega QA remains pending after Dec 7. Retain the explicitly requested E85 folder for that review.

The repository-wide layout check fails on upstream unregistered E86/E89/E90/E91/E92 folders in the checked snapshot; E85 itself is registered. Only E85 registry edits are authorized, so those sibling entries were not changed. See results/layout_check.json for the exact checked commit and paths. Shared agents-config refresh failed because its /dfs filesystem is full; existing local rules were read, and E85 uses writable /lfs storage.

TLDR-end: [cert-judge: E85] Frontier references improve RPS but all fail the registered primary C1 condition; H1 is NOT SUPPORTED. Full results reproduce exactly, with conservative API spend below $25.
