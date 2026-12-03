"""12-02-2026 E84 bounded Stanford gateway judge calls; no outcome scoring."""
import json, os, time, urllib.request, urllib.error, threading, math, argparse
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from zoneinfo import ZoneInfo
import numpy as np
from prompts84 import build_all, EXP
from run_local84 import parse_json
URL='https://aiapi-prod.stanford.edu/'
MODELS={'DeepSeek V4.1 Flash 1017':(0.225e-6,1.8e-6),'Kimi K3':(4.5e-6,22.5e-6)}
class Runner:
 def __init__(self):
  self.key=Path(os.path.expanduser('~/keys/stanford_stair_bm_gateway_key.txt')).read_text().strip()
  self.lock=threading.Lock(); self.used=2.; self.reserved=0.; self.stop=False
  self.path=EXP/'results/api_forecasts.jsonl'; self.done=set(); self.attempts={}
  if self.path.exists():
   for line in self.path.read_text().splitlines():
    r=json.loads(line); self.used+=r['budget_charge_usd']; k=(r['model'],r['condition'],r['item_id']); self.attempts[k]=self.attempts.get(k,0)+1
    if r['status']=='ok' or self.attempts[k]>=2: self.done.add(k)
 def call(self,model,condition,r):
  key=(model,condition,r['item_id'])
  if key in self.done:return
  f1=condition.endswith('F1'); cap=1 if f1 else 1024; ir,orr=MODELS[model]
  # UTF-8 byte count is a conservative token upper bound, plus protocol overhead.
  reserve=1.1*((len(r['system'].encode())+len(r['user'].encode())+2048)*ir+cap*orr)
  with self.lock:
   if self.stop or reserve>1 or self.used+self.reserved+reserve>60:return
   self.reserved+=reserve
  row={k:r[k] for k in ('item_id','task','prompt_sha256')}; row.update(model=model,condition=condition,harness='Stanford gateway OpenAI-compatible API',date=datetime.now(ZoneInfo('America/Los_Angeles')).isoformat())
  body={'model':model,'messages':[{'role':'system','content':r['system']},{'role':'user','content':r['user']}],'temperature':0,'max_tokens':cap,'reasoning_effort':'none'}
  if model.startswith('DeepSeek'):body['thinking']={'type':'disabled'}
  if f1:body.update(logprobs=True,top_logprobs=5)
  start=time.time(); charge=reserve
  try:
   req=urllib.request.Request(URL+'v1/chat/completions',data=json.dumps(body).encode(),headers={'Authorization':'Bearer '+self.key,'Content-Type':'application/json'})
   with urllib.request.urlopen(req,timeout=120) as response:
    cost=response.headers.get('x-litellm-response-cost'); d=json.load(response)
   u=d.get('usage',{}); usage_cost=u.get('prompt_tokens',0)*ir+u.get('completion_tokens',0)*orr
   row.update(usage=u,cost_usd=float(cost) if cost is not None else None,rate_cost_usd=usage_cost,returned_model=d.get('model'))
   charge=max(float(cost),usage_cost) if cost is not None else reserve
   if cost is None:
    with self.lock:self.stop=True
   ch=d['choices'][0]; text=ch['message'].get('content') or ''; row.update(text=text,finish_reason=ch.get('finish_reason'),status='ok')
   if f1:
    content=(ch.get('logprobs') or {}).get('content') or []
    top=content[0].get('top_logprobs',[]) if content else []
    mass=np.zeros(6); found=set(); lp=[]
    for q in top:
     token=q['token'].strip()
     if token in list('012345'):
      mass[int(token)]+=math.exp(q['logprob']); found.add(int(token)); lp.append({'token':q['token'],'logprob':q['logprob']})
    row.update(digit_mass=float(mass.sum()),digit_support=len(found),digit_logprobs=lp,truncated_support=len(found)<6)
    if not mass.sum():raise ValueError('no_digit_logprob_mass')
    row['probs']=(mass/mass.sum()).tolist()
   else:
    p,s,total=parse_json(text); row.update(probs=p,score=s,original_sum=total)
  except urllib.error.HTTPError as e:
   row.update(status='http_error',http_code=e.code) # no raw HTTP response or secret-bearing exception
  except Exception as e:
   row.update(status='failed',error_type=type(e).__name__,error=str(e)[:100] if isinstance(e,(ValueError,KeyError)) else 'request_or_parse_failure')
  row.update(wall_seconds=time.time()-start,budget_charge_usd=charge,reserve_usd=reserve)
  with self.lock:
   self.reserved-=reserve; self.used+=charge
   if charge>reserve:self.stop=True
   with self.path.open('a') as f:f.write(json.dumps(row)+'\n')
   print(model,condition,r['item_id'],row['status'],'budget_used',round(self.used,4),flush=True)
 def run(self,limit):
  prompts=build_all()
  for model in MODELS:
   for condition in ['PH4_F1','PH4_F2','P69_F1']:
    with ThreadPoolExecutor(max_workers=3) as pool:
     list(pool.map(lambda r:self.call(model,condition,r),prompts[condition][:limit]))
  print('DONE budget charge incl $2 historical reserve',self.used,flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--limit',type=int,default=100);a=p.parse_args();Runner().run(a.limit)
