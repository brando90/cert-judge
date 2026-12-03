#!/usr/bin/env python3
"""12-03-2026 score distributions; display clipping only, no analytical transformation."""
import collections,datetime,json
from pathlib import Path
from zoneinfo import ZoneInfo
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
E=Path(__file__).resolve().parents[1];E90=next(E.parent.glob('90_*'))
rows={r['id']:r for r in json.loads((E90/'results/defect_manifest.json').read_text())['items'] if r['admitted']}
groups=collections.defaultdict(list)
for path in (E/'forecasts').glob('*.json'):
 r=json.loads(path.read_text())
 if r['status']=='ok':groups[r['model_key']].append(r)
families=['C0','C1','D1','D2','D3','D4','D6','D7','D8'];labels=['Identity','Preserving rewrite','Joint inconsistency','Vacuity','False statement','Complete deletion','Subtle false (8 tasks)','Buggy predicate','Domain omission (4 tasks)']
(E/'figures').mkdir(exist_ok=True)
for model,forecasts in sorted(groups.items()):
 fig,ax=plt.subplots(figsize=(11,6.8));rng=np.random.default_rng(91)
 for mode,color,offset in [('M2','#1f77b4',-.14),('M1','#d95f02',.14)]:
  rr=sorted([r for r in forecasts if r['mode']==mode],key=lambda r:r['id']);xs=[];ys=[]
  for r in rr:
   fam=rows[r['id']]['family'];xs.append(np.clip(r['parsed']['p_defective'],1e-4,1-1e-4));ys.append(families.index(fam)+offset+rng.uniform(-.065,.065))
  ax.scatter(xs,ys,s=21,alpha=.65,color=color,label=f'{mode}: {len(rr)}/{len(rows)} forecasts')
 ax.set_xscale('logit');ticks=[.0001,.001,.01,.1,.5,.9,.99,.999,.9999];ax.set_xticks(ticks,[str(x) for x in ticks]);ax.set_xlim(.00007,.99993)
 ax.set_yticks(range(len(families)),labels);ax.invert_yaxis();ax.axvline(.5,color='black',linestyle='--',linewidth=1,label='Fixed detection threshold')
 ax.set_xlabel('P(defective), logit axis; values clipped only for display');ax.set_title(f'12-03-2026: {model} formal-spec forecasts\nNamed-obligation labels; implementation/specification boundary is a material limitation',fontsize=12,pad=14)
 ax.grid(True);ax.legend(loc='upper center',bbox_to_anchor=(.5,-.14),ncol=3,fontsize=8);fig.tight_layout(rect=[0,.04,1,.97]);fig.savefig(E/'figures'/f'{model}_scores_12-03-2026.png',dpi=180);fig.savefig(E/'figures'/f'{model}_scores_12-03-2026.pdf');plt.close(fig)
print('plotted',sorted(groups),datetime.datetime.now(ZoneInfo('America/Los_Angeles')).isoformat())
