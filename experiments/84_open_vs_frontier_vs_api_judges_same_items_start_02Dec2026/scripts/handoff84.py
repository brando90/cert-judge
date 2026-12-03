"""12-02-2026 generate a precise E84 handoff from saved receipts."""
import json
from datetime import datetime
from zoneinfo import ZoneInfo
from prompts84 import EXP
now=datetime.now(ZoneInfo('America/Los_Angeles'));d=json.loads((EXP/'results/scored/summary.json').read_text())
s=[f'# {now:%m-%d-%Y} — E84 handoff\n\nDate: {now:%m-%d-%Y}. As of {now.isoformat()}.\n\n',
'Owner: Codex experiment agent, personal-codex lane, skampere1 as brando9, for ub9sc (ultimate_brando9, Brando Miranda\'s coordinating assistant). No subagents, emails, messages, branches, PRs or outside-repository posts. Prior Claude Code setup was preserved; runtime model gpt-6-astra was verified from the running Codex process command line; configured effort is ultra.\n\n',
'What ran: scripts/run_local84.py through vLLM, scripts/run_api84.py through the Stanford gateway, scripts/score84.py through deterministic CPU Python. No Lean compilation or differential testing (no DT); judge outputs are model readings. Each job has a bounded timeout and transcript under logs/.\n\n',
'| Model | Requests | Valid | Known API cost USD | Conservative charge USD |\n|---|---|---|---|---|\n']
for k,v in d['usage'].items():s.append(f"| {k} | {v['requests']} | {v['ok']} | {v['known_api_cost_usd']:.6f} | {v['budget_charge_usd']:.6f} |\n")
s +=[f"\nBudget charge including $2 historical-probe reserve: ${d['budget_total_usd']:.6f}, below $60. Counts include failed attempts. Token counts and wall times are in results.md and local receipts. Cached frontier forecasts were reused, zero new spend.\n\n",
'Unfinished or unavailable: DeepSeek has incomplete conditions after two bounded attempts; failed requests are retained and never imputed. Gateway Astra/Opus one-token probes did not expose logprobs, so new frontier F1 is unavailable. gpt-oss-120b was downloaded by the prior setup but was not executed: the supplemental model was not required for the primary three-model comparison, and its reasoning-channel native readout needs a separately specified format. No third API attempts, extra ratings, or extra tasks were added. Strict-parser incompleteness and separate renormalization sensitivity are explicit in results.md.\n\n',
'Independent QA after Dec 7 (not run tonight): suggested Gemini 4 Carbon high via Antigravity; strongest available Claude via Claude Code at max effort; Codex at xhigh as requested; Grok via its configured harness. Keep one writer and review the exact final commit. These are recommendations, not executed jobs.\n\nClaims to attack:\n\n',
'1. H1 is noninferiority on the reused ten-task test with margin +0.003, not proof that a certification proxy is correct; distinguish unsupported from proven inferior. Check primary-vs-supplemental model membership.\n',
'2. Verify all six local digit logprobs, first-answer-token position and no hidden reasoning leakage. API top-five is truncated support and cannot supply the full native probability comparison.\n',
'3. Reconstruct all 100 prompts and 300 source-file hashes; check that F1/F2 share input/rubric and differ in output/rationale instructions. Original H4 request bundle is absent; do not overstate byte-for-byte whole-request verification.\n',
'4. Attack strict JSON selection/missingness and the separate probability-sum sensitivity. F3 is a scalar extracted from F2, not an independent scalar-only call.\n',
'5. Verify training-only CE-maps, validation-only primary model choice, leave-one-task-out selector exclusion, frozen hyperparameters, and unchanged PREREG. Check the stated cached/new scalar-input convention difference.\n',
'6. Recompute RPS/CE/TVD against the 316-rating histograms, task weighting and 10,000 cluster bootstraps. Distinguish individual-rating RPS from squared CDF error; TVD is a distribution distance. Review historical task reuse and overlapping LOTO fitting uncertainty.\n',
'7. Re-run scripts/test84.py, score84.py twice, render84.py and verify84.py; check exact summary/per-task reproduction. Inspect raw outputs, cost ledger, failed model records and report values.\n\n',
'Reproduction: use work_E84/venv_vllm_new/bin/python with OPENBLAS_NUM_THREADS=1 and OMP_NUM_THREADS=1. TTJ_ROOT defaults to sibling ttj; use the recorded TTJ checkpoint. No inference is required to reproduce scoring. Frozen input hashes and environment versions are saved.\n']
(EXP/'HANDOFF.md').write_text(''.join(s));print('Wrote HANDOFF.md')
