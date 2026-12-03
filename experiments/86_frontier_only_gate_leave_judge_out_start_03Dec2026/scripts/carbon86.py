"""12-03-2026 Carbon recovery; Google API, Allen VeriBench key; no outcome access."""
import json, time, threading, urllib.request, urllib.error, argparse
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from zoneinfo import ZoneInfo
from prompts86 import EXP, build_all
from parse86 import parse
LOCK=threading.Lock()
LEDGER=EXP/'logs/carbon_ledger_12-03-2026.jsonl'
class Runner:
 def __init__(self):
  self.key=(Path.home()/'keys/gemini_allen_key.txt').read_text().strip()
  self.used=json.loads((EXP/'logs/gateway_ledger.json').read_text())['spent_usd_est']
  self.reserved=sum(json.loads(x.read_text())["reserve_usd"] for x in (EXP/"logs/carbon_reservations").glob("*.json"));self.failures=0;self.stop=False
  if LEDGER.exists():self.used+=sum(json.loads(l)['budget_charge_usd'] for l in LEDGER.read_text().splitlines())
 def request(self,method,body,timeout=600):
  req=urllib.request.Request('https://generativelanguage.googleapis.com/v1beta/models/gemini-4-carbon:'+method,data=json.dumps(body).encode(),headers={'x-goog-api-key':self.key,'Content-Type':'application/json'})
  with urllib.request.urlopen(req,timeout=timeout) as f:return json.load(f)
 def one(self,work):
  cfg,row,probe=work;style='PF' if probe else cfg.split('_')[-1]
  base={'systemInstruction':{'parts':[{'text':row['system']}]},'contents':[{'role':'user','parts':[{'text':row['user']}]}]}
  try:n=self.request('countTokens',{'contents':[{'parts':[{'text':row['system']+'\n\n'+row['user']}]}]},60)['totalTokens']
  except Exception as e:
   print(cfg,row['item_id'],'countTokens failed',type(e).__name__,getattr(e,'code',None),flush=True);return
  cap=1 if probe else 8192;reserve=(n+256)*4e-6+cap*20e-6
  with LOCK:
   if self.stop or self.failures>20 or self.used+self.reserved+reserve>25:
    print(cfg,row['item_id'],'STOP budget/failures',flush=True);return
   self.reserved+=reserve
  rec={'date':datetime.now(ZoneInfo('America/Los_Angeles')).isoformat(),'config':cfg,'item_id':row['item_id'],'prompt_sha256':row['prompt_sha256'],'seed':86,'model':'gemini-4-carbon','harness':'Google Gemini Developer API','lane':'Allen VeriBench key','style':style,'task':row.get('task'),'reserve_usd':reserve,'status':'error'}
  # Persist reservation before network call; unfinished receipts retain maximum charge after restart.
  rid=cfg+'_'+row['item_id'];reservations=EXP/'logs/carbon_reservations';reservations.mkdir(exist_ok=True)
  rp=reservations/(rid+'.json');rp.write_text(json.dumps({'reserve_usd':reserve}))
  charge=reserve
  try:
   d=self.request('generateContent',{**base,'generationConfig':{'maxOutputTokens':cap,'thinkingConfig':{'thinkingLevel':'HIGH'}}})
   u=d.get('usageMetadata',{});inp=u.get('promptTokenCount',0);out=max(u.get('candidatesTokenCount',0)+u.get('thoughtsTokenCount',0),u.get('totalTokenCount',0)-inp)
   if u:charge=inp*4e-6+out*20e-6
   raw=''.join(p.get('text','') for c in d.get('candidates',[]) for p in c.get('content',{}).get('parts',[]) if not p.get('thought'))
   parsed=parse(style,raw)
   rec.update(usage={'input_tokens':inp,'output_tokens':out,'cost_usd_est':charge},returned_model=d.get('modelVersion'),raw_response=raw,parsed=parsed,status='ok' if parsed or probe else 'unparsable',finish_reasons=[c.get('finishReason') for c in d.get('candidates',[])])
   if not u or charge>reserve:self.stop=True
  except Exception as e:rec.update(error=type(e).__name__,http_code=getattr(e,'code',None))
  with LOCK:
   self.reserved-=reserve;self.used+=charge
   if rec['status']!='ok':self.failures+=1
   rec['budget_charge_usd']=charge
   with LEDGER.open('a') as f:f.write(json.dumps(rec)+'\n')
   if not probe:
    with (EXP/'forecasts'/f'{cfg}.jsonl').open('a') as f:f.write(json.dumps(rec)+'\n')
   rp.unlink()
  print(cfg,row['item_id'],rec['status'],'charge',round(charge,6),'total',round(self.used,6),flush=True)
 def run(self,probe=False):
  if probe:return self.one(('probe',{'item_id':'probe','system':'Return OK.','user':'OK','prompt_sha256':'probe'},True))
  work=[]
  for cfg,style in [('C07_carbon_PF','PF'),('C08_carbon_COT','COT')]:
   rows=build_all()[style];old=[json.loads(l) for l in (EXP/'forecasts'/f'{cfg}.jsonl').read_text().splitlines()]
   done={(r['item_id'],r['prompt_sha256'],r['seed']) for r in old if r['status']=='ok'}
   work.extend((cfg,r,False) for r in rows if (r['item_id'],r['prompt_sha256'],86) not in done)
  print('Missing',len(work),'prior paid',self.used,flush=True)
  with ThreadPoolExecutor(4) as ex:list(ex.map(self.one,work))
if __name__=='__main__':
 assert not (EXP/'results/frozen_forecasts.json').exists(), 'Forecasts frozen; inference closed'
 a=argparse.ArgumentParser();a.add_argument('--probe',action='store_true');args=a.parse_args();Runner().run(args.probe)
