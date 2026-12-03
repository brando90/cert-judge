# 12-02-2026 — E84 amendments and implementation receipts

Date: 12-02-2026. As of 22:17 PST. No E84 human-outcome evaluation yet.

- The PREREG header's 22:17 PST was typed ahead of the actual push at approximately 22:13 PST; the Git timestamp and STATUS receipt govern. PREREG bytes remain unchanged.
- vLLM 0.34.0 initialization failed before inference: FlashInfer sampling compilation used CUDA 12.4 and rejected --compress-mode=size. Recovery sets VLLM_USE_FLASHINFER_SAMPLER=0 and CUDA_HOME=/usr/local/cuda-12.8; same model, prompt, precision and decoding.
- API one-item probes with top_logprobs=20 returned HTTP 400. Connectivity probes with top_logprobs=5 succeeded for DeepSeek V4.1 Flash 1017 and Kimi K3. Use top-5, record truncated support; these are diagnostic F1 forecasts, excluded from primary H2. Retry the four failed item-condition requests once; retain failed records. Astra and Opus gateway one-token probes returned no logprobs, so no frontier F1 batch is eligible. Existing frontier F2 retained.
- Gateway /model/info reports USD/token rates: DeepSeek input 0.000000225, output 0.0000018; Kimi input 0.0000045, output 0.0000225. Budget reserves use UTF-8 bytes plus 2048 overhead as token upper bound, max output tokens, and a 1.1 multiplier; actual charge is maximum of response cost and usage times rates. Missing cost stops dispatch. HTTP failure reserves are conservatively charged; historic probes including four new connectivity calls covered by $2 reserve, actual historic usage unavailable in scratch scripts/logs. No bulk calls until one-item probes returned cost evidence. Expected actual batch cost below $25, hard $60 total.

- 22:18 PST: second local launch loaded weights but produced zero forecasts: transformers 5 returned a dictionary from apply_chat_template. Explicit return_dict=False restores token-ID list. Empty output retained in logs; retry unchanged scientific configuration.

- 22:25 PST, before any human-outcome scoring: Qwen3-8B F2 includes JSON probability vectors summing to 0.95, failing the frozen 0.02 tolerance. Retain those failures in primary F2. Add a separately labeled F2_renorm sensitivity that normalizes any six finite nonnegative entries with positive sum and a valid scalar; no imputation or primary-verdict change. This uses saved responses, zero new calls, and isolates parser tolerance from forecast quality.

- 22:25 PST, no outcome scoring yet: after the first batch ended at conservative charge $18.705708, retry unsuccessful API rows once with DeepSeek thinking={type: disabled}. Some DeepSeek responses used all 1024 output tokens as hidden reasoning despite reasoning_effort=none. Same prompts/output cap/temperature, at most two requests per item-condition. Successful rows are never rerun; original failed outputs retained.

- 22:27 PST: API recovery ended at conservative charge $19.405639, below $60. The explicit thinking field was rejected by the gateway on most retries; no third attempts. Incomplete DeepSeek conditions remain unmeasured in primary all-file comparisons.
- H4 input audit passed all 300 file hashes against TTJ Exp28. Original whole request bundle is absent in this clone; rebuilt text is from the committed builder. Frozen input/code hashes are recorded before scoring in results/frozen_inputs.json.

- 22:30 PST, before outcome scoring: primary local selection and H1/H2 decisions use the three explicitly named primary Qwen3 models (8B, 14B, 32B). Coder is supplemental and receives its own exploratory comparisons; it cannot retroactively replace a primary candidate.

- 12-02-2026 22:43:21 PST: hardware-only scheduling amendment, before outcome scoring. Permit the supplemental Qwen3-Coder run concurrently on a separately verified idle allowed GPU while Qwen3-32B continues. The original one-model-at-a-time hardware policy is relaxed to use idle GPU3; model, bfloat16 precision, prompts, decoding, primary membership and decision rules are unchanged. The sequential queue skips Coder if its output/receipt already exists.

- 12-02-2026 22:52 PST, before outcome scoring: implementation clarification for the registered F3 scalar extraction. A valid integer final_score_0_5 remains usable for F3 even when the same JSON fails F2 probability normalization. Extract scalar independently, without filling missing scores; derive F3 from cached H4 scalars too. Primary frontier pool remains the original three F2 forecasts, and primary F2/H2 rules are unchanged.
