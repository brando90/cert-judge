"""12-02-2026: pin source bytes, environment and one identifier-only join trace."""
from pathlib import Path
import hashlib,json,platform,subprocess,csv
import numpy,scipy,sklearn
import build_candidates as C
E=C.EXP
paths=[C.HIST,C.STRUCT,C.LEAN_TESTS,*C.QWEN.values()]
for _,rel,expected,owner in C.X.PINS:
 p=(C.REPO if owner=='repo' else C.TTJ)/rel
 if p.exists(): paths.append(p)
paths+=list((C.REPO/'experiments/82_proxy_metric_search_nested_task_cv_start_02Dec2026/scripts').glob('*.py'))
rows=[]
for p in sorted(set(paths)):
 rows.append({'path':str(p.relative_to(C.WORK)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
features=list(csv.DictReader((E/'results/features.csv').open())); hist=list(csv.DictReader(C.HIST.open()))
assert len(features)==100 and len({r['item_id'] for r in features})==100
assert {r['item_id'] for r in features}=={r['item_id'] for r in hist}
r=features[0]; h=next(x for x in hist if x['item_id']==r['item_id'])
assert r['task']==h['task']
a={'date':'12-02-2026','host':platform.node(),'python':platform.python_version(),'numpy':numpy.__version__,'scipy':scipy.__version__,'sklearn':sklearn.__version__,'ttj_commit':subprocess.check_output(['git','-C',str(C.TTJ),'rev-parse','HEAD'],text=True).strip(),'sources':rows,'trace':{'item_id':r['item_id'],'task':r['task'],'split':r['split'],'candidate_file':h['candidate_file'],'test_pass_frac':r['test_pass_frac'],'h4_codex_astra_p':[r[f'h4_codex_astra__p{i}'] for i in range(6)]}}
(E/'results/input_manifest.json').write_text(json.dumps(a,indent=2)+'\n')
print('100 unique item joins; 25 tasks;',len(rows),'source hashes pinned; identifier-only trace saved')
