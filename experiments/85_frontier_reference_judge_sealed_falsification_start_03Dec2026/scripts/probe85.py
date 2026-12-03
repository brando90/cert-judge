"""12-03-2026 bounded outcome-free availability probes. No API keys used."""
import os,json,subprocess,tempfile,time,concurrent.futures
from pathlib import Path
EXP=Path(__file__).resolve().parents[1]
def one(pair):
 lane,model=pair
 env={k:v for k,v in os.environ.items() if k not in {'ANTHROPIC_API_KEY','OPENAI_API_KEY','GEMINI_API_KEY','XAI_API_KEY','CLAUDE_CODE_OAUTH_TOKEN'}}
 prompt='Reply with exactly the single token OK. Do not use tools.'
 if lane=='codex':
  cmd=['codex','--ask-for-approval','never','exec','--json','--skip-git-repo-check','--sandbox','read-only','--model',model,'--ignore-user-config','-c','forced_login_method="chatgpt"','-c','model_reasoning_effort="high"','-']
 else:
  cmd=['agy','--model',model,'--output-format','json','--print-timeout','120s','-p='+prompt]
 t=time.time()
 try:
  with tempfile.TemporaryDirectory(prefix='e85_probe_') as d:
   r=subprocess.run(cmd,input=prompt if lane=='codex' else '',capture_output=True,text=True,env=env,cwd=d,timeout=150)
  rec=dict(lane=lane,model=model,exit=r.returncode,seconds=time.time()-t,stdout=r.stdout,stderr=r.stderr)
 except subprocess.TimeoutExpired: rec=dict(lane=lane,model=model,status='timeout',seconds=time.time()-t)
 (EXP/'logs'/('probe_'+model+'.json')).write_text(json.dumps(rec,indent=2))
 print(lane,model,rec.get('exit',rec.get('status')),flush=True)
 return rec
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(3) as ex:list(ex.map(one,[('codex','gpt-6-astra'),('agy','claude-opus-5-5-high'),('agy','gemini-4-carbon-high')]))
