"""12-03-2026 Build matched H4 requests without outcome scoring."""
import csv,json,hashlib,importlib.util,sys,shutil
from pathlib import Path
E=Path(__file__).resolve().parents[1];R=E.parents[1];T=R.parent/'ttj';B=next((T/'experiments').glob('28_*'))
spec=importlib.util.spec_from_file_location('builder',B/'scripts/build_h4_bundle.py');b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
sys.path.insert(0,str(R/'experiments/69_proxy_target_proper_score/69b/scripts'));import common as c
sha=lambda x:hashlib.sha256(x).hexdigest()
audit={r['item']:r for r in json.loads((B/'results/input_hash_audit_11-26-2026.json').read_text())['items']}
old=Path('/lfs/skampere1/0/brando9/veribench_vb100_phase7/experiments/100_karpathy_recipe_tc_judge_search_human_train_val_test')
meta={r['item']:r for r in map(json.loads,(old/'inputs/items.jsonl').read_text().splitlines())}
records=[]
for it,a in sorted(audit.items()):
 if a['set']=='old':
  m=meta[it];paths=[old/m[k] for k in ['py_ann_path','ref_ann_path','candidate_path']];task=m['task']
 else:
  m=next(x for x in c.items_from_ratings() if x['item_id']==it);task=m['task'];base=b.EXP09_MAIN;paths=[base/task/'python_source/source.py',base/m['gold_file'],base/m['candidate_file']]
 blobs=[p.read_bytes() for p in paths]
 assert [sha(x) for x in blobs]==[a[k] for k in ['py_sha256','ref_sha256','cand_sha256']],it
 texts=[x.decode('utf8','replace') for x in blobs]
 # Original old prompt file names are the file basenames; native names match E84.
 user=b.build_user_prompt(*sum(([p.name,s] for p,s in zip(paths,texts)),[]))
 records.append(dict(id=it,task=task,set=a['set'],system=b.build_h4_system(),user=user))
(E/'results/requests.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in records))
shutil.copyfile(B/'data_11-26-2026/structural_features_11-26-2026.csv',E/'results/structural_features.csv')
(E/'results/input_audit.json').write_text(json.dumps({'date':'12-03-2026','items':len(records),'hash_matched_files':3*len(records),'requests_sha256':sha((E/'results/requests.jsonl').read_bytes()),'old_source':str(old),'ttj_commit':__import__('subprocess').check_output(['git','-C',str(T),'rev-parse','HEAD'],text=True).strip(),'source_audit_sha256':sha((B/'results/input_hash_audit_11-26-2026.json').read_bytes())},indent=2))
(E/'results/selected_lanes.json').write_text(json.dumps([['codex','gpt-6-astra'],['claude','claude-opus-5-5'],['agy','gemini-4-carbon-high']],indent=2))
print('Prepared',len(records),'requests; matched',3*len(records),'file hashes; no outcome scoring.')
