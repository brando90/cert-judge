"""12-03-2026 bounded Stanford gateway forecasts; locked reservation ledger, $25 total cap."""
import argparse,concurrent.futures,hashlib,json,os,threading,time,urllib.request,urllib.error
from pathlib import Path
from infer85 import parse,now,E
LOCK=threading.Lock()
class Runner:
 def __init__(self):
  self.key=(Path.home()/'keys/stanford_stair_bm_gateway_key.txt').read_text().strip();self.path=E/'gateway_ledger.json';self.reserved=0.;self.stop=False
  if self.path.exists():self.ledger=json.loads(self.path.read_text())
  else:
   probes=json.loads((E/'logs/gateway_probes_12-03-2026.json').read_text());self.ledger={'date':'12-03-2026','cap_usd':25.,'spent_or_reserved_unknown_usd':sum(r['cost_usd'] for r in probes),'probe_receipts':probes,'calls':[]}
 def call(self,ref,row,probe=False):
  model={'R1':'gpt-6-astra','R2':'claude-opus-5-5','R4':'gpt-6.1-sol','R5':'claude-fable-5-1'}[ref];ir,orr={'R1':(5e-6,25e-6),'R2':(2e-6,5e-6),'R4':(1e-6,5e-6),'R5':(5e-6,25e-6)}[ref]
  cap=1 if probe else 4096;system='' if probe else row['system'];user='Reply OK.' if probe else row['user'];reserve=1.1*((len(system.encode())+len(user.encode())+2048)*ir+cap*orr)
  key=hashlib.sha256(f"{model}|{row['prompt_sha256']}|{row['seed']}".encode()).hexdigest();path=E/'forecasts'/f'{key}.json'
  if path.exists():
   rec=json.loads(path.read_text())
   if rec.get('status')=='ok':return 'cached'
   if sum(a.get('gateway',False) for a in rec.get('attempts',[]))>=2:return 'failed_exhausted'
  else:rec={'date':'12-03-2026','ref':ref,'model':model,'id':row['id'],'task':row['task'],'set':row['set'],'seed':row['seed'],'prompt_sha256':row['prompt_sha256'],'attempts':[]}
  previous=rec.get('harness','gateway')
  for a in rec['attempts']:a.setdefault('harness',previous)
  rec['harness']='Stanford gateway API';attempt={'started':now(),'gateway':True,'harness':'Stanford gateway API'}
  with LOCK:
   if self.stop or self.ledger['spent_or_reserved_unknown_usd']+self.reserved+reserve>25:return 'budget_stopped'
   self.reserved+=reserve
   # Persist reservation before sending: a crash cannot erase possible paid spend.
   self.ledger['spent_or_reserved_unknown_usd']+=reserve
   self.reserved-=reserve
   self.path.write_text(json.dumps(self.ledger,indent=2)+'\n')
  start=time.time();charge=reserve
  try:
   body={'model':model,'messages':[{'role':'system','content':system},{'role':'user','content':user}],'max_tokens':cap}
   if not probe:body['reasoning_effort']='high'
   req=urllib.request.Request('https://aiapi-prod.stanford.edu/v1/chat/completions',data=json.dumps(body).encode(),headers={'Authorization':'Bearer '+self.key,'Content-Type':'application/json'})
   with urllib.request.urlopen(req,timeout=240) as r:cost=r.headers.get('x-litellm-response-cost');d=json.load(r)
   u=d.get('usage',{});rate_cost=u.get('prompt_tokens',0)*ir+u.get('completion_tokens',0)*orr
   charge=max(float(cost),rate_cost) if cost is not None else reserve
   text=d['choices'][0]['message'].get('content') or ''
   attempt.update(raw_response=text,usage=u,metadata={'returned_model':d.get('model'),'finish_reason':d['choices'][0].get('finish_reason'),'effort':'high' if not probe else 'default','max_tokens':cap,'header_cost_usd':float(cost) if cost is not None else None,'rate_cost_usd':rate_cost})
   if d.get('model')!=model:self.stop=True;raise ValueError('returned_model_mismatch')
   if probe:rec.update(status='ok' if text else 'empty_probe',parsed=None)
   else:rec.update(status='ok',parsed=parse(text))
   if cost is None:self.stop=True
  except urllib.error.HTTPError as ex:attempt.update(error_type='HTTPError',http_code=ex.code);rec['status']='error'
  except Exception as ex:attempt.update(error_type=type(ex).__name__,error=str(ex) if isinstance(ex,ValueError) else 'request_or_parse_failure');rec['status']='error'
  attempt.update(seconds=time.time()-start,budget_charge_usd=charge,reserve_usd=reserve);rec['attempts'].append(attempt);rec['billed_usd']=sum(a.get('budget_charge_usd',0) for a in rec['attempts'])
  with LOCK:
   self.ledger['spent_or_reserved_unknown_usd']+=charge-reserve
   self.ledger['calls'].append({'model':model,'id':row['id'],'seed':row['seed'],'status':rec['status'],'charge_usd':charge,'usage':attempt.get('usage',{}),'time':now()})
   if charge>reserve or self.ledger['spent_or_reserved_unknown_usd']>25:self.stop=True
   self.path.write_text(json.dumps(self.ledger,indent=2)+'\n')
   target=E/'logs'/f'gateway_probe_retry_{model}.json' if probe else path;target.write_text(json.dumps(rec,indent=2)+'\n')
   print(now(),model,row['id'],row['seed'],rec['status'],'budget_charge',round(self.ledger['spent_or_reserved_unknown_usd'],6),flush=True)
  return rec['status']
 def one(self,job):
  ref,row=job
  for a in range(2):
   status=self.call(ref,row)
   if status!='error':return status
   time.sleep(2**a*3)
  return status
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--ref',default='R2');p.add_argument('--probe',action='store_true');p.add_argument('--limit',type=int,default=0);a=p.parse_args();r=Runner()
 if a.probe:r.call(a.ref,{'id':'availability_probe','task':'none','set':'probe','seed':85,'prompt_sha256':'probe'},True)
 else:
  rows=list(map(json.loads,(E/'all_requests.jsonl').read_text().splitlines()))
  if a.limit:rows=rows[:a.limit]
  with concurrent.futures.ThreadPoolExecutor(8) as pool:list(pool.map(r.one,[(a.ref,x) for x in rows]))
  print(now(),'DONE',r.ledger['spent_or_reserved_unknown_usd'],flush=True)
