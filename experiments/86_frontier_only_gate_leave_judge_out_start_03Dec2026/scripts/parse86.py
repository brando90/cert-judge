"""12-03-2026 Exp 86 response parsers (deterministic, no model call).

PF / COT : the LAST JSON object in the reply that has final_score_0_5 and score_distribution; acceptance rule of
           TTJ Exp 28 parse_h4_json (non-negative, |sum-1| <= 0.05, renormalized).
RS       : the LAST JSON object with an integer final_score_0_5 in 0..5.
PW       : the LAST JSON object with p_mostly, p_partial in [0,1]; if p_mostly > p_partial both are set to their mean
           (monotone repair, counted in 'repaired').
"""
from __future__ import annotations

import json
import math


def _objects(raw: str):
    dec = json.JSONDecoder(); out = []
    s = raw.replace("```json", " ").replace("```", " ")
    i = s.find("{")
    while i >= 0:
        try:
            obj, end = dec.raw_decode(s[i:])
            if isinstance(obj, dict):
                out.append(obj)
            i = s.find("{", i + max(end, 1))
        except ValueError:
            i = s.find("{", i + 1)
    return out


def _int05(v):
    if isinstance(v, bool):
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return int(f) if math.isfinite(f) and f == int(f) and 0 <= f <= 5 else None


def parse(style: str, raw: str):
    for obj in reversed(_objects(raw or "")):
        try:
            if style in ("PF", "COT"):
                s = _int05(obj.get("final_score_0_5")); dist = obj.get("score_distribution")
                if s is None or not isinstance(dist, dict):
                    continue
                probs = [float(dist[str(k)]) for k in range(6)]; tot = sum(probs)
                if any(not math.isfinite(p) or p < 0 for p in probs) or abs(tot - 1.0) > 0.05:
                    continue
                probs = [p / tot for p in probs]
                return {"final_score_0_5": s, "probs": probs, "expected_score": sum(k * p for k, p in enumerate(probs))}
            if style == "RS":
                s = _int05(obj.get("final_score_0_5"))
                if s is None:
                    continue
                return {"final_score_0_5": s, "scalar": s / 5.0}
            if style == "PW":
                pm, pp = float(obj["p_mostly"]), float(obj["p_partial"])
                if not (0 <= pm <= 1 and 0 <= pp <= 1):
                    continue
                rep = pm > pp
                if rep:
                    pm = pp = (pm + pp) / 2
                return {"p_mostly": pm, "p_partial": pp, "repaired": rep, "scalar": (pm + pp) / 2}
        except (KeyError, TypeError, ValueError):
            continue
    return None
