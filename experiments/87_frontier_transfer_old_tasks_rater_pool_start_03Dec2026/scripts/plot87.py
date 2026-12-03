"""12-03-2026 E87 frontier scores: matplotlib, task-clustered intervals."""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
E=Path(__file__).resolve().parents[1]
a=json.loads((E/'results/analysis.json').read_text());model=a['selected']['model']
fig,axes=plt.subplots(2,3,figsize=(14,7),layout='constrained')
methods=[model+'__'+x for x in ['T0','T1','T2','T3']]+['CONST','STRONG_length_CE']
labels=['Frontier raw','Frontier moment map','Frontier CE map','Frontier pool-aware','CONST','Length + CE map']
for row,(frame,title) in enumerate([('native_main__sealed10','Native TEST: 10 tasks; fitted on TRAIN10'),('old__loto25','Old: 25 tasks; target-pool LOTO adaptation')]):
 for col,metric in enumerate(['rps','ce','tvd']):
  ax=axes[row,col]
  for j,name in enumerate(methods):
   x,lo,hi=a['tables'][frame][name][metric];color='#145DA0' if j<4 else '#666666'
   ax.errorbar(x,j,xerr=np.array([[x-lo],[hi-x]]),fmt='o',color=color,capsize=3)
  ax.set_yticks(range(len(labels)),labels if col==0 else ['']*len(labels));ax.invert_yaxis();ax.set_xlabel(metric.upper()+' (lower is better)');ax.set_title(title if col==1 else metric.upper());ax.grid(True,alpha=.35)
fig.suptitle('12-03-2026 — E87: '+model+'\n95% task bootstrap intervals; H1 '+a['H1']+'; H2 '+a['H2'],fontsize=13)
out=E/'figures';out.mkdir(exist_ok=True)
fig.savefig(out/'12-03-2026_frontier_transfer.png',dpi=180)
fig.savefig(out/'12-03-2026_frontier_transfer.pdf')
plt.close(fig)
