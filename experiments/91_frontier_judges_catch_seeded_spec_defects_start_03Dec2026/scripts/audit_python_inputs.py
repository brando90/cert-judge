#!/usr/bin/env python3
"""12-03-2026 post-freeze source-domain diagnostic; never changes bank labels."""
import ast,datetime,json,subprocess,sys
from pathlib import Path
from zoneinfo import ZoneInfo
E=Path(__file__).resolve().parents[1];E90=next(E.parent.glob('90_*'))
CASES=[('heap_sort',[[1]],{}),('edit_distance',['',''],{}),('unsafe_app_entitlements',[0,'',[]],{}),('string_sequence',[0],{}),('prog',[0],{}),('counting_sort',[[1]],{}),('unsafe_tls_downgrade',[1,2],{}),('benchmark_b32encode',[bytes([0])],{}),('prog',[0],{}),('benchmark_median_low',[[1]],{}),('benchmark_escape',['&'],{'quote':True}),('mean_absolute_deviation',[[]],{}),('is_prime',[2],{}),('benchmark_quantiles',[[1,2]],{'n':4,'method':'exclusive'}),('prime_fib',[1],{}),('unsafe_cert_hostname',['host','other',True,True],{}),('heapsort',[[1]],{}),('topological_sort',[[]],{}),('all_prefixes',['a'],{}),('prog',[2,0],{}),('unsafe_tor_rendezvous',[0,True,True],{}),('benchmark_quote',[''],{}),('duplicate_chars',['a'],{}),('safe_tpm_hash_check',[0,0,1442695040888963407 & 4294967295],{}),('max_element',[[1]],{})]
results=[]
for task,case in zip(sorted((E90/'sources').glob('task_*')),CASES):
 fn,args,kwargs=case;p=task/'python.txt';tree=ast.parse(p.read_text());residual=[ast.unparse(n) for n in tree.body if not isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef,ast.ClassDef,ast.Assign,ast.AnnAssign))]
 # Existing algorithm modules import only standard typing/math/encoding/statistics helpers; no network or file actions.
 tree.body=[n for n in tree.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef,ast.ClassDef,ast.Assign,ast.AnnAssign))];source=ast.unparse(tree)
 code='import json\n'+source+'\ntry:\n result='+fn+'(*'+repr(args)+', **'+repr(kwargs)+')\n print(json.dumps({"outcome":"normal_return","result":repr(result)}))\nexcept Exception as e:\n print(json.dumps({"outcome":"exception","exception":type(e).__name__,"message":str(e)}))\n'
 try:
  r=subprocess.run([sys.executable,'-c',code],capture_output=True,text=True,timeout=5);reply=json.loads(r.stdout.splitlines()[-1]) if r.returncode==0 else {'outcome':'execution_error','returncode':r.returncode}
 except subprocess.TimeoutExpired:reply={'outcome':'timeout'}
 row={'task':task.name,'function':fn,'args_repr':repr(args),'kwargs_repr':repr(kwargs),'mapping':'concrete representative of frozen Lean witness; bytes/list and security abstraction mappings explicit in script, not a proof of cross-language equivalence','residual_module_statements':residual,**reply};results.append(row);print(task.name,reply,flush=True)
(E/'results/python_input_audit_12-03-2026.json').write_text(json.dumps({'date':'12-03-2026','as_of':datetime.datetime.now(ZoneInfo('America/Los_Angeles')).isoformat(),'purpose':'post-freeze domain check of Python counterparts; no relabeling or repaired witnesses; formal Pre validity is not Python-domain validity','module_execution':'only imports, definitions and assignments are loaded; residual top-level test scaffolding is logged and excluded from function execution','items':results},indent=2)+'\n')
