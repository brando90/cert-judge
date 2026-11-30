# How to run experiment 71

Work from the cert-judge root. Write `PREREG.md` first. Do not look at test-set decisions until the pre-registration is on disk.

Packet (read-only; `/dfs/scratch0` may be full):

```bash
export CJ71_PACKET=/dfs/scratch0/brando9/cert-judge-exp69b/trustworthy-theorem-judges/experiments/09_prepare_packets_and_collect_human_ratings_start_28Sep2026/rating_task_packet/main_rating_task
export CJ71_PY=/lfs/mercury2/0/brando9/miniconda/bin/python
export CJ71_VLLM=/lfs/mercury2/0/brando9/.venvs/jfe/bin/python
export CJ71_KEY=/dfs/scratch0/brando9/keys/openai_bm_key_koyejolab.txt
```

## 71A, $0, no model calls

```bash
$CJ71_PY experiments/71_reasoning_and_ensemble_proper_score/scripts/eval_71a.py \
  --forecasts experiments/69_proxy_target_proper_score/69b/results/forecasts_all_measured.jsonl \
  --out experiments/71_reasoning_and_ensemble_proper_score/results/eval_71a.json
```

## 71B scorer

Dry-run (no packet, no key):

```bash
$CJ71_PY experiments/71_reasoning_and_ensemble_proper_score/scripts/score_reasoning_native6.py \
  --dry-run --out experiments/71_reasoning_and_ensemble_proper_score/results/forecasts_dry_run.jsonl
```

SNAP Qwen3-8B, $0, only if `nvidia-smi` shows at least two completely free GPUs and `HF_HUB_OFFLINE=1` can load the snapshot:

```bash
export HF_HOME=/lfs/mercury2/0/brando9/.cache/huggingface
export HF_HUB_OFFLINE=1
export VLLM_USE_FLASHINFER_SAMPLER=0
export VLLM_ATTENTION_BACKEND=FLASH_ATTN
export CJ71_TP=2
$CJ71_VLLM experiments/71_reasoning_and_ensemble_proper_score/scripts/score_reasoning_native6.py \
  --backend vllm --model Qwen/Qwen3-8B --judge snap_qwen3_8b_cot \
  --packet-root "$CJ71_PACKET" --tp "$CJ71_TP" \
  --out experiments/71_reasoning_and_ensemble_proper_score/results/forecasts_snap_qwen3_8b_cot.jsonl
```

OpenAI, shared $40 cap (ledger is cumulative):

```bash
LEDGER=experiments/71_reasoning_and_ensemble_proper_score/results/spend_ledger.json
$CJ71_PY experiments/71_reasoning_and_ensemble_proper_score/scripts/score_reasoning_native6.py \
  --backend openai --model gpt-4.1 --judge api_gpt_4_1_cot \
  --api-key-file "$CJ71_KEY" --cap 40 --ledger "$LEDGER" \
  --packet-root "$CJ71_PACKET" \
  --out experiments/71_reasoning_and_ensemble_proper_score/results/forecasts_api_gpt_4_1_cot.jsonl

$CJ71_PY experiments/71_reasoning_and_ensemble_proper_score/scripts/score_reasoning_native6.py \
  --backend openai --model gpt-5.4 --judge api_gpt_5_4_cot \
  --api-key-file "$CJ71_KEY" --cap 40 --ledger "$LEDGER" \
  --packet-root "$CJ71_PACKET" \
  --out experiments/71_reasoning_and_ensemble_proper_score/results/forecasts_api_gpt_5_4_cot.jsonl
```

## 71B evaluation and combined ensemble

```bash
$CJ71_PY experiments/71_reasoning_and_ensemble_proper_score/scripts/eval_71b.py \
  --forecasts experiments/71_reasoning_and_ensemble_proper_score/results/forecasts_*_cot.jsonl \
  --baseline-forecasts experiments/69_proxy_target_proper_score/69b/results/forecasts_all_measured.jsonl \
  --out-dir experiments/71_reasoning_and_ensemble_proper_score/results
```

## Tests

```bash
$CJ71_PY -m pytest experiments/71_reasoning_and_ensemble_proper_score/tests/test_71.py -q
```
