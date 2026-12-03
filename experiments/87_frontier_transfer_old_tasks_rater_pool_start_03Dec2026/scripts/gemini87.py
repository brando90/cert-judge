"""12-03-2026 Carbon high recovery, same $25 aggregate cap. No tools/grounding."""
import json,hashlib,threading,time,urllib.request,urllib.error,argparse
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from forecast87 import E,parse
LOCK=threading.Lock();URL='https://generativelanguage.googleapis.com/v1beta/models/gemini-4-carbon:generateContent'
class Runner:
 def __init__(self):
  self.key=(Path.home()/'keys/gemini_allen_key.txt').read_text().strip();self.reserved=0;self.stop=False
  self.ledger=E/'results/gemini_ledger.jsonl';self.used=0
  for p in [self.ledger,E/'results/gateway_ledger.jsonl']:
   if p.exists():self.used+=sum(json.loads(l)['budget_charge_usd'] for l in p.read_text().splitlines())
 def call(self,row,probe=False):
  cap=1 if probe else 8192;reserve=1.1*((len(row['system'].encode())+len(row['user'].encode())+4096)*4e-6+cap*20e-6)
  with LOCK:
   if self.stop or self.used+self.reserved+reserve>25:return {'error':'BUDGET_STOP'}
   self.reserved+=reserve
  r={'model':'gemini-4-carbon-high','harness':'Google Gemini Developer API, Allen VeriBench key','id':row['id'],'probe':probe,'reserve_usd':reserve,'time':time.time()};charge=reserve
  body={'systemInstruction':{'parts':[{'text':row['system']}]},'contents':[{'role':'user','parts':[{'text':row['user']}]}],'generationConfig':{'maxOutputTokens':cap,'thinkingConfig':{'thinkingLevel':'HIGH'}}}
  try:
   req=urllib.request.Request(URL,data=json.dumps(body).encode(),headers={'x-goog-api-key':self.key,'Content-Type':'application/json'})
   with urllib.request.urlopen(req,timeout=600) as f:d=json.load(f)
   u=d.get('usageMetadata',{});text=''.join(p.get('text','') for c in d.get('candidates',[]) for p in c.get('content',{}).get('parts',[]) if not p.get('thought'))
   # Bill all input at full rate (ignore any cache discount), and all generated/thought tokens.
   inp=u.get('promptTokenCount',0);output=max(u.get('candidatesTokenCount',0)+u.get('thoughtsTokenCount',0),u.get('totalTokenCount',0)-inp)
   charge=inp*4e-6+output*20e-6 if u else reserve
   if not u:self.stop=True
   r.update(status='ok',usage=u,input_tokens=inp,output_including_thought_tokens=output,returned_model=d.get('modelVersion'),text=text,probs=parse(text),finish_reasons=[c.get('finishReason') for c in d.get('candidates',[])])
  except urllib.error.HTTPError as e:r.update(status='http_error',http_code=e.code)
  except Exception as e:r.update(status='error',error=type(e).__name__)
  with LOCK:
   self.reserved-=reserve;self.used+=charge
   if charge>reserve:self.stop=True
   r['budget_charge_usd']=charge
   with self.ledger.open('a') as f:f.write(json.dumps(r)+'\n')
  print(row['id'],r['status'],'parsed',bool(r.get('probs')),'charge',round(charge,5),'aggregate',round(self.used,5),flush=True)
  return r
 def run(self,pilot=False):
  rows=[json.loads(x) for x in (E/'results/requests.jsonl').read_text().splitlines()]
  if pilot:
   r=self.call(rows[-1]);(E/'results/gemini_pilot.json').write_text(json.dumps(r));return
  def one(row):
   key=hashlib.sha256(('gemini-4-carbon-high'+row['prompt_sha256']+'8703').encode()).hexdigest();p=E/'results/cache'/(key+'.json');r=json.loads(p.read_text()) if p.exists() else {'id':row['id'],'model':'gemini-4-carbon-high','prompt_sha256':row['prompt_sha256'],'seed':8703,'attempts':[]}
   if r.get('probs'):return
   for _ in range(sum(x.get('harness','').startswith('Google Gemini') for x in r['attempts']),2):
    z=self.call(row)
    if z.get('error')=='BUDGET_STOP':return
    r['attempts'].append(z);r['probs']=z.get('probs');p.write_text(json.dumps(r))
    if r['probs']:return
    time.sleep(2)
  with ThreadPoolExecutor(8) as ex:list(ex.map(one,rows))
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--pilot',action='store_true');ap.add_argument('--probe',action='store_true');a=ap.parse_args();r=Runner()
 if a.probe:r.call({'id':'probe','system':'Respond with OK.','user':'OK'},True)
 else:r.run(a.pilot)
