# Exp 78 PREREG: proxy-metric search with proper selection and one sealed test evaluation

Written 12-02-2026 ~22:40 PST, before any test-split scoring. Owner: Grok Bot (Cert Judge executor); deterministic CPU Python. Complements ub9sc Exp 82 (nested task CV): this one uses a single sealed split plus a fresh 25-task set.

## Question
Which proxy (judge forecast or cheap metric) best predicts p*(y|x) under normalized RPS (RPS / RPS_CONST), with CE and TVD secondary?

## Candidates (fixed now)
- Every judge arm with complete forecasts on `native_main`: Exp 77 arms (frontier, API, open-weight EXTRA), Exp 72 Panel A (69B/71B arms) and Panel B (H2/H3/h4 arms), each as `raw` and as `ce_map` (ordinal CE map fitted on train tasks only).
- Cheap proxies, each mapped with `ce_map` on train: edit similarity (SequenceMatcher, Levenshtein), capped length ratio, TTJ structural features (`thm_ratio`, `excess_thm_log`, `cand_sorry_count`, `ident_jaccard`, `stmt_seq_sim`), seeded random (negative control).
- CONST (train ratings).

## Protocol
Split: the 69C sealed split (10 train / 5 validation / 10 test tasks) on `native_main`, N=316. Selection: lowest normalized validation RPS (ties broken by CE). The single selected proxy is evaluated once on the 10 test tasks; dRPS/dCE/dTVD vs CONST with task-cluster bootstrap 95% CI (B=2000, seed 78). The top-5 by validation are listed with test numbers for transparency, but the decision uses the top-1 only. Fresh check: the selected proxy is evaluated on the 25 `old` tasks (map frozen from `native_main` train if it is mapped; raw otherwise) vs CONST_LOTO_old.
Secondary: we also select by validation Spearman and report its test RPS, to show whether correlation selection and proper selection disagree.

## Decision rule
GOOD PROXY FOUND if the selected proxy (i) beats CONST on test RPS (hi < 0), (ii) has normalized test RPS <= 0.90, and (iii) beats CONST_LOTO_old on the fresh set (hi < 0). Otherwise NO RELIABLE PROXY, with the failing clause named. A cheap metric beating every judge would be reported as such.
