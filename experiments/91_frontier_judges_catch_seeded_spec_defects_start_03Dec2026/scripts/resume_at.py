#!/usr/bin/env python3
"""12-03-2026 bounded quota-reset retry, fixed bank and included CLI only."""
import argparse,datetime,json,sys,time
from zoneinfo import ZoneInfo
import run_judges as J
p=argparse.ArgumentParser();p.add_argument('--model',choices=['opus','carbon','opus_cc_su'],required=True);p.add_argument('--at',required=True);p.add_argument('--probe-mode',choices=['M1','M2'],default='M2');p.add_argument('--workers',type=int,choices=[1,2],default=1);p.add_argument('--smoke',action='store_true');a=p.parse_args()
now=lambda:datetime.datetime.now(ZoneInfo('America/Los_Angeles'))
target=datetime.datetime.fromisoformat('2026-12-03T'+a.at+':00-08:00')
print(now().isoformat(),'SCHEDULED',a.model,'at',target.isoformat(),flush=True)
delay=(target-now()).total_seconds()
if delay>0:time.sleep(delay)
assert (J.E/'BANK_FROZEN.json').exists()
bank=json.loads((J.E90/'results/defect_manifest.json').read_text());row=next(r for r in bank['items'] if r['admitted'])
status=J.one((a.model,a.probe_mode,row));print(now().isoformat(),'RESET_PROBE',status,flush=True)
if status=='ok' and not J.STOP.is_set():
 sys.argv=['run_judges.py','--models',a.model,'--modes','M2,M1','--workers',str(a.workers)]+(['--smoke'] if a.smoke else []);J.main()
print(now().isoformat(),'SCHEDULE_END',a.model,flush=True)
