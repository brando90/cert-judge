"""12-03-2026 Audit provenance and tool use without reading human outcomes."""
import json,collections,datetime
from run88 import E,SUFFIX,sha,parse
rows={r['id']:r for r in map(json.loads,(E/'results/requests.jsonl').read_text().splitlines())}
routes=collections.defaultdict(set);route_counts=collections.Counter();counts=collections.Counter();events=collections.Counter();returned=collections.Counter();errors=[]
for p in (E/'results/cache').glob('*.json'):
 z=json.loads(p.read_text());r=rows[z['id']];k=z['seed']-8800
 prompt=r['system']+'\n\n'+r['user']+'\n\n'+SUFFIX[k]+f' Replicate seed label: {z["seed"]}. Do not use tools.'
 assert z['prompt_sha256']==sha(prompt),(p.name,'prompt')
 assert p.stem==sha(z['model']+sha(prompt)+str(z['seed'])),(p.name,'cache_key')
 assert z['task']==r['task'] and z['set']==r['set'],(p.name,'join')
 if z['status']=='ok':
  assert parse(z['text'])==z['parsed'],(p.name,'parser')
  routes[z['model']+'/'+z['id']].add(z['lane']);route_counts[z['model']+'/'+z['lane']]+=1
 counts[z['model']+'/'+z['status']]+=1
for p in (E/'logs').glob('*.json'):
 z=json.loads(p.read_text());lane=z.get('lane')
 if lane=='codex':
  for line in z.get('stdout','').splitlines():
   try:d=json.loads(line)
   except ValueError:continue
   if d.get('type')=='item.completed':events[d.get('item',{}).get('type','unknown')]+=1
 elif lane and lane.startswith('claude'):
  try:d=json.loads(z.get('stdout','{}'))
  except ValueError:continue
  for m in d.get('modelUsage',{}):returned['Claude Code/'+m]+=1
 elif lane=='stanford_api':returned['Stanford gateway/'+str(z.get('response',{}).get('model','unavailable'))]+=1
spent=sum(x['budget_charge_usd'] for x in json.loads((E/'results/gateway_probes.json').read_text()))+sum(x['budget_charge_usd'] for x in json.loads((E/'results/sol_ledger.json').read_text()))
assert spent<=25,spent
out={'date':datetime.datetime.now().astimezone().isoformat(),'harness':'deterministic CPU Python, no model call; no human outcomes read','counts':dict(counts),'successful_route_counts':dict(route_counts),'mixed_route_files':{k:sorted(v) for k,v in routes.items() if len(v)>1},'codex_completed_item_types':dict(events),'provider_reported_models':dict(returned),'paid_cost_or_reserved_usd':spent,'checks':['all cache keys bind model, prompt and seed','task and pool joins match frozen request construction','successful probabilities reparse exactly','paid actuals plus unresolved reservations <= $25']}
(E/'results/forecast_audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
