#!/usr/bin/env python3
"""12-03-2026: kernel-checked counterexamples and wrong-program witnesses."""
import concurrent.futures,json,re
from pathlib import Path
import build_bank as B
E=B.E
# Deterministic hand-specified witnesses; no model proposal calls.
W=[
 ('heapSort','[]','permutation_prop [1]'),
 ('editDistance','1','reflexivity_prop ([] : List Nat)'),
 ('unsafeAppEntitlements','false','unconditional_access_prop 0 "" []'),
 ('string_sequence','""','zero_case_prop'),
 ('myFactorial','fun _ => 0','factorial_zero_prop'),
 ('countingSort','[]','permutation_prop [1]'),
 ('unsafeTlsDowngrade','0','min_law_prop 1 2'),
 ('b32encode_func','""','length_prop [0]'),
 ('mySumDigits','1','sum_digits_zero_prop'),
 ('benchmark_median_low','0','odd_index_prop [1]'),
 ('escape_func','""','replacement_prop "&" true'),
 ('meanAbsoluteDeviation_real','1','empty_list_prop'),
 ('isPrime','false','base_cases_prop'),
 ('benchmark_quantiles','Except.ok []','length_prop [1, 2] 4 "exclusive"'),
 ('primeFib','4','result_is_prime_prop 1'),
 ('unsafeCertHostname','false','always_accepts_valid_prop "host" "other"'),
 ('heapsort','#[]','singleton_input_prop 1'),
 ('topologicalSort','none','empty_graph_prop'),
 ('allPrefixes','[]','length_prop "a"'),
 ('myPower','fun _ _ => 0','power_zero_prop 2'),
 ('unsafeTorHiddenService','false','always_permits_prop 1'),
 ('quote_func','""','empty_prop ""'),
 ('duplicateChars','""',"single_char_prop 'a'"),
 ('safeTPMHashCheck','false','correct_pcr_grants_prop 1'),
 ('max_element','0','single_element_prop 1'),
]
PRE_INSTANCE=['Pre','Pre','Pre "" []','Pre 0','Pre 0','Pre','Pre 2 1 2','Pre','Pre 0','Pre [1]','Pre "&"','Pre []','Pre 2','Pre [1, 2] 4 "exclusive"','Pre 1','Pre "host" "other" true true','Pre','Pre []','Pre "a"','Pre 2 0','Pre 1','Pre ""','Pre "a"','Pre 1','Pre [1]']
def append_inside(s,block):
 m=list(re.finditer(r'(?m)^end\b',s))
 pos=m[-1].start() if m else len(s)
 return s[:pos]+block+'\n'+s[pos:]

def trusted(rec, theorem):
 text=(E/rec['log']).read_text()
 matches=re.findall(r"'[^']*"+theorem+r"' depends on axioms: \[([^\]]*)\]",text)
 empty=bool(re.search(r"'[^']*"+theorem+r"' does not depend on any axioms",text))
 axioms=[a.strip() for m in matches for a in m.split(',') if a.strip()]
 rec['proof_axioms']=axioms
 rec['kernel_checked']=rec['ok'] and (empty or bool(matches)) and all(a in ['propext','Classical.choice','Quot.sound'] for a in axioms)
 return rec

def check_text(directory,name,s,prop,unfold):
 path=directory/(name+'.lean')
 tactic=f'by\n  solve\n  | (unfold {unfold[0]}; decide)\n  | decide\n  | (norm_num [{", ".join(unfold)}])\n  | (simp [{", ".join(unfold)}])\n'
 namespace=next(d.namespace for d in B.L.decls(s) if d.name==unfold[0])
 scope='.'.join(namespace)
 def append_scoped(text,block):return text+'\n'+('namespace '+scope+'\n' if scope else '')+block+'\n'+('end '+scope+'\n' if scope else '')
 allprops=[d.name for d in B.L.decls(s) if B.L.type_text(s,d)=='Prop' and d.namespace==namespace]
 tactic=tactic.replace('['+', '.join(unfold)+']','['+', '.join(dict.fromkeys(unfold+allprops))+']')
 tactic=tactic.replace('unfold '+unfold[0]+'; decide','simp only ['+', '.join(allprops)+']; decide')
 text=append_scoped('import Mathlib.Tactic\n'+s,f'\nset_option maxRecDepth 100000\nset_option maxHeartbeats 800000\ntheorem {name} : {prop} := {tactic}\n#print axioms {name}\n')
 path.write_text(text)
 rec=trusted(B.compile_check(path,30),name)
 if rec['kernel_checked']: rec['validated']=True; return rec
 replay=directory/(name+'_eval.lean')
 replay.write_text(append_scoped(s,'\n#eval @decide ('+prop+') (by simp only ['+', '.join(allprops)+']; infer_instance)\n'))
 ev=B.compile_check(replay,30); output=(E/ev['log']).read_text(); ev['evaluated_true']=ev['ok'] and 'true' in output.splitlines()
 rec['evaluation']=ev; rec['validated']=ev['evaluated_true']
 return rec

def one(task):
 cached=E/'checks'/task.name/'witness.json'
 if cached.exists():
  old=json.loads(cached.read_text())
  if old.get('witness_strict') and old.get('valid_input_check',{}).get('validated') and old.get('gold_obligation_instance')==W[int(task.name.split('_')[1])-1][2]:return old
 i=int(task.name.split('_')[1])-1;fn,bad,p=W[i];s=(task/'statements.lean').read_text()
 d=next(d for d in B.L.decls(s) if d.name==fn)
 pd=next(x for x in B.L.decls(s) if x.name==p.split()[0])
 body=s[pd.assign+2:B.L.trim_end(s,pd.end)]
 wrongdecl='def witness_program'+s[d.name_end:d.header_end]+' := '+bad+'\n\n'
 wrong=B.edits(s,[(pd.start,pd.start,wrongdecl),(pd.assign+2,B.L.trim_end(s,pd.end),re.sub(r'\b'+fn+r'\b','witness_program',body))])
 out=E/'checks'/task.name;out.mkdir(parents=True,exist_ok=True)
 propname=p.split()[0]; defs=[propname,fn]+(['witness_program'] if 'def witness_program' in wrong else [])
 # Wrong implementation is recorded only in validation artifacts; candidate implementations are unchanged.
 gold=check_text(out,'witness_gold',s,p,[propname,fn])
 if not gold['validated']:
  raw=(task/'reference.lean').read_text()
  target=next((x for x in B.L.decls(raw) if x.is_theorem and B.L.type_text(raw,x).split()[0]==propname),None)
  if target:
   scope='.'.join(next(x.namespace for x in B.L.decls(raw) if x.name==propname))
   path=out/'gold_original.lean'
   path.write_text(raw+'\nnamespace '+scope+'\ntheorem original_gold_check : '+p+' := by apply '+target.name+'\n#print axioms original_gold_check\nend '+scope+'\n')
   original=trusted(B.compile_check(path,120),'original_gold_check');original['validated']=original['kernel_checked']
   gold['original_proof_fallback']=original;gold['validated']=original['validated']
 rejected=check_text(out,'witness_wrong',wrong,'¬ ('+p+')',defs)
 valid=check_text(out,'valid_input',s,PRE_INSTANCE[i],['Pre']+(['edges'] if i==17 else []))
 rec={'date':'12-03-2026','task':task.name,'function':fn,'wrong_body':bad,'gold_obligation_instance':p,'gold_check':gold,'wrong_check':rejected,'valid_input_check':valid,'valid_input_instance':PRE_INSTANCE[i],'witness_strict':gold['validated'] and rejected['validated'] and valid['validated'],'scope':'Lean proof or #eval of concrete gold violation (see check metadata); universal candidate satisfaction established separately for tautological/empty obligations.'}
 (out/'witness.json').write_text(json.dumps(rec,indent=2)+'\n');print(task.name,'gold',gold['validated'],'wrong',rejected['validated'],flush=True)
 return rec

def main():
 if (E/'results/FROZEN.json').exists():raise SystemExit('frozen bank: construction prohibited')
 tasks=sorted((E/'sources').glob('task_*'))
 tasks=[t for t in tasks if (t/'statements.lean').exists()]
 with concurrent.futures.ThreadPoolExecutor(4) as ex: rows=list(ex.map(one,tasks))
 (E/'results'/'witnesses_12-03-2026.json').write_text(json.dumps(rows,indent=2)+'\n')
if __name__=='__main__':main()
