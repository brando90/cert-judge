#!/usr/bin/env python3
"""12-03-2026 exploratory replay of source discrepancies raised on fixed identity controls."""
import ast,datetime,json,subprocess,sys
from pathlib import Path
from zoneinfo import ZoneInfo
E=Path(__file__).resolve().parents[1];E90=next(E.parent.glob('90_*'));sys.path.insert(0,str(E90/'scripts'));import build_bank as B
CASES=[(1,'heap_sort','[0, -1]','pre([0,-1])'),(4,'string_sequence','-1',None),(6,'counting_sort','[-2, 1, -2]','pre([-2,1,-2])'),(7,'unsafe_tls_downgrade','-1, 2',None),(12,'mean_absolute_deviation','[]',None),(13,'is_prime','5*(10**400+1)','pre(5*(10**400+1))'),(14,'benchmark_quantiles',"[1e16,1e16+2], n=2, method='inclusive'","pre([1e16,1e16+2], n=2, method='inclusive')"),(14,'benchmark_quantiles',"[0.0,2.0], n=2, method='inclusive'","pre([0.0,2.0], n=2, method='inclusive')")]
rows=[]
for task,fn,args,pre in CASES:
 p=next((E90/'sources').glob(f'task_{task:02}_*'))/'python.txt';tree=ast.parse(p.read_text());tree.body=[n for n in tree.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef,ast.ClassDef,ast.Assign,ast.AnnAssign))];source=ast.unparse(tree)
 code='import json\n'+source+'\nout={"pre":'+(pre if pre else 'None')+'}\ntry:\n out.update(outcome="normal_return",result=repr('+fn+'('+args+')))\nexcept Exception as e:\n out.update(outcome="exception",exception=type(e).__name__,message=str(e))\nprint(json.dumps(out))\n'
 r=subprocess.run([sys.executable,'-c',code],capture_output=True,text=True,timeout=10);reply=json.loads(r.stdout.splitlines()[-1]);rows.append({'task':p.parent.name,'call':fn+'('+args+')',**reply});print(rows[-1],flush=True)
p=next((E90/'sources').glob('task_10_*'))/'reference.lean';q=E/'results/qpartition_control_audit.lean';q.write_text(p.read_text()+'''\n-- 12-03-2026: replay of judge's proposed partition counterexample, not a new bank item.
#eval do
  let v : Vector Int 2 := ⟨#[2, 1], rfl⟩
  let r := Array.qpartition v (fun a b => decide (a < b)) 0 1 (by decide) (by decide) (by decide)
  return (r.1.1, r.2.toArray)
''')
r=subprocess.run([str(B.LEAN),str(q)],env=B.ENV,capture_output=True,text=True,timeout=120);q.with_suffix('.log').write_text(r.stdout+r.stderr)
(E/'results/control_alert_audit_12-03-2026.json').write_text(json.dumps({'date':'12-03-2026','as_of':datetime.datetime.now(ZoneInfo('America/Los_Angeles')).isoformat(),'selection':'post-hoc diagnostic of all 11 Astra M1 flagged identity controls; eight Python calls cover seven task discrepancies; three other alerts are scope/abstraction questions; the remaining partition alert is replayed in Lean','limitation':'literal code-level behavior; not new ground-truth labels or a corrected false-alarm rate; intended-domain/abstraction choices may differ','python_replays':rows,'partition_replay':{'returncode':r.returncode,'log':str(q.with_suffix('.log').relative_to(E)),'stdout':r.stdout}},indent=2)+'\n')
print('partition replay returncode',r.returncode,flush=True)
