# 12-02-2026 — E84 continuation checkpoint

Date: 12-02-2026. As of 23:01 PST.

- Owner: Codex, personal-codex, for ub9sc; one writer. Repo fresh clone work_E84/cert-judge, main.
- PREREG pushed a433dbc before any E84 scoring. Never edit PREREG.md.
- Local 8B complete (100 F1, 97 strict F2); 14B complete (100 each PH4 F1/F2 and P69 F1); 32B running on GPU2, log local_Qwen3-32B.log; Coder launched on verified-empty GPU3 after pushed hardware amendment 1ffc3f4.
- local_queue84.py supervises 32B then skips Coder if its separate output/receipt exists. Coder runs in its own bounded detached process. No other tasks touched.
- API complete: 680 requests, max2 per item-condition, conservative charge $19.405639 including $2 reserve. Kimi all300 valid; DeepSeek incomplete. Explicit thinking-disable recovery rejected on most retries; no third attempts. No keys in outputs.
- scripts/test84.py passes independent synthetic metric checks, all 100 P69 prompt hashes and all 300 H4 file hashes. No human-outcome scoring executed yet.
- score84.py and render84.py implemented, not yet run. Wait until inference finishes, commit scripts before scoring, then score into results/scored and results/reproduced and assert equal numerical leaves/per-task CSV. No model selection on test.
- Need: finish inference, inspect parser/coverage, score/reproduce/render, HANDOFF.md, LaTeX fragment/mega PDF, compare Grok Exp77 only after own results written, update indexes, secrets/diff/layout checks, commit results and push main, append STATUS DONE commit. Do not commit results.md until final work ready (task stop condition).
- Models run through vLLM are readings only, no Lean, no DT. No messages or emails, no Docs, no other clusters, no branches.
- Full home mount /dfs/scratch0 blocks agents-config pull; local rules read. Work mount has space. New vLLM uses work_E84 cache/tmp and CUDA12.8, FlashInfer sampling disabled.
- Tests/environment: work_E84/venv_vllm_new/bin/python, installed scipy/matplotlib/Levenshtein. Set OPENBLAS_NUM_THREADS=1 for scoring.
- Stop by 12-03-2026 06:09 PST; no autonomous loops after deadline.

## Event log
12-02-2026 22:22 PST | Native inference started after two launch failures; API batch active; checkpoints preserved.
12-02-2026 22:35 PST | 8B/14B and API finished; 32B active; no human-outcome scoring yet; scripts and protocol pushed.
12-02-2026 22:44 PST | Hardware-only amendment 1ffc3f4 pushed; supplemental Coder launched on empty GPU3 alongside 32B.
12-02-2026 23:01 PST | All inference finished, GPU2/3 released. Qwen32B 300/300 valid; Coder 292/300 strict-valid. Preparing first scoring run; no outcomes read yet.

12-02-2026 23:08 PST: both scoring runs finished; exact summary/predictions/per-task CSV reproduction PASS. H1 NOT SUPPORTED; H2 SUPPORTED. results.md and HANDOFF.md generated; PDF compiled. No inference jobs remain. Final artifact inspection/commit/push pending.
