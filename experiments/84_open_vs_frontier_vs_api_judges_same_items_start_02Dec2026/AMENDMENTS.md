# 12-02-2026 — E84 amendments and implementation receipts

Date: 12-02-2026. As of 22:17 PST. No E84 human-outcome evaluation yet.

- The PREREG header's 22:17 PST was typed ahead of the actual push at approximately 22:13 PST; the Git timestamp and STATUS receipt govern. PREREG bytes remain unchanged.
- vLLM 0.34.0 initialization failed before inference: FlashInfer sampling compilation used CUDA 12.4 and rejected --compress-mode=size. Recovery sets VLLM_USE_FLASHINFER_SAMPLER=0 and CUDA_HOME=/usr/local/cuda-12.8; same model, prompt, precision and decoding.
- API one-item probes with top_logprobs=20 returned HTTP 400. Connectivity probes with top_logprobs=5 succeeded for DeepSeek V4.1 Flash 1017 and Kimi K3. Use top-5, record truncated support; these are diagnostic F1 forecasts, excluded from primary H2. Retry the four failed item-condition requests once; retain failed records. Astra and Opus gateway one-token probes returned no logprobs, so no frontier F1 batch is eligible. Existing frontier F2 retained.
- Gateway /model/info reports USD/token rates: DeepSeek input 0.000000225, output 0.0000018; Kimi input 0.0000045, output 0.0000225. Budget reserves use UTF-8 bytes plus 2048 overhead as token upper bound, max output tokens, and a 1.1 multiplier; actual charge is maximum of response cost and usage times rates. Missing cost stops dispatch. HTTP failure reserves are conservatively charged; historic probes including four new connectivity calls covered by $2 reserve, actual historic usage unavailable in scratch scripts/logs. No bulk calls until one-item probes returned cost evidence. Expected actual batch cost below $25, hard $60 total.

- 22:18 PST: second local launch loaded weights but produced zero forecasts: transformers 5 returned a dictionary from apply_chat_template. Explicit return_dict=False restores token-ID list. Empty output retained in logs; retry unchanged scientific configuration.
