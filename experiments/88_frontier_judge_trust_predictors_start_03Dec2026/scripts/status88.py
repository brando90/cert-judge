"""12-03-2026 Read-only E88 forecast progress; no human labels or scoring."""
import json,collections,datetime
from pathlib import Path
E=Path(__file__).resolve().parents[1]
c=collections.Counter();by=collections.defaultdict(lambda:collections.defaultdict(set))
for p in (E/'results/cache').glob('*.json'):
 try:z=json.loads(p.read_text())
 except ValueError:continue
 c[z['model'],z['status']]+=1
 if z['status']=='ok':by[z['model']][z['id']].add(z['seed'])
r={'date':datetime.datetime.now().astimezone().isoformat(),'models':{m:{'successful_samples':c[m,'ok'],'failed_samples':c[m,'failed'],'complete_five_files':sum(len(x)==5 for x in v.values())} for m,v in by.items()}}
print(json.dumps(r,indent=2))
