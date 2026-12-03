"""Experiment 84 prompt builder (12-02-2026). Deterministic CPU code, no model call.

Two prompt families, both reused verbatim from the existing judge forecasts so the new arms are paired with them:
  P69   : Experiment 69B native 6-class prompt (common.RUBRIC + common.build_user, files cut at 12,000 chars).
          The rebuilt prompt_sha256 must equal the sha256 stored in 69B forecasts_all_measured.jsonl for every item.
  PH4   : trustworthy-theorem-judges Experiment 28 zero-demo H4 prompt (build_h4_system + build_user_prompt),
          the prompt behind h4_codex_astra / h4_agy_opus / h4_agy_argon.
Formats:
  F1    : native class probabilities = renormalised next-token probabilities of the digits 0..5 (one token, T=0).
          P69 already ends in "Answer with ONLY one digit, 0 to 5." For PH4-F1 the H4 output block (JSON spec) is
          replaced by a one-digit answer line; the rubric, conventions and the three files are unchanged.
  F2    : verbalized probabilities: PH4 exactly (JSON with score_distribution), greedy decoding.
  F3    : single verbalized rating: final_score_0_5 from the same F2 JSON, turned into a distribution (see score84.py).
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
REPO = EXP.parents[1]
TTJ = Path(__import__("os").environ.get("TTJ_ROOT", str(REPO.parent / "ttj")))
sys.path.insert(0, str(REPO / "experiments/69_proxy_target_proper_score/69b/scripts"))
import common as C  # noqa: E402

PACKET = TTJ / "experiments/09_prepare_packets_and_collect_human_ratings_start_28Sep2026/rating_task_packet/main_rating_task"
H4_BUILDER = TTJ / "experiments/28_multi_family_distributional_judge_and_open_weight_lora_on_new_ratings_start_26Nov2026/scripts/build_h4_bundle.py"
P69_FORECASTS = REPO / "experiments/69_proxy_target_proper_score/69b/results/forecasts_all_measured.jsonl"

H4_CUT = "Also output a calibrated 6-category probability distribution"
F1_TAIL = ("Answer with ONLY one digit, 0 to 5: the final score (final_score_0_5) that a careful expert rater following "
           "these instructions gives. No other text.")


def _h4():
    spec = importlib.util.spec_from_file_location("build_h4_bundle_exp28", H4_BUILDER)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def sha(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()


def items() -> list[dict]:
    return C.items_from_ratings()  # 100 items, path repair for T06 item020; ratings are NOT used by any judge


def build_all() -> dict[str, list[dict]]:
    h4 = _h4()
    sys_h4 = h4.build_h4_system()
    assert H4_CUT in sys_h4
    sys_h4_f1 = sys_h4[: sys_h4.index(H4_CUT)] + F1_TAIL
    out = {"P69_F1": [], "PH4_F1": [], "PH4_F2": []}
    for it in items():
        task = it["task"]
        gold, gcut = C.read_capped(PACKET, it["gold_file"])
        cand, ccut = C.read_capped(PACKET, it["candidate_file"])
        user69 = C.build_user(gold, cand)
        base = {"item_id": it["item_id"], "task": task, "split": it["split"]}
        out["P69_F1"].append({**base, "system": C.RUBRIC, "user": user69, "truncated": gcut or ccut,
                              "prompt_sha256": sha(C.RUBRIC + user69)})
        py = (PACKET / task / "python_source/source.py").read_bytes().decode("utf-8", "replace")
        ref = (PACKET / it["gold_file"]).read_bytes().decode("utf-8", "replace")
        cnd = (PACKET / it["candidate_file"]).read_bytes().decode("utf-8", "replace")
        userh4 = h4.build_user_prompt("source.py", py, "reference.lean", ref, Path(it["candidate_file"]).name, cnd)
        out["PH4_F2"].append({**base, "system": sys_h4, "user": userh4, "truncated": False, "prompt_sha256": sha(sys_h4 + userh4)})
        out["PH4_F1"].append({**base, "system": sys_h4_f1, "user": userh4, "truncated": False, "prompt_sha256": sha(sys_h4_f1 + userh4)})
    return out


def check_p69_pairing(prompts: list[dict]) -> dict:
    stored = {}
    for line in P69_FORECASTS.read_text().splitlines():
        r = json.loads(line)
        stored.setdefault(r["item_id"], set()).add(r["prompt_sha256"])
    match = sum(1 for p in prompts if stored.get(p["item_id"]) == {p["prompt_sha256"]})
    return {"items": len(prompts), "sha_match_69b": match}


if __name__ == "__main__":
    allp = build_all()
    chk = check_p69_pairing(allp["P69_F1"])
    print(json.dumps(chk))
    for k, v in allp.items():
        L = [len(r["system"]) + len(r["user"]) for r in v]
        print(k, len(v), "chars min/median/max", min(L), sorted(L)[len(L) // 2], max(L), "sys_sha", sha(v[0]["system"])[:12])
