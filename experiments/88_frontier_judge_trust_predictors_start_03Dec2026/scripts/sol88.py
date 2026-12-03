"""12-03-2026 E88 bounded Stanford Sol fallback; one writer, $25 experiment cap."""
import json,time,threading,concurrent.futures,urllib.request,urllib.error,datetime,argparse
from pathlib import Path
from run88 import E,SUFFIX,sha,parse
LOCK=threading.Lock();MODEL='gpt-6.1-sol';MAXOUT=4096
STOP=datetime.datetime.fromisoformat('2026-12-03T14:10:42-08:00').timestamp()
LEDGER=E/'results/sol_ledger.json';KEY=None

def main(limit,workers):
 global KEY
 KEY=(Path.home()/'keys/stanford_stair_bm_gateway_key.txt').read_text().strip()
 ledger=json.loads(LEDGER.read_text()) if LEDGER.exists() else []
 probe=sum(r['budget_charge_usd'] for r in json.loads((E/'results/gateway_probes.json').read_text()))
 rows=[json.loads(l) for l in (E/'results/requests.jsonl').read_text().splitlines()]
 # Interleave pools by task order to avoid spending the entire budget on just one pool.
 pools=[[r for r in rows if r['set']==s] for s in sorted(set(r['set'] for r in rows))]
 rows=[p[i] for i in range(max(map(len,pools))) for p in pools if i<len(p)]
 jobs=[(r,k) for r in rows for k in range(5)];bad=0;stop=False
 def persist():LEDGER.write_text(json.dumps(ledger,indent=2)+'\n')
 def one(job):
  nonlocal bad,stop
  r,k=job;prompt=r['system']+'\n\n'+r['user']+'\n\n'+SUFFIX[k]+f' Replicate seed label: {8800+k}. Do not use tools.';h=sha(prompt);cachekey=sha(MODEL+h+str(8800+k));path=E/'results/cache'/f'{cachekey}.json'
  if path.exists() and json.loads(path.read_text())['status']=='ok':return
  with LOCK:
   prior=[x for x in ledger if x['cache_key']==cachekey]
   if len(prior)>=2 or stop or time.time()>STOP:return
   # UTF-8 bytes upper-bound ordinary text tokens; +100 covers chat wrappers.
   reserve=(len(prompt.encode())+100)*2.5e-6+MAXOUT*5e-6
   spent=probe+sum(x['budget_charge_usd'] for x in ledger)
   if spent+reserve>25:stop=True;print('BUDGET_STOP',spent,flush=True);return
   z={'date':datetime.datetime.now().astimezone().isoformat(),'model':MODEL,'harness':'Stanford gateway chat completions','cache_key':cachekey,'id':r['id'],'seed':8800+k,'attempt':len(prior)+1,'reserve_usd':reserve,'budget_charge_usd':reserve,'status':'reserved','max_completion_tokens':MAXOUT};ledger.append(z);persist()
  body={'model':MODEL,'messages':[{'role':'user','content':prompt}],'reasoning_effort':'high','max_completion_tokens':MAXOUT}
  text='';usage=None;rc=1;response={}
  try:
   req=urllib.request.Request('https://aiapi-prod.stanford.edu/v1/chat/completions',data=json.dumps(body).encode(),headers={'Authorization':'Bearer '+KEY,'Content-Type':'application/json'})
   with urllib.request.urlopen(req,timeout=300) as x:cost=x.headers.get('x-litellm-response-cost');response=json.load(x)
   ch=response['choices'][0];text=ch['message'].get('content') or '';usage=response.get('usage');rc=0
   charged=float(cost) if cost is not None else reserve
   update={'status':'returned','usage':usage,'returned_model':response.get('model'),'finish_reason':ch.get('finish_reason'),'cost_usd':charged,'budget_charge_usd':charged,'cost_source':'response header' if cost is not None else 'published gateway model/info rates'}
  except urllib.error.HTTPError as ex:update={'status':'http_error','http_code':ex.code}
  except Exception as ex:update={'status':'failed','error_type':type(ex).__name__}
  # No headers, request credentials, or arbitrary exception messages are persisted.
  (E/'logs'/f'{cachekey}_sol_a{z["attempt"]}.json').write_text(json.dumps({'date':'12-03-2026','lane':'stanford_api','model':MODEL,'response':response,'receipt':update}))
  parsed=parse(text);ok=rc==0 and parsed is not None
  path.write_text(json.dumps({'date':datetime.datetime.now().astimezone().isoformat(),'lane':'stanford_api','model':MODEL,'id':r['id'],'task':r['task'],'set':r['set'],'seed':8800+k,'prompt_sha256':h,'text':text,'parsed':parsed,'usage':usage,'status':'ok' if ok else 'failed','returncode':rc}))
  with LOCK:
   z.update(update);persist();bad=0 if ok else bad+1
   if bad>=6:stop=True
   print(r['id'],k,'ok' if ok else 'failed','charged',z['budget_charge_usd'],'total',probe+sum(x['budget_charge_usd'] for x in ledger),flush=True)
 def filejob(batch):
  for job in batch:one(job)
 batches=[jobs[i:i+5] for i in range(0,min(limit,len(jobs)),5)]
 with concurrent.futures.ThreadPoolExecutor(workers) as p:list(p.map(filejob,batches))
 print('SOL_DONE',flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--limit',type=int,default=875);p.add_argument('--workers',type=int,default=8);a=p.parse_args();main(a.limit,a.workers)
