#!/usr/bin/env python3
"""12-02-2026: Extract anonymous, portable inputs without scoring outcomes."""
import csv, hashlib, json
from pathlib import Path
E=Path(__file__).resolve().parents[1]
R=next(p for p in E.parents if (p/'py_src/cert_judge').exists())
pins={}
def read(p):
    raw=p.read_bytes(); pins[str(p.relative_to(R)) if p.is_relative_to(R) else str(p)]=hashlib.sha256(raw).hexdigest(); return raw.decode()
def dump(p,d): p.write_text(json.dumps(d,indent=2,allow_nan=False)+'\n')
e58=R/'experiments/58_open_weight_judges_on_e39_e42_probes'
a=json.loads(read(e58/'results/full_13_judges_2026-10-30/ANALYSIS.json'))
items=json.loads(read(e58/'results/criterion_items.json'))['items']
# Authentic corrected three-expert labels; explicit legacy alias used by E67.
labels=[]
for fn in ['participant1_data_correct_prompt.tsv','participant2_data_pass_1.tsv','participant3_data_pass_1.tsv']:
    rows=csv.DictReader(read(R/'experiments/human_labels'/fn).splitlines(),delimiter='\t'); d={}
    for row in rows:
        if (row['human_score_0_5'] or '').strip():
            name=Path(row['candidate_file']).stem.replace('1_unsafeMultiply_safe','0_unsafeMultiply_safe')
            d[name]=float(row['human_score_0_5'])
    labels.append(d)
for it in items: it['ratings']=[d[it['item']] for d in labels if it['item'] in d]
units=[]
for u in a['units']:
    hp=R.parent/'e58_merged/main/harvest/e39'/ (u['config'].replace('|','__')+'.json')
    h=json.loads(read(hp)); reps={it['item']:[] for it in items}
    for c in h['cells']:
        if c['kind']=='crit' and c['key'] in reps and c['level']==0 and c['status'] in ['measured','deterministic'] and c.get('score') is not None:
            reps[c['key']].append(float(c['score']))
    units.append({k:u[k] for k in ['config','model_key','prompt_key','model_family']} | {'proxy':u['indices']['C_ms_gold'],'saved_criterion':u['criteria']['heldout']['spearman'],'repeats':[reps[it['item']] for it in items],'harness':h.get('harness'),'selector':h.get('selector'),'kwargs':h.get('kwargs')})
dump(E/'data/historical.json',{'date':'12-02-2026','items':items,'units':units,'saved_gate':a['gate']})
for snapshot in ['N251','N_live']:
    path=next((R/'experiments').glob('72_*/results/ratings_item_hist_'+snapshot+'.csv'))
    rows=list(csv.DictReader(read(path).splitlines()))
    for row in rows:
        row['counts']=[int(row['c'+str(k)]) for k in range(6)]
    dump(E/f'data/{snapshot}.json',rows)
files=[R/'experiments/69_proxy_target_proper_score/69b/results/forecasts_all_measured.jsonl']+sorted((R/'experiments/71_reasoning_and_ensemble_proper_score/results').glob('forecasts_api*_cot.jsonl'))
forecasts=[]
for path in files:
    for line in read(path).splitlines():
        row=json.loads(line)
        forecasts.append({k:row.get(k) for k in ['judge','model','source','item_id','task','split','probs','status']})
dump(E/'data/native_forecasts.json',forecasts)
dump(E/'data/input_pins.json',{'date':'12-02-2026','sha256':pins})
print('Prepared',len(units),'historical configurations;',len(forecasts),'native forecast rows. No outcomes scored.')
