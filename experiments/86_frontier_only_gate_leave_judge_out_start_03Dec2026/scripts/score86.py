"""12-03-2026 Exp 86 scoring (deterministic CPU code, no model call). Implements PREREG.md with the pre-scoring AMENDMENTS.md.

Run: ../../../../venv86/bin/python score86.py [--out DIR]   (needs Levenshtein for the E72 judge-free baselines)
Asserts the SHA-256 of every forecast file against results/frozen_forecasts.json before reading any rating.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import json
import platform
import sys
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
REPO = EXP.parents[1]
TTJ = Path(__import__("os").environ.get("TTJ_ROOT", str(REPO.parent / "ttj")))
sys.path.insert(0, str(next((REPO / "experiments").glob("72_*")) / "scripts"))
import run_exp72 as E  # noqa: E402

M = E.M
B = 10000
SEED = 86
N_SUB = 2000
PANEL = ["C01_astra_PF", "C02_astra_RS", "C03_astra_COT", "C04_opus_PF", "C05_opus_RS", "C06_opus_PW", "C07_carbon_PF",
         "C08_carbon_COT", "C09_neon_PF", "C10_neon_PW", "C11_sonnet_PF", "C12_grok_PF", "C13_sonnet_RS"]
MODEL_OF = {c: c.split("_")[1] for c in PANEL}
STYLE_OF = {c: c.split("_")[2] for c in PANEL}
MODEL_NAME = {"astra": "gpt-6-astra (Codex CLI, reasoning high)", "opus": "claude-opus-5-5 (Claude Code CLI, effort high)",
              "carbon": "gemini-4-carbon-high (agy)", "neon": "gemini-4-neon-high (agy)", "sonnet": "claude-sonnet-5-5-high (agy)",
              "grok": "grok-4.7 (Grok CLI, effort high)"}
ARANGE = np.arange(6)


def sha_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def write(p: Path, d) -> None:
    p.write_text(json.dumps(d, indent=1, allow_nan=True, default=float) + "\n")


# ------------------------------------------------------------------ vectorized losses (checked against E68 metrics in tests)
def losses(P: np.ndarray, Cnt: np.ndarray) -> dict[str, np.ndarray]:
    P = np.clip(P, 0, None); P = P / P.sum(1, keepdims=True)
    F = np.cumsum(Cnt / Cnt.sum(1, keepdims=True), 1)[:, :5]
    Q = np.cumsum(P, 1)[:, :5]
    rps = ((Q - F) ** 2).mean(1) + (F * (1 - F)).mean(1)
    ce = -(Cnt * np.log(np.maximum(P, M.DEFAULT_CE_FLOOR))).sum(1) / Cnt.sum(1)
    tvd = 0.5 * np.abs(P - Cnt / Cnt.sum(1, keepdims=True)).sum(1)
    return {"rps": rps, "ce": ce, "tvd": tvd}


class Frame:
    """sealed: fit on train tasks, score test tasks. loto: each task held out, fit on the other 24."""

    def __init__(self, name, data):
        self.name = name; self.data = data
        if name == "sealed":
            self.folds = [(data.idx("train"), np.arange(data.n))]
            self.eval = data.idx("test")
        else:
            self.folds = [(np.where(data.t_arr != t)[0], np.where(data.t_arr == t)[0]) for t in data.all_tasks]
            self.eval = np.arange(data.n)
        self.tasks = sorted(set(data.t_arr[self.eval]))
        self.tmask = [self.eval[data.t_arr[self.eval] == t] for t in self.tasks]
        self.draws = np.random.default_rng(SEED).integers(len(self.tasks), size=(B, len(self.tasks)))
        self.Cnt = np.array([M.rating_counts(r) for r in data.rl])

    def fit_scalar(self, s):
        out = np.zeros((self.data.n, 6))
        for tr, te in self.folds:
            out[te] = M.fit_ce_ordinal(s[tr], [self.data.rl[i] for i in tr])(s[te])
        return out

    def const(self):
        out = np.zeros((self.data.n, 6))
        for tr, te in self.folds:
            out[te] = M.fit_const([self.data.rl[i] for i in tr])(np.zeros(len(te)))
        return out

    def task_losses(self, P):
        L = losses(P, self.Cnt)
        return {k: np.array([v[m].mean() for m in self.tmask]) for k, v in L.items()}

    def boot(self, v):
        v = np.asarray(v); q = np.quantile(v[self.draws].mean(1), [0.025, 0.975])
        return {"mean": float(v.mean()), "lo": float(q[0]), "hi": float(q[1])}

    def corr(self, x, y):
        """file-level Spearman/Pearson on eval files with task-cluster bootstrap (4 files per task)."""
        g = np.array(self.tmask); assert len(set(map(len, self.tmask))) == 1
        ix = g[self.draws].reshape(B, -1)  # preregistered task draws
        out = {}
        for name, rank in (("spearman", True), ("pearson", False)):
            def c(a, b):
                a = a - a.mean(-1, keepdims=True); b = b - b.mean(-1, keepdims=True); den = np.sqrt((a * a).sum(-1) * (b * b).sum(-1))
                return np.divide((a * b).sum(-1), den, out=np.full(den.shape, np.nan), where=den > 1e-14)
            xe, ye = x[self.eval], y[self.eval]
            pt = float(c(rankdata(xe) if rank else xe, rankdata(ye) if rank else ye))
            xa, ya = x[ix], y[ix]
            dr = c(rankdata(xa, axis=1) if rank else xa, rankdata(ya, axis=1) if rank else ya); dr = dr[np.isfinite(dr)]
            q = np.quantile(dr, [0.025, 0.975]) if len(dr) else [np.nan, np.nan]
            out[name] = {"mean": pt, "lo": float(q[0]), "hi": float(q[1])}
        return out


def load_configs(data, frozen):
    if __import__("os").environ.get("E86_SYNTH") == "1":  # code test only: random forecasts, no judge output is read
        rng = np.random.default_rng(1); raw = {}
        for c in PANEL:
            if STYLE_OF[c] in ("PF", "COT"):
                raw[c] = {i: {"probs": rng.dirichlet(np.ones(6)).tolist(), "expected_score": 2.5} for i in data.ids}
                for i in data.ids:
                    raw[c][i]["expected_score"] = float(np.dot(ARANGE, raw[c][i]["probs"]))
            else:
                raw[c] = {i: {"scalar": float(rng.uniform())} for i in data.ids}
        return raw
    from prompts86 import build_all
    expected = build_all()
    raw = {}
    for c in PANEL + ["X_fable_PF"]:
        p = EXP / "forecasts" / f"{c}.jsonl"
        if not p.exists():
            continue
        assert sha_file(p) == frozen["files"][c]["sha256"], f"frozen hash mismatch {c}"
        got = {}
        style = "PF" if c == "X_fable_PF" else STYLE_OF[c]
        want = {r["item_id"]: r["prompt_sha256"] for r in expected[style]}
        for line in p.read_text().splitlines():
            r = json.loads(line)
            if r["status"] == "ok" and r["item_id"] not in got and r.get("seed") == 86 and want.get(r["item_id"]) == r.get("prompt_sha256"):
                got[r["item_id"]] = r["parsed"]
        raw[c] = got
    return raw


def gate(fr, P, Pconst):
    a = fr.task_losses(P); b = fr.task_losses(Pconst)
    d = {k: fr.boot(a[k] - b[k]) for k in a}
    ok = d["rps"]["hi"] < 0 and d["ce"]["mean"] < 0 and d["tvd"]["mean"] < 0
    return {"pass": bool(ok), "d": d, "abs": {k: fr.boot(a[k]) for k in a}}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default=str(EXP / "results")); args = ap.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    synth = __import__("os").environ.get("E86_SYNTH") == "1"
    frozen = None if synth else json.loads((EXP / "results/frozen_forecasts.json").read_text())
    if not synth:
        for c, info in frozen["files"].items():
            assert sha_file(EXP / "forecasts" / f"{c}.jsonl") == info["sha256"], c
    hist = next((REPO / "experiments").glob("72_*")) / "results/ratings_item_hist_N_live.csv"
    data = E.Data(E.items_from_hist(hist), "N316")
    assert data.n == 100 and data.n_ratings == 316 and len(data.all_tasks) == 25
    raw = load_configs(data, frozen)
    complete = [c for c in PANEL if c in raw and all(i in raw[c] for i in data.ids)]
    excluded = {c: (len(raw.get(c, {})) if c in raw else 0) for c in PANEL if c not in complete}
    models = sorted(set(MODEL_OF[c] for c in complete))
    pa, _ = E.load_panel_a(data); pb, _ = E.load_panel_b(data, TTJ)
    frames = {f: Frame(f, data) for f in ("sealed", "loto")}
    R = {"date": "12-03-2026", "complete_configs": complete, "excluded_configs": excluded, "models": models,
         "bootstrap": {"draws": B, "seed": SEED, "unit": "task"}, "frames": {}}
    if len(complete) < 3:
        R["verdict"] = "INCONCLUSIVE"; R["reason"] = "fewer than 3 complete configurations"; write(out / "summary86.json", R); print(R); return
    agg_name = f"AGG ({len(complete)}-config linear pool)"
    label_free = {}
    for c in complete:
        if STYLE_OF[c] in ("PF", "COT"):
            label_free[c] = np.array([raw[c][i]["expected_score"] for i in data.ids])
        else:
            label_free[c] = 5 * np.array([raw[c][i]["scalar"] for i in data.ids])
    rows_drop, rows_pair = [], []
    for fname, fr in frames.items():
        preds = {}
        for c in complete:
            if STYLE_OF[c] in ("PF", "COT"):
                preds[c] = np.array([raw[c][i]["probs"] for i in data.ids], float)
            else:
                preds[c] = fr.fit_scalar(np.array([raw[c][i]["scalar"] for i in data.ids], float))
        Pc = fr.const()
        base = {"CONST": Pc,
                "length_ratio_baseline": fr.fit_scalar(pb["length_ratio_capped"]["scalar_fit"]),
                "ref_gpt41_cemap [EXTRA]": fr.fit_scalar(pa["api_gpt_4_1"]["scalar_fit"]),
                "older_ensemble7 [EXTRA, E81 inputs]": np.mean([pa[k]["probs"] for k in E.PANEL_A_JUDGES], 0),
                "old_frontier_H4_pool [old outputs]": np.mean([pb[k]["probs"] for k in ("h4_codex_astra", "h4_agy_opus", "h4_agy_argon")], 0)}
        pool = lambda S: np.mean([preds[c] for c in S], 0)  # noqa: E731

        def logit_pool(S):
            lg = np.mean([np.log(np.clip(preds[c], 1e-6, None)) for c in S], 0); e = np.exp(lg - lg.max(1, keepdims=True)); return e / e.sum(1, keepdims=True)
        # best single frontier configuration: sealed = lowest validation RPS; loto = lowest RPS on other 24 tasks
        if fname == "sealed":
            vi = data.idx("val"); Cv = fr.Cnt[vi]
            vr = {c: float(losses(preds[c][vi], Cv)["rps"].mean()) for c in complete}
            pick = min(complete, key=lambda c: (vr[c], c)); best = preds[pick]; sel = {"picked": pick, "validation_rps": vr}
        else:
            best = np.zeros((data.n, 6)); sel = {"picked": {}}
            for t in data.all_tasks:
                o = data.t_arr != t
                tr = np.where(o)[0]
                # Train selection and all fitted maps exclude this outer held-out task.
                tl = {}
                for c in complete:
                    if STYLE_OF[c] in ("PF", "COT"):
                        ptrain = preds[c][tr]
                    else:
                        scalar = np.array([raw[c][i]["scalar"] for i in data.ids])
                        ptrain = M.fit_ce_ordinal(scalar[tr], [data.rl[i] for i in tr])(scalar[tr])
                    ll = losses(ptrain, fr.Cnt[tr])["rps"]
                    tl[c] = float(np.mean([ll[data.t_arr[tr] == u].mean() for u in data.all_tasks if u != t]))
                pk = min(complete, key=lambda c: (tl[c], c)); best[data.t_arr == t] = preds[pk][data.t_arr == t]; sel["picked"][t] = pk
        methods = {agg_name: pool(complete), "AGG logit pool [sensitivity]": logit_pool(complete),
                   "AGG PF/COT-only pool [sensitivity]": pool([c for c in complete if STYLE_OF[c] in ("PF", "COT")]),
                   "best single frontier config (selected)": best, **base}
        for c in complete:
            methods[c] = preds[c]
        if fname == "sealed" and "X_fable_PF" in raw:
            te = data.idx("test")
            if all(data.ids[i] in raw["X_fable_PF"] for i in te):
                Pf = Pc.copy()  # placeholder rows outside test are never scored in the sealed frame
                for i in te:
                    Pf[i] = raw["X_fable_PF"][data.ids[i]]["probs"]
                methods["X_fable_PF [EXTRA, gateway, not in gate]"] = Pf
        # Diagnostic controls; no model selection or gate threshold depends on these.
        oracle = fr.Cnt / fr.Cnt.sum(1, keepdims=True)
        methods["ORACLE histogram [diagnostic]"] = oracle
        methods["UNIFORM [diagnostic]"] = np.full_like(oracle, 1 / 6)
        methods["SHUFFLED aggregate [diagnostic]"] = pool(complete)[np.random.default_rng(SEED).permutation(data.n)]
        mt = {}
        tl_c = fr.task_losses(Pc)
        for k, P in methods.items():
            a = fr.task_losses(P)
            mt[k] = {"abs": {m: fr.boot(a[m]) for m in a}, "d_const": {m: fr.boot(a[m] - tl_c[m]) for m in a},
                     "corr": fr.corr(P @ ARANGE, data.human05), "bias": fr.boot(np.array([(P @ ARANGE - data.human05)[m].mean() for m in fr.tmask])), "human_mean": float(data.human05[fr.eval].mean()), "judge_mean": float((P @ ARANGE)[fr.eval].mean()), "task_losses": {m: a[m].tolist() for m in a}}
        agg_tl = fr.task_losses(methods[agg_name])
        paired = {}
        for k in methods:
            if k.startswith("AGG ("):
                continue
            a = fr.task_losses(methods[k])
            paired[k] = {m: fr.boot(agg_tl[m] - a[m]) for m in a}  # negative favours AGG
        full = gate(fr, pool(complete), Pc)
        full["spearman"] = mt[agg_name]["corr"]["spearman"]
        drops = {}
        for c in complete:
            g = gate(fr, pool([x for x in complete if x != c]), Pc); drops[("judge", c)] = g
        for m in models:
            S = [x for x in complete if MODEL_OF[x] != m]
            drops[("model", m)] = gate(fr, pool(S), Pc)
        for (kind, name), g in drops.items():
            S = [x for x in complete if (x != name if kind == "judge" else MODEL_OF[x] != name)]
            sp = fr.corr(pool(S) @ ARANGE, data.human05)["spearman"]
            g["spearman"] = sp
            rows_drop.append({"frame": fname, "kind": kind, "dropped": name, "n_configs": len(S), "pass": g["pass"],
                              **{f"d{m}_{s}": g["d"][m][s] for m in ("rps", "ce", "tvd") for s in ("mean", "lo", "hi")},
                              "spearman": sp["mean"], "spearman_lo": sp["lo"], "spearman_hi": sp["hi"],
                              "delta_drps_vs_full": g["d"]["rps"]["mean"] - full["d"]["rps"]["mean"]})
        for a_, b_ in itertools.combinations(complete, 2):
            g = gate(fr, pool([x for x in complete if x not in (a_, b_)]), Pc)
            rows_pair.append({"frame": fname, "drop1": a_, "drop2": b_, "pass": g["pass"],
                              **{f"d{m}_{s}": g["d"][m][s] for m in ("rps", "ce", "tvd") for s in ("mean", "lo", "hi")}})
        from functools import lru_cache
        @lru_cache(maxsize=None)
        def subset_gate(S):
            return gate(fr, pool(S), Pc)
        rng = np.random.default_rng(SEED); subs = {}
        for k in (3, 5, 8):
            if k > len(complete):
                continue
            res = []
            for _ in range(N_SUB):
                S = tuple(sorted(rng.choice(complete, size=k, replace=False))); g = subset_gate(S)
                res.append((g["pass"], g["d"]["rps"]["mean"], g["d"]["rps"]["hi"]))
            arr = np.array([[r[1], r[2]] for r in res])
            subs[k] = {"passes_all": [bool(r[0]) for r in res], "n_subsets": N_SUB, "pass_fraction": float(np.mean([r[0] for r in res])),
                       "drps_mean_quantiles_2.5_50_97.5": np.quantile(arr[:, 0], [0.025, 0.5, 0.975]).tolist(),
                       "drps_hi_quantiles_2.5_50_97.5": np.quantile(arr[:, 1], [0.025, 0.5, 0.975]).tolist(),
                       "drps_mean_all": arr[:, 0].tolist()}
        R["frames"][fname] = {"methods": mt, "paired_agg_minus": paired, "full_gate": full, "selection": sel, "subsets": subs,
                              "tasks": fr.tasks, "n_eval_files": int(len(fr.eval)),
                              "drops": {f"{k[0]}:{k[1]}": {"pass": v["pass"], "d": v["d"], "spearman": v["spearman"]} for k, v in drops.items()}}
        print(fname, "FULL pass", full["pass"], full["d"]["rps"], flush=True)
    # ---- literal PREREG decision
    S, L = R["frames"]["sealed"], R["frames"]["loto"]
    full_pass = S["full_gate"]["pass"] and L["full_gate"]["pass"]
    single_keep = sum(S["drops"][f"judge:{c}"]["pass"] and L["drops"][f"judge:{c}"]["pass"] for c in complete)
    model_keep = sum(S["drops"][f"model:{m}"]["pass"] and L["drops"][f"model:{m}"]["pass"] for m in models)
    n_single, n_model = len(complete), len(models)
    f1 = (n_single - single_keep) >= 2 or model_keep < n_model
    harm = S["full_gate"]["d"]["rps"]["lo"] > 0 or L["full_gate"]["d"]["rps"]["lo"] > 0
    if len(models) < 5:
        verdict = "INCONCLUSIVE"
    elif full_pass and not f1 and single_keep >= n_single - 1:
        verdict = "SUPPORTED"
    elif full_pass and f1:
        verdict = "REFUTED"
    elif not full_pass and harm:
        verdict = "REFUTED"
    else:
        verdict = "NOT SUPPORTED"
    pair_keep = {}
    for fname in frames:
        pair_keep[fname] = sum(r["pass"] for r in rows_pair if r["frame"] == fname)
    both_pairs = sum(1 for a_, b_ in itertools.combinations(complete, 2)
                     if all(r["pass"] for r in rows_pair if r["drop1"] == a_ and r["drop2"] == b_))
    R["decision"] = {"verdict": verdict, "G86_full_pass": full_pass, "sealed_pass": S["full_gate"]["pass"], "loto_pass": L["full_gate"]["pass"],
                     "single_drops_keeping_pass": f"{single_keep}/{n_single}", "model_drops_keeping_pass": f"{model_keep}/{n_model}",
                     "F1_fires": bool(f1), "harm": bool(harm), "pairs_keeping_pass_both_frames": f"{both_pairs}/{len(list(itertools.combinations(complete, 2)))}",
                     "pairs_keeping_pass_by_frame": pair_keep}
    R["joint_subsets"] = {k: {"n_subsets": N_SUB, "pass_fraction_both_frames": float(np.mean(np.logical_and(S["subsets"][k]["passes_all"], L["subsets"][k]["passes_all"])))} for k in S["subsets"]}
    # ---- secondary: label-free peer-agreement proxy vs criterion across configurations (E58-shaped, exploratory)
    crit = {c: -S["methods"][c]["abs"]["rps"]["mean"] for c in complete}
    proxy = {}
    for c in complete:
        others = np.mean([label_free[x] for x in complete if x != c], 0)
        proxy[c] = float(np.corrcoef(rankdata(label_free[c]), rankdata(others))[0, 1])
    x = np.array([proxy[c] for c in complete]); y = np.array([crit[c] for c in complete])
    rho = float(np.corrcoef(rankdata(x), rankdata(y))[0, 1])
    prng = np.random.default_rng(SEED); perm = np.array([np.corrcoef(rankdata(x), rankdata(prng.permutation(y)))[0, 1] for _ in range(10000)])
    R["peer_agreement_meta"] = {"spearman": rho, "perm_p_one_sided": float((1 + np.sum(perm >= rho)) / 10001), "bar": 0.45,
                                "passes_old_bar": bool(rho >= 0.45 and (1 + np.sum(perm >= rho)) / 10001 < 0.05), "proxy": proxy, "criterion_neg_sealed_rps": crit}
    R["environment"] = {"python": platform.python_version(), "numpy": np.__version__}
    R["inputs"] = {"hist": str(hist.relative_to(REPO)), "hist_sha256": sha_file(hist), "frozen_forecasts_sha256": None if synth else sha_file(EXP / "results/frozen_forecasts.json"), "synthetic_test_run": synth}
    write(out / "summary86.json", R)
    for name, rows in (("drops.csv", rows_drop), ("pairs.csv", rows_pair)):
        with (out / name).open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print("DECISION", json.dumps(R["decision"]), flush=True)


if __name__ == "__main__":
    main()
