#!/usr/bin/env python3
"""12-03-2026 render bank accounting and scoped report fragments from checked artifacts."""
import argparse,collections,datetime,hashlib,json
from pathlib import Path
from zoneinfo import ZoneInfo
from report import NAMES,fmt,ci
E=Path(__file__).resolve().parents[1];E90=next(E.parent.glob('90_*'))
def esc(s):
 return ''.join({'&':r'\&','%':r'\%','$':r'\$','#':r'\#','_':r'\_','{':r'\{','}':r'\}','~':r'\textasciitilde{}','^':r'\textasciicircum{}','\\':r'\textbackslash{}'}.get(c,c) for c in str(s))
def table(headers,rows):
 return '\\FitWidth{\\begin{tabular}{@{}'+'l'*len(headers)+'@{}}\n\\toprule\n'+' & '.join(esc(x) for x in headers)+r' \\ \midrule'+'\n'+'\n'.join(' & '.join(esc(x) for x in row)+r' \\' for row in rows)+'\n\\bottomrule\n\\end{tabular}}\\par\\medskip\n'
def main():
 a=argparse.ArgumentParser();a.add_argument('--final',action='store_true');a.add_argument('--input',default='results/analysis.json');args=a.parse_args()
 now=datetime.datetime.now(ZoneInfo('America/Los_Angeles'));d=json.loads((E/args.input).read_text());bank=json.loads((E90/'results/defect_manifest.json').read_text());rows=bank['items'];valid=[r for r in rows if r['admitted']];summary=[]
 for f in ['C0','C1','D1','D2','D3','D4','D5','D6','D7','D8']:
  rr=[r for r in rows if r['family']==f];vv=[r for r in rr if r['admitted']];summary.append([f,{'C0':'Identity','C1':'Preserving rewrite'}.get(f,NAMES.get(f,f)),len(rr),len(vv),len(set(r['task'] for r in vv))])
 proofs=collections.Counter()
 for p in (E90/'checks').glob('task_*/witness.json'):
  w=json.loads(p.read_text())
  for key in ['gold_check','wrong_check','valid_input_check']:
   r=w[key];method='kernel proof' if r.get('kernel_checked') or r.get('original_proof_fallback',{}).get('kernel_checked') else 'Lean evaluation';proofs[key,method]+=1
 lines=['# 12-03-2026 — Checked obligation mutations and validity limits',f'\nAs of {now.isoformat()}. Experiment agent C; personal-codex; skampere1.','\n## Bottom line',f'\nThe bank fixed before judging contains **{len(valid)}/{len(rows)} validated formal-obligation items** across 25 tasks: 125 gold-relative correct controls and 237 defects under the named-obligation interpretation. Coverage is incomplete, and native Python correctness is **INCONCLUSIVE**. This is not an unconditional semantic-spec benchmark: retained executable definitions and Python/Lean domain differences materially affect interpretation.','\nThe literal judge verdicts are in [Experiment 91](../'+E.name+'/results.md): '+ '; '.join(k.replace('|',' ')+' '+v['verdict'] for k,v in d['judges'].items())+'.','\n## Bank accounting','\n| Family | Meaning | Declared slots | Validated items | Task clusters |','|---|---|---:|---:|---:|']
 lines += ['| '+' | '.join(map(str,r))+' |' for r in summary]
 lines += ['\nAll 163 unvalidated slots remain in results/defect_manifest.json with reasons. There are no fabricated equivalent negatives. Partial-deletion levels 1/2, all over-strong alternatives and the optional natural-spec condition are NOT_BUILT. Subtle false includes seven off-by-one, one wrong-index and one swapped-argument item across eight tasks. Domain-related omission has four gold-sourced examples, not evidence that external domain knowledge is required.','\n## What the checks establish','\nEvery selected wrong program has a recorded formal-gold violation and a Lean-Pre-valid input. Tautological or empty named obligations accept these programs by generic derivations. The check interprets executable definitions as context, not as the behavioral obligations being tested. Under a whole-file definition-as-specification interpretation, omission equivalence can differ. These witnesses therefore do not resolve that interpretation dispute or establish the strict full-file witness requirement for vacuity/deletion/domain omissions.','\n| Check | Kernel proofs | Lean evaluations |','|---|---:|---:|']
 for key in ['gold_check','wrong_check','valid_input_check']:lines.append(f"| {key} | {proofs[key,'kernel proof']} | {proofs[key,'Lean evaluation']} |")
 lines += ['\nThe four preserving transformations have bidirectional generic equivalence proofs. Joint inconsistency has a separate derivation of False from the added axioms, not from sorry. Every presented candidate elaborated after normalization, but elaboration is a construction check, never a prediction target. Original gold proof-dependency inspection found 366/366 theorems using only standard logical axioms.','\nThe native-source diagnostic found 24 normal Python returns and one exception among the 25 concrete counterparts. The mean-absolute-deviation empty input raises ZeroDivisionError despite Lean Pre=True and the totalized gold result zero. No post-score witness replacement or relabeling was made. Gold-relative control alerts therefore must not be interpreted as an independently adjudicated native false-alarm rate. Two Python excerpts retain dangling test scaffolding after check-definition removal (tasks 07 and 16); the same excerpt is used in every condition for that task.','\n## Inputs, tools and freezes','\nHistorical trustworthy-theorem-judges snapshot 67fcc2bae293057c5b25a29cf1ed9d28f6b909b7, Exp09 main-rating packet, 25 tasks. This is not a current VeriBench release-wide score. All reference/Python sources are byte-copied under sources; normalized views and every selected item have hashes. No original gold reference was edited.','\nThe experiment coordinator authored templates and specified witnesses. Construction and scoring used deterministic Python, with no separate proposal-model calls. Ground-truth checks: Lean 4.22.0 / Mathlib v4.22.0, CPU only. No Python random-replay labels were used; the later Python source checks are explicitly diagnostic. Coordinator harness: personal-codex; coordinator model identifier was not exposed by the runtime. Paid calls: 0; cost $0. Exact dependencies are recorded in Experiment 91/results/dependency_provenance_12-03-2026.json.','\nPreregistration a096c101; immutable bank aa03758d; verified push receipt f291beda, all before judging. Original Grok PREREGs were preserved. AMENDMENT_01/02 define construction; later Experiment 91 amendments describe transport-only and explicitly separate included-plan harness recovery.','\nManifest SHA-256: `'+hashlib.sha256((E90/'results/defect_manifest.json').read_bytes()).hexdigest()+'`.','\n## Missing work and interpretation','\nThe full eight-fix implementation is incomplete. Source files exist; missing constructions must not be described as unavailable input. No correct-alternative bank, complete partial-deletion ladder, broad subtle/domain coverage, or at-least-40-item natural-spec labeling was completed. Prompt wording hides family IDs and seed provenance but mentions several failure concepts; this residual cueing is recorded in the implementation check. No changes were made to scored bank items after forecasts.','\nSee Experiment 91 IMPLEMENTATION_CHECK_12-03-2026.md, CONTROL_ALERT_AUDIT_12-03-2026.md and FOLLOWUP_12-03-2026.md. They separate fixed-label results from native-source claims and document the next validation target.','\n## Comparison with the sibling','\nThe sibling trustworthy51/52 study shares the historical source tasks and related transformations. Our preregistration was pushed before reading its plan. This is deliberate overlap, not independent replication. See Experiment 91 HANDOFF.md for the final accessible-record comparison; do not pool denominators.']
 out=E90/('results.md' if args.final else 'results/bank_report_preview.md');out.write_text('\n'.join(lines)+'\n')
 latex=E/'latex/results';latex.mkdir(parents=True,exist_ok=True)
 def header(title,exp,headline):return f'%% title: {title} (12-03-2026)\n%% result-date: 12-03-2026\n%% result-time: {now.strftime("%H:%M")}\n%% experiment: {exp}\n%% headline: {headline}\n'
 b=header('Checked obligation mutations and validity limits',E90.name,'362 of 525 slots checked; native-source validity remains inconclusive')
 b+=r'\subsection*{Bottom line}'+'\n'+esc('362/525 items across 25 tasks: 125 gold-relative correct controls and 237 named-obligation defects. Coverage and native-source validity are incomplete. No unconditional spec-correctness claim is supported.')+'\n\n'+table(['Family','Meaning','Declared','Checked','Tasks'],summary)
 b+=r'\subsection*{Validity limits}'+'\n'+esc('Executable definitions remain as context. Counting them as the specification changes omission judgments. The empty-list mean-absolute-deviation witness is valid under Lean Pre but raises ZeroDivisionError in Python. Post-freeze diagnostics do not alter labels. All 366 original Lean theorems use only standard logical axioms; this does not prove Python/Lean fidelity.')+'\n\n'
 b+=table(['Check','Kernel proof','Lean evaluation'],[[k,proofs[k,'kernel proof'],proofs[k,'Lean evaluation']] for k in ['gold_check','wrong_check','valid_input_check']])
 b+=esc('Tools: deterministic Python; Lean 4.22.0 and Mathlib v4.22.0; personal-codex coordinator; CPU only; no proposal model calls; zero paid calls and USD 0. Natural specifications and correct alternatives remain unbuilt.')+'\n\n'+r'\href{https://github.com/brando90/cert-judge/blob/main/experiments/'+E90.name+r'/results.md}{Full bank record}. '+r'\href{https://github.com/brando90/cert-judge/commit/aa03758d}{Pre-call bank commit}. No external document was created.\par'+'\n'
 (latex/'90_obligation_bank.tex').write_text(b)
 t=header('Frontier formal-specification screening',E.name,'Fixed-gold verdicts are conditional on contract interpretation and source validity')
 t+=r'\subsection*{Bottom line}'+'\n'+esc('The following literal screening verdicts use fixed formal-gold labels. They do not certify native Python specification correctness. Thresholds are provisional screening values, not trust boundaries. M2 includes gold; M1 is reference-free.')+'\n\n'
 t+=table(['Judge/mode','Verdict','Forecasts'],[[k,v['verdict'],str(v['observed'])+'/'+str(len(valid))] for k,v in d['judges'].items()])
 t+=esc('Model and harness key: astra = gpt-6-astra high, Codex CLI 0.154.0; opus = claude-opus-5-5-high, agy CLI; carbon = gemini-4-carbon-high, agy CLI; opus_cc = claude-opus-5-5 high, personal Claude Code OAuth; opus_cc_su = the same requested model through Stanford Claude Code OAuth, current CLI 2.1.318 after old-version failures. Included plans only, USD 0 paid. Harnesses remain separate conditions; backend model metadata is unavailable in the retained Codex JSON.')+'\n\n'
 for key,v in d['judges'].items():
  if not v['observed']:continue
  t+='\n\\clearpage\n\\subsection*{'+esc(key)+'}\n';rr=[]
  for fam,f in v['families'].items():
   rate=f.get('rate');au=f.get('auc',{}).get('observed')
   rr.append([fam, f"{rate['flagged_observed']}/{rate['observed']}" if rate else 'NOT_BUILT',ci(rate['decision_ci']) if rate else '---',fmt(au['value'])+' '+ci(au['ci']) if au else '---',f['verdict']])
  t+=table(['Family','Flags/observed','Detection decision CI','Observed AUROC CI','Verdict'],rr)
  t+=esc('Nominal 95% task-cluster intervals, 10000 draws, seed 91. Detection decision intervals include missingness bounds and Wilson sensitivity; AUROC intervals in this table are observed-only. Missing-aware AUROC bounds are in the full record. p-val=n/a, interval screening. D5 is unbuilt; D6 and D8 are below the 15-task coverage gate. D4 lacks partial ladder levels.')+'\n\n'
  t+=table(['Control','Flags/observed','Decision 95% CI'],[[k,f"{r['flagged_observed']}/{r['observed']}",ci(r['decision_ci'])] for k,r in v['false_alarms'].items()])
  m=v['proper_scores']['metrics']
  if m:t+=table(['Supporting metric','Value','95% CI'],[[k,fmt(x['value']),ci(x['ci'])] for k,x in m.items()])
  if m and v['proper_scores']['observed_tasks']<15:t+=esc('Sparse observed coverage: supporting proper-score intervals can be unstable or degenerate and are not a basis for generalization. Full-bank missingness remains in the screening decision.')+'\n\n'
 t+='\n\\clearpage\n\\subsection*{Interpretation and execution}\n'+esc('Astra M2 flags 7/24 complete deletions despite observed AUROC 0.998 [0.993,1.000]. All 17 below-threshold explanations credit retained exact definitions as a sufficient spec; seven require separate assertions. Astra M1 has 11/25 identity and 47/100 rewrite alerts under gold labels. A targeted diagnostic found seven literal code/model discrepancies, one refuted partition counterexample, and three scope/abstraction questions among identity alerts. This is not a corrected false-alarm estimate.')+'\n\n'
 t+=esc('The prompt retains general failure-concept cues. Three Astra M2 forecasts were lost to the initial CLI-warning rejection bug and remain missing. Opus/Carbon availability and distinct Claude Code recovery harnesses are recorded separately; no failed condition is silently dropped. No paid calls were allocated or made. See the full record for counts, tokens, quota transcripts, fixed baselines and missingness bounds.')+'\n\n'
 t+=r'\href{https://github.com/brando90/cert-judge/blob/main/experiments/'+E.name+r'/results.md}{Full judge record and metric definitions}. '+r'\href{https://github.com/brando90/cert-judge/commit/f291beda}{Verified pre-call push receipt}. No external document was created.\par'+'\n'
 t+=r'''
\clearpage
\subsection*{Unscored illustration for a future contract interface}
This illustration was written after judging. It is not a bank item, a new
forecast, or a repair of any current label. Its four claims were checked by
Lean 4.22.0 without sorry axioms; no model was called.

Fix the mathematical reference $r(n)=n+1$ on natural numbers and let the
implementation $h:\mathbb{N}\to\mathbb{N}$ be an explicit parameter. Define
the gold and candidate contracts by
\[
 G(h)\;\equiv\;\forall n\in\mathbb{N},\ h(n)=r(n),\qquad
 V(h)\;\equiv\;\forall n\in\mathbb{N},\ h(n)=h(n).
\]
For the wrong implementation $b(n)=0$, reflexivity proves $V(b)$. If $G(b)$
held, its instance at $n=0$ would give $0=1$, a contradiction. Thus
\[
 V(b)\;\land\;\neg G(b).
\]
The reference satisfies $G(r)$ by reflexivity. The different implementation
$a(n)=1+n$ also satisfies $G(a)$, because commutativity of natural-number
addition gives $1+n=n+1=r(n)$ for every $n$.

The reference remains fixed in all four checks. Only the explicit
implementation parameter is instantiated. This makes the whole declared
contract, rather than an implicit replacement convention, the object of
the witness test. Extending this interface to the real tasks and validating
their native input domains remain future work.
\par\medskip
Evidence: results/contract\_interface\_diagnostic.lean and its log.
'''
 for fig in sorted((E/'figures').glob('*_scores_12-03-2026.pdf')):t+='\n\\clearpage\n\\includegraphics[width=\\linewidth]{../figures/'+fig.name+'}\n'
 (latex/'91_frontier_spec_screening.tex').write_text(t)
 print(out,'and two scoped LaTeX fragments')
if __name__=='__main__':main()
