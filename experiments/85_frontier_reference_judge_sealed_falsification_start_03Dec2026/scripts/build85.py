"""12-03-2026 outcome-blind prompt construction and input pins."""
import csv,json,hashlib,importlib.util
from pathlib import Path
E=Path(__file__).resolve().parents[1]; CJ=E.parents[1]; TTJ=CJ.parent/'trustworthy-theorem-judges'
E28=next((TTJ/'experiments').glob('28_*'))
spec=importlib.util.spec_from_file_location('h4',E28/'scripts/build_h4_bundle.py'); h4=importlib.util.module_from_spec(spec);spec.loader.exec_module(h4)
sha=lambda b:hashlib.sha256(b).hexdigest()
system=h4.build_h4_system()
variant=system.replace('Rate exactly as a careful expert human rater following these instructions would.','Apply the instructions below as a careful expert human rater would apply them.').replace('The six probabilities in score_distribution must be non-negative and sum to 1.0.','Assign non-negative probabilities to all six scores; their total must equal 1.0.')
audit={r['item']:r for r in json.loads((E28/'results/input_hash_audit_11-26-2026.json').read_text())['items']}
hist=next((CJ/'experiments').glob('72_*'))/'results/ratings_item_hist_N_live.csv'
packet=TTJ/'experiments/09_prepare_packets_and_collect_human_ratings_start_28Sep2026/rating_task_packet/main_rating_task'
rows=[]; pins={}
for r in csv.DictReader(hist.open()):
 paths=[packet/r['task']/'python_source/source.py',packet/r['task']/'gold_lean/reference.lean',packet/r['candidate_file']]
 texts=[]
 for p,k in zip(paths,['py_sha256','ref_sha256','cand_sha256']):
  b=p.read_bytes(); assert sha(b)==audit[r['item_id']][k],(r['item_id'],k); texts.append(b.decode('utf-8','replace'));pins[str(p.relative_to(CJ.parent))]=sha(b)
 user=h4.build_user_prompt('source.py',texts[0],'reference.lean',texts[1],paths[2].name,texts[2])
 for seed,s in [(8500,system),(8501,variant)]:
  rows.append(dict(id=r['item_id'],task=r['task'],set='native_main',seed=seed,system=s,user=user,prompt_sha256=sha((s+'\n\n'+user).encode())))
(E/'requests.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows))
for root in [CJ,TTJ]:
 for p in ([hist,hist.with_name('ratings_item_hist_N251.csv')] if root==CJ else [E28/'data_11-26-2026/human_ratings_old_11-26-2026.csv',E28/'scripts/build_h4_bundle.py',E28/'results/input_hash_audit_11-26-2026.json']):pins[str(p.relative_to(CJ.parent))]=sha(p.read_bytes())
pins[str((E/'requests.jsonl').relative_to(CJ.parent))]=sha((E/'requests.jsonl').read_bytes())
(E/'input_pins.json').write_text(json.dumps(pins,indent=2)+'\n')
print('12-03-2026 built',len(rows),'requests; 100/100 native files hash-match TTJ28 input audit; sha',sha((E/'requests.jsonl').read_bytes()))
