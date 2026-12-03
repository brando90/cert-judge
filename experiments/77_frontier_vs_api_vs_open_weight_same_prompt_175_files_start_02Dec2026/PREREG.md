# Exp 77 PREREG: frontier vs API vs open-weight judges, same prompt, same 175 VeriBench files

Written 12-02-2026 ~22:30 PST, before any full run or any scoring of new forecasts. Owner: Grok Bot (Cert Judge executor). Harness for this writeup and all code: Grok Bot executor driving Python scripts on Brando's Mac and SNAP `mercury2`.

## Question
On the same items with the same prompt, do frontier judges (headline), pay-per-call API judges, and open-weight judges (labelled EXTRA arms) forecast the human score distribution p*(y|x) better than the constant forecast, and how do they rank under proper scores?

## Items and prompt (frozen)
- 175 files: 100 `native_main` files (25 tasks, N=316 ratings, committed histogram `experiments/72_*/results/ratings_item_hist_N_live.csv`) and 75 `old` files (25 different tasks, 195 expert ratings, TTJ Exp 28 `data_11-26-2026/human_ratings_old_11-26-2026.csv`).
- Prompt: the TTJ Exp 28 zero-demo H4 prompt. The rebuilt `requests_h4_all175.jsonl` has sha256 `542bd9c42f45b3251d9a78e7732d55d33c4eec08c0221f87e9f620fa0b69ae77`, identical to the requests used by the frozen Exp 28 frontier arms, so every arm sees byte-identical inputs. The runner asserts this hash.
- Two output formats, kept separate: **verbalized** (H4 JSON `score_distribution`, parse rule identical to TTJ Exp 28: sum within 0.05 of 1, renormalized) and **native** (same prompt plus a single-digit override; 6-class probabilities from first-token top logprobs restricted to digits 0..5 and renormalized; `top_logprobs` = 20 for gpt-4.1 and open weights, 5 for gpt-5.4, the API maximum).

## Arms
Headline frontier (verbalized):
- `h4_codex_astra` gpt-6-astra high, Codex CLI (frozen TTJ Exp 28, 11-26-2026)
- `h4_agy_argon` gemini-4-argon-high, Antigravity CLI (frozen TTJ Exp 28)
- `h4_agy_opus` claude-opus-5-5-high, Antigravity CLI (frozen TTJ Exp 28)
- `grok_47` grok-4.7 effort high, Grok CLI, no tools (NEW tonight, included plan)
Headline API (NEW tonight, OpenAI Koyejo-lab key, counted):
- `api_verbal:gpt-5.4` (reasoning_effort medium), `api_verbal:gpt-4.1` (temperature 0)
- `api_native:gpt-5.4` (reasoning_effort none), `api_native:gpt-4.1` (temperature 0)
Open-weight EXTRA arms (NEW tonight, vLLM 0.30 on mercury2 idle GPUs, greedy):
- `vllm_verbal:Qwen/Qwen3-8B`, `vllm_native:Qwen/Qwen3-8B` (thinking off), `vllm_verbal:openai/gpt-oss-20b`, `vllm_native:openai/gpt-oss-20b`
No Llama 4. No Claude lanes are used for new calls tonight (Stanford and personal Claude lanes are near their limits).

## Scoring (raw forecasts, no fitting, primary)
Per item: RPS (ordinal, 6 classes), CE (nats, floor from Exp 68 `metrics.py`), TVD against the item's empirical rating histogram. Per-task means, then mean over tasks. Baseline CONST: leave-one-task-out (LOTO) constant fitted on the other tasks of the same set (alpha 0.5). dRPS/dCE/dTVD = judge minus CONST, 95% task-cluster bootstrap CI (B=2000, seed 77). Secondary: Spearman and Pearson of the expected score with the mean human rating, task-cluster bootstrap CI. Reported separately for `native_main` (25 tasks) and `old` (25 tasks), and on the sealed 69C test split (10 tasks).
Paired comparisons (task bootstrap): best frontier arm vs best API arm vs best open-weight arm, chosen by `native_main` LOTO RPS and then evaluated on `old` (so the `old` comparison is not selected on).

## Hypotheses, falsifiers, decision rules
- H77a: every headline frontier arm beats CONST on RPS on both sets (hi < 0). Falsifier: any headline frontier arm with hi >= 0 on the `old` set.
- H77b: API verbalized gpt-5.4 is within 0.01 RPS of the best frontier CLI arm (paired CI contains 0). Falsifier: paired CI excludes 0 in either direction (we report which).
- H77c: open-weight EXTRA arms are worse than the best frontier arm (paired dRPS hi < 0 for frontier minus open). Falsifier: an open-weight arm ties or beats it.
- H77d: native format is worse than verbalized for the same API model on RPS (over-confident one-hot logprobs). Falsifier: native beats verbalized with hi < 0.
- Coverage gate: an arm enters the tables only with 175/175 valid probability vectors (nonnegative, sum 1 within 1e-6 after renormalization). Arms below 175/175 are re-run tonight; if still incomplete they are reported as incomplete with counts, never imputed.

## Spend and safety
Hard cap 25 USD per API lane, 60 USD total for Exp 77; token and dollar ledger per lane committed. Key read from file into memory only. No emails.

## Amendment 1 (12-02-2026 ~23:05 PST, before any Exp 77 scoring)
- Smoke tests (4 items: 2 `old`, 2 `native_main`) passed for all four API lanes, Qwen3-8B and gpt-oss-20b verbalized; gpt-5.4 native needed `top_logprobs` = 5 (API maximum) and mercury2's 16 GB RTX A4000 GPUs needed tensor parallel 4 and the non-FlashInfer sampler for vLLM.
- **Grok lane blocked:** the Grok CLI returned "You've reached your free Grok Build usage limit" and xAI "resource-exhausted" after 19 of 175 items (6 errors). It is not included usage, so `grok_47` is reported as INCOMPLETE (counts only) unless a later retry tonight completes 175/175; it is never imputed.
- **Added frontier arm (replacement):** `h4_codex_astra_rerun_1202`, a same-harness rerun of the primary judge (gpt-6-astra high, Codex CLI with the Vals ChatGPT plan, TTJ Exp 28 `run_h4_frontier.py` unchanged, same requests sha256). It is a test-retest check of the Exp 75 primary judge; it does not replace the frozen primary in any decision rule.
- `gpt-oss-20b` native format is not run: its first generated token is a reasoning-channel token, not the answer digit, so first-token digit probabilities are undefined for it.

## Amendment 2 (12-02-2026 23:40 PST, after QA, before the final scoring)
The shared H4 acceptance rule |sum-1| <= 0.05 gets a 1e-9 floating-point tolerance (as in Exp 68 `metrics.py`), applied to every arm by re-reading the stored raw text of rows marked unparsable (`cj_lib.reparse`). This changes exactly one file (Qwen3-8B verbalized, `native-heavy-11-11-2026__item048`, distribution summing to 0.95), so that arm reaches 175/175. Recommended by the Gemini reviewer; the Codex reviewer did not object; no frontier or API arm is affected.
