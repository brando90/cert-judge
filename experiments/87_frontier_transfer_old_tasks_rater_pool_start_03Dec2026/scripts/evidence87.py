"""12-03-2026 E87 immutable forecast manifest and counted execution evidence."""
import argparse,collections,hashlib,json,platform,subprocess
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
E=Path(__file__).resolve().parents[1];CJ=E.parents[1];ROOT=CJ.parent;TTJ=ROOT/'ttj'
def stamp():return datetime.now(ZoneInfo('America/Los_Angeles')).isoformat()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def rev(p):return subprocess.check_output(['git','-C',str(p),'rev-parse','HEAD'],text=True).strip()
def freeze():
 target=E/'results/forecast_freeze.json'
 assert not target.exists(),'Never silently overwrite a forecast freeze'
 requests={r['id']:r for r in map(json.loads,(E/'results/requests.jsonl').read_text().splitlines())}
 files=list((E/'results/cache').glob('*.json'));counts=collections.defaultdict(collections.Counter);seen=set()
 for p in files:
  r=json.loads(p.read_text());key=(r['model'],r['id']);assert key not in seen;seen.add(key)
  assert r['prompt_sha256']==requests[r['id']]['prompt_sha256'];assert r['seed']==8703
  assert p.stem==hashlib.sha256((r['model']+r['prompt_sha256']+'8703').encode()).hexdigest()
  counts[r['model']]['valid' if r.get('probs') is not None else 'failed' if r.get('attempts') else 'unattempted']+=1
 external=[next((CJ/'experiments').glob('68_*'))/'scripts/metrics.py',next((CJ/'experiments').glob('77_*'))/'scripts/cj_lib.py',CJ/'experiments/69_proxy_target_proper_score/69b/scripts/common.py',next((CJ/'experiments/archive').glob('44_*'))/'inputs/items.jsonl',next((CJ/'experiments').glob('77_*'))/'forecasts/codex_astra_rerun_1202.jsonl']
 e28=next((TTJ/'experiments').glob('28_*'))
 external+=list(e28.joinpath('results').glob('h4_codex_astra*.jsonl'))+list(e28.joinpath('results').glob('h4_agy_opus*.jsonl'))+list(e28.joinpath('results').glob('h4_agy_argon*.jsonl'))
 identity_glob=str(next((TTJ/'experiments').glob('09_*')).joinpath('ratings').relative_to(ROOT))+'/*native_main*.csv'
 identity_hashes=sorted(sha(p) for p in ROOT.glob(identity_glob))
 files += [E/'results/requests.jsonl',E/'results/input_audit.json',E/'results/input_freeze.json']
 for name in ['probes.json','gateway_ledger.jsonl','gemini_ledger.jsonl','gateway_prices.json']:
  p=E/'results'/name
  if p.exists():files.append(p)
 out={'date':'12-03-2026','as_of':stamp(),'purpose':'Frozen before first judge-outcome score; no model calls may change this manifest','coverage':dict(counts),'files':{str(p.relative_to(E)):sha(p) for p in files},'external_files':{str(p.relative_to(ROOT)):sha(p) for p in external},'scripts':{str(p.relative_to(E)):sha(p) for p in (E/'scripts').glob('*.py')},'cert_judge_commit':rev(CJ),'ttj_commit':rev(TTJ)}
 out['external_glob_hashes']={identity_glob:identity_hashes}
 dump(target,out);print('Frozen',dict(counts),sha(target))
def usage():
 native={};success=collections.defaultdict(collections.Counter)
 def add(model,r):
  z=native.setdefault(model,{'recorded_attempts':0,'attempts_with_usage':0,'attempts_without_usage':0,'counters':{}});z['recorded_attempts']+=1;u=r.get('usage')
  if u:
   z['attempts_with_usage']+=1
   for k,v in u.items():
    if isinstance(v,(int,float)):z['counters'][k]=z['counters'].get(k,0)+v
  else:z['attempts_without_usage']+=1
 for p in (E/'results/cache').glob('*.json'):
  r=json.loads(p.read_text())
  for x in r['attempts']:
   if 'harness' not in x:add(r['model'],x)
  if r.get('probs') is not None:
   success[r['model']][r['attempts'][-1].get('harness','included-plan native CLI')]+=1
 for r in json.loads((E/'results/probes.json').read_text()):add(r['model'],r)
 paid={};total=0
 for name in ['gateway_ledger.jsonl','gemini_ledger.jsonl']:
  p=E/'results'/name
  if not p.exists():continue
  for r in map(json.loads,p.read_text().splitlines()):
   z=paid.setdefault(r['model'],{'counted_calls':0,'calls_with_usage':0,'calls_without_usage':0,'input_tokens':0,'output_tokens_including_thought_when_reported':0,'budget_charge_usd':0.,'statuses':{}});z['counted_calls']+=1
   u=r.get('usage',{});z['calls_with_usage' if u else 'calls_without_usage']+=1;z['input_tokens']+=r.get('input_tokens',u.get('prompt_tokens',0));z['output_tokens_including_thought_when_reported']+=r.get('output_including_thought_tokens',u.get('completion_tokens',0));z['budget_charge_usd']+=r['budget_charge_usd'];total+=r['budget_charge_usd'];s=r.get('status','unknown');z['statuses'][s]=z['statuses'].get(s,0)+1
 assert total<=25
 dump(E/'results/usage.json',{'date':'12-03-2026','as_of':stamp(),'native_including_probes':native,'successful_forecast_harnesses':dict(success),'paid_including_probes_and_errors':paid,'total_budget_charge_usd':total,'cap_usd':25,'native_marginal_charge_usd':0,'native_limitations':'Original Opus and Carbon drivers were each interrupted once, with up to eight calls in flight per driver. Before immediate checkpointing, each worker could also have one earlier completed attempt not yet saved. Thus up to sixteen started attempts per interrupted driver may lack receipts. Counts above are recorded attempts, not a fabricated exact total. Gemini CLI does not expose token counters in captured responses; interrupted or usage-less attempts have unknown tokens. No paid runner was interrupted.','token_convention':'Native counter names preserved without conflating cache-read/create tokens. Paid input/output counters are provider usage; failed calls with no usage consume full conservative reservation, not an assertion of actual billing.','environment':{'python':platform.python_version(),'host':platform.node(),'numpy':__import__('numpy').__version__,'scipy':__import__('scipy').__version__,'sklearn':__import__('sklearn').__version__}})
 print('Counted budget charge',total)
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--freeze',action='store_true');ap.add_argument('--usage',action='store_true');a=ap.parse_args()
 if a.freeze:freeze()
 if a.usage:usage()
