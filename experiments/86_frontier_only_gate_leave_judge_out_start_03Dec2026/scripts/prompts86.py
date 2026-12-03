"""12-03-2026 Exp 86 prompt builder. Deterministic CPU code, no model call.

Builds the four prompt STYLES of the frontier-only 13-configuration panel on the 100 native_main files
(25 VeriBench VBV1 tasks, the same files as E72/E77/E84), reusing the TTJ Exp 28 H4 zero-demo rubric verbatim:
  PF  : probability forecast. H4 system + user prompt (JSON with score_distribution), verbatim TTJ E28 H4.
  RS  : rubric score. Same rubric; the distribution request is removed; output {"final_score_0_5": k, ...}.
  PW  : pairwise-to-rating. Same rubric and files; the judge gives the probability that the agent file covers the
        gold file at least "mostly" (score >= 4) and the probability it is at least partial (score >= 2), i.e. two
        pairwise agent-vs-gold comparisons, which are turned into a rating distribution by a train-fit map.
  COT : chain of thought then forecast. Same as PF, but the judge first writes a free-text analysis, then the JSON.
Freshness (F2 rule): every system prompt starts with the line FRESH_TAG, so no prompt is byte-identical to an
earlier E28/E77/E84 request and every call is a new call (prompt-variant seed 86).
Ratings are never read by this module except through item metadata (ids, task, split, file paths).
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
REPO = EXP.parents[1]
TTJ = Path(os.environ.get("TTJ_ROOT", str(REPO.parent / "ttj")))
sys.path.insert(0, str(REPO / "experiments/69_proxy_target_proper_score/69b/scripts"))
import common as C  # noqa: E402

PACKET = TTJ / "experiments/09_prepare_packets_and_collect_human_ratings_start_28Sep2026/rating_task_packet/main_rating_task"
H4_BUILDER = TTJ / "experiments/28_multi_family_distributional_judge_and_open_weight_lora_on_new_ratings_start_26Nov2026/scripts/build_h4_bundle.py"
FRESH_TAG = "[Exp 86 independent assessment, prompt-variant seed 86. Judge this item on its own.]\n\n"
H4_CUT = "Also output a calibrated 6-category probability distribution"
JSON_LINE = "Answer with ONLY one JSON object (no markdown fences, no extra text) with exactly these keys:"

RS_TAIL = ('Answer with ONLY one JSON object (no markdown fences, no extra text) with exactly these keys:\n'
           '{"A": "Y" or "N", "B": "Y" or "N", "C": "Y" or "N", "D": "none" or "handful" or "dominates", '
           '"base_score": integer 0-5, "final_score_0_5": integer 0-5, "rationale": "2-4 sentences"}')
PW_TAIL = ('Pairwise comparison task (instead of a single score): compare the Agent Lean file directly against the '
           'Gold Lean file, theorem by theorem, under the rubric above.\n'
           'Report two probabilities that a randomly drawn careful expert rater would judge:\n'
           '- "p_mostly": the agent theorem statements cover the gold theorem statements at least MOSTLY (final score 4 or 5);\n'
           '- "p_partial": the agent theorem statements cover the gold ones at least PARTIALLY (final score 2 or more).\n'
           'p_mostly must not exceed p_partial. Answer with ONLY one JSON object (no markdown fences, no extra text) '
           'with exactly these keys:\n{"p_mostly": number in [0,1], "p_partial": number in [0,1], "rationale": "2-4 sentences"}')
COT_HEAD = ("First write your reasoning as plain text under the heading ANALYSIS: list each gold theorem and say "
            "whether and how an agent theorem covers it, then decide A, B, C, D and the score. After the analysis, end "
            "your answer with exactly one JSON object (no markdown fences) with exactly these keys:")

STYLES = ("PF", "RS", "PW", "COT")


def _h4():
    spec = importlib.util.spec_from_file_location("build_h4_bundle_exp28", H4_BUILDER)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def sha(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()


def systems() -> dict[str, str]:
    h4 = _h4()
    s = h4.build_h4_system()
    assert H4_CUT in s and JSON_LINE in s
    head = s[: s.index(H4_CUT)]
    out = {
        "PF": FRESH_TAG + s,
        "RS": FRESH_TAG + head + RS_TAIL,
        "PW": FRESH_TAG + head + PW_TAIL,
        "COT": FRESH_TAG + s.replace(JSON_LINE, COT_HEAD),
    }
    assert out["COT"] != out["PF"]
    return out


def items() -> list[dict]:
    return C.items_from_ratings()  # 100 items; ratings are NOT passed to any judge


def build_all() -> dict[str, list[dict]]:
    h4 = _h4()
    sy = systems()
    out = {k: [] for k in STYLES}
    for it in items():
        task = it["task"]
        py = (PACKET / task / "python_source/source.py").read_bytes().decode("utf-8", "replace")
        ref = (PACKET / it["gold_file"]).read_bytes().decode("utf-8", "replace")
        cnd = (PACKET / it["candidate_file"]).read_bytes().decode("utf-8", "replace")
        user = h4.build_user_prompt("source.py", py, "reference.lean", ref, Path(it["candidate_file"]).name, cnd)
        for k in STYLES:
            out[k].append({"item_id": it["item_id"], "task": task, "split": it["split"], "system": sy[k], "user": user,
                           "prompt_sha256": sha(sy[k] + user)})
    return out


if __name__ == "__main__":
    allp = build_all()
    manifest = {}
    for k, v in allp.items():
        L = [len(r["system"]) + len(r["user"]) for r in v]
        manifest[k] = {"n": len(v), "system_sha256": sha(v[0]["system"]),
                       "all_prompts_sha256": sha("".join(r["prompt_sha256"] for r in v)),
                       "chars_min_median_max": [min(L), sorted(L)[len(L) // 2], max(L)]}
    print(json.dumps(manifest, indent=1))
    if "--write" in sys.argv:
        (EXP / "results/prompt_manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")
        for k in STYLES:
            (EXP / f"results/system_{k}.txt").write_text(systems()[k])
