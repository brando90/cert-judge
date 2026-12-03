"""12-03-2026 presentation-only proper-score figure; no new statistical computation."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator,FormatStrFormatter
E=Path(__file__).resolve().parents[1];d=json.loads((E/'results/analysis.json').read_text());f=d['frames']['sealed_N_live'];models=d['freeze']['reference_selection']['models']
keys=[r+':ce_map' for r in d['primary_references']]+['CONST','SIMPLE:seqmatcher'];labels=[models[r]+' (CE map)' for r in d['primary_references']]+['CONST','SequenceMatcher (CE map)']
fig,axes=plt.subplots(1,3,figsize=(15,4.7),sharey=True)
for ax,m in zip(axes,['rps','ce','tvd']):
 for i,k in enumerate(keys):
  q=f['methods'][k]['d'+m];ax.errorbar(q['mean'],i,xerr=[[q['mean']-q['lo']],[q['hi']-q['mean']]],fmt='o',capsize=4,color=['#2474a8','#d76b18','#29934a','#333333','#777777'][i])
 ax.set_yticks(range(len(keys)),labels);ax.axvline(0,color='#777777',linestyle='--');ax.grid(True);ax.set_title(m.upper());ax.set_xlabel('Difference versus CONST; lower is better');ax.xaxis.set_major_locator(MaxNLocator(4));ax.xaxis.set_major_formatter(FormatStrFormatter('%.3f'))
axes[0].invert_yaxis();fig.suptitle('12-03-2026 E85: H1 NOT SUPPORTED for all three frontier references\nHistorical 10-task test; C1 shuffle condition fails; 95% task-cluster intervals',fontsize=12)
fig.tight_layout();fig.savefig(E/'results/primary_proper_scores_12-03-2026.png',dpi=160);fig.savefig(E/'results/primary_proper_scores_12-03-2026.pdf');plt.close(fig)
