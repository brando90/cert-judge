"""12-03-2026 Probe existing owned included Claude accounts; no new API use."""
from run88 import E,call
import concurrent.futures,json,datetime
p=E/'results/claude_other_accounts.json';assert not p.exists()
def one(lane):
 r=call(lane,'claude-opus-5-5','Reply only OK. Do not use tools.','probe_'+lane,120);r.update(lane=lane,model='claude-opus-5-5');print(lane,r['status'],r['text'][:150],flush=True);return r
with concurrent.futures.ThreadPoolExecutor(2) as x:rows=list(x.map(one,['claude_generic','claude_s1']))
p.write_text(json.dumps({'date':datetime.datetime.now().astimezone().isoformat(),'rows':rows},indent=2))
