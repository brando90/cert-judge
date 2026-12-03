export HF_HOME=/lfs/mercury2/0/brando9/cj-exp77-1202/hf VLLM_WORKER_MULTIPROC_METHOD=spawn VLLM_USE_FLASHINFER_SAMPLER=0
PY=/lfs/mercury2/0/brando9/uv_envs/jv_vllm/bin/python
CUDA_VISIBLE_DEVICES=0,1,2,3 $PY run77.py --lane vllm_verbal:openai/gpt-oss-20b --requests requests_h4_all175.jsonl --out out/vllm_verbal_gpt_oss_20b.jsonl --tp 4 --max-len 65536 --max-tokens 16384 --retry-failed > logs/retry_oss2.log 2>&1
echo RETRY_OSS2_DONE >> logs/retry_oss2.log
CUDA_VISIBLE_DEVICES=0,1,2,3 $PY run77.py --lane vllm_verbal:Qwen/Qwen3-8B --requests requests_h4_all175.jsonl --out out/vllm_verbal_qwen3_8b.jsonl --tp 4 --max-len 40960 --max-tokens 4096 --retry-failed > logs/retry_qv2.log 2>&1
echo RETRY_QV2_DONE >> logs/retry_qv2.log
