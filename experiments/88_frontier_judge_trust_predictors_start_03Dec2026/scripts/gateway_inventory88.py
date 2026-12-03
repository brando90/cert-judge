"""12-03-2026 Read-only existing Stanford model catalogue, no generation."""
import urllib.request,json,datetime
from pathlib import Path
E=Path(__file__).resolve().parents[1]
key=(Path.home()/'keys/stanford_stair_bm_gateway_key.txt').read_text().strip()
try:
 req=urllib.request.Request('https://aiapi-prod.stanford.edu/v1/models',headers={'Authorization':'Bearer '+key})
 with urllib.request.urlopen(req,timeout=40) as r:d=json.load(r)
 names=[x['id'] for x in d.get('data',[]) if any(y in x.get('id','').lower() for y in ['astra','sol','opus','fable','carbon','argon','grok'])]
 out={'date':datetime.datetime.now().astimezone().isoformat(),'status':'ok','models':names,'generation_calls':0,'paid_usd':0}
except Exception as e:out={'date':datetime.datetime.now().astimezone().isoformat(),'status':'failed','error_type':type(e).__name__,'generation_calls':0,'paid_usd':0}
(E/'results/gateway_inventory.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
