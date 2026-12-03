"""12-03-2026 post-scoring presentation only; reads frozen analysis, changes no statistics."""
import json
from pathlib import Path
from render85 import ci,fmt
E=Path(__file__).resolve().parents[1]
def run():
 d=json.loads((E/'results/analysis.json').read_text());f=d['frames']['sealed_N_live'];refs=d['primary_references'];models=d['freeze']['reference_selection']['models']
 pvals=', '.join(models[r]+' '+fmt(f['decisions'][r]['p_raw']['C1']) for r in refs)
 summary='**Why the primary claim did not pass:** all three mapped frontier references beat CONST on RPS and have negative CE/TVD point differences, but none passes C1, the within-task whole-file label shuffle (uncorrected RPS permutation p: '+pvals+'). C3 rating reassignment passes after Holm correction for all three. Only '+str(f['heterogeneous_tasks'])+'/'+str(f['n_tasks'])+' test tasks have heterogeneous file histograms. This is insufficient evidence for the registered within-task condition, not evidence that the judges are worse than CONST or that within-task discrimination is exactly zero.'
 text=(E/'results.md').read_text();assert '**Why the primary claim did not pass:**' not in text
 assert all(f['decisions'][r]['holm_corrected']=='NOT SUPPORTED' and f['decisions'][r]['p_raw']['C1']>.05 and f['decisions'][r]['p_holm']['C3']<=.05 for r in refs)
 text=text.replace('**Never-inspected-task correctness:',summary+'\n\n**Never-inspected-task correctness:',1)
 text=text.replace('Original Carbon R3 is INCONCLUSIVE / NOT_COMPUTABLE because complete forecasts are missing.','Original Carbon R3 — NOT_COMPUTABLE. Missing complete fresh forecasts prevent the registered test; correctness is INCONCLUSIVE.',1)
 picture='![12-03-2026 primary RPS, CE and TVD differences](results/primary_proper_scores_12-03-2026.png)\n\nFigure: historical ten-task test, train-fit maps; unadjusted 95% task-cluster intervals. RPS, CE and TVD advantages alone do not satisfy H1 because C1 fails. Model readings, no Lean replay, no DT. The separate [RPS frame comparison](results/frontier_dRPS_12-03-2026.png) uses R1=Astra, R2=Opus and R4=Sol.'
 text=text.replace('## Metrics and scope',picture+'\n\n## Metrics and scope',1)
 old=d['frames']['old_loto']['methods'];raw=', '.join(models[r]+': '+ci(old[r+':raw']['drps']) for r in refs)
 compare='The old-pool result needs a strict distinction: all three raw-forecast dRPS intervals include zero ('+raw+'), consistent with E75/E77’s lack of a raw old-pool win. The old-pool CE-mapped LOTO rows pass the descriptive rule after fitting on the other 24 old-pool tasks. That is target-pool adaptation; it is not zero-shot transfer from native_main. On native_main LOTO all three mapped references pass the descriptive rule, whereas the ten-task primary split fails C1. These different frames, training data and within-task permutation support explain why their verdicts differ. N251 and N316 both give primary NOT SUPPORTED for all three.'
 assert all(old[r+':raw']['drps']['lo']<0<old[r+':raw']['drps']['hi'] for r in refs)
 text=text.replace('Gateway total conservative','Attempt counts are driver CLI invocations or gateway requests, including recorded retries. Internal CLI backend retries are not separately observable; unavailable usage is not treated as a zero-token measurement.\n\nGateway total conservative',1)
 text=text.replace('## What failed last and handoff',compare+'\n\n## What failed last and handoff',1)
 if (E/'results/full_report_audit.json').exists():
  a=json.loads((E/'results/full_report_audit.json').read_text());text=text.replace('## Verification and limits','## Verification and limits\n\nAll '+str(a['all_table_lines_checked'])+' report table lines match the frozen JSON renderer; see results/full_report_audit.json. Credential and histogram-only provenance checks pass in results/artifact_audit.json.',1)
 layout=json.loads((E/'results/layout_check.json').read_text())
 if layout['exit_code']:
  text+='\nRepository-wide layout check: **FAIL outside E85**. E85 has its registry entry; the check reports unregistered upstream folders: '+', '.join('`'+x+'`' for x in layout['unregistered'])+'. The user permits only E85 registry edits, so sibling rows were not changed.\n'
 (E/'results.md').write_text(text)
if __name__=='__main__':run()
