"""12-03-2026 E88 included-plan frontier calls, bounded and resumable."""
import os,json,time,hashlib,subprocess,tempfile,concurrent.futures,argparse,threading
from pathlib import Path
E=Path(__file__).resolve().parents[1]; LOCK=threading.Lock()
DEADLINE=1796338242 # replaced below from explicit timezone timestamp
from datetime import datetime
DEADLINE=datetime.fromisoformat('2026-12-03T14:10:42-08:00').timestamp()
SUFFIX=['Assess this case independently.','Make an independent assessment of this case.','Evaluate this case on its own merits.','Provide your independent evaluation of this case.','Judge this case independently using the stated rubric.']
def sha(x):return hashlib.sha256(x.encode()).hexdigest()
def parse(text):
 try:
  o,_=json.JSONDecoder().raw_decode(text[text.index('{'):]);v=o['final_score_0_5'];p=[float(o['score_distribution'][str(i)]) for i in range(6)]
  import math
  assert type(v) is int and 0<=v<=5 and all(math.isfinite(x) and x>=0 for x in p) and abs(sum(p)-1)<=.05+1e-9
  return {'probs':[x/sum(p) for x in p],'score':v,'confidence':o.get('confidence')}
 except (ValueError,KeyError,AssertionError,TypeError):return None

def call(lane,model,prompt,tag,timeout=360):
 env={k:v for k,v in os.environ.items() if k not in {'ANTHROPIC_API_KEY','OPENAI_API_KEY','GEMINI_API_KEY','XAI_API_KEY','ANTHROPIC_AUTH_TOKEN','ANTHROPIC_BASE_URL','CLAUDE_CODE_OAUTH_TOKEN'}}
 with tempfile.TemporaryDirectory(prefix='e88-') as cwd:
  if lane=='codex':
   cmd=['codex','--ask-for-approval','never','exec','--json','--skip-git-repo-check','--dangerously-bypass-approvals-and-sandbox','--model',model,'--ignore-user-config','-c','forced_login_method="chatgpt"','-c','model_reasoning_effort="high"','-']
  elif lane in ('claude','claude_personal','claude_generic','claude_s1'):
   env['CLAUDE_CONFIG_DIR']=str(E.parents[2]/'claude_sessions88');Path(env['CLAUDE_CONFIG_DIR']).mkdir(exist_ok=True)
   env['CLAUDE_CODE_OAUTH_TOKEN']=(Path.home()/{'claude_personal':'keys/claude_personal_oauth_token.txt','claude':'keys/claude_su_oauth_token.txt','claude_generic':'keys/claude_code_oauth_token.txt','claude_s1':'keys/claude_s1_subscription_20260913.txt'}[lane]).read_text().strip()
   cmd=['claude','-p','--model',model,'--effort','high','--tools','','--dangerously-skip-permissions','--output-format','json']
  elif lane=='agy':cmd=['agy','--dangerously-skip-permissions','--model',('claude-opus-5-5-high' if model=='claude-opus-5-5' else model),'--print-timeout','360s','-p='+prompt]
  else:cmd=['grok','-p',prompt,'--model',model,'--effort','high','--tools','']
  if lane.startswith('claude') or lane=='agy':
   from meter88 import preflight
   admitted,reason=preflight(lane,model,env,cwd,tag)
   if not admitted:return {'text':'Included-plan admission stopped: '+reason,'usage':None,'returncode':75,'status':'failed'}
  try:
   p=subprocess.run(cmd,input=prompt if lane in ('codex','claude','claude_personal','claude_generic','claude_s1') else '',capture_output=True,text=True,cwd=cwd,env=env,timeout=timeout)
   raw=p.stdout;err=p.stderr;rc=p.returncode
  except subprocess.TimeoutExpired as ex:raw=(ex.stdout or b'');err='timeout';rc=124;raw=raw.decode(errors='replace') if isinstance(raw,bytes) else raw
 # redaction exact env secrets, token-shaped strings; no raw key-bearing environment written
 import re
 for k,v in os.environ.items():
  if any(z in k.upper() for z in ['KEY','TOKEN','SECRET','PASSWORD']) and len(v)>10:raw=raw.replace(v,'[REDACTED]');err=err.replace(v,'[REDACTED]')
 raw=re.sub(r'(?:sk-[A-Za-z0-9_-]{16,}|Bearer [A-Za-z0-9_.-]{16,})','[REDACTED]',raw)
 err=re.sub(r'(?:sk-[A-Za-z0-9_-]{16,}|Bearer [A-Za-z0-9_.-]{16,})','[REDACTED]',err)
 (E/'logs'/f'{tag}.json').write_text(json.dumps({'date':'12-03-2026','lane':lane,'model':model,'returncode':rc,'stdout':raw,'stderr':err}))
 text=raw.strip();usage=None
 if lane=='codex':
  text=''
  for l in raw.splitlines():
   try:
    v=json.loads(l)
    if v.get('type')=='item.completed' and v['item'].get('type')=='agent_message':text=v['item'].get('text','')
    if v.get('type')=='turn.completed':usage=v.get('usage')
   except (ValueError,KeyError):pass
 elif lane in ('claude','claude_personal','claude_generic','claude_s1'):
  try:v=json.loads(raw);text=v.get('result','');usage=v.get('usage')
  except ValueError:pass
 return {'text':text,'usage':usage,'returncode':rc,'status':'ok' if rc==0 and text else 'failed'}

LANES=[('codex','gpt-6-astra'),('claude','claude-opus-5-5'),('agy','gemini-4-carbon-high'),('codex','gpt-6.1-sol'),('claude','claude-fable-5-1'),('agy','gemini-4-argon-high'),('grok','grok-4.7')]
def probe():
 def one(pair):
  lane,model=pair;r=call(lane,model,'Reply with only the single token OK. Do not use tools.',f'probe_{lane}_{model}',120);r.update(lane=lane,model=model);print(lane,model,r['status'],r['returncode'],flush=True);return r
 with concurrent.futures.ThreadPoolExecutor(7) as p:rows=list(p.map(one,LANES))
 (E/'results/probes.json').write_text(json.dumps(rows,indent=2))

def run(only=None,workers=None,lane_override=None):
 sel=json.loads((E/'results/selected_lanes.json').read_text());sel=[(lane_override or l,m) for l,m in sel if l!='stanford_api' and (only is None or m==only)];rows=[json.loads(l) for l in (E/'results/requests.jsonl').read_text().splitlines()]
 stopped={m:False for _,m in sel};bad={m:0 for _,m in sel}
 def one(job):
  lane,model,r,rep=job
  if stopped[model] or time.time()>DEADLINE:return
  prompt=r['system']+'\n\n'+r['user']+'\n\n'+SUFFIX[rep]+f' Replicate seed label: {8800+rep}. Do not use tools.';h=sha(prompt);key=sha(model+h+str(8800+rep));path=E/'results/cache'/f'{key}.json'
  if path.exists() and json.loads(path.read_text())['status']=='ok':return
  prior=[p for p in (E/'logs').glob(key+'_a*.json') if p.stem.rsplit('_a',1)[1].isdigit()];first=max([int(p.stem.rsplit('_a',1)[1])+1 for p in prior]+[0])
  if first>=4:return
  z=None
  for a in range(first,4):
   if stopped[model] or time.time()>DEADLINE:return
   z=call(lane,model,prompt,key+f'_a{a}',360);z.update(model=model,lane=lane,id=r['id'],task=r['task'],set=r['set'],seed=8800+rep,prompt_sha256=h,attempt=a+1,date=datetime.now().astimezone().isoformat());z['parsed']=parse(z['text']);z['status']='ok' if z['status']=='ok' and z['parsed'] else 'failed'
   if z['status']=='ok':
    with LOCK:bad[model]=0
    break
   low=z['text'].lower()
   if model=='claude-opus-5-5' and lane=='claude_personal' and ('limit' in low or 'credits' in low):lane='agy'
   if z['returncode']==0 or a>=first+1:break # at most two new attempts in this invocation
   time.sleep(min(30,2**(a+1)))
  if z is None:return
  path.write_text(json.dumps(z))
  with LOCK:
   if z['status']!='ok':bad[model]+=1
   if bad[model]>=6:
    stopped[model]=True;print('CIRCUIT_STOP',model,'six consecutive failed samples',flush=True)
   print(model,r['id'],rep,z['status'],flush=True)
 def modelrun(pair):
  lane,model=pair;jobs=[(lane,model,r,rep) for r in rows for rep in range(5)]
  with concurrent.futures.ThreadPoolExecutor(workers or (6 if lane=='agy' else 5)) as p:list(p.map(one,jobs))
 (E/'results/cache').mkdir(exist_ok=True)
 with concurrent.futures.ThreadPoolExecutor(3) as p:list(p.map(modelrun,sel))
 print('DRIVER_DONE',json.dumps(stopped),flush=True)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--probe',action='store_true');a.add_argument('--run',action='store_true');a.add_argument('--model');a.add_argument('--workers',type=int);a.add_argument('--lane');v=a.parse_args()
 if v.probe:probe()
 if v.run:run(v.model,v.workers,v.lane)
