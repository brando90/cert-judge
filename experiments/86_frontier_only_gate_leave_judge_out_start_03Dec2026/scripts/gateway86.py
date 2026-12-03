"""12-03-2026 Exp86 bounded same-model Opus gateway recovery; no human outcomes."""
import json,threading,time,urllib.request,urllib.error,argparse
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from zoneinfo import ZoneInfo
from prompts86 import EXP,build_all
from parse86 import parse
LOCK=threading.Lock();URL='https://aiapi-prod.stanford.edu/'
class Runner:
 def __init__(self):
  self.key=(Path.home()/'keys/stanford_stair_bm_gateway_key.txt').read_text().strip();self.reserved=0;self.stop=False
  self.ledger=EXP/'logs/opus_gateway_ledger_12-03-2026.jsonl'
  self.used=json.loads((EXP/'logs/gateway_ledger.json').read_text())['spent_usd_est']
  for p in [self.ledger,EXP/'logs/carbon_ledger_12-03-2026.jsonl']:
   if p.exists():self.used+=sum(json.loads(l)['budget_charge_usd'] for l in p.read_text().splitlines())
  self.rd=EXP/'logs/opus_reservations';self.rd.mkdir(exist_ok=True)
  self.reserved=sum(json.loads(p.read_text())['reserve_usd'] for p in self.rd.glob('*.json'))
  req=urllib.request.Request(URL+'model/info',headers={'Authorization':'Bearer '+self.key})
  with urllib.request.urlopen(req,timeout=30) as f:cat=json.load(f)
  self.rate=next(x['model_info'] for x in cat['data'] if x['model_name']=='claude-opus-5-5')
  self.rate={k:self.rate[k] for k in ['input_cost_per_token','output_cost_per_token']}
  (EXP/'results/opus_gateway_rates.json').write_text(json.dumps({'date':'12-03-2026','model':'claude-opus-5-5',**self.rate},indent=2))
 def one(self,work):
  cfg,row,probe=work;style=cfg.split('_')[-1];mt=1 if probe else 8192
  reserve=1.25*((len(row['system'].encode())+len(row['user'].encode())+4096)*self.rate['input_cost_per_token']+mt*self.rate['output_cost_per_token'])
  with LOCK:
   if self.stop or self.used+self.reserved+reserve>25:return
   self.reserved+=reserve
  rp=self.rd/(cfg+'_'+row['item_id']+'.json');rp.write_text(json.dumps({'reserve_usd':reserve}))
  rec={'date':datetime.now(ZoneInfo('America/Los_Angeles')).isoformat(),'config':cfg,'item_id':row['item_id'],'task':row.get('task'),'prompt_sha256':row['prompt_sha256'],'seed':86,'model':'claude-opus-5-5','harness':'Stanford gateway OpenAI-compatible API','lane':'Stanford lab gateway','style':style,'reserve_usd':reserve,'status':'error'};charge=reserve
  body={'model':'claude-opus-5-5','messages':[{'role':'system','content':row['system']},{'role':'user','content':row['user']}],'max_tokens':mt,'reasoning_effort':'none' if probe else 'high'}
  try:
   req=urllib.request.Request(URL+'v1/chat/completions',data=json.dumps(body).encode(),headers={'Authorization':'Bearer '+self.key,'Content-Type':'application/json'})
   with urllib.request.urlopen(req,timeout=600) as f:cost=f.headers.get('x-litellm-response-cost');d=json.load(f)
   u=d.get('usage',{});raw=d['choices'][0]['message'].get('content') or '';parsed=parse(style,raw)
   if u:charge=max(float(cost or 0),u.get('prompt_tokens',0)*self.rate['input_cost_per_token']+u.get('completion_tokens',0)*self.rate['output_cost_per_token'])
   rec.update(status='ok' if parsed or probe else 'unparsable',usage=u,raw_response=raw,parsed=parsed,returned_model=d.get('model'),header_cost_usd=float(cost or 0))
   if not u or charge>reserve:self.stop=True
  except Exception as e:rec.update(error=type(e).__name__,http_code=getattr(e,'code',None))
  with LOCK:
   self.reserved-=reserve;self.used+=charge;rec['budget_charge_usd']=charge
   with self.ledger.open('a') as f:f.write(json.dumps(rec)+'\n')
   if not probe:
    with (EXP/'forecasts'/f'{cfg}.jsonl').open('a') as f:f.write(json.dumps(rec)+'\n')
   rp.unlink()
  print(cfg,row['item_id'],rec['status'],'charge',round(charge,6),'total',round(self.used,6),flush=True)
  if rec['status']!='ok':time.sleep(30)
 def run(self,probe=False):
  if probe:return self.one(('probe_PF',{'item_id':'probe','system':'Return OK.','user':'OK','prompt_sha256':'probe'},True))
  allp=build_all()
  for cfg in ['C05_opus_RS','C06_opus_PW','C04_opus_PF']:
   rows=allp[cfg.split('_')[-1]];old=[json.loads(l) for l in (EXP/'forecasts'/f'{cfg}.jsonl').read_text().splitlines()]
   done={(r['item_id'],r['prompt_sha256'],r['seed']) for r in old if r['status']=='ok'}
   todo=[(cfg,r,False) for r in rows if (r['item_id'],r['prompt_sha256'],86) not in done]
   print(cfg,'missing',len(todo),'budget charged',self.used,flush=True)
   with ThreadPoolExecutor(4) as ex:list(ex.map(self.one,todo))
if __name__=='__main__':
 assert not (EXP/'results/frozen_forecasts.json').exists(), 'Forecasts frozen; inference closed'
 a=argparse.ArgumentParser();a.add_argument('--probe',action='store_true');args=a.parse_args();Runner().run(args.probe)
