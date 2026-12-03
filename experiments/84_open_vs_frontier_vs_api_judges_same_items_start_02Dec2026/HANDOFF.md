# 12-02-2026 — E84 handoff

Date: 12-02-2026. As of 2026-12-02T23:07:14.154906-08:00.

Owner: Codex experiment agent, personal-codex lane, skampere1 as brando9, for ub9sc (ultimate_brando9, Brando Miranda's coordinating assistant). No subagents, emails, messages, branches, PRs or outside-repository posts. Prior Claude Code setup was preserved; runtime model gpt-6-astra was verified from the running Codex process command line; configured effort is ultra.

What ran: scripts/run_local84.py through vLLM, scripts/run_api84.py through the Stanford gateway, scripts/score84.py through deterministic CPU Python. No Lean compilation or differential testing (no DT); judge outputs are model readings. Each job has a bounded timeout and transcript under logs/.

| Model | Requests | Valid | Known API cost USD | Conservative charge USD |
|---|---|---|---|---|
| Qwen/Qwen3-14B | 300 | 300 | 0.000000 | 0.000000 |
| Qwen/Qwen3-32B | 300 | 300 | 0.000000 | 0.000000 |
| Qwen/Qwen3-8B | 200 | 197 | 0.000000 | 0.000000 |
| Qwen/Qwen3-Coder-30B-A3B-Instruct | 300 | 292 | 0.000000 | 0.000000 |
| DeepSeek V4.1 Flash 1017 | 378 | 223 | 0.758363 | 1.596333 |
| Kimi K3 | 302 | 300 | 13.089740 | 15.809305 |

Budget charge including $2 historical-probe reserve: $19.405639, below $60. Counts include failed attempts. Token counts and wall times are in results.md and local receipts. Cached frontier forecasts were reused, zero new spend.

Unfinished or unavailable: DeepSeek has incomplete conditions after two bounded attempts; failed requests are retained and never imputed. Gateway Astra/Opus one-token probes did not expose logprobs, so new frontier F1 is unavailable. gpt-oss-120b was downloaded by the prior setup but was not executed: the supplemental model was not required for the primary three-model comparison, and its reasoning-channel native readout needs a separately specified format. No third API attempts, extra ratings, or extra tasks were added. Strict-parser incompleteness and separate renormalization sensitivity are explicit in results.md.

Independent QA after Dec 7 (not run tonight): suggested Gemini 4 Carbon high via Antigravity; strongest available Claude via Claude Code at max effort; Codex at xhigh as requested; Grok via its configured harness. Keep one writer and review the exact final commit. These are recommendations, not executed jobs.

Claims to attack:

1. H1 is noninferiority on the reused ten-task test with margin +0.003, not proof that a certification proxy is correct; distinguish unsupported from proven inferior. Check primary-vs-supplemental model membership.
2. Verify all six local digit logprobs, first-answer-token position and no hidden reasoning leakage. API top-five is truncated support and cannot supply the full native probability comparison.
3. Reconstruct all 100 prompts and 300 source-file hashes; check that F1/F2 share input/rubric and differ in output/rationale instructions. Original H4 request bundle is absent; do not overstate byte-for-byte whole-request verification.
4. Attack strict JSON selection/missingness and the separate probability-sum sensitivity. F3 is a scalar extracted from F2, not an independent scalar-only call.
5. Verify training-only CE-maps, validation-only primary model choice, leave-one-task-out selector exclusion, frozen hyperparameters, and unchanged PREREG. Check the stated cached/new scalar-input convention difference.
6. Recompute RPS/CE/TVD against the 316-rating histograms, task weighting and 10,000 cluster bootstraps. Distinguish individual-rating RPS from squared CDF error; TVD is a distribution distance. Review historical task reuse and overlapping LOTO fitting uncertainty.
7. Re-run scripts/test84.py, score84.py twice, render84.py and verify84.py; check exact summary/per-task reproduction. Inspect raw outputs, cost ledger, failed model records and report values.

Reproduction: use work_E84/venv_vllm_new/bin/python with OPENBLAS_NUM_THREADS=1 and OMP_NUM_THREADS=1. TTJ_ROOT defaults to sibling ttj; use the recorded TTJ checkpoint. No inference is required to reproduce scoring. Frozen input hashes and environment versions are saved.

12-02-2026 validation: exact summary, prediction-array and per-task-loss reproduction passed. Repository-wide layout check still flags concurrently owned Exps 75–79 and 83 as unregistered; E84 is registered and no other experiment was edited. A premature verification invocation occurred before the second run finished; rerunning after completion passed. PDF command-line utilities were absent; PyMuPDF was installed for local visual inspection.
