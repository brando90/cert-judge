"""12-03-2026 E87 bounded included-plan inference; no API credentials used."""
import concurrent.futures as cf, hashlib,json,os,subprocess,tempfile,time,argparse
from pathlib import Path
E=Path(__file__).resolve().parents[1]
MODELS=['gpt-6-astra','claude-opus-5-5','gemini-4-carbon-high','gpt-6.1-sol','claude-fable-5-1','gemini-4-argon-high','grok-4.7']
def call(model,prompt):
 env={k:v for k,v in os.environ.items() if not any(x in k for x in ['API_KEY','AUTH_TOKEN','OAUTH_TOKEN'])}
 if model.startswith('gpt'):
  env['CODEX_HOME']=str(Path.home()/'.codex')
  cmd=['codex','--ask-for-approval','never','exec','--json','--skip-git-repo-check','--sandbox','danger-full-access','--model',model,'--ignore-user-config','-c','forced_login_method=chatgpt','-c','model_reasoning_effort="high"','-']
 elif model.startswith('claude'):
  cmd=[str(Path.home()/'.local/bin/claude-stanford-guarded'),'-p','--dangerously-skip-permissions','--model',model,'--effort','high','--tools','','--output-format','json']
 elif model.startswith('gemini'):cmd=['agy','--dangerously-skip-permissions','--model',model,'--output-format','json','--print-timeout','550s','-p',prompt]
 else:cmd=['grok','-p','--model',model,'--effort','high','--tools','',prompt]
 with tempfile.TemporaryDirectory(dir=E/'logs') as d:
  p=subprocess.run(cmd,input=prompt if model.startswith(('gpt','claude')) else '',text=True,capture_output=True,cwd=d,env=env,timeout=600)
 text=p.stdout;usage=None;meta={}
 if model.startswith('gpt'):
  text=''
  for l in p.stdout.splitlines():
   try:r=json.loads(l)
   except ValueError:continue
   if r.get('type')=='item.completed' and r.get('item',{}).get('type')=='agent_message':text=r['item']['text']
   if r.get('type')=='turn.completed':usage=r.get('usage')
   if r.get('type') in ['error','turn.failed']:meta['error']=str(r)[:500]
 elif model.startswith(('claude','gemini')):
  try:
   r=json.loads(text);text=r.get('result',r.get('response',text));usage=r.get('usage');meta={k:r[k] for k in ['modelUsage','is_error','model'] if k in r}
  except ValueError:pass
 # Return no stderr: native tools may include auth internals. Diagnostics only sanitized classes.
 return {'returncode':p.returncode,'text':text,'usage':usage,'metadata':meta,'stderr_flags':[s for s in ['limit','quota','overage','No space left','not found','auth','unsupported','timeout','timed out','deadline','rate','exhausted','cancel'] if s.lower() in p.stderr.lower()]}
def parse(text):
 try:
  d=json.JSONDecoder().raw_decode(text[text.index('{'):])[0];q=[float(d['score_distribution'][str(i)]) for i in range(6)]
  import math
  assert all(math.isfinite(x) and x>=0 for x in q) and abs(sum(q)-1)<=.050000001
  return [x/sum(q) for x in q]
 except (ValueError,KeyError,AssertionError,TypeError):return None
def probe(m):
 t=time.time()
 try:r=call(m,'Reply with exactly one token: OK. Do not use tools.');r['ok']=r['returncode']==0 and str(r['text']).strip()=='OK'
 except Exception as e:r={'ok':False,'error':type(e).__name__}
 r.update(model=m,elapsed=time.time()-t);return r
def run(model):
 rows=[json.loads(x) for x in (E/'results/requests.jsonl').read_text().splitlines()]
 cache=E/'results/cache';cache.mkdir(exist_ok=True)
 def one(row):
  key=hashlib.sha256((model+row['prompt_sha256']+'8703').encode()).hexdigest();p=cache/(key+'.json')
  if p.exists() and json.loads(p.read_text()).get('probs'):return
  q=None
  attempts=json.loads(p.read_text()).get('attempts',[]) if p.exists() else []
  for a in range(len(attempts),3 if model.startswith('gemini') else 2):
   if (E/'results'/('STOP_'+model)).exists():break
   try:r=call(model,row['system']+'\n\n'+row['user']);q=parse(r['text'])
   except Exception as e:r={'error':type(e).__name__};q=None
   attempts.append(r)
   if any(t in str(r.get('text','')).lower() for t in ['hit your 5-hour limit','usage credits are required','usage limit','resource-exhausted']):(E/'results'/('STOP_'+model)).write_text('12-03-2026 explicit included-plan limit; no further calls')
   p.write_text(json.dumps({'id':row['id'],'model':model,'prompt_sha256':row['prompt_sha256'],'seed':8703,'probs':q,'attempts':attempts}))
   if q:break
   time.sleep(2**(a+1))
  p.write_text(json.dumps({'id':row['id'],'model':model,'prompt_sha256':row['prompt_sha256'],'seed':8703,'probs':q,'attempts':attempts}))
  print(model,row['id'],'ok' if q else 'failed',flush=True)
 with cf.ThreadPoolExecutor(8) as ex:list(ex.map(one,rows))
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--probe',action='store_true');a.add_argument('--model');args=a.parse_args()
 if args.probe:
  with cf.ThreadPoolExecutor(7) as ex:r=list(ex.map(probe,MODELS))
  (E/'results/probes.json').write_text(json.dumps(r,indent=2));print([(x['model'],x['ok']) for x in r])
 elif args.model:run(args.model)
