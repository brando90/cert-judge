"""12-03-2026 Stanford subscription-only probe; credential in memory only."""
import os,subprocess,json,tempfile
from pathlib import Path
E=Path(__file__).resolve().parents[1]
env={k:v for k,v in os.environ.items() if k not in {'ANTHROPIC_API_KEY','ANTHROPIC_AUTH_TOKEN','ANTHROPIC_BASE_URL','CLAUDE_CODE_OAUTH_TOKEN','CLAUDE_CONFIG_DIR'}}
env['CLAUDE_CODE_OAUTH_TOKEN']=(Path.home()/'keys/claude_su_oauth_token.txt').read_text().strip()
env['CLAUDE_CONFIG_DIR']=str(Path.home()/'.claude-su-node')
try:
 with tempfile.TemporaryDirectory(prefix='e85_claude_') as d:
  r=subprocess.run(['claude','-p','--model','claude-opus-5-5','--effort','high','--tools','','--max-turns','1','--output-format','json','Reply with exactly the single token OK.'],input='',capture_output=True,text=True,env=env,cwd=d,timeout=120)
 rec={'exit':r.returncode,'stdout':r.stdout,'stderr':r.stderr}
except subprocess.TimeoutExpired:rec={'status':'timeout'}
(E/'logs/probe_stanford.json').write_text(json.dumps(rec,indent=2))
print('Stanford probe complete',rec.get('exit',rec.get('status')))
