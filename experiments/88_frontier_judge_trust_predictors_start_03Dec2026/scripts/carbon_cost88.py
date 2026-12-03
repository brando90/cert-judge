"""12-03-2026 Carbon input-only cost audit; countTokens makes no forecast."""
import urllib.request,json,concurrent.futures,datetime
from pathlib import Path
from run88 import E,SUFFIX
key=(Path.home()/'keys/gemini_allen_key.txt').read_text().strip()
rows=[json.loads(l) for l in (E/'results/requests.jsonl').read_text().splitlines()]
def one(r):
 p=r['system']+'\n\n'+r['user']+'\n\n'+SUFFIX[0]+' Replicate seed label: 8800. Do not use tools.'
 body={'contents':[{'parts':[{'text':p}]}]}
 try:
  req=urllib.request.Request('https://generativelanguage.googleapis.com/v1beta/models/gemini-4-carbon:countTokens',data=json.dumps(body).encode(),headers={'x-goog-api-key':key,'Content-Type':'application/json'})
  with urllib.request.urlopen(req,timeout=45) as x:d=json.load(x)
  return {'id':r['id'],'input_tokens':d['totalTokens']}
 except Exception as e:return {'id':r['id'],'error_type':type(e).__name__}
with concurrent.futures.ThreadPoolExecutor(8) as p:out=list(p.map(one,rows))
z={'date':datetime.datetime.now().astimezone().isoformat(),'harness':'Google API countTokens, no generation','model':'gemini-4-carbon','price_source':'https://aistudio.google.com/docs/pricing','input_usd_per_million':4,'output_including_thinking_usd_per_million':20,'rows':out,'input_only_usd_five_replicates_approx':sum(x.get('input_tokens',0) for x in out)*5*4e-6}
(E/'results/carbon_input_cost.json').write_text(json.dumps(z,indent=2));print('completed',len([x for x in out if 'input_tokens' in x]),'input_only_usd',z['input_only_usd_five_replicates_approx'])
