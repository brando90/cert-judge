# 12-02-2026 — E84 continuation checkpoint

Date: 12-02-2026. As of 22:22 PST.

- Owner: Codex, personal-codex, for ub9sc; one writer. Repo fresh clone work_E84/cert-judge, main.
- PREREG pushed a433dbc before any E84 scoring. Never edit PREREG.md.
- Local 8B running, PID 2363018, log local_Qwen3-8B_retry2.log; full F1 done, F2 underway.
- local_queue84.py waits for that exact PID then runs 14B, 32B, Coder sequentially on empty allowed GPUs. Bounded deadline 05:30 PST; no other tasks touched.
- run_api84.py batch runs DeepSeek and Kimi, 3 concurrent HTTP calls, max 600 distinct condition/items, $60 bound including $2 historic reserve. JSONL flushes each call; no keys in outputs. DeepSeek sometimes spends entire cap on reasoning and returns empty text; after queue completes, retry failed rows once with explicit thinking disabled (prospective amendment needed), preserving failures and max 2 attempts. Kimi JSON currently valid.
- scripts/test84.py passes independent synthetic metric checks, all 100 P69 prompt hashes and all 300 H4 file hashes. No human-outcome scoring executed yet.
- score84.py and render84.py implemented, not yet run. Wait until inference finishes, commit scripts before scoring, then score into results/scored and results/reproduced and assert equal numerical leaves/per-task CSV. No model selection on test.
- Need: finish inference, inspect parser/coverage, supplementary gpt-oss only if time (cached), score/reproduce/render, HANDOFF.md, LaTeX fragment/mega PDF, compare Grok Exp77 only after own results written, update indexes, secrets/diff/layout checks, commit results and push main, append STATUS DONE commit. Do not commit results.md until final work ready (task stop condition).
- Models run through vLLM are readings only, no Lean, no DT. No messages or emails, no Docs, no other clusters, no branches.
- Full home mount /dfs/scratch0 blocks agents-config pull; local rules read. Work mount has space. New vLLM uses work_E84 cache/tmp and CUDA12.8, FlashInfer sampling disabled.
- Tests/environment: work_E84/venv_vllm_new/bin/python, installed scipy/matplotlib/Levenshtein. Set OPENBLAS_NUM_THREADS=1 for scoring.
- Stop by 12-03-2026 06:09 PST; no autonomous loops after deadline.

## Event log
12-02-2026 22:22 PST | Native inference started after two launch failures; API batch active; checkpoints preserved.
