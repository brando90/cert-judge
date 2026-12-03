# 12-03-2026 — Exp 86 handoff

Date: 12-03-2026. As of 2026-12-03T10:22:15.794419-08:00. Sole replacement writer: personal-codex, Codex CLI gpt-6-astra high, skampere1 user brando9. Original author: Claude Code claude-opus-5-5, Stanford lane. No email or outside-repository publication.

## What ran

- PREREG pushed at 8634da63. Recovery amendment/cache preservation pushed at e4f27866. Final amendments, 11-configuration panel, all forecasts and SHA-256 manifest pushed at 3c618459 BEFORE human-outcome scoring.
- 11 complete configurations: Astra PF/RS/COT (Codex CLI Stanford then personal), Opus PF/RS/PW (Stanford Claude Code then same-model Stanford gateway, high), Neon PF/PW and Sonnet PF/RS (Antigravity cached calls), Grok PF (Grok CLI high). Each has 100 files / 25 tasks. Every model/harness is recorded per forecast row.
- Carbon PF 60/100 and COT 57/100 excluded; no imputation. Google Carbon direct recovery: one probe plus 24 forecast attempts, all HTTP503. Direct Argon probe also HTTP503. No replacement-orchestrator Antigravity calls; no Vals Claude or Llama 4.
- Fable gateway comparison: 40 sealed-test forecasts plus one train pilot, outside gate and selection. Historical Fable ledger reconciles exactly: 764938 input / 36351 output tokens, USD 9.466930 estimate. Final conservative paid accounting including all recovered availability probes: USD 19.16762475 / USD 25. Per-model tokens, attempts and estimates: results.md and logs/*ledger*. Subscription usage counters are incomplete for initial retries/terminated calls; missing counters are not zero consumption.
- Statistical harness: deterministic CPU Python, no model call; six deterministic tests; frozen hashes and all 300 packet file hashes checked. Fresh rerun reproduces summary86.json, drops.csv and pairs.csv byte for byte. An independent per-individual-rating formula reproduces sealed RPS/CE/TVD differences and task intervals to 1e-12. These are model readings, no Lean replay, no differential testing (no DT).

## Result and scope

Literal amended reduced-panel verdict SUPPORTED. Sealed dRPS -0.024582408186683915 [-0.04458579727763295, -0.012494113212258816]; LOTO dRPS -0.0356775306192075 [-0.06019467686571807, -0.014815628220516141]. All 11 single, five whole-model and 55 pair removals keep the pass. Task bootstrap 10000 draws, seed 86; CE/TVD directions agree. Size-three subsets: 1991/2000 joint passes; sizes five/eight: 2000/2000 each. No clear sealed advantage over the validation-selected single Opus judge.

The requested 13-configuration gate is UNMEASURED, and the historical C_ms_gold proxy gate is NOT_COMPUTABLE for these models because missing-specification ladders were not collected. Forecast agreement cannot be renamed proxy correctness. Previously exposed tasks and mixed harnesses limit confirmation. All conclusions are conditional on this fixed human-rating snapshot and complete subset.

## Reproduction

From the cert-judge checkout:
```
../venv86/bin/python experiments/86_frontier_only_gate_leave_judge_out_start_03Dec2026/tests/test86.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 ../venv86/bin/python experiments/86_frontier_only_gate_leave_judge_out_start_03Dec2026/scripts/score86.py --out experiments/86_frontier_only_gate_leave_judge_out_start_03Dec2026/results/reproduce
../venv86/bin/python experiments/86_frontier_only_gate_leave_judge_out_start_03Dec2026/scripts/verify86.py
```
Inference launchers refuse calls after the freeze manifest exists. TTJ inputs are in ../ttj at the revision recorded in results/input_provenance_12-03-2026.json. Temporary process working directories were removed; no experiment jobs remain. Keep this instructed continuation checkout and its cached evidence.

## Independent QA after December 7: claims to attack

Requested future reviewers: Gemini Carbon high, Claude, Codex xhigh and Grok. None was dispatched for independent review during this run. Check:
1. Whether the availability-only 13-to-11 reduction and at-most-one-single-loss amendment justify the scoped verdict; never describe it as 12/13 observed.
2. Whether all task splits, original packet bytes, seed/prompt cache keys and scalar-to-distribution fits are faithful; in particular, verify no held-out labels enter LOTO single-judge selection.
3. Whether bootstrap uncertainty conditional on fitted maps and overlapping LOTO fits is understated; removal intervals are marginal, not simultaneous.
4. Whether requested model identities/efforts are sufficiently verified when original CLI records lack returned model and tool-event traces; quantify mixed-lane confounding.
5. Whether exploratory peer agreement is mistaken for the historical C_ms_gold proxy. Its configuration-permutation p-value assumes exchangeability that related prompts/models may violate.
6. Whether the full panel is needed given subset passes and the inconclusive sealed comparison with a selected single judge.
7. Whether conservative accounting includes every original probe and pilot; unknown CLI retry tokens and failed API processing remain limitations.
8. Whether the thin reused-task panel, lack of independent repeat forecasts and absence of new blank/vacuous controls support any broader claim. They do not establish task-disjoint transfer or semantic correctness.

## Unfinished / failure record

Full Carbon configurations and exact historical-gate reconstruction remain unavailable. Any later completion after seeing these outcomes must be labelled exploratory or use a newly preregistered evaluation. Global layout check reports unrelated unregistered E89-E92 folders; E86 own registration passes. Do not edit siblings. Initial Carbon batch lacked exponential backoff and reached 24 failed forecasts with four requests in flight at the failure stop; it was not repeated. Initial manual status times were corrected in AMENDMENTS.md; git timestamps and machine receipts are authoritative. The reporting phase begins and ends on 12-03-2026; hard stop 14:50 PST was respected.
