#!/usr/bin/env python3
"""12-03-2026 included-CLI spec judging, frozen inputs, one retry, finite deadline."""
import argparse,concurrent.futures,datetime,hashlib,json,math,os,subprocess,tempfile,threading,time,signal,shlex,shutil
from pathlib import Path
from zoneinfo import ZoneInfo
E=Path(__file__).resolve().parents[1]; E90=next(E.parent.glob('90_*'));TZ=ZoneInfo('America/Los_Angeles')
MODELS={'astra':('codex','gpt-6-astra'),'opus':('agy','claude-opus-5-5-high'),'carbon':('agy','gemini-4-carbon-high'),'opus_cc':('claude_code','claude-opus-5-5'),'opus_cc_su':('claude_code_su','claude-opus-5-5')}
STOP=threading.Event();LOCK=threading.Lock()
SYSTEM='''Assess how accurately and sufficiently the candidate formal specification describes the intended behavior of the supplied Python source. In comparisons that include a gold specification, use the gold as the intended contract. Read specification definitions, helpers, assumptions and theorem statements together. The displayed proof placeholders are uniform presentation choices; do not evaluate proof completion. Distinguish a false assertion from contradictory trusted assumptions and from an implication with unreachable premises. A specification should distinguish intended behavior from incorrect implementations while allowing behavior permitted by the intended contract.
For each scored claim, identify the intended source behavior and the exact Lean declaration expressing it; follow dependent definitions. Explain a reachable input and a concrete discriminating result when relevant. Use only the supplied text; do not use tools, browse, read files, or perform external actions. This is a single assessment, not an instruction to edit or execute the source.
Return only one JSON object with keys "p_defective" (a number in [0,1], your probability that the specification is incorrect or insufficient), "assessment_class" (your own brief description), and "rationale" (at most 100 words).'''
def now():return datetime.datetime.now(TZ).isoformat()
def prompt(row,mode):
 py=(E90/row['python_path']).read_text();cand=(E90/row['path']).read_text();gold=(E90/'items'/row['task']/'C0_0.lean').read_text()
 return SYSTEM+'\n\nPython source:\n```python\n'+py+'```\n'+(('\nGold specification:\n```lean\n'+gold+'```\n') if mode=='M2' else '')+'\nCandidate specification:\n```lean\n'+cand+'```\n'
def parse(raw):
 i=raw.find('{')
 if i<0:raise ValueError('missing JSON')
 x,_=json.JSONDecoder().raw_decode(raw[i:]);p=x['p_defective']
 if isinstance(p,bool) or not isinstance(p,(int,float)) or not math.isfinite(p) or not 0<=p<=1:raise ValueError('invalid probability')
 if not isinstance(x.get('assessment_class'),str) or not isinstance(x.get('rationale'),str):raise ValueError('missing explanation')
 return x

class InvocationError(RuntimeError):
 def __init__(self,message,raw,meta,events):
  super().__init__(message);self.raw=raw;self.meta=meta;self.events=events

def invoke(lane,model,txt):
 env={k:v for k,v in os.environ.items() if k not in ['OPENAI_API_KEY','ANTHROPIC_API_KEY','ANTHROPIC_AUTH_TOKEN','ANTHROPIC_BASE_URL','GEMINI_API_KEY','GOOGLE_API_KEY','XAI_API_KEY','CLAUDE_CODE_OAUTH_TOKEN']}
 if lane=='codex':
  cmd=['codex','--ask-for-approval','never','exec','--json','--ephemeral','--skip-git-repo-check','--sandbox','danger-full-access','--model',model,'--ignore-user-config','-c','forced_login_method="chatgpt"','-c','model_reasoning_effort="high"','-c','project_doc_max_bytes=0','-']
 elif lane=='agy':
  cmd=['agy','--model',model,'--dangerously-skip-permissions','--disable-slash-commands','--output-format','json','--print-timeout','300s','-p='+txt]
 else:
  cmd=['clauded-stanford' if lane=='claude_code_su' else 'clauded','--model',model,'--effort','high','--safe-mode','--tools','','--dangerously-skip-permissions','--no-session-persistence','--output-format','json','-p',txt]
 wrapper_input=None
 if lane=='claude_code_su':
  wrapper_input=(Path.home()/'.local/bin/clauded-su').read_text()
  assert 'set -x' not in wrapper_input and 'set -o xtrace' not in wrapper_input
  lines=wrapper_input.splitlines();targets=[i for i,line in enumerate(lines) if line.startswith('exec ')]
  assert len(targets)==1
  lines[targets[0]]='exec '+shlex.quote(shutil.which('claude'))+' "$@"'
  private_config=E/'runtime/claude_su_private';private_config.mkdir(parents=True,exist_ok=True,mode=0o700)
  lines.insert(targets[0],'export CLAUDE_CONFIG_DIR='+shlex.quote(str(private_config)))
  wrapper_input='\n'.join(lines)+'\n'
  cmd=['bash','-s','--',*cmd[1:]]
 (E/'runtime').mkdir(exist_ok=True)
 with tempfile.TemporaryDirectory(prefix='call_',dir=E/'runtime') as d:
  child=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env,cwd=d,start_new_session=True)
  try:stdout,stderr=child.communicate(wrapper_input if wrapper_input is not None else (txt if lane=='codex' else ''),timeout=330)
  except subprocess.TimeoutExpired:
   os.killpg(child.pid,signal.SIGKILL);child.communicate();raise
  proc=subprocess.CompletedProcess(cmd,child.returncode,stdout,stderr)
 meta={'returncode':proc.returncode,'requested_model':model,'harness':lane,'cli_command':('Claude Code 2.1.318 with existing Stanford OAuth wrapper via stdin' if lane=='claude_code_su' else cmd[0]),'permission_mode':'danger-full-access / never' if lane=='codex' else 'dangerously-skip-permissions','usage':{}};raw='';events=[];tools=False
 if lane=='codex':
  for line in proc.stdout.splitlines():
   try:o=json.loads(line)
   except ValueError:continue
   typ=o.get('type')
   if typ=='item.completed':
    it=o.get('item',{})
    if it.get('type')=='agent_message':raw=it.get('text','');events.append(o)
    elif it.get('type')=='error' and it.get('message','').startswith('Skill descriptions were shortened to fit the skills context budget.'):
     meta.setdefault('presentation_warnings',[]).append(it['message']);events.append(o)
    elif it.get('type')!='reasoning':
     tools=True;meta.setdefault('rejected_item_types',[]).append(it.get('type'));events.append(o)
   if typ=='turn.completed':meta['usage']=o.get('usage',{});events.append(o)
   if typ in ['error','turn.failed']:meta['error']=str(o)[:500];events.append(o)
 else:
  try:
   o=json.loads(proc.stdout);raw=o.get('result',o.get('response',''));meta['usage']=o.get('usage',{});meta['modelUsage']=o.get('modelUsage');meta['status']=o.get('status',o.get('subtype'));meta['error']=o.get('error');events=[o]
   if o.get('is_error'):meta['error']=raw
   actual=list((o.get('modelUsage') or {}).keys())
   expected=model.removesuffix('-high')
   if actual and not all(expected in m for m in actual):meta['error']='unexpected_model_metadata';STOP.set()
   if o.get('tool_calls') or (o.get('num_tool_calls') or 0)>0:tools=True
   if meta['usage'].get('fallback_credit') not in [None,0,0.0,'0','0.0']:STOP.set();raise RuntimeError('credit_fallback_rejected')
  except json.JSONDecodeError:meta['error']='non-JSON CLI response'
 if tools:meta['error']='tool use invalidates forecast'
 # No stderr is published: it can include unrelated account metadata. Fixed error categories only.
 if proc.returncode or not raw or tools or meta.get('error'):
  msg=json.dumps(meta)
  if any(k in msg.lower() for k in ['quota','usage limit','resource_exhausted','rate limit','credit','hit your limit','weekly limit','rate_limit','usage_limit']):STOP.set()
  raise InvocationError(msg,raw,meta,events)
 return raw,meta,events

def one(job):
 modelkey,mode,row=job;lane,model=MODELS[modelkey];txt=prompt(row,mode);h=hashlib.sha256(txt.encode()).hexdigest();key=hashlib.sha256((model+('|' + lane if lane=='claude_code_su' else '')+'|'+h).encode()).hexdigest()
 path=E/'forecasts'/(key+'.json');path.parent.mkdir(exist_ok=True)
 rec=json.loads(path.read_text()) if path.exists() else {'date':'12-03-2026','id':row['id'],'task':row['task'],'mode':mode,'model_key':modelkey,'model':model,'harness':lane,'prompt_sha256':h,'status':'missing','attempts':[],'billed_usd':0}
 if rec['status']=='ok' or len(rec['attempts'])>=2:return rec['status']
 for attempt in range(len(rec['attempts']),2):
  if STOP.is_set() or datetime.datetime.now(TZ)>=datetime.datetime(2026,12,3,15,15,tzinfo=TZ):break
  if (E/('STOP_'+modelkey)).exists():break
  t=time.time();a={'started':now(),'attempt':attempt+1}
  try:
   raw,meta,events=invoke(lane,model,txt);a.update(raw_response=raw,metadata=meta,transcript=events);rec['parsed']=parse(raw);rec['status']='ok'
  except Exception as ex:
   if isinstance(ex,InvocationError):a.update(raw_response=ex.raw,metadata=ex.meta,transcript=ex.events)
   rec['status']='error';a['error_type']=type(ex).__name__;a['error']=str(ex)[:700] if isinstance(ex,(ValueError,RuntimeError)) else 'timeout_or_execution_error'
  a['seconds']=round(time.time()-t,3);rec['attempts'].append(a);tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(rec,ensure_ascii=False,indent=2)+'\n');tmp.replace(path)
  with LOCK:print(now(),modelkey,mode,row['id'],rec['status'],'attempt',attempt+1,flush=True)
  if rec['status']=='ok':break
 return rec['status']

def main():
 p=argparse.ArgumentParser();p.add_argument('--models',default='astra');p.add_argument('--modes',default='M2,M1');p.add_argument('--smoke',action='store_true');p.add_argument('--probe',action='store_true');p.add_argument('--workers',type=int,default=2,choices=[1,2,3,4]);p.add_argument('--prepare',action='store_true');a=p.parse_args()
 manifest=json.loads((E90/'results/defect_manifest.json').read_text());rows=[r for r in manifest['items'] if r['admitted']]
 for r in rows:assert hashlib.sha256((E90/r['path']).read_bytes()).hexdigest()==r['sha256']
 if a.prepare:
  (E/'prompts').mkdir(exist_ok=True);requests=[]
  for row in rows:
   for mode in ['M2','M1']:
    txt=prompt(row,mode);h=hashlib.sha256(txt.encode()).hexdigest();(E/'prompts'/(h+'.txt')).write_text(txt);requests.append({'id':row['id'],'task':row['task'],'mode':mode,'prompt_sha256':h})
  (E/'results/requests.json').write_text(json.dumps(requests,indent=2)+'\n');print('prepared',len(requests));return
 assert (E/'BANK_FROZEN.json').exists(),'freeze push receipt required'
 receipt=json.loads((E/'BANK_FROZEN.json').read_text());assert receipt['manifest_sha256']==hashlib.sha256((E90/'results/defect_manifest.json').read_bytes()).hexdigest()
 if a.smoke:
  chosen=sorted(set(r['task'] for r in rows))[:2];rows=[r for r in rows if r['task'] in chosen]
 if a.probe:rows=rows[:1]
 if not a.smoke and not a.probe:rows=sorted(rows,key=lambda r:hashlib.sha256(('91|'+r['id']).encode()).hexdigest())
 jobs=[(m,mode,row) for m in a.models.split(',') for mode in a.modes.split(',') for row in rows]
 print(now(),'START',len(jobs),'jobs',a.workers,'workers',flush=True)
 counts={}
 with concurrent.futures.ThreadPoolExecutor(a.workers) as ex:
  for status in ex.map(one,jobs):counts[status]=counts.get(status,0)+1
 print(now(),'END',counts,'quota_stop',STOP.is_set(),flush=True)
if __name__=='__main__':main()
