"""12-03-2026 Read-only frontier recovery inventory; never save provider configuration."""
from pathlib import Path
import urllib.request,json,datetime,concurrent.futures
E=Path(__file__).resolve().parents[1]
def one(kind):
 try:
  if kind=='google':
   key=(Path.home()/'keys/gemini_allen_key.txt').read_text().strip();url='https://generativelanguage.googleapis.com/v1beta/models';headers={'x-goog-api-key':key}
  else:
   key=(Path.home()/'keys/stanford_stair_bm_gateway_key.txt').read_text().strip();url='https://aiapi-prod.stanford.edu/model/info?model=gpt-6.1-sol';headers={'Authorization':'Bearer '+key}
  with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=40) as r:d=json.load(r)
  if kind=='google':out={'models':[{'name':x.get('name'),'displayName':x.get('displayName')} for x in d.get('models',[]) if any(z in x.get('name','').lower() for z in ['carbon','argon','gemini-4'])]}
  else:
   # Explicit allowlist prevents key-bearing litellm_params or provider secrets from leaving memory.
   out={'models':[{'model_name':x.get('model_name'),'rates':{k:v for k,v in x.get('model_info',{}).items() if k in ['input_cost_per_token','output_cost_per_token','cache_read_input_token_cost','max_input_tokens','max_output_tokens','mode']}} for x in d.get('data',[]) if x.get('model_name')=='gpt-6.1-sol']}
  out.update(status='ok')
 except Exception as e:out={'status':'failed','error_type':type(e).__name__}
 return kind,out
with concurrent.futures.ThreadPoolExecutor(2) as p:d=dict(p.map(one,['google','stanford_sol_rates']))
d['date']=datetime.datetime.now().astimezone().isoformat();(E/'results/recovery_inventory.json').write_text(json.dumps(d,indent=2));print(json.dumps(d))
