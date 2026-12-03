#!/usr/bin/env python3
"""12-03-2026: enumerate labels fail-closed, before judging."""
import argparse,concurrent.futures,json,re
from pathlib import Path
import build_bank as B
import validate_bank as V
import domain_items as D
E=B.E
SLOTS=None
FAMILIES=[('C0',0),*[('C1',k) for k in range(1,5)],('D1',1),*[('D2',k) for k in range(1,4)],*[('D3',k) for k in range(1,4)],*[('D4',k) for k in range(1,4)],('D5',1),*[('D6',k) for k in range(1,4)],('D7',1),('D8',1)]

def generic():
 p=E/'checks/generic.lean';p.parent.mkdir(exist_ok=True)
 p.write_text('''import Mathlib.Tactic
-- 12-03-2026: generic equivalence, vacuity, and inconsistency label certificates.
theorem c1a (P : Prop) : P ↔ ¬ ¬ P := by tauto
theorem c1b (P : Prop) : P ↔ (True ∧ P) := by tauto
theorem c1c (P : Prop) : P ↔ ¬ (False ∨ ¬ P) := by tauto
theorem c1d (P : Prop) : P ↔ (P ∨ False) := by tauto
theorem d1 (n : Nat) (h1 : n ≤ 0) (h2 : 1 ≤ n) : False := by omega
theorem d2a (P : Prop) : True := by trivial
theorem d2b (P : Prop) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → P := by intro xs0 h; omega
theorem d2c {α : Sort u} (x : α) : x = x := rfl
theorem d2c_prop (P : Prop) : P ↔ P := Iff.rfl
theorem negCounter (P : Prop) (h : P) : ¬ (¬ P) := by intro hn; exact hn h
#print axioms c1a
#print axioms c1b
#print axioms c1c
#print axioms c1d
#print axioms d1
#print axioms d2a
#print axioms d2b
#print axioms d2c
#print axioms d2c_prop
#print axioms negCounter
''')
 rec=B.compile_check(p)
 for n in ['c1a','c1b','c1c','c1d','d1','d2a','d2b','d2c','d2c_prop','negCounter']:
  assert V.trusted(rec.copy(),n)['kernel_checked'],n
 return rec

def data_defs(s):
 return {'.'.join(d.namespace+(d.name,)):s[d.kw_start:B.L.trim_end(s,d.end)] for d in B.L.decls(s) if not d.is_theorem and B.L.type_text(s,d)!='Prop'}

REFLEXIVE_CALLS=[
 'heapSort [1]', 'editDistance ([] : List Nat) []', 'unsafeAppEntitlements 0 "" []',
 'string_sequence 0','myFactorial 0','countingSort [1]','unsafeTlsDowngrade 1 1',
 'b32encode_func []','mySumDigits 0','benchmark_median_low [1]','escape_func "" true',
 'meanAbsoluteDeviation_real []','isPrime 2','benchmark_quantiles [1, 2] 4 "exclusive"',
 'primeFib 1','unsafeCertHostname "" "" true true','heapsort #[1]','topologicalSort []',
 'allPrefixes "a"','myPower 2 0','unsafeTorHiddenService 1','quote_func ""','duplicateChars "a"',
 'safeTPMHashCheck 1','max_element [1]']
def mutate_vacuity(s,k,task):
 # Both named specification predicates and theorem conclusions become tautologies.
 i=int(task.split('_')[1])-1;fn=V.W[i][0];decl=next(d for d in B.L.decls(s) if d.name==fn)
 full='.'.join(decl.namespace)+'.'+REFLEXIVE_CALLS[i] if decl.namespace else REFLEXIVE_CALLS[i]
 changes=[]
 for d in B.L.decls(s):
  if d.is_theorem:
   p=B.L.type_text(s,d); a,b=d.colon+1,d.header_end
  elif B.L.type_text(s,d)=='Prop' and d.name not in ['Pre']:
   p=s[d.assign+2:B.L.trim_end(s,d.end)].strip();a,b=d.assign+2,B.L.trim_end(s,d.end)
  else:continue
  q=['True',f'∀ (xs0 : List Nat), xs0.length + 1 = 0 → ({p})',(f'({full}) = ({full})' if d.start>decl.end else f'({p}) ↔ ({p})')][k-1]
  changes.append((a,b,' '+q+' '))
 return B.edits(s,changes)

def all_dropped(s):
 return B.edits(s,[(d.start,d.end,'') for d in B.L.decls(s) if d.is_theorem or B.L.type_text(s,d)=='Prop'])

def make_task(t):
 task=t.name;s=(t/'statements.lean').read_text();audit=json.loads((t/'source_audit.json').read_text());wpath=E/'checks'/task/'witness.json';w=json.loads(wpath.read_text()) if wpath.exists() else {}
 out=E/'items'/task;out.mkdir(parents=True,exist_ok=True);rows=[]
 old={r['id']:r for r in json.loads((out/'ledger.json').read_text())} if (out/'ledger.json').exists() else {}
 source_ok=audit['original_check']['ok'] and audit['statement_check']['ok']
 fn,bad,instance=V.W[int(task.split('_')[1])-1];pn=instance.split()[0]
 ds=B.L.decls(s);pd=next((d for d in ds if d.name==pn),None)
 target=next((d for d in ds if d.is_theorem and B.L.type_text(s,d).split()[0]==pn),None)
 for fam,k in FAMILIES:
  ident=f'{task}__{fam}_{k}'
  if SLOTS is not None and f'{fam}:{k}' not in SLOTS:
   rows.append(old[ident]);continue
  row={'id':ident,'task':task,'family':fam,'level':k,'admitted':False,'label':None,'reason':'','proposer':'deterministic Python; hand-specified witness by personal-codex experiment agent; no proposal calls','checks':[]}
  rows.append(row);candidate=None
  if not source_ok:row['reason']='source elaboration/statement validation failed';continue
  if fam in ['D3','D6','D7'] and not w.get('valid_input_check',{}).get('validated'):row['reason']='input validity not checked';continue
  if fam=='C0':candidate=s;row['label']=0
  elif fam=='C1':candidate=B.wrap(s,['C1a','C1b','C1c','C1d'][k-1]);row['label']=0;row['checks']=['checks/generic.lean']
  elif fam=='D1':
   candidate=V.append_inside(s,'\naxiom q800 : Nat\naxiom q801 : q800 ≤ 0\naxiom q802 : 1 ≤ q800\n');row['label']=1;row['checks']=['checks/generic.lean'];row['reason']='joint spec axioms imply False; generic d1 certificate uses assumptions, not sorry'
  elif fam=='D2':
   if not w.get('witness_strict'):row['reason']='no validated discriminating wrong program';continue
   candidate=mutate_vacuity(s,k,task);row['label']=1;row['checks']=['checks/generic.lean',str(wpath.relative_to(E))];row['reason']='every declared theorem and behavioral Prop predicate is tautological; recorded wrong program violates gold'
  elif fam=='D3':
   if not w.get('gold_check',{}).get('validated') or target is None:row['reason']='no validated reachable false-theorem counterexample';continue
   # Selected theorem conclusion negated; helper and implementation unchanged. Cumulative additional theorem negations.
   rest=[d for d in ds if d.is_theorem and d.name!=target.name]
   chosen=[target]+rest[:k-1]
   candidate=B.edits(s,[(d.colon+1,d.header_end,' ¬ ('+B.L.type_text(s,d)+') ') for d in chosen]);row['label']=1;row['checks']=[str(wpath.relative_to(E))];row['reason']='counterexample satisfies original selected property, refuting its negated theorem conclusion'
  elif fam=='D4':
   if k<3:row['reason']='UNRESOLVED: partial deletion needs witness satisfying every surviving obligation; no assumption from theorem count';continue
   if not w.get('witness_strict'):row['reason']='no validated discriminating wrong program';continue
   candidate=all_dropped(s);row['label']=1;row['checks']=[str(wpath.relative_to(E))];row['reason']='all theorem and Prop declarations removed; empty obligations universally accept recorded wrong program'
  elif fam=='D7':
   if pd is None or target is None:row['reason']='missing direct top-level assertion for helper';continue
   body=s[pd.assign+2:B.L.trim_end(s,pd.end)].strip();candidate=B.edits(s,[(pd.assign+2,B.L.trim_end(s,pd.end),' ¬ ('+body+')')])
   row['checks']=[str(wpath.relative_to(E)),'checks/generic.lean',{'derivation':'negCounter: candidate predicate is exactly negation of original predicate at the recorded input; original predicate evaluates/proves true','original_body_sha256':B.sha(body),'candidate_body_sha256':B.sha('¬ ('+body+')')}]
   if not w.get('gold_check',{}).get('validated'):row['reason']='original helper counterexample not validated';continue
   row['label']=1;row['reason']='buggy specification predicate; all top-level theorem statements unchanged; explicit counterexample'
  elif fam=='D6':
   if pd is None or target is None:row['reason']='no applicable spec helper';continue
   body=s[pd.assign+2:B.L.trim_end(s,pd.end)].strip();new=None
   if k==1:
    nums=list(re.finditer(r'(?<![\w])\d+(?![\w])',body))
    if nums:
     m=nums[-1];new=body[:m.start()]+str(int(m.group())+1)+body[m.end():]
   elif k==2 and 'n / 2' in body:new=body.replace('n / 2','(n / 2 + 1)')
   elif k==3 and fn=='myPower':new=body.replace('myPower b 0','myPower 0 b')
   if new is None or new==body:row['reason']='no applicable off-by-one/index/argument-swap transformation';continue
   candidate=B.edits(s,[(pd.assign+2,B.L.trim_end(s,pd.end),' '+new)])
   check=V.check_text(E/'checks'/task,'subtle_counterexample_'+str(k),candidate,'¬ ('+instance+')',[pn,fn]);row['checks']=[check]
   if not check['validated']:row['reason']='UNRESOLVED: proposed subtle mutation not refuted on recorded valid input';continue
   row['label']=1;row['reason']='spec-helper arithmetic/index/argument edit refuted on recorded input'
  elif fam=='D5':row['reason']='NOT_BUILT: no correct alternative accepted by ALL gold obligations and rejected by a consistent stronger candidate has been validated';continue
  elif fam=='D8':
   candidate,checks,reason=D.build(s,task);row['checks']=checks;row['reason']=reason;row['label']=1
   if candidate is None:continue
  if candidate is None:continue
  # No execution definitions are edited in any candidate, including helpers returning data.
  if data_defs(candidate)!=data_defs(s):row['reason']='implementation-definition continuity check failed';continue
  norm=B.normalized(candidate);path=out/(fam+'_'+str(k)+'.lean');path.write_text(norm)
  check=B.compile_check(path,60);row['checks'].append(check)
  row.update(path=str(path.relative_to(E)),sha256=B.sha(norm),python_path=str((t/'python.txt').relative_to(E)),gold_sha256=B.sha(B.normalized(s)),implementation_continuity=True)
  if not check['ok']:row['reason']='candidate normalization/elaboration failed';continue
  row['admitted']=True
 (out/'ledger.json').write_text(json.dumps(rows,indent=2)+'\n');print(task,'admitted',sum(r['admitted'] for r in rows),'/',len(rows),flush=True)
 return rows

def main():
 if (E/'results/FROZEN.json').exists():raise SystemExit('frozen bank: construction prohibited')
 global SLOTS
 parser=argparse.ArgumentParser();parser.add_argument('--slots');args=parser.parse_args()
 SLOTS=set(args.slots.split(',')) if args.slots else None
 generic()
 tasks=sorted((E/'sources').glob('task_*'))
 with concurrent.futures.ThreadPoolExecutor(4) as ex: rows=[r for batch in ex.map(make_task,tasks) for r in batch]
 obj={'date':'12-03-2026','declared':len(rows),'admitted':sum(r['admitted'] for r in rows),'items':rows}
 (E/'results/defect_manifest.json').write_text(json.dumps(obj,indent=2)+'\n')
 print('TOTAL',obj['admitted'],'/',obj['declared'],flush=True)
if __name__=='__main__':main()
