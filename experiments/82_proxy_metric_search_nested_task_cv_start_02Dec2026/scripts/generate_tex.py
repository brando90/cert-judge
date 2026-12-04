"""12-02-2026: generate the research-report fragment from the checked JSON, no hand-entered scores."""
import json
from pathlib import Path
from make_report import fmt
E=Path(__file__).resolve().parents[1]; repo=E.parents[1]
r=json.loads((E/'results/e82_results.json').read_text())
t=[f'%% title: Nested task-level proxy selection (12-02-2026)', '%% result-date: 12-02-2026','%% result-time: '+r['date'].split()[1], '%% experiment: '+E.name, '%% headline: '+r['decision']['verdict']+' under the registered four-clause proxy rule; rating prediction is not certification.',r'\subsection*{Bottom line}',r'\textbf{'+r['decision']['verdict']+r'} under the frozen decision rule.',r'The analysis uses 316 ratings on 100 files from 25 historical VeriBench tasks.',r'All map fitting and candidate selection are nested within training tasks; the historical sealed split contains 10 test tasks.',r'The confidence intervals resample tasks with 10,000 draws.',r'\subsection*{Registered comparisons}',r'\FitWidth{\begin{tabular}{@{}l l l l@{}}',r'\toprule Comparison & RPS difference [95\% interval] & CE difference [95\% interval] & TVD difference [95\% interval] \\ \midrule']
for k,label in [('N1','Nested vs CONST'),('N2','Nested vs visible tests'),('S1','Sealed vs CONST'),('S2','Sealed vs visible tests')]:
 t.append(label+' & '+' & '.join(fmt(r[k][m]) for m in ['rps','ce','tvd'])+r' \\')
t +=[r'\bottomrule\end{tabular}}',r'\subsection*{Absolute scores}',r'\FitWidth{\begin{tabular}{@{}l l l l@{}}',r'\toprule Procedure & RPS [95\% interval] & CE [95\% interval] & TVD [95\% interval] \\ \midrule']
for scope in ['cv','sealed']:
 for n,label in [('P*[primary]','Selected'),('CONST','CONST'),('test_pass_frac|ce_map','Visible tests')]:
  x=r['headline_'+scope][n];t.append(scope+' '+label+' & '+' & '.join(fmt(x['absolute_ci'][m]) for m in ['rps','ce','tvd'])+r' \\')
t +=[r'\bottomrule\end{tabular}}',r'\subsection*{Limits and certified-property selector}', 'H2 holds: '+str(r['H2']['H2_holds'])+'. F2 (control hijack) holds: '+str(r['H2']['F2_holds'])+'.',r'Useful forecasts of human ratings do not establish semantic correctness or a trustworthy certificate.',r'The intervals condition on overlapping fitted cross-validation models, and the historical test labels have appeared in earlier analyses.',r'H2 contains historical rated demonstrations; H4 contains rater-derived conventions.',r'Visible-test elaboration can credit vacuous examples or proofs containing sorry.',r'\subsection*{Harness and reproducibility}',r'Deterministic CPU Python on skampere1, personal-codex lane; inherited Claude Code implementation audited and completed in Codex.',r'Zero new judge calls, zero new judge tokens, zero API cost.',r'Cached OpenAI API, Codex, Claude Code, Antigravity and vLLM judge forecasts retain the model identities in the linked report.',r'The prior Lean extraction uses Lean v4.22.0 and Mathlib 79e94a09; no differential testing.',r'Full candidate tables, secondary Spearman and Pearson statistics, source hashes and reproduction evidence are in the experiment folder.',r'\url{https://github.com/brando90/cert-judge/tree/main/experiments/'+E.name+'}',r'No Google Doc was created: this run explicitly prohibits posting outside repositories.']
i=t.index(r'\subsection*{Harness and reproducibility}')
t=t[:i]+[r'\subsection*{Harness and reproducibility}',
'Deterministic CPU Python on skampere1, personal-codex lane; inherited Claude Code implementation completed in Codex.',
'Zero new judge calls, tokens or API cost. Cached model and harness identities, secondary correlations and verification receipts are in the linked report.',
'Prior extraction: Lean v4.22.0, Mathlib 79e94a09; no differential testing.',
r'\href{https://github.com/brando90/cert-judge/tree/main/experiments/'+E.name+r'}{Full results, model ledger, source hashes and reproduction evidence.}']
p=repo/'latex/results/82_proxy_metric_search_nested_task_cv.tex' ;p.write_text('\n'.join(t)+'\n');print(p)
