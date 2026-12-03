"""12-03-2026 Bounded same-model included-plan recovery probes."""
import json,concurrent.futures
from run88 import E,call
pairs=[('claude_personal','claude-opus-5-5'),('agy','claude-opus-5-5-high')]
def one(z):
 r=call(*z,'Reply with only OK. Do not use tools.','recovery_probe_'+z[0],120);print(z,r['status'],r['text'][:120],flush=True);return {'lane':z[0],'model':z[1],**r}
with concurrent.futures.ThreadPoolExecutor(2) as p:rows=list(p.map(one,pairs))
(E/'results/recovery_probes.json').write_text(json.dumps(rows,indent=2))
