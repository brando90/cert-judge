# 12-02-2026 — E81 continuation checkpoint
As of 12-02-2026. Owner vals-codex, Codex GPT-6 Astra; CPU only, no calls.
PREREG pushed b574ef4; independent scripts and portable anonymous inputs pushed 5d4c12d.
Run: setsid nohup timeout 7200 env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 ../venv/bin/python -u experiments/81_leave_judge_out_gate_stability_start_02Dec2026/scripts/run81.py --out results.
Log logs/run81.log. End is DONE in log or timeout; absolute task ceiling 12-03-2026 06:23 PST.
Historical gate is E58 C_ms_gold vs criterion over 114 model-prompt configurations, NOT ensemble-human correlation.
Native_main 316 ratings have no E58 forecast coverage. Never substitute the seven available native forecasts as the historical gate.
Six unit tests pass. First prepare failed on a blank TSV field; fixed, retry succeeded; both logs retained.
Completed: REFUTED historical robustness (4/13 single, 36/78 pair removals below bar); N251/N316 gate INCONCLUSIVE. Nine tests pass. All 20 numeric artifacts reproduce byte-for-byte. Report/figure/mega PDF rendered; registry and HANDOFF written. Pending final diff/privacy checks, commit/push, STATUS DONE.
Keep PREREG bytes unchanged. Final results.md commit is the stop condition; do all work before that commit.

12-02-2026: canonical input pin repaired label join; complete analysis and scratch rerun each ended DONE; no running analysis worker remains.
