"""12-03-2026 dated, bounded analysis wrapper; no network or model calls."""
import argparse,hashlib,json,os,subprocess,sys
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
E=Path(__file__).resolve().parents[1];CJ=E.parents[1]
def now():return datetime.now(ZoneInfo('America/Los_Angeles')).isoformat()
a=argparse.ArgumentParser();a.add_argument('--out',default='results');z=a.parse_args()
r=json.loads((E/'FORECAST_PUSHED.json').read_text());assert r['pushed'] is True
committed=subprocess.check_output(['git','show',r['commit']+':'+str((E/'FORECAST_FREEZE.json').relative_to(CJ))],cwd=CJ)
assert hashlib.sha256(committed).hexdigest()==r['freeze_sha256']
env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
print(now(),'START deterministic CPU fit/rescore',z.out,'freeze_commit',r['commit'],flush=True)
p=subprocess.run([sys.executable,str(E/'scripts/analyze85.py'),'--run','--out',z.out],env=env,cwd=CJ,timeout=1800)
print(now(),'END deterministic CPU fit/rescore',z.out,'exit',p.returncode,flush=True);sys.exit(p.returncode)
