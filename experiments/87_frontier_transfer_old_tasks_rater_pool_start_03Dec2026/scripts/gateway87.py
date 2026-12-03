"""12-03-2026 bounded Stanford gateway recovery. Keys loaded inside Python only."""
import json,os,hashlib,threading,time,urllib.request,urllib.error,argparse
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from forecast87 import E,parse
URL='https://aiapi-prod.stanford.edu/';LOCK=threading.Lock()
class Runner:
 def __init__(self):
  self.key=(Path.home()/'keys/stanford_stair_bm_gateway_key.txt').read_text().strip();self.reserved=0;self.stop=False
  self.ledger=E/'results/gateway_ledger.jsonl'
  self.used=sum(json.loads(x)['budget_charge_usd'] for p in [self.ledger,E/'results/gemini_ledger.jsonl'] if p.exists() for x in p.read_text().splitlines())
  req=urllib.request.Request(URL+'model/info',headers={'Authorization':'Bearer '+self.key})
  with urllib.request.urlopen(req,timeout=30) as f:catalog=json.load(f)
  self.rates={}
  for r in catalog['data']:
   if r.get('model_name') in ['claude-opus-5-5','gpt-6.1-sol','claude-fable-5-1','gpt-6-astra']:
    info=r['model_info'];self.rates[r['model_name']]={k:info[k] for k in ['input_cost_per_token','output_cost_per_token']}
  (E/'results/gateway_prices.json').write_text(json.dumps(self.rates,indent=2))
 def call(self,model,row,probe=False):
  pr=self.rates[model];mt=1 if probe else 4096
  reserve=1.1*((len(row['system'].encode())+len(row['user'].encode())+4096)*pr['input_cost_per_token']+mt*pr['output_cost_per_token'])
  with LOCK:
   if self.stop or self.used+self.reserved+reserve>25:return {'error':'BUDGET_STOP'}
   self.reserved+=reserve
  record={'model':model,'item':row['id'],'probe':probe,'reserve_usd':reserve,'harness':'Stanford gateway OpenAI-compatible API','time':time.time()};charge=reserve
  body={'model':model,'messages':[{'role':'system','content':row['system']},{'role':'user','content':row['user']}],'max_tokens':mt,'reasoning_effort':'none' if probe else 'high'}
  try:
   req=urllib.request.Request(URL+'v1/chat/completions',data=json.dumps(body).encode(),headers={'Authorization':'Bearer '+self.key,'Content-Type':'application/json'})
   with urllib.request.urlopen(req,timeout=600) as f:cost=f.headers.get('x-litellm-response-cost');r=json.load(f)
   usage=r.get('usage',{});text=r['choices'][0]['message'].get('content') or '';tokens_cost=usage.get('prompt_tokens',0)*pr['input_cost_per_token']+usage.get('completion_tokens',0)*pr['output_cost_per_token']
   charge=max(float(cost or 0),tokens_cost) if usage else reserve
   if not usage:self.stop=True
   record.update(returned_model=r.get('model'),usage=usage,header_cost_usd=float(cost) if cost else None,rate_cost_usd=tokens_cost,text=text,status='ok',probs=parse(text))
  except urllib.error.HTTPError as e:record.update(status='http_error',http_code=e.code)
  except Exception as e:record.update(status='error',error=type(e).__name__)
  with LOCK:
   self.reserved-=reserve;self.used+=charge
   if charge>reserve:self.stop=True
   record['budget_charge_usd']=charge
   with self.ledger.open('a') as f:f.write(json.dumps(record)+'\n')
  print(model,row['id'],record['status'],'charge',round(charge,5),'total',round(self.used,5),flush=True)
  return record
 def run(self,model):
  rows=[json.loads(x) for x in (E/'results/requests.jsonl').read_text().splitlines()];cache=E/'results/cache';cache.mkdir(exist_ok=True)
  def one(row):
   key=hashlib.sha256((model+row['prompt_sha256']+'8703').encode()).hexdigest();p=cache/(key+'.json');r=json.loads(p.read_text()) if p.exists() else {'id':row['id'],'model':model,'prompt_sha256':row['prompt_sha256'],'seed':8703,'attempts':[]}
   if r.get('probs'):return
   previous=sum(x.get('harness','').startswith('Stanford gateway') for x in r['attempts'])
   for _ in range(previous,2):
    x=self.call(model,row)
    if x.get('error')=='BUDGET_STOP':return
    r['attempts'].append(x);r['probs']=x.get('probs');p.write_text(json.dumps(r))
    if r['probs']:return
    time.sleep(2)
  with ThreadPoolExecutor(8) as ex:list(ex.map(one,rows))
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--probe',action='store_true');ap.add_argument('--model');a=ap.parse_args();r=Runner()
 if a.probe:
  for m in ([a.model] if a.model else r.rates):r.call(m,{'id':'probe','system':'Return exactly OK.','user':'OK'},True)
 else:r.run(a.model)
