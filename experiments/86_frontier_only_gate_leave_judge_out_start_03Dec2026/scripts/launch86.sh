#!/bin/bash
# 12-03-2026 Exp 86 launcher: one detached process per configuration; logs in ../logs/run_<cfg>.log
cd "$(dirname "$0")"
for c in C01_astra_PF C02_astra_RS C03_astra_COT C04_opus_PF C05_opus_RS C06_opus_PW C12_grok_PF; do
  setsid nohup python3 run86.py --configs $c --workers 8 >> ../logs/run_$c.log 2>&1 < /dev/null &
done
for c in C07_carbon_PF C08_carbon_COT C09_neon_PF C10_neon_PW C11_sonnet_PF C13_sonnet_RS; do
  setsid nohup python3 run86.py --configs $c --workers 6 >> ../logs/run_$c.log 2>&1 < /dev/null &
done
setsid nohup python3 run86.py --configs X_fable_PF --splits test --workers 8 --cap-usd 12 >> ../logs/run_X_fable_PF.log 2>&1 < /dev/null &
