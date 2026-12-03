#!/usr/bin/env python3
"""12-03-2026 rebuild the two pinned local VeriBench imports; no model calls."""
import json,subprocess
import build_bank as B
results=[]
for stem in ['heapsort_max_heapify','heapsort_build_heap']:
 p=B.E/'runtime/veribench/cs_set'/f'{stem}.lean'
 r=subprocess.run([str(B.LEAN),'-o',str(p.with_suffix('.olean')),str(p)],env=B.ENV,capture_output=True,text=True,timeout=180)
 p.with_suffix('.log').write_text(r.stdout+r.stderr)
 results.append({'date':'12-03-2026','source':str(p.relative_to(B.E)),'source_sha256':B.sha(p.read_text()),'returncode':r.returncode})
 assert r.returncode==0
(B.E/'results/runtime_12-03-2026.json').write_text(json.dumps(results,indent=2)+'\n')
print(results)
