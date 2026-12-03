#!/usr/bin/env python3
"""12-02-2026: metadata-only provenance and coverage audit; no model calls."""
import csv
import json
from pathlib import Path
import run_exp80 as R

E = R.EXP
read = lambda p: list(csv.DictReader(Path(p).open()))
splits = read(next(R.TTJ.glob('experiments/27*/data_11-24-2026/task_splits_11-24-2026.csv')))
test = sorted(t for t, s in R.C.SPLIT.items() if s == 'test')
overlap = {s: sorted(r['task'] for r in splits if r['split'] == s and r['task'] in test) for s in ('train','val','test')}
oldpath = next(R.REPO.glob('experiments/58*/results/criterion_items.json'))
old = json.loads(oldpath.read_text())['items']
new = read(R.HIST['N_live'])
oldtasks = sorted({r['task'] for r in old})
gatepath = next(R.REPO.glob('experiments/58*/results/full_13*/ANALYSIS.json'))
gate = json.loads(gatepath.read_text())
models = sorted({u['model_key'] for u in gate['units']})
outside = {}
for name, filename in R.E72.H4_FILES.items():
    rows = [json.loads(s) for s in (R.TTJ/R.E72.H4_DIR/filename).read_text().splitlines() if s.strip()]
    ids = sorted({r['id'] for r in rows if not r['id'].startswith('native-heavy')})
    outside[name] = {'item_ids': ids, 'n_items':len(ids), 'n_tasks':len({x.rsplit('__agent',1)[0] for x in ids})}
h2 = read(R.TTJ/R.E72.H2_FILE)
outside['H2'] = {'item_ids': sorted({r['item'] for r in h2 if r['set']=='old'})}
out = {'date':'12-02-2026', 'test_tasks':test, 'h3_exp27_split_overlap':overlap,
       'historical_gate_models':models, 'historical_gate_n_models':len(models),
       'historical_gate_criterion_tasks':oldtasks, 'historical_gate_criterion_items':len(old),
       'historical_gate_task_overlap':sorted(set(oldtasks)&set(R.C.SPLIT)),
       'historical_gate_new_task_forecasts':'NOT_FOUND in E58 full_13 ANALYSIS/criterion_items and E64 protocol; gate outputs concern old task pool, not the 100 native_main files',
       'outside_current_rated_pool':outside,
       'sources':{str(p.relative_to(R.REPO)):R.sha256_file(p) for p in (oldpath,gatepath)},
       'judge_harness_model_metadata': R.E72.JUDGE_INFO,
       'h2_correction':'Exp25 PREREG section data: four rated demos from old training tasks; not zero-demo. No new-pool task demos documented.',
       'h3_leak':'Exp27 build_h3_requests.py pools all train ratings into base rate; task_12 and task_13 are Exp69C test. Task_11 and task_24 are Exp27 validation, not base-rate training.',
       'scope':'Previously opened test split. Exp69C/71/72 test results already public; Exp74 CV fits across these tasks. E80 fits use only designated train tasks, but never-used-to-select claim cannot be certified.'}
(E/'results/input_audit.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:out[k] for k in ('date','h3_exp27_split_overlap','historical_gate_n_models','historical_gate_task_overlap')},indent=2))

counts = {}
for snap,path in R.HIST.items():
    rows=read(path)
    assert len({r['item_id'] for r in rows}) == 100
    assert all(sum(int(r['c'+str(k)]) for k in range(6))==int(r['n_ratings']) for r in rows)
    counts[snap]={'items':len(rows),'tasks':len({r['task'] for r in rows}),
                  'ratings':sum(int(r['n_ratings']) for r in rows),
                  'split_rating_counts':{s:sum(int(r['n_ratings']) for r in rows if r['split']==s) for s in sorted({r['split'] for r in rows})}}
(E/'results/rating_count_check.json').write_text(json.dumps({'date':'12-02-2026','checks':counts},indent=2)+'\n')

# Post hoc descriptive support size, added after observing control non-rejections.
from fractions import Fraction
from collections import Counter, defaultdict
import math
support={}
for snap,path in R.HIST.items():
    groups=defaultdict(list)
    for r in read(path):
        if r['split']=='test':
            groups[r['task']].append(tuple(Fraction(int(r['c'+str(k)]),int(r['n_ratings'])) for k in range(6)))
    sizes={t:math.factorial(len(g))//math.prod(math.factorial(n) for n in Counter(g).values()) for t,g in groups.items()}
    support[snap]={'informative_tasks':sum(n>1 for n in sizes.values()),'distinct_joint_label_assignments':math.prod(sizes.values()),'distinct_assignments_per_task':sizes}
(E/'results/c1_support_posthoc.json').write_text(json.dumps({'date':'12-02-2026','status':'post hoc descriptive; does not alter verdict','snapshots':support},indent=2)+'\n')
