"""12-03-2026 recover old packet text by exact historical audit hashes; no labels scored."""
import json,hashlib,importlib.util
from pathlib import Path
E=Path(__file__).resolve().parents[1];CJ=E.parents[1];TTJ=CJ.parent/'trustworthy-theorem-judges';E28=next((TTJ/'experiments').glob('28_*'))
X=Path('/lfs/skampere1/0/brando9/vb100/experiments/100_karpathy_recipe_tc_judge_search_human_train_val_test')
spec=importlib.util.spec_from_file_location('h4',E28/'scripts/build_h4_bundle.py');h4=importlib.util.module_from_spec(spec);spec.loader.exec_module(h4)
audit={r['item']:r for r in json.loads((E28/'results/input_hash_audit_11-26-2026.json').read_text())['items'] if r['set']=='old'}
systems={r['seed']:r['system'] for r in map(json.loads,(E/'requests.jsonl').read_text().splitlines())}
rows=[];art=[]
for it in map(json.loads,(X/'inputs/items.jsonl').read_text().splitlines()):
 if it['item'] not in audit:continue
 texts=[]
 for k,h in [('py_ann_path','py_sha256'),('ref_ann_path','ref_sha256'),('candidate_path','cand_sha256')]:
  p=X/it[k];b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==audit[it['item']][h],(it['item'],k);texts.append(b.decode('utf-8','replace'))
 user=h4.build_user_prompt(it['gold_file_name'].replace('.lean','.py'),texts[0],it['gold_file_name'],texts[1],it['candidate_file'],texts[2])
 art.append({'id':it['item'],'task':it['task'],'set':'old','py_text':texts[0],'ref_text':texts[1],'cand_text':texts[2]})
 for seed,system in systems.items():rows.append({'id':it['item'],'task':it['task'],'set':'old','seed':seed,'system':system,'user':user,'prompt_sha256':hashlib.sha256((system+'\n\n'+user).encode()).hexdigest()})
assert len(art)==75 and len(rows)==150
for name,data in [('old_requests.jsonl',rows),('old_artifacts.jsonl',art)]:
 p=E/name;p.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in data));print(name,len(data),hashlib.sha256(p.read_bytes()).hexdigest())
