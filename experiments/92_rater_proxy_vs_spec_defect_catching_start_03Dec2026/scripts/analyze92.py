"""Exp 92 (AMENDMENT_01/02): rater-proxy quality (Exp 77 dRPS vs CONST) vs seeded-spec-defect catching (Exp 91).
CPU only, no model calls. Reads committed Exp 77 / Exp 90 / Exp 91 artifacts; writes results/analysis92.json."""
import json, pathlib, hashlib
import numpy as np
HERE = pathlib.Path(__file__).resolve().parents[1]; EXP = HERE.parent
E77 = next(EXP.glob('77_*')); E90 = next(EXP.glob('90_*')); E91 = next(EXP.glob('91_*'))
DRAWS, SEED, MIN_TASKS = 10000, 92, 15
ARMS = [  # (arm name, Exp 77 key, Exp 91 model_key, harness note)
 ('gpt-6-astra high, Codex CLI', 'h4_codex_astra_rerun_1202', 'astra', 'Exp77 Codex CLI Vals ChatGPT plan; Exp91 Codex CLI 0.154.0 personal ChatGPT plan'),
 ('gpt-6-astra high, Codex CLI (Exp77 frozen 11-26 RPS, sensitivity)', 'h4_codex_astra', 'astra', 'same Exp91 source'),
 ('claude-opus-5-5 high, Antigravity CLI', 'h4_agy_opus', 'opus', 'Exp77 165/175 agy + 10/175 Claude CLI; Exp91 agy'),
 ('gemini-4-argon high, Antigravity CLI', 'h4_agy_argon', None, 'no Exp91 source'),
 ('gemini-4-carbon high, Antigravity CLI', None, 'carbon', 'agy quota-blocked: no RPS, no Exp91 forecasts'),
 ('claude-opus-5-5 high, Claude Code first-party OAuth (descriptive)', None, 'opus_cc_su', 'no matched RPS'),
]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    e77 = json.loads((E77/'results/exp77_eval.json').read_text())['arms']
    a91 = json.loads((E91/'results/analysis.json').read_text())
    man = E90/'results/defect_manifest.json'
    rows = [r for r in json.loads(man.read_text())['items'] if r['admitted']]
    ps = {}
    for p in sorted((E91/'forecasts').glob('*.json')):
        r = json.loads(p.read_text())
        if r['status'] == 'ok': ps.setdefault((r['model_key'], r['mode']), {})[r['id']] = float(r['parsed']['p_defective'])
    rng = np.random.default_rng(SEED)
    built = {m: [f for f, v in a91['judges']['astra|'+m]['families'].items() if v.get('build_status') == 'BUILT'] for m in ['M2','M1']}
    def gaps(mk, mode):
        P = ps.get((mk, mode), {}); out = {}
        for fam in built[mode]:
            per = {}
            for t in sorted({r['task'] for r in rows}):
                dd = [P[r['id']] for r in rows if r['task']==t and r['family']==fam and r['id'] in P]
                for ref in ['C0', 'C1']:
                    cc = [P[r['id']] for r in rows if r['task']==t and r['family']==ref and r['id'] in P]
                    if cc and dd: per.setdefault(ref, {})[t] = float(np.mean(dd) - np.mean(cc))
            out[fam] = {'tasks_with_family_forecast': len({r['task'] for r in rows if r['family']==fam and r['id'] in P})}
            for ref in ['C0', 'C1']:
                v = np.array(list(per.get(ref, {}).values()))
                if len(v) == 0: out[fam]['vs_'+ref] = {'paired_tasks': 0}; continue
                b = v[rng.integers(0, len(v), (DRAWS, len(v)))].mean(1)
                lo, hi = np.quantile(b, [.025, .975])
                out[fam]['vs_'+ref] = {'paired_tasks': len(v), 'gap_mean': float(v.mean()), 'ci': [float(lo), float(hi)],
                                       'reading': 'positive separation' if lo > 0 else ('reversal' if hi < 0 else 'inconclusive')}
        return out
    res = {'date': '12-03-2026', 'seed': SEED, 'draws': DRAWS, 'inputs': {'exp77_eval.json': sha(E77/'results/exp77_eval.json'), 'exp91_analysis.json': sha(E91/'results/analysis.json'), 'exp90_manifest': sha(man)}, 'arms': []}
    for name, k77, mk, note in ARMS:
        a = {'arm': name, 'harness_note': note}
        if k77:
            n, o = e77[k77]['native_loto'], e77[k77]['old_loto']
            a['rps'] = {s: {'rps': d['rps'], 'const_rps': d['const_rps'], 'drps': d['drps'], 'dce': d['dce'], 'dtvd': d['dtvd']} for s, d in [('native_main', n), ('old', o)]}
            a['beats_const'] = bool(n['drps']['hi'] < 0)
        if mk:
            for mode in ['M2', 'M1']:
                j = a91['judges'].get(mk+'|'+mode)
                if not j: continue
                fam = {f: {'verdict': v.get('verdict'), 'build': v.get('build_status'), 'observed_tasks_min': None} for f, v in j['families'].items()}
                tasks_obs = {f: len({r['task'] for r in rows if r['family']==f and r['id'] in ps.get((mk,mode), {})}) for f in built[mode]}
                scorable = all(tasks_obs[f] >= MIN_TASKS for f in built[mode])
                notcert = [f for f in built[mode] if j['families'][f]['verdict'] == 'NOT CERTIFIED']
                fa_notcert = [k for k, v in j['false_alarms'].items() if v and v['decision_ci'][0] > 0.15]
                a[mode] = {'exp91_verdict': j['verdict'], 'observed': j['observed'], 'tasks_observed_per_built_family': tasks_obs, 'scorable': scorable,
                           'not_certified_families': notcert, 'false_alarm_lower_gt_015': fa_notcert,
                           'catching_fails_primary': bool(notcert or fa_notcert),
                           'families': {f: {'verdict': j['families'][f]['verdict'], 'rate': j['families'][f].get('rate', {}).get('rate_bounds'), 'flagged': j['families'][f].get('rate', {}).get('flagged_observed'), 'n': j['families'][f].get('rate', {}).get('items'), 'auroc': j['families'][f].get('auc')} for f in built[mode]},
                           'false_alarms': {k: {'flagged': v['flagged_observed'], 'observed': v['observed'], 'items': v['items'], 'decision_ci': v['decision_ci']} for k, v in j['false_alarms'].items() if v},
                           'ranking_view': gaps(mk, mode)}
        res['arms'].append(a)
    sc = [a for a in res['arms'] if a.get('beats_const') is not None and a.get('M2', {}).get('scorable') and 'sensitivity' not in a['arm']]
    cx = [a['arm'] for a in sc if a['beats_const'] and a['M2']['catching_fails_primary']]
    nbeat = sum(a['beats_const'] for a in sc)
    res['scorable_arms'] = [a['arm'] for a in sc]; res['counterexamples_M2'] = cx
    res['verdict_H92'] = 'FALSIFIED' if cx else ('SUPPORTED' if nbeat >= 3 else 'INCONCLUSIVE')
    res['baselines_M2'] = {k: {'verdict': v['verdict'], 'not_certified': [f for f in built['M2'] if v['families'][f]['verdict']=='NOT CERTIFIED']} for k, v in a91['baselines'].items() if k.endswith('|M2') or '|' not in k}
    (HERE/'results').mkdir(exist_ok=True)
    (HERE/'results/analysis92.json').write_text(json.dumps(res, indent=1))
    print(res['verdict_H92'], cx, res['scorable_arms'])
if __name__ == '__main__': main()
