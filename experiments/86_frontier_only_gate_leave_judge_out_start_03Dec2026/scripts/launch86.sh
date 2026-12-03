#!/bin/bash
# 12-03-2026 E86 recovery launcher; bounded calls; no Antigravity or new Fable calls.
set -euo pipefail
cd "$(dirname "$0")"
if [ -f ../results/frozen_forecasts.json ]; then
  echo 'Forecasts frozen: inference is closed. Run score86.py to reproduce.'
  exit 1
fi
export TMPDIR=/lfs/skampere1/0/brando9/at3866/work_E86/tmp
setsid nohup python3 -u run86.py --configs C01_astra_PF,C02_astra_RS,C03_astra_COT --workers 8 --retries 1 --timeout 600 >> ../logs/recovery_astra_12-03-2026.log 2>&1 < /dev/null &
setsid nohup python3 -u gateway86.py >> ../logs/recovery_opus_gateway_12-03-2026.log 2>&1 < /dev/null &
