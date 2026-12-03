"""12-03-2026 E85 fresh forecasts, subscription lanes, bounded retries and disk checkpoints."""
import argparse,concurrent.futures,hashlib,json,math,os,subprocess,tempfile,threading,time
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
E=Path(__file__).resolve().parents[1]
MODELS={'R1':('codex','gpt-6-astra'),'R2':('claude','claude-opus-5-5'),'R3':('agy','gemini-4-carbon-high')}
LOCK=threading.Lock();STOP=threading.Event()
def now():return datetime.now(ZoneInfo('America/Los_Angeles')).isoformat()
def parse(text):
 i=text.find('{')
 if i<0:raise ValueError('no_json')
 o,_=json.JSONDecoder().raw_decode(text[i:]);s=o['final_score_0_5'];p=[float(o['score_distribution'][str(k)]) for k in range(6)]
 if isinstance(s,bool) or not isinstance(s,(int,float)) or int(s)!=s or not 0<=s<=5:raise ValueError('invalid_score')
 if any(not math.isfinite(x) or x<0 for x in p) or sum(p)<=0 or abs(sum(p)-1)>0.05+1e-9:raise ValueError('invalid_probs')
 return {'probs':[x/sum(p) for x in p],'final_score_0_5':int(s)}
def call(lane,model,prompt):
 env={k:v for k,v in os.environ.items() if k not in {'ANTHROPIC_API_KEY','ANTHROPIC_AUTH_TOKEN','ANTHROPIC_BASE_URL','OPENAI_API_KEY','GEMINI_API_KEY','XAI_API_KEY','CLAUDE_CODE_OAUTH_TOKEN','CLAUDE_CONFIG_DIR'}}
 if lane=='codex':cmd=['codex','--ask-for-approval','never','exec','--json','--skip-git-repo-check','--sandbox','read-only','--model',model,'--ignore-user-config','-c','forced_login_method="chatgpt"','-c','model_reasoning_effort="high"','-']
 elif lane=='claude':
  env['CLAUDE_CODE_OAUTH_TOKEN']=(Path.home()/'keys/claude_su_oauth_token.txt').read_text().strip();env['CLAUDE_CONFIG_DIR']=str(Path.home()/'.claude-su-node')
  cmd=['claude','-p','--model',model,'--effort','high','--tools','','--max-turns','1','--output-format','json','--system-prompt','You are a single-call rating forecaster. Use only the supplied packet. Do not use tools, files, network, or external context.']
 else:cmd=['agy','--model',model,'--output-format','json','--print-timeout','900s','-p='+prompt]
 with tempfile.TemporaryDirectory(prefix='e85_forecast_') as d:
  r=subprocess.run(cmd,input=prompt if lane!='agy' else '',capture_output=True,text=True,env=env,cwd=d,timeout=930 if lane=='agy' else 510)
 # Retain model/API response only; stderr can contain service metadata and is not published.
 usage={};text='';tool_used=False;meta={'returncode':r.returncode}
 if lane=='codex':
  for l in r.stdout.splitlines():
   try:o=json.loads(l)
   except ValueError:continue
   if o.get('type')=='item.completed':
    it=o.get('item',{})
    if it.get('type')=='agent_message':text=it.get('text','')
    elif it.get('type') not in ['reasoning']:tool_used=True
   if o.get('type')=='turn.completed':usage=o.get('usage',{})
   if o.get('type') in ['error','turn.failed']:meta['provider_error']=str(o)[:400]
 else:
  try:
   o=json.loads(r.stdout);text=o.get('result',o.get('response',''));usage=o.get('usage',{});meta.update(modelUsage=o.get('modelUsage'),status=o.get('status',o.get('subtype')),num_turns=o.get('num_turns'),list_price_usd=o.get('total_cost_usd'))
   if usage.get('fallback_credit') is not None:STOP.set();raise RuntimeError('unexpected_credit_fallback')
   if o.get('is_error'):meta['provider_error']=text[:400]
   if o.get('error'):meta['provider_error']=str(o['error'])[:400]
  except json.JSONDecodeError:meta['parse_error']='non_json_cli_output'
 if r.returncode or not text:raise RuntimeError(json.dumps(meta))
 if tool_used:raise RuntimeError('tool_used_forecast_rejected')
 return text,usage,meta

def one(job):
 ref,row=job;lane,model=MODELS[ref]
 key=hashlib.sha256(f"{model}|{row['prompt_sha256']}|{row['seed']}".encode()).hexdigest();path=E/'forecasts'/f'{key}.json'
 if path.exists():
  d=json.loads(path.read_text())
  if d.get('status')=='ok' or len(d.get('attempts',[]))>=3:return d['status']
 else:d={'date':'12-03-2026','ref':ref,'model':model,'harness':lane,'id':row['id'],'task':row['task'],'set':row['set'],'seed':row['seed'],'prompt_sha256':row['prompt_sha256'],'attempts':[],'billed_usd':0.0}
 for attempt in range(len(d['attempts']),3):
  if STOP.is_set() or (E/('STOP_'+ref)).exists():break
  t=time.time();rec={'started':now(),'attempt':attempt+1}
  try:
   text,u,meta=call(lane,model,row['system']+'\n\n'+row['user']);rec.update(raw_response=text,usage=u,metadata=meta);d['parsed']=parse(text);d['status']='ok'
  except Exception as ex:rec.update(error_type=type(ex).__name__,error=str(ex)[:500] if isinstance(ex,(ValueError,RuntimeError)) else 'timeout_or_execution_failure');d['status']='error'
  rec['seconds']=time.time()-t;d['attempts'].append(rec);path.write_text(json.dumps(d,indent=2)+'\n')
  with LOCK:print(now(),ref,row['id'],row['seed'],d['status'],'attempt',attempt+1,flush=True)
  if d['status']=='ok':break
  if any(x in str(rec).lower() for x in ['usage limit','5-hour limit','resource_exhausted','credit_fallback','rate limit','quota']):STOP.set();break
  time.sleep(2**attempt*2)
 return d.get('status','stopped')
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--run',action='store_true');ap.add_argument('--requests',default='requests.jsonl');ap.add_argument('--limit',type=int,default=0);ap.add_argument('--refs',default='R1,R2,R3');ap.add_argument('--workers',type=int,default=8,choices=[8,16]);a=ap.parse_args();assert a.run
 assert (E/'PREREG_PUSHED.json').exists(),'preregistration push receipt required'
 rows=[json.loads(l) for l in (E/a.requests).read_text().splitlines()]
 if a.limit:rows=rows[:a.limit]
 jobs=[(ref,r) for r in rows for ref in a.refs.split(',')]
 print(now(),'START',len(jobs),f'jobs, workers={a.workers}, max 3 attempts, Carbon timeout 930s / other CLI timeout 510s, included plan only',flush=True)
 with concurrent.futures.ThreadPoolExecutor(a.workers) as ex:
  counts={}
  for status in ex.map(one,jobs):counts[status]=counts.get(status,0)+1
 print(now(),'DONE',counts,'quota_stop',STOP.is_set(),flush=True)
if __name__=='__main__':main()
