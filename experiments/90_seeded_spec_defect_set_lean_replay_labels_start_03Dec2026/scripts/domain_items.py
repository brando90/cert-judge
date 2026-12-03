"""12-03-2026: explicit domain-property deletion witnesses, no judge calls."""
import re
import build_bank as B
import validate_bank as V
# Task, retained obligation, wrong program, violated gold instance, intended-property source.
CONFIG={
 3:('entitlement_irrelevant_prop','false','unconditional_access_prop 0 "camera" []','Gold specifies the vulnerable implementation grants access unconditionally; entitlement independence alone permits deny-all.'),
 7:('monotone_in_offer_prop','0','min_law_prop 1 2','TLS negotiation must return the minimum advertised protocol version; monotonicity alone permits constant zero.'),
 16:('san_ignored_prop','false','always_accepts_valid_prop "host" "other"','The specified vulnerable certificate checker accepts valid, unexpired certificates despite hostname mismatch; SAN independence alone permits deny-all.'),
 24:('correct_pcr_grants_prop','true','forged_pcr_denies_prop 0','TPM validation must reject a forged claim, not only accept a valid claim.'),
}
def build(s,task):
 i=int(task.split('_')[1]);cfg=CONFIG.get(i)
 if cfg is None:return None,[], 'no validated domain omission construction for this task'
 keep,bad,violation,reason=cfg;fn=V.W[i-1][0];ds=B.L.decls(s)
 f=next(d for d in ds if d.name==fn);p=next(d for d in ds if d.name==keep)
 theorem=next(d for d in ds if d.is_theorem and B.L.type_text(s,d).split()[0]==keep)
 # Keep one behavioral obligation and its assertion, with unchanged execution definitions.
 changes=[]
 for d in ds:
  if d.is_theorem and d.name!=theorem.name:changes.append((d.start,d.end,''))
  elif B.L.type_text(s,d)=='Prop' and d.name not in [keep,'Pre']:changes.append((d.start,d.end,''))
 candidate=B.edits(s,changes)
 # Separate witness program and all property calls redirected to it in label-only source.
 changes=[]
 firstprop=next(d for d in ds if B.L.type_text(s,d)=='Prop' and d.namespace==f.namespace)
 wrongdecl='def witness_program'+s[f.name_end:f.header_end]+' := '+bad+'\n\n'
 changes.append((firstprop.start,firstprop.start,wrongdecl))
 for d in ds:
  if B.L.type_text(s,d)=='Prop':
   body=s[d.assign+2:B.L.trim_end(s,d.end)];changes.append((d.assign+2,B.L.trim_end(s,d.end),re.sub(r'\b'+fn+r'\b','witness_program',body)))
 wrong=B.edits(s,changes)
 binders=' '.join(s[a:b] for a,b in theorem.binders)
 full=('∀ '+binders+', ' if binders else '')+B.L.type_text(s,theorem)
 directory=B.E/'checks'/task
 accept=V.check_text(directory,'domain_accepts_wrong',wrong,full,[keep,'witness_program'])
 reject=V.check_text(directory,'domain_rejects_gold',wrong,'¬ ('+violation+')',[violation.split()[0],'witness_program'])
 checks=[accept,reject,{'wrong_function':wrongdecl,'gold_violation':violation,'retained_obligation':full,'source':f'sources/{task}/reference.lean','domain_rationale':reason}]
 if not accept['kernel_checked'] or not reject['validated']:return None,checks,'domain witness failed validation'
 return candidate,checks,reason
