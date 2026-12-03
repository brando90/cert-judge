"""12-03-2026: reconstruct exact historical inputs; no outcome scoring."""
import json,hashlib,sys,importlib.util,csv,subprocess
from pathlib import Path
E=Path(__file__).resolve().parents[1];CJ=E.parents[1];TTJ=CJ.parent/'ttj'
E28=next((TTJ/'experiments').glob('28_*'))
spec=importlib.util.spec_from_file_location('b',E28/'scripts/build_h4_bundle.py');b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
sys.path.insert(0,str(CJ/'experiments/69_proxy_target_proper_score/69b/scripts'));import common as C
sha=lambda v:hashlib.sha256(v).hexdigest()
audit={r['item']:r for r in json.loads((E28/'results/input_hash_audit_11-26-2026.json').read_text())['items']}
# Exact-byte recovery, no substitution with newer references.
index={}
for root in [CJ/'data',TTJ/'experiments/09_prepare_packets_and_collect_human_ratings_start_28Sep2026/rating_task_packet']:
 for p in root.rglob('*'):
  if p.suffix in ['.py','.lean'] and p.is_file():index.setdefault(sha(p.read_bytes()),p)
# Recover the six exact old references from the published historical object.
recovered=E/'results/recovered_refs';recovered.mkdir(exist_ok=True)
for a in audit.values():
 if a['ref_sha256'] not in index:
  task=a['item'].split('__agent')[0]
  rel='experiments/100_karpathy_recipe_tc_judge_search_human_train_val_test/inputs/references/annotation/'+task+'.lean'
  content=subprocess.check_output(['git','-C','/lfs/skampere1/0/brando9/veribench','show','7d44faa22a:'+rel])
  assert sha(content)==a['ref_sha256']
  p=recovered/(task+'.lean');p.write_bytes(content);index[sha(content)]=p
rows=[];missing=[];manifest=[]
native={x['item_id']:x for x in C.items_from_ratings()}
old={r['item']:r for r in csv.DictReader((E28/'data_11-26-2026/human_ratings_old_11-26-2026.csv').open())}
oldtasks=sorted({r['task'] for r in old.values()},key=lambda s:sha(('exp87|'+s).encode()))
system=b.build_h4_system()+'\nIndependent forecast, variant seed 8703: assess the supplied artifact anew; return the requested six-category distribution and concise evidence.'
for item,a in sorted(audit.items()):
 keys=['py_sha256','ref_sha256','cand_sha256']; paths=[index.get(a[k]) for k in keys]
 if any(p is None for p in paths):missing.append({'item':item,'missing':[k for k,p in zip(keys,paths) if p is None]});continue
 texts=[p.read_bytes().decode('utf-8','replace') for p in paths]
 task=old[item]['task'] if item in old else native[item]['task'];pool='old' if item in old else 'native_main'
 split=('train' if oldtasks.index(task)<10 else 'val' if oldtasks.index(task)<15 else 'test') if pool=='old' else C.SPLIT[task]
 user=b.build_user_prompt(paths[0].name,texts[0],paths[1].name,texts[1],paths[2].name,texts[2])
 rows.append({'id':item,'task':task,'pool':pool,'split':split,'system':system,'user':user,'prompt_sha256':sha((system+'\n\n'+user).encode())})
 manifest.append({'id':item,'task':task,'pool':pool,'split':split,'hashes':{k:a[k] for k in keys},'paths':[str(p.relative_to(CJ.parent)) for p in paths],'length_ratio':min(1,len(texts[2])/max(1,len(texts[1])))})
(E/'results/input_audit.json').write_text(json.dumps({'matched':len(rows),'missing':missing,'items':manifest},indent=2))
(E/'results/requests.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows))
print('Matched',len(rows),'Missing',missing,flush=True)
assert len(rows)==175
