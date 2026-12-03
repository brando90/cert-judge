"""12-03-2026 E85 matplotlib figure, task-clustered intervals; grids on every axis."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
E=Path(__file__).resolve().parents[1];d=json.loads((E/'results/analysis.json').read_text())
fig,axs=plt.subplots(1,3,figsize=(14,5))
for ax,(name,f) in zip(axs,[(n,d['frames'][n]) for n in ['sealed_N_live','native_loto','old_loto']]):
 keys=[r+':ce_map' for r in d['primary_references']]+['CONST','SIMPLE:seqmatcher'];keys=[k for k in keys if k in f['methods']]
 for i,k in enumerate(keys):
  r=f['methods'][k]['drps'];ax.errorbar(r['mean'],i,xerr=[[r['mean']-r['lo']],[r['hi']-r['mean']]],fmt='o',capsize=4)
 ax.set_yticks(range(len(keys)),keys);ax.invert_yaxis();ax.axvline(0,color='gray',linestyle='--');ax.grid(True);ax.set_title(name);ax.set_xlabel('RPS difference vs CONST (95% task CI)')
fig.suptitle('12-03-2026 E85: fresh frontier references with train-fit CE maps');fig.tight_layout();fig.savefig(E/'results/frontier_dRPS_12-03-2026.png',dpi=160);fig.savefig(E/'results/frontier_dRPS_12-03-2026.pdf');plt.close(fig)
