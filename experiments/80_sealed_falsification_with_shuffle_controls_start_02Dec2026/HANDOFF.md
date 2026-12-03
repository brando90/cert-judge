# 12-02-2026: E80 handoff for independent review after 12-07-2026

**Doc link:** <https://github.com/brando90/cert-judge/blob/main/experiments/80_sealed_falsification_with_shuffle_controls_start_02Dec2026/HANDOFF.md>

As of: 12-02-2026 22:33:42 PST. Analysis and 24/24 headline reproduction checks complete. Primary N316 verdict INCONCLUSIVE; selected frontier NOT SUPPORTED. Final publication receipt is in STATUS_E80.txt.

What ran: skampere1, user brando9, personal-codex lane. Codex agent, GPT-6-based runtime (exact model suffix/effort unavailable in session metadata); deterministic CPU Python scoring, no model calls. The earlier draft identifies Claude Code claude-opus-5-5 via Stanford. No Lean check, no DT applicable. No GPUs, paid inference, external posts, emails or messages. New model usage: 0 calls, 0 input/output tokens, $0.00. Historical forecast harness/model metadata is in results.md and results/input_audit.json.

PREREG was pushed before any E80 human-outcome scoring at 201f4fa. The initial analysis uses that script revision; 2e7498f/e368d77 add report/audit/reproduction code and export-only null-draw/noise additions. PREREG itself has not changed since its push. Full input SHA-256 values are in PREREG.md and input_pins.json. Seeds: score bootstrap80, permutations801–804, secondary correlation69. No renumbering was needed: E80 was free.

Read results.md first, then results/exp80_results.json, results/reproduction.json, logs/run_12-02-2026.log and logs/reproduce_12-02-2026.log. Eight outcome-free tests check loss enumeration, canonical metric parity, C1 task preservation/CONST invariance, C3 rating conservation, p-values and verdict branches. Numerical table cells are generated directly from saved JSON, not transcribed. Null draws are saved for primary and selected frontier at each snapshot.

The specific original request has irreducible input limits: these test tasks have been inspected in published E69C/71/72 and used across E74 cross-validation; this cannot be labeled a never-inspected fresh-task confirmation. E58's 13-model certification gate has no forecast coverage on this native_main task pool in the searched artifacts. E72's 13 available forecast judges are a different panel. The trust index is not the calibrated GPT-4.1 reference. Missing gate scores were not fabricated. H3 has cross-split prompt leakage; H2 uses old-task rated examples, not zero demonstrations.

Independent QA is intentionally deferred until after Dec7. Claims it should attack:
- Do the raw-forecast identifiers, histograms and split joins refer to exactly the same files? Is the current historical-gate coverage search sufficient?
- Does the C1/C3 implementation preserve the intended null, with the correct one-sided tails, ties and rejection ordering? Does C3's fixed file count match the scientific question?
- Does failure of the within-task control distinguish missing signal from low power? Avoid interpreting non-rejection as proof of no association.
- Does reusing E68 fitters/E72 loaders limit independence? Check optimizer convergence and frozen-forecast versus snapshot-refitted-map wording.
- Are conditional task-bootstrap intervals adequate with only 10 test tasks? LOTO training folds overlap; its fixed-map permutations are descriptive, not full-pipeline inferential p-values.
- Is H2's old-task demonstration provenance clean with respect to semantic overlap? H3 is excluded from selection; no unqualified fresh-task claim should survive.
- Does the reported verdict follow the original amended PREREG, including CE/TVD signs and both control gates? Distinguish the operational reference verdict from correctness of the certified-property index.
- RPS and CE are proper scores; TVD is a distance. The pooled task oracle is label-informed and is not a mathematical bound on file-level prediction.

Suggested review lanes (suggestions, not launched): Gemini 4 Carbon / high / Antigravity; Claude Fable 5.1 / max / Claude Code; GPT-6 Astra / xhigh as requested / Codex; strongest available Grok / high / Grok CLI (verify exact version and included usage at review time). Keep each reviewer on the committed artifacts and reconcile numerical disagreement against deterministic code. No new inference budget is needed for reviewing these cached-data claims.

Reproduction from work_E80: use .venv/bin/python with OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1. Run scripts/run_exp80.py --run under setsid nohup timeout10800, then scripts/verify_headlines.py, scripts/audit_inputs.py and scripts/render_results.py. The baseline run writes N250.json, N251.json, N_live.json and combined exp80_results.json. Verification re-fits both sealed and LOTO headline forecasts from scratch and fails on differences above 1e-12. See checkpoint for absolute paths.

Repository-wide layout check initially failed on unrelated unregistered experiment folders; E80 was registered. Keep the requested E80 path for the scheduled independent QA; archive only when that review is resolved and executable imports are updated. Other agents’ work remains intact. Shared-instruction refresh failed on local FETCH_HEAD storage; existing local rules were used.

Post hoc descriptive diagnostic: 4/10 N316 test tasks have differing file rating distributions (3/10 N251). This does not change the control gates or verdict. Grok Exp75 had only a PREREG on the fetched main revision; see results/comparison_grok75.json.
