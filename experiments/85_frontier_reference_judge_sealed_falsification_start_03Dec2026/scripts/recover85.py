"""12-03-2026 one bounded additional attempt for exhausted Astra HTTP429 entries."""
import concurrent.futures,json,time
from infer85 import E,call,parse,now
rows={(r['id'],r['seed']):r for r in map(json.loads,(E/'all_requests.jsonl').read_text().splitlines())}
def one(p):
 d=json.loads(p.read_text())
 if d['ref']!='R1' or d['status']=='ok' or len(d['attempts'])!=3 or '429' not in d['attempts'][-1].get('error',''):return
 row=rows[d['id'],d['seed']];a={'started':now(),'attempt':4,'recovery':'pre-scoring infrastructure amendment'};t=time.time()
 try:
  text,u,meta=call('codex','gpt-6-astra',row['system']+'\n\n'+row['user']);a.update(raw_response=text,usage=u,metadata=meta);d['parsed']=parse(text);d['status']='ok'
 except Exception as ex:a.update(error_type=type(ex).__name__,error=str(ex)[:500] if isinstance(ex,(ValueError,RuntimeError)) else 'timeout_or_execution_failure');d['status']='error'
 a['seconds']=time.time()-t;d['attempts'].append(a);p.write_text(json.dumps(d,indent=2)+'\n');print(now(),d['id'],d['seed'],d['status'],flush=True)
if __name__=='__main__':
 print(now(),'START cooldown 60 seconds; at most one extra request per exhausted 429',flush=True);time.sleep(60)
 with concurrent.futures.ThreadPoolExecutor(8) as pool:list(pool.map(one,list((E/'forecasts').glob('*.json'))))
 # Only exhausted infrastructure entries, still before any outcome scoring.
 failed=[]
 for p in (E/'forecasts').glob('*.json'):
  d=json.loads(p.read_text())
  if d['ref']=='R1' and d['status']!='ok' and any('429' in a.get('error','') for a in d['attempts']):failed.append(rows[d['id'],d['seed']])
 if failed:
  from gateway85 import Runner
  runner=Runner();status=runner.call('R1',{'id':'availability_probe','task':'none','set':'probe','seed':85,'prompt_sha256':'probe'},True)
  if status in ['ok','empty_probe'] and not runner.stop:
   with concurrent.futures.ThreadPoolExecutor(8) as pool:list(pool.map(runner.one,[('R1',r) for r in failed]))
 print(now(),'DONE',flush=True)
