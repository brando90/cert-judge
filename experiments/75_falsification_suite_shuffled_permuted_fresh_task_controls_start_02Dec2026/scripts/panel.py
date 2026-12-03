"""Native_main judge panel for Exps 76-B2 and 78: every complete arm, raw and ce_map variants on the 69C sealed split."""
import numpy as np
import cj_lib as L

PANEL_A_INFO = {"api_gpt_4_1": "gpt-4.1 69B native logprobs, OpenAI API", "api_gpt_4_1_mini": "gpt-4.1-mini 69B native logprobs, OpenAI API",
                "api_gpt_5_4": "gpt-5.4 69B native logprobs, OpenAI API", "api_gpt_5_4_mini": "gpt-5.4-mini 69B native logprobs, OpenAI API",
                "snap_qwen3_8b": "Qwen3-8B 69B native logprobs, vLLM on SNAP (open-weight)", "api_gpt_4_1_cot": "gpt-4.1 71B CoT then logprobs, OpenAI API",
                "api_gpt_5_4_cot": "gpt-5.4 71B CoT then logprobs, OpenAI API"}


PANEL_B_INFO = {"H2_astra": "GPT-6 Astra (high reasoning), Codex CLI one-turn, 3 repeats binned (alpha 0.5); Exp 25/27 H2 prompt (frozen, Exp 72 Panel B)",
                "H2_opus": "Claude Opus 5.5 (high), Claude Code one-turn, 3 repeats binned (alpha 0.5); Exp 25/27 H2 prompt (frozen, Exp 72 Panel B)",
                "H3_astra_native_probs": "GPT-6 Astra (high reasoning), Codex CLI one-turn, 4 rated train-task demonstrations; Exp 27 H3 verbalized 6-class probabilities (frozen, Exp 72 Panel B)"}
E27 = "experiments/27_build_a_judge_that_beats_the_constant_forecast_on_held_out_tasks_old_new_ratings_start_24Nov2026"
# underlying model checkpoint of each arm, for leave-one-MODEL-out (QA fix): arms sharing a checkpoint are dropped together
MODEL_OF = {"h4_codex_astra": "gpt-6-astra", "h4_codex_astra_rerun_1202": "gpt-6-astra", "H2_astra": "gpt-6-astra", "H3_astra_native_probs": "gpt-6-astra",
            "h4_agy_opus": "claude-opus-5-5", "H2_opus": "claude-opus-5-5", "h4_agy_argon": "gemini-4-argon",
            "api_verbal_gpt_5_4": "gpt-5.4", "api_native_gpt_5_4": "gpt-5.4", "69b71b_api_gpt_5_4": "gpt-5.4", "69b71b_api_gpt_5_4_cot": "gpt-5.4",
            "api_verbal_gpt_4_1": "gpt-4.1", "api_native_gpt_4_1": "gpt-4.1", "69b71b_api_gpt_4_1": "gpt-4.1", "69b71b_api_gpt_4_1_cot": "gpt-4.1",
            "69b71b_api_gpt_4_1_mini": "gpt-4.1-mini", "69b71b_api_gpt_5_4_mini": "gpt-5.4-mini",
            "ow_verbal_qwen3_8b": "qwen3-8b", "ow_native_qwen3_8b": "qwen3-8b", "69b71b_snap_qwen3_8b": "qwen3-8b", "ow_verbal_gpt_oss_20b": "gpt-oss-20b"}


def load_panel_b(nat):
    """Exp 72 Panel B frozen H2/H3 forecasts on native_main (same construction as run_exp72.load_panel_b)."""
    import csv
    out = {}
    h2 = {}
    for r in csv.DictReader(open(L.TTJ / E27 / "data_11-24-2026/judge_scores_h2_11-24-2026.csv")):
        if r["set"] == "new":
            h2.setdefault(r["judge"], {}).setdefault(r["item"], []).append(float(r["score_0to5"]) / 5.0)
    for name in ("H2_astra", "H2_opus"):
        sm = h2.get(name, {})
        if all(i in sm for i in nat.ids):
            out[name] = np.vstack([L.M.binned_repeats_to_probs(sm[i], alpha=0.5) for i in nat.ids])
    h3 = {}
    for rel in ("results/h3_features_trainval_11-24-2026.csv", "results/h3_features_test_11-24-2026.csv"):
        for r in csv.DictReader(open(L.TTJ / E27 / rel)):
            if r["item"].startswith("native-heavy"):
                h3[r["item"]] = L.M.validate_probs([float(r[f"p{k}"]) for k in range(6)])
    if all(i in h3 for i in nat.ids):
        out["H3_astra_native_probs"] = np.vstack([h3[i] for i in nat.ids])
    return out


def native_panel(nat, include_e77=True):
    """{judge: {"Q": (100,6), "label", "group"}} for judges with 100/100 native coverage."""
    out = {}
    for a, info in L.load_arms(include_e77).items():
        Q, m = L.matrix(info["probs"], nat)
        if not m:
            out[a] = {"Q": Q, "label": info["label"] + " | " + info["harness"], "group": info["group"]}
    for j, pr in L.load_panel_a().items():
        Q, m = L.matrix(pr, nat)
        if not m and j in PANEL_A_INFO:
            out["69b71b_" + j] = {"Q": Q, "label": PANEL_A_INFO[j], "group": "open_weight_extra" if "qwen" in j else "api_native"}
    for j, Q in load_panel_b(nat).items():
        out[j] = {"Q": Q, "label": PANEL_B_INFO[j], "group": "frontier"}
    for j in out:
        out[j]["model"] = MODEL_OF.get(j, j)
    return out


def variants(panel, nat):
    """raw and ce_map (fit on 69C train tasks) for each judge -> {name: (Q, judge)}"""
    tr = np.where(nat.split == "train")[0]; rl = nat.rating_lists()
    out = {}
    for j, v in panel.items():
        s = (v["Q"] * L.K6).sum(1)
        out[f"{j}:raw"] = (v["Q"], j)
        out[f"{j}:ce_map"] = (L.M.fit_ce_ordinal(s[tr], [rl[i] for i in tr])(s), j)
    return out


def split_rps(Q, nat, split):
    idx = np.where(nat.split == split)[0]; sub = nat.subset(idx)
    Lx = L.item_losses(Q[idx], sub.counts)
    return float(L.task_mean(Lx["rps"], sub.tidx, len(sub.all_tasks)).mean()), float(L.task_mean(Lx["ce"], sub.tidx, len(sub.all_tasks)).mean())


def const_train(nat):
    return L.const_from(nat.counts[nat.split == "train"], nat.n)


def test_report(Q, nat, seed, B=2000):
    te = np.where(nat.split == "test")[0]; sub = nat.subset(te)
    return L.report(Q[te], sub, const_train(nat)[te], seed=seed, B=B)


def logit_avg(Qs):
    lg = np.mean([np.log(np.clip(q, 1e-6, 1)) for q in Qs], 0); e = np.exp(lg - lg.max(1, keepdims=True))
    return e / e.sum(1, keepdims=True)
