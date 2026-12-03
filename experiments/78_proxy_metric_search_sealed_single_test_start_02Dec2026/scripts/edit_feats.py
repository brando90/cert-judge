"""Exp 78 cheap proxies: difflib.SequenceMatcher ratio (default autojunk) and normalized Levenshtein similarity, gold reference text vs candidate text."""
import json, difflib, csv, sys
from rapidfuzz.distance import Levenshtein
rows = [json.loads(l) for l in open(sys.argv[1])]
with open(sys.argv[2], "w", newline="") as f:
    w = csv.writer(f); w.writerow(["item", "set", "seqmatcher_ratio_ref_vs_cand", "levenshtein_norm_sim_ref_vs_cand"])
    for r in rows:
        w.writerow([r["item"], r["set"], round(difflib.SequenceMatcher(None, r["ref_text"], r["cand_text"]).ratio(), 6), round(Levenshtein.normalized_similarity(r["ref_text"], r["cand_text"]), 6)])
print("rows", len(rows))
