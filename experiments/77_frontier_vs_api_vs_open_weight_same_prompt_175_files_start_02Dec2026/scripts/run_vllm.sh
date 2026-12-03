#!/bin/bash
# usage: run_vllm.sh <gpu> <lane> <name>   (smoke on 4 items, validity check, then full 175)
set -u
cd /lfs/mercury2/0/brando9/cj-exp77-1202
export HF_HOME=/lfs/mercury2/0/brando9/cj-exp77-1202/hf CUDA_VISIBLE_DEVICES=$1 VLLM_WORKER_MULTIPROC_METHOD=spawn
PY=/lfs/mercury2/0/brando9/uv_envs/jv_vllm/bin/python
$PY run77.py --lane "$2" --requests requests_h4_all175.jsonl --out smoke/$3.jsonl --limit 4 --max-len 32768 > logs/$3_smoke.log 2>&1
ok=$($PY -c "import json;print(sum(1 for l in open('smoke/$3.jsonl') if json.loads(l)['status']=='ok'))")
echo "SMOKE $3 ok=$ok/4" >> logs/$3_smoke.log
if [ "$ok" -ge 3 ]; then $PY run77.py --lane "$2" --requests requests_h4_all175.jsonl --out out/$3.jsonl --max-len 32768 > logs/$3.log 2>&1; echo "EXIT $?" >> logs/$3.log; else echo "SMOKE FAILED, full run skipped" >> logs/$3_smoke.log; fi
