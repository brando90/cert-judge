"""Shared loaders and fast proper-score scoring for cert-judge Exps 75-79 (Grok Bot, 12-02-2026).

RPS / CE / TVD definitions are identical to experiments/68_*/scripts/metrics.py (rps_item, ce_item with floor 1e-12, tvd_item);
a unit test checks the vectorized versions against metrics.py on every item.
"""
from __future__ import annotations
import csv, json, os, sys
from pathlib import Path
import numpy as np

_HERE = Path(__file__).resolve()
_REPO = _HERE.parents[3] if _HERE.parents[1].name == "experiments" or _HERE.parents[2].name == "experiments" else Path.home() / "agent-tools/cj-overnight-1202/cj"
CJ = Path(os.environ.get("CJ_ROOT", _REPO))
TTJ = Path(os.environ.get("TTJ_ROOT", CJ.parent / "ttj" if (CJ.parent / "ttj").exists() else Path.home() / "agent-tools/cj-overnight-1202/ttj"))
_E77_DEFAULT = next((CJ / "experiments").glob("77_frontier_vs_api_vs_open_weight_same_prompt_175_files_*"), None)
E77_OUT = Path(os.environ.get("E77_OUT", (_E77_DEFAULT / "forecasts") if _E77_DEFAULT else Path.home() / "agent-tools/cj-overnight-1202/work/out77"))
PARSE_TOL = 0.05 + 1e-9  # Exp 77 Amendment 2: shared H4 acceptance rule |sum-1| <= 0.05 with a 1e-9 float tolerance (as metrics.py), applied to every arm
EXP = CJ / "experiments"
sys.path.insert(0, str(next(EXP.glob("68_*")) / "scripts"))
sys.path.insert(0, str(EXP / "69_proxy_target_proper_score/69b/scripts"))
import metrics as M  # noqa: E402
import common as C69  # noqa: E402

E28 = next((TTJ / "experiments").glob("28_*"))
FLOOR = M.DEFAULT_CE_FLOOR
K6 = np.arange(6)


class DataSet:
    def __init__(self, name, ids, tasks, counts, split=None):
        o = np.argsort(ids)
        self.name = name
        self.ids = [ids[i] for i in o]
        self.tasks = np.asarray([tasks[i] for i in o])
        self.counts = np.asarray([counts[i] for i in o], dtype=float)  # (n,6)
        self.n = len(self.ids)
        self.nr = self.counts.sum(1)
        self.p = self.counts / self.nr[:, None]
        self.split = None if split is None else np.asarray([split[i] for i in o])
        self.all_tasks = sorted(set(self.tasks.tolist()))
        self.tidx = np.asarray([self.all_tasks.index(t) for t in self.tasks])
        self.h05 = (self.p * K6).sum(1)

    def rating_lists(self, idx=None):
        idx = range(self.n) if idx is None else idx
        return [[k for k in range(6) for _ in range(int(self.counts[i, k]))] for i in idx]

    def subset(self, idx, name=None):
        idx = list(idx)
        d = DataSet.__new__(DataSet)
        d.name = name or self.name; d.ids = [self.ids[i] for i in idx]; d.tasks = self.tasks[idx]; d.counts = self.counts[idx]
        d.n = len(idx); d.nr = d.counts.sum(1); d.p = d.counts / d.nr[:, None]
        d.split = None if self.split is None else self.split[idx]
        d.all_tasks = sorted(set(d.tasks.tolist())); d.tidx = np.asarray([d.all_tasks.index(t) for t in d.tasks]); d.h05 = (d.p * K6).sum(1)
        return d


def load_native():
    h = next(EXP.glob("72_*")) / "results/ratings_item_hist_N_live.csv"
    ids, tasks, counts, split = [], [], [], []
    for r in csv.DictReader(open(h)):
        ids.append(r["item_id"]); tasks.append(r["task"]); counts.append([int(r[f"c{k}"]) for k in range(6)])
        split.append(C69.SPLIT[r["task"]])
    d = DataSet("native_main", ids, tasks, counts, split)
    assert d.n == 100 and int(d.counts.sum()) == 316 and len(d.all_tasks) == 25
    return d


def load_old():
    f = E28 / "data_11-26-2026/human_ratings_old_11-26-2026.csv"
    ids, tasks, counts = [], [], []
    for r in csv.DictReader(open(f)):
        rs = [int(x) for x in r["ratings_sorted_0to5_rater_identity_removed"].split()]
        ids.append(r["item"]); tasks.append(r["task"]); counts.append([rs.count(k) for k in range(6)])
    d = DataSet("old_fresh", ids, tasks, counts)
    assert d.n == 75 and int(d.counts.sum()) == 195 and len(d.all_tasks) == 25
    return d


def valid(q):
    q = np.asarray(q, dtype=float)
    if q.shape != (6,) or not np.all(np.isfinite(q)) or np.any(q < 0) or q.sum() <= 0:
        return None
    return q / q.sum()


def reparse(r):
    """Verbatim TTJ Exp 28 parse_h4_json logic on the stored raw text, but with tolerance PARSE_TOL; None if still invalid."""
    raw = r.get("raw_response") or ""
    raw = raw.split("assistantfinal")[-1] if "assistantfinal" in raw else raw
    i = raw.find("{")
    if i < 0 or r.get("error") != "unparsable":
        return None
    try:
        obj, _ = json.JSONDecoder().raw_decode(raw[i:])
        s = int(obj["final_score_0_5"]); probs = [float(obj["score_distribution"][str(k)]) for k in range(6)]; tot = sum(probs)
        if not (0 <= s <= 5) or any(p < 0 for p in probs) or abs(tot - 1.0) > PARSE_TOL:
            return None
        return np.asarray(probs) / tot
    except Exception:
        return None


REPARSED = {}


def _from_jsonl(path, idkey="id"):
    out, bad, src = {}, 0, {}
    for l in open(path):
        if not l.strip():
            continue
        r = json.loads(l)
        if r.get("status") != "ok":
            q = reparse(r)  # Amendment 2: rows rejected only by the float edge of the 0.05 rule are re-read with PARSE_TOL
            if q is not None:
                k = r[idkey].split("#")[0]; out[k] = q; src[k] = "reparsed"
            continue
        q = valid((r.get("parsed") or {}).get("probs"))
        if q is None:
            bad += 1; continue
        out[r[idkey].split("#")[0]] = q; src[r[idkey].split("#")[0]] = "ok"  # later valid rows overwrite earlier (resume)
    REPARSED[Path(path).name] = sorted(k for k, v in src.items() if v == "reparsed")
    return out, bad


E77_LANES = {  # arm name -> (file stem, label, model, harness, group)
    "h4_codex_astra_rerun_1202": ("codex_astra_rerun_1202", "gpt-6-astra (reasoning high), verbalized, same-harness rerun 12-02-2026", "Codex CLI (Vals ChatGPT plan), TTJ Exp 28 run_h4_frontier.py unchanged", "frontier"),
    "grok_47": ("grok_47", "grok-4.7 (effort high)", "Grok CLI, no tools, included plan", "frontier"),
    "api_verbal_gpt_5_4": ("api_verbal_gpt-5_4", "gpt-5.4 (reasoning medium), verbalized", "OpenAI chat completions API (Koyejo-lab key)", "api"),
    "api_verbal_gpt_4_1": ("api_verbal_gpt-4_1", "gpt-4.1 (T=0), verbalized", "OpenAI chat completions API (Koyejo-lab key)", "api"),
    "api_native_gpt_5_4": ("api_native_gpt-5_4", "gpt-5.4 (reasoning none), native digit logprobs top-5", "OpenAI chat completions API (Koyejo-lab key)", "api_native"),
    "api_native_gpt_4_1": ("api_native_gpt-4_1", "gpt-4.1 (T=0), native digit logprobs top-20", "OpenAI chat completions API (Koyejo-lab key)", "api_native"),
    "ow_verbal_qwen3_8b": ("vllm_verbal_qwen3_8b", "Qwen/Qwen3-8B (thinking off), verbalized", "vLLM 0.30 on SNAP mercury2, greedy", "open_weight_extra"),
    "ow_native_qwen3_8b": ("vllm_native_qwen3_8b", "Qwen/Qwen3-8B (thinking off), native digit logprobs", "vLLM 0.30 on SNAP mercury2, greedy", "open_weight_extra"),
    "ow_verbal_gpt_oss_20b": ("vllm_verbal_gpt_oss_20b", "openai/gpt-oss-20b, verbalized", "vLLM 0.30 on SNAP mercury2, greedy", "open_weight_extra"),
}
FROZEN_H4 = {
    "h4_codex_astra": ("h4_codex_astra_11-26-2026.jsonl", "gpt-6-astra (reasoning high), verbalized", "Codex CLI (Vals ChatGPT plan), TTJ Exp 28", "frontier"),
    "h4_agy_argon": ("h4_agy_argon_11-26-2026.jsonl", "gemini-4-argon-high, verbalized", "Antigravity CLI, TTJ Exp 28", "frontier"),
    "h4_agy_opus": ("h4_agy_opus_11-26-2026.jsonl", "claude-opus-5-5-high, verbalized", "mixed harness: 165/175 Antigravity CLI + 10/175 (item091-item100) Claude CLI `claude -p --model claude-opus-5-5 --effort high`, TTJ Exp 28", "frontier"),
}


def load_arms(include_e77=True):
    """All 175-item same-prompt arms -> {arm: {"probs": {id: q}, "label", "harness", "group", "n_bad"}}."""
    arms = {}
    for a, (f, lab, har, g) in FROZEN_H4.items():
        pr, bad = _from_jsonl(E28 / "results" / f)
        arms[a] = {"probs": pr, "label": lab, "harness": har, "group": g, "n_bad": bad}
    if include_e77:
        for a, (stem, lab, har, g) in E77_LANES.items():
            p = E77_OUT / f"{stem}.jsonl"
            if not p.exists():
                raise FileNotFoundError(f"Exp 77 forecast file missing: {p} (set E77_OUT)")
            if True:
                pr, bad = _from_jsonl(p)
                arms[a] = {"probs": pr, "label": lab, "harness": har, "group": g, "n_bad": bad}
    return arms


def load_panel_a():
    """69B / 71B frozen native_main forecasts (100 files only): {judge: {item_id: q}}."""
    rows = []
    for p in [EXP / "69_proxy_target_proper_score/69b/results/forecasts_all_measured.jsonl",
              EXP / "71_reasoning_and_ensemble_proper_score/results/forecasts_api_gpt_4_1_cot.jsonl",
              EXP / "71_reasoning_and_ensemble_proper_score/results/forecasts_api_gpt_5_4_cot.jsonl"]:
        rows += [json.loads(l) for l in open(p) if l.strip()]
    out = {}
    for r in rows:
        q = valid(r.get("probs")) if r.get("probs") is not None else None
        if q is not None:
            out.setdefault(r["judge"], {})[r["item_id"]] = q
    return out


def matrix(probs_by_id, ds):
    miss = [i for i in ds.ids if i not in probs_by_id]
    if miss:
        return None, len(miss)
    return np.vstack([probs_by_id[i] for i in ds.ids]), 0


# ---------------- fast scoring
def loss_tables(Q):
    """A_rps[i,y], A_ce[i,y] for forecast rows Q (n,6) and a single rating y."""
    cum = np.cumsum(Q, 1)[:, :5]
    ind = (np.arange(5)[None, :] >= np.arange(6)[:, None]).astype(float)  # (6 y, 5 k)
    A_rps = ((cum[:, None, :] - ind[None, :, :]) ** 2).mean(2)  # (n,6)
    A_ce = -np.log(np.maximum(Q, FLOOR))
    return A_rps, A_ce


def item_losses(Q, counts):
    """Per-item RPS, CE, TVD of forecasts Q against histograms counts (row-aligned)."""
    A_rps, A_ce = loss_tables(Q)
    n = counts.sum(1)
    p = counts / n[:, None]
    return {"rps": (A_rps * counts).sum(1) / n, "ce": (A_ce * counts).sum(1) / n, "tvd": 0.5 * np.abs(Q - p).sum(1)}


def task_mean(v, tidx, nt):
    s = np.bincount(tidx, weights=v, minlength=nt); c = np.bincount(tidx, minlength=nt)
    return s / c


def boot_ci(task_vec, B=2000, seed=0):
    rng = np.random.default_rng(seed)
    t = np.asarray(task_vec); n = len(t)
    draws = t[rng.integers(0, n, size=(B, n))].mean(1)
    return float(t.mean()), float(np.quantile(draws, 0.025)), float(np.quantile(draws, 0.975))


def const_loto(ds, alpha=0.5):
    Q = np.zeros((ds.n, 6))
    for t in ds.all_tasks:
        tr = ds.tasks != t
        c = ds.counts[tr].sum(0)
        Q[~tr] = (c + alpha) / (c.sum() + 6 * alpha)
    return Q


def const_from(counts, n, alpha=0.5):
    c = np.asarray(counts).sum(0)
    return np.tile((c + alpha) / (c.sum() + 6 * alpha), (n, 1))


def ce_map_loto(scalar, ds):
    Q = np.zeros((ds.n, 6)); rl = ds.rating_lists()
    for t in ds.all_tasks:
        te = np.where(ds.tasks == t)[0]; tr = np.where(ds.tasks != t)[0]
        Q[te] = M.fit_ce_ordinal(scalar[tr], [rl[i] for i in tr])(scalar[te])
    return Q


def spearman(x, y):
    return float(M.spearman_corr(x, y))


def pearson(x, y):
    return float(M.pearson_corr(x, y))


def corr_ci(x, y, ds, kind="spearman", B=2000, seed=0):
    fn = M.spearman_corr if kind == "spearman" else M.pearson_corr
    b = M.task_cluster_bootstrap(list(ds.tasks), lambda ii: fn(x[ii], y[ii]), draws=B, seed=seed)
    return {"point": float(b["point"]), "lo": float(b["ci_lo"]), "hi": float(b["ci_hi"]), "finite_draws": int(b["finite_draws"])}


def report(Q, ds, Qc, seed=0, B=2000, corr=True):
    """RPS/CE/TVD (task-mean) of Q, CONST Qc, paired diffs with task-bootstrap CIs; Spearman/Pearson secondary."""
    L = item_losses(Q, ds.counts); Lc = item_losses(Qc, ds.counts); nt = len(ds.all_tasks)
    out = {"n_items": ds.n, "n_tasks": nt, "n_ratings": int(ds.counts.sum())}
    for i, k in enumerate(("rps", "ce", "tvd")):
        a = task_mean(L[k], ds.tidx, nt); c = task_mean(Lc[k], ds.tidx, nt)
        m, lo, hi = boot_ci(a - c, B, seed + i)
        out[k] = float(a.mean()); out[f"const_{k}"] = float(c.mean())
        out[f"d{k}"] = {"mean": m, "lo": lo, "hi": hi}
    out["norm_rps"] = out["rps"] / out["const_rps"]
    out["beats_const_rps"] = out["drps"]["hi"] < 0
    ev = (Q * K6).sum(1)
    sa = M.scalar_agreement_summary(ev, ds.h05)
    out["scalar"] = {k: float(sa[k]) for k in ("judge_mean_05", "human_mean_05", "bias_05", "mae_05", "icc_a1")}
    if corr:
        out["spearman"] = corr_ci(ev, ds.h05, ds, "spearman", B, seed + 10)
        out["pearson"] = corr_ci(ev, ds.h05, ds, "pearson", B, seed + 11)
    return out
