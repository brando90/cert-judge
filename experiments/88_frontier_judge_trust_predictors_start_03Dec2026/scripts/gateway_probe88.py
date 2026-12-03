"""12-03-2026 Two counted one-token connectivity probes, $2 conservative total reservation."""
import urllib.request,urllib.error,json,datetime,time
from pathlib import Path
E=Path(__file__).resolve().parents[1];out=E/'results/gateway_probes.json'
assert not out.exists(),'Do not repeat completed probes.'
key=(Path.home()/'keys/stanford_stair_bm_gateway_key.txt').read_text().strip()
rows=[]
for model in ['gpt-6.1-sol','claude-fable-5-1']:
 row={'date':datetime.datetime.now().astimezone().isoformat(),'model':model,'harness':'Stanford gateway chat completions','max_tokens':1,'reserve_usd':1.0,'budget_charge_usd':1.0}
 body={'model':model,'messages':[{'role':'user','content':'Reply with only OK.'}],'max_tokens':1}
 try:
  req=urllib.request.Request('https://aiapi-prod.stanford.edu/v1/chat/completions',data=json.dumps(body).encode(),headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
  with urllib.request.urlopen(req,timeout=45) as r:
   cost=r.headers.get('x-litellm-response-cost');d=json.load(r)
  ch=d['choices'][0];row.update(status='answered' if (ch.get('message') or {}).get('content') else 'empty_or_truncated',usage=d.get('usage'),returned_model=d.get('model'),finish_reason=ch.get('finish_reason'),response=(ch.get('message') or {}).get('content'),cost_usd=float(cost) if cost is not None else None)
  if cost is not None:row['budget_charge_usd']=float(cost)
 except urllib.error.HTTPError as e:row.update(status='http_error',http_code=e.code)
 except Exception as e:row.update(status='failed',error_type=type(e).__name__)
 rows.append(row);out.write_text(json.dumps(rows,indent=2)+'\n');print(model,row['status'],'budget_charge_usd',row['budget_charge_usd'],flush=True)
 if sum(x['budget_charge_usd'] for x in rows)>2:break
