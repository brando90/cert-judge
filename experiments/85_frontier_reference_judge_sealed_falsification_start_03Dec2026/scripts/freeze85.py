"""12-03-2026 pre-scoring SHA-256 freeze. Run only once all inference jobs have stopped."""
import hashlib,json,subprocess
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
E=Path(__file__).resolve().parents[1];CJ=E.parents[1];TTJ=CJ.parent/'trustworthy-theorem-judges'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert not (E/'FORECAST_FREEZE.json').exists(),'freeze is immutable'
files=list((E/'forecasts').glob('*.json'))+list((E/'scripts').glob('*.py'))+[E/'requests.jsonl',E/'old_requests.jsonl',E/'old_artifacts.jsonl',E/'input_pins.json',E/'all_requests.jsonl',E/'gateway_ledger.json',E/'ENVIRONMENT.json',E/'REFERENCE_SELECTION.json']
probes=[]
for p in sorted((E/'logs').glob('probe*.json')):
 r=json.loads(p.read_text());v={};s=r.get('stdout','')
 try:v=json.loads(s).get('usage',{})
 except ValueError:
  for line in s.splitlines():
   try:o=json.loads(line)
   except ValueError:continue
   if 'usage' in o:v=o['usage']
 probes.append({'file':str(p.relative_to(E)),'model':r.get('model','claude-opus-5-5'),'harness':r.get('lane','Stanford Claude Code'),'exit':r['exit'],'usage':v,'billed_usd':0.0})
files+=list((E/'logs').glob('*probe*.json'))
from infer85 import parse
requests={(r['id'],r['seed']):r for r in map(json.loads,(E/'all_requests.jsonl').read_text().splitlines())}
assert len(requests)==350
assert sha(E/'requests.jsonl')=='841802ee9631671f6f5fae0e4d84fbe673ac1409b61e6f9cf1cf11cd7d9f4c3e'
assert sha(E/'old_requests.jsonl')=='9a9047c08932c478bf3ba426f8e00a712cc3270eb33eee02981800d0d54ad1ed'
coverage={};usage={} 
for p in (E/'forecasts').glob('*.json'):
 r=json.loads(p.read_text());k=r['ref'];q=requests[r['id'],r['seed']]
 assert r['model']=={'R1':'gpt-6-astra','R2':'claude-opus-5-5','R3':'gemini-4-carbon-high','R4':'gpt-6.1-sol'}[k]
 assert all(r[f]==q[f] for f in ['prompt_sha256','task','set'])
 assert p.stem==hashlib.sha256(f"{r['model']}|{r['prompt_sha256']}|{r['seed']}".encode()).hexdigest()
 if r['status']=='ok':assert parse(r['attempts'][-1]['raw_response'])==r['parsed']
 c=coverage.setdefault(k,{'native_main':0,'old':0,'failed':0});c[r['set'] if r['status']=='ok' else 'failed']+=1
 u=usage.setdefault(k,{'model':r['model'],'harness':r['harness'],'calls':0,'input_tokens':0,'output_tokens':0,'cached_input_tokens':0,'cache_creation_input_tokens':0,'reasoning_tokens':0,'usage_missing_calls':0,'billed_usd':0.0,'api_budget_charge_usd':0.0,'harness_counts':{},'successful_harness_counts':{},'list_price_usd_not_billed':0.0})
 if r['status']=='ok':u['successful_harness_counts'][r['harness']]=u['successful_harness_counts'].get(r['harness'],0)+1
 for a in r['attempts']:
  u['calls']+=1;u['harness_counts'][a.get('harness',r['harness'])]=u['harness_counts'].get(a.get('harness',r['harness']),0)+1;v=a.get('usage',{});u['usage_missing_calls']+=int(not v)
  for name,aliases in [('input_tokens',['input_tokens','prompt_tokens']),('output_tokens',['output_tokens','completion_tokens']),('cached_input_tokens',['cached_input_tokens','cache_read_input_tokens','cache_read_tokens']),('cache_creation_input_tokens',['cache_creation_input_tokens','cache_write_input_tokens']),('reasoning_tokens',['reasoning_output_tokens','thinking_tokens'])]:u[name]+=sum(int(v.get(x,0) or 0) for x in aliases)
  u['api_budget_charge_usd']+=float(a.get('budget_charge_usd') or 0)
  u['billed_usd']+=float(a.get('metadata',{}).get('header_cost_usd') or 0)
  u['reasoning_tokens']+=int(v.get('output_tokens_details',{}).get('thinking_tokens',0) or 0)
  u['reasoning_tokens']+=int(v.get('completion_tokens_details',{}).get('reasoning_tokens',0) or 0)
  if 'prompt_tokens' in v and not any(v.get(k) for k in ['cached_input_tokens','cache_read_input_tokens','cache_read_tokens']):u['cached_input_tokens']+=int(v.get('prompt_tokens_details',{}).get('cached_tokens',0) or 0)
  if 'prompt_tokens' in v and not any(v.get(k) for k in ['cache_creation_input_tokens','cache_write_input_tokens']):u['cache_creation_input_tokens']+=int(v.get('prompt_tokens_details',{}).get('cache_creation_tokens',v.get('prompt_tokens_details',{}).get('cache_write_tokens',0)) or 0)
  u['list_price_usd_not_billed']+=float(a.get('metadata',{}).get('list_price_usd') or 0)
# All reused code/forecasts also pinned under repo-relative paths.
external={}
for n in ['68','69','71','72','80']:
 for p in (CJ/'experiments').glob(n+'*/**/scripts/*.py'):external[str(p.relative_to(CJ.parent))]=sha(p)
E28=next((TTJ/'experiments').glob('28_*'))
for p in list((E28/'results').glob('h4_*.jsonl'))+[E28/'data_11-26-2026/human_ratings_old_11-26-2026.csv']:
 external[str(p.relative_to(CJ.parent))]=sha(p)
d={'date':'12-03-2026','time':datetime.now(ZoneInfo('America/Los_Angeles')).isoformat(),'files':{str(p.relative_to(E)):sha(p) for p in sorted(files)},'external':external,'coverage':coverage,'usage':usage,'cli_probes':probes,'reference_selection':json.loads((E/'REFERENCE_SELECTION.json').read_text()),'prereg_commit':'8834c8e0','human_scoring_before_freeze':False,'gateway_ledger':json.loads((E/'gateway_ledger.json').read_text()) if (E/'gateway_ledger.json').exists() else None,'canceled_requests':json.loads((E/'logs/interrupted_12-03-2026.json').read_text())}
(E/'FORECAST_FREEZE.json').write_text(json.dumps(d,indent=2)+'\n')
with (E/'AMENDMENTS.md').open('a') as f:
 f.write('\n## '+d['time']+' — forecast freeze before scoring\n\nFORECAST_FREEZE.json SHA-256: `'+sha(E/'FORECAST_FREEZE.json')+'`. Its files map lists every forecast file SHA-256; external lists reused code and historical forecasts. Coverage: `'+json.dumps(coverage)+'`. No outcomes have been scored. The freeze is committed and pushed before analyze85.py runs.\n')
print(json.dumps({'coverage':coverage,'usage':usage,'freeze_sha256':sha(E/'FORECAST_FREEZE.json')},indent=2))
