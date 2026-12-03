import json, hashlib, importlib.util, os
from pathlib import Path
TTJ=Path(os.environ.get("TTJ_ROOT", Path.home()/"agent-tools/cj-overnight-1202/ttj"))
E28=next((TTJ/'experiments').glob('28_*'))
spec=importlib.util.spec_from_file_location('b',E28/'scripts/build_h4_bundle.py'); b=importlib.util.module_from_spec(spec); spec.loader.exec_module(b)
audit={r['item']:r for r in json.load(open(E28/'results/input_hash_audit_11-26-2026.json'))['items']}
h=lambda s: hashlib.sha256(s.encode('utf-8')).hexdigest()
recs=[json.loads(l) for l in open('artifacts_all175.jsonl')]
bad=0
for r in recs:
    a=audit[r['item']]
    if (h(r['py_text']),h(r['ref_text']),h(r['cand_text']))!=(a['py_sha256'],a['ref_sha256'],a['cand_sha256']): bad+=1
print('records',len(recs),'hash mismatches (decoded text)',bad)
sp=b.build_h4_system(); out=Path('requests_h4_all175.jsonl')
with out.open('w',encoding='utf-8') as f:
    for r in recs:
        u=b.build_user_prompt(r['py_name'],r['py_text'],r['ref_name'],r['ref_text'],r['cand_name'],r['cand_text'])
        f.write(json.dumps({"id": r["item"], "task": r["task"], "set": r["set"], "system": sp, "user": u}, ensure_ascii=False) + "\n")
print('sha',hashlib.sha256(out.read_bytes()).hexdigest()); print('expect 542bd9c42f45b3251d9a78e7732d55d33c4eec08c0221f87e9f620fa0b69ae77')
