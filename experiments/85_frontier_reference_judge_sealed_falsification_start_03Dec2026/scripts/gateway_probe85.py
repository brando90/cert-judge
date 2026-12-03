"""12-03-2026 one-output-token Stanford gateway probes; keys stay inside Python."""
import urllib.request,urllib.error,json,time
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
E=Path(__file__).resolve().parents[1];key=(Path.home()/'keys/stanford_stair_bm_gateway_key.txt').read_text().strip();out=[]
for model,ir,orr in [('claude-opus-5-5',2e-6,5e-6),('gpt-6.1-sol',1e-6,5e-6),('claude-fable-5-1',5e-6,25e-6)]:
 row={'date':'12-03-2026','model':model,'harness':'Stanford gateway OpenAI-compatible API','input_rate':ir,'output_rate':orr,'reserve_usd':.02};t=time.time()
 try:
  body={'model':model,'messages':[{'role':'user','content':'Reply OK.'}],'max_tokens':1}
  req=urllib.request.Request('https://aiapi-prod.stanford.edu/v1/chat/completions',data=json.dumps(body).encode(),headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
  with urllib.request.urlopen(req,timeout=60) as r:cost=r.headers.get('x-litellm-response-cost');d=json.load(r)
  u=d.get('usage',{});row.update(status='ok',usage=u,response=d['choices'][0]['message'].get('content'),returned_model=d.get('model'),header_cost_usd=float(cost) if cost is not None else None,cost_usd=max(float(cost or 0),u.get('prompt_tokens',0)*ir+u.get('completion_tokens',0)*orr))
 except urllib.error.HTTPError as e:row.update(status='http_error',http_code=e.code,cost_usd=.02)
 except Exception as e:row.update(status='error',error_type=type(e).__name__,cost_usd=.02)
 row['seconds']=time.time()-t;out.append(row);(E/'logs/gateway_probes_12-03-2026.json').write_text(json.dumps(out,indent=2)+'\n');print(model,row['status'],row.get('response'),row['cost_usd'],flush=True)
