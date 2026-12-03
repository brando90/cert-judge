#!/usr/bin/env python3
"""12-03-2026 read-only check of imported proof dependencies in original gold; no relabeling."""
import concurrent.futures,datetime,json,re,subprocess,sys
from pathlib import Path
from zoneinfo import ZoneInfo
E=Path(__file__).resolve().parents[1];E90=next(E.parent.glob('90_*'));sys.path.insert(0,str(E90/'scripts'));import build_bank as B
out=E/'results/gold_axioms';out.mkdir(exist_ok=True)
def one(p):
 s=p.read_text();names=['.'.join(d.namespace+(d.name,)) for d in B.L.decls(s) if d.is_theorem];q=out/(p.parent.name+'.lean');q.write_text(s+'\n\n-- 12-03-2026 independent dependency inspection; original source above.\n'+'\n'.join('#print axioms '+n for n in names)+'\n')
 try:
  run=subprocess.run([str(B.LEAN),str(q)],env=B.ENV,capture_output=True,text=True,timeout=180);log=run.stdout+run.stderr;rc=run.returncode
 except subprocess.TimeoutExpired:log='TIMEOUT';rc=124
 q.with_suffix('.log').write_text(log);found={}
 for n in names:
  m=re.search("'[^']*"+re.escape(n)+r"' depends on axioms: \[([^\]]*)\]",log);empty=bool(re.search("'[^']*"+re.escape(n)+"' does not depend on any axioms",log))
  axioms=[a.strip() for a in m.group(1).split(',') if a.strip()] if m else []
  found[n]={'axioms':axioms,'trusted_standard_only':rc==0 and (bool(m) or empty) and all(a in ['propext','Classical.choice','Quot.sound'] for a in axioms)}
 r={'task':p.parent.name,'original_sha256':B.sha(s),'returncode':rc,'theorems':found};print(r['task'],rc,sum(x['trusted_standard_only'] for x in found.values()),'/',len(found),flush=True);return r
with concurrent.futures.ThreadPoolExecutor(4) as ex:rows=list(ex.map(one,sorted((E90/'sources').glob('task_*/reference.lean'))))
(E/'results/gold_axioms_12-03-2026.json').write_text(json.dumps({'date':'12-03-2026','as_of':datetime.datetime.now(ZoneInfo('America/Los_Angeles')).isoformat(),'purpose':'check original gold negatives for hidden nonstandard proof dependencies; does not change fixed labels','items':rows},indent=2)+'\n')
