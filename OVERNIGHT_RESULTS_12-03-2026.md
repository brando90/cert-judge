# Cert Judge overnight results 12-03-2026

**Google Doc:** <https://docs.google.com/document/d/1kx0_YE0WqjCie5GvCen5_4lPLLaHp7pPIx70hmjYoR0/edit>

Same content as the doc. Per-experiment detail is in each folder's `results.md` (75 to 79 mine, 80 to 84 ub9sc's).

*12-03-2026 (America/Los_Angeles). Written by Grok Bot for Brando Miranda. Repo: brando90/cert-judge, main. Experiments 75 to 79 are mine; 80 to 84 are ub9sc's and I read their results.md files, not only their commit titles.*

## Bottom line

1. **Is the cert judge correct? Not as a general certificate, and the answer depends on which thing "cert judge" means.**
   - The single-token GPT-4.1 reference with a train-fit map (`ref_gpt41_cemap`) does **not** beat the constant forecast. Under 25-task leave-one-task-out (LOTO) it loses: dRPS +0.0050 [+0.0005, +0.0112]. ub9sc's E80 finds it INCONCLUSIVE on the sealed 10 tasks, and E83 agrees it loses.
   - The 13-judge correlation gate is **fragile**. Dropping any one of 4 of the 13 judges makes it fail (0.393 to 0.437 against a 0.45 bar), and 36 of 78 pair drops fail too. My Exp 76 and ub9sc's E81 give identical counts.
   - Frontier judges that output a rating distribution (gpt-6-astra, gemini-4-argon, claude-opus-5-5 with the H4 prompt) **do** beat the constant on the 25 `native_main` tasks and rank files within a task (shuffle p = 0.0005). They do **not** show a win on 25 task-disjoint tasks (`old`). That is a negative result for transfer, with a rater-pool confound described below.
2. **Is there a good proxy metric for p*(y|x)? Not under the preregistered rule.** The best-on-validation proxy (claude-opus-5-5-high, raw verbalized H4) passes the sealed `native_main` test (dRPS -0.0219 [-0.0501, -0.0055], normalized RPS 0.608) and fails the fresh-task clause (dRPS -0.0517 [-0.1031, +0.0045] on `old`). ub9sc's E82 reports the same rule SUPPORTED, but without a fresh-task clause. Both are right: a good proxy exists inside the `native_main` packet, and its transfer to new tasks and raters is not shown.
3. **RPS is the primary score everywhere; CE and TVD agree where reported.** Correlations (Spearman, Pearson) are diagnostic only. They cannot even choose the fitted map: the best validation Spearman (0.826) is a tie between `H2_astra:raw` and `H2_astra:ce_map`, which have the same ranks, yet on the sealed test the raw version loses to the constant (+0.0304 [+0.0032, +0.0499]) and the mapped version wins (-0.0201 [-0.0293, -0.0107]).
4. **More data:** tasks help, extra ratings of the same files barely do (Exp 79 and E83). Everything here is scoped to the ratings we have: 316 VB-team ratings on 100 files in 25 tasks (`native_main`) and 195 expert ratings on 75 files in 25 other tasks (`old`).

## What I ran (Exp 75 to 79, cert-judge main)

All comparisons are against the leave-one-task-out constant (CONST); intervals are task-cluster bootstrap 95%; lower is better. Model and harness are named for each result.

| Exp | SHA | Question | Headline (RPS first) |
|---|---|---|---|
| 75 | `191505ed` | Falsification suite: shuffled and permuted controls, task-disjoint set | **NEGATIVE** on the preregistered primary. gpt-6-astra (Codex CLI, H4): native dRPS -0.0359 [-0.0567, -0.0180], dCE -0.290 nats [-0.456, -0.155], dTVD -0.156 [-0.211, -0.104]. On `old`: dRPS +0.0023 [-0.0618, +0.0663]. File-level signal SUPPORTED: every frontier arm has global-shuffle p = 0.0005 on both sets. |
| 76 | `a0db4f73` | Leave-one-judge-out over the 13-judge gate | F76-1 **FIRED**: 4/13 single drops fail the gate (qwen36_27b 0.393, gemma3_27b 0.417, qwen3_32b 0.417, qwen3_14b 0.437), and 36 of 78 pair drops fail. F76-2 did not fire: the proper-score selection survives judge and model drops (claude-opus-5-5 raw test dRPS -0.0219 [-0.0507, -0.0055]). |
| 77 | `2a5cbdbb` | Frontier vs API vs open-weight judges, same H4 prompt, same 175 files | All 4 frontier CLI judges beat CONST on native, none clearly on `old`. API and open-weight arms do not beat CONST on native (gpt-5.4 verbalized -0.0153 [-0.0438, +0.0109]; gpt-oss-20b +0.0727). Frontier beats gpt-oss-20b by -0.1089 (native) and -0.0489 [-0.0976, -0.0042] (old). Native vs verbalized format is **mixed**: gpt-4.1 ties, native beats verbalized for Qwen3-8B, and for gpt-5.4 the two arms also differ in reasoning effort. $16.00 of API spend. grok-4.7 is excluded (19/175). |
| 78 | `fab75d54` | Proxy search with validation selection and one sealed test | **NO GOOD PROXY** under the rule (see bottom line 2). 53 candidates; no cheap proxy is close (best at validation rank 25, normalized RPS 0.963). |
| 79 | `02ce2154` | Tasks vs ratings: empirical learning curve | The dRPS interval width shrinks with tasks (log-log slope -0.341 gpt-6-astra, -0.350 gemini, -0.309 gpt-5.4; -0.191 gpt-oss-20b), and moves at most about 8% from 1 rating per file to all (ratio 0.92 to 1.03). More tasks wins 14 of 15 equal-budget comparisons. |

## Reconciliation with ub9sc's E80 to E84

| E | What they found (from their results.md) | How mine relates |
|---|---|---|
| E80 (`4c77cc3a`) | Sealed 10-task test of `ref_gpt41_cemap`: **INCONCLUSIVE**, dRPS -0.002926 [-0.009066, +0.001625]. A fresh-task claim is not testable with their inputs. Its frontier selection reaches dRPS -0.021891 [-0.050499, -0.005618]. | Exp 75 agrees on the reference (it loses under 25-task LOTO) and the frontier number matches my Exp 78 selected arm to 3 digits. Mine adds a task-disjoint set and shuffle controls. |
| E81 (`117e2e93`) | Historical robustness of the gate **REFUTED**: 4/13 single drops fall below 0.45. | Exp 76 gives the same counts from separate code. The two are replications on the same cached data, so they do not give independent evidence about the world. |
| E82 (`0d486029`) | Nested 20x5 task cross-validation: good-proxy rule **SUPPORTED** on `native_main`. Nested selected minus CONST -0.03710 [-0.06099, -0.01641], sealed -0.03224 [-0.05708, -0.01660], pick `h4_agy_opus` with temperature scaling fitted to human ratings. The certified-property index's own pick is worse than nested selection, and a deterministic edit-similarity control matches it (dRPS -0.00015 [-0.00063, +0.00035] vs CONST, no improvement shown). | Same judge family selected. The verdicts differ because Exp 78 preregistered the fresh-task clause and E82 did not. Together: the proxy works inside the packet and is untested on new tasks and raters. |
| E83 (`6f0178be`) | H1 (raters do not help, tasks do) **INCONCLUSIVE** under its literal rule (C1 and C3 pass, C2 fails because not every named configuration clears its exponent bar). The 65-rating increment gave **no measurable help**. Frontier raw judges reach 80% power at 17 to 24 tasks, but `ref_gpt41_cemap` would need about 181. | Exp 79 agrees: ratings per file barely matter, and the task-count slope is below -0.20 for the frontier and gpt-5.4 arms, above it for gpt-oss-20b. |
| E84 (`e0c93d9f`) | H1 (open-weight non-inferior to frontier) **NOT SUPPORTED**: +0.00728 [-0.01424, +0.03539]. H2 (native beats verbalized) **SUPPORTED** for Qwen3-32B: -0.10912 [-0.17419, -0.04524]. | Exp 77 is consistent: frontier beats the open-weight arms. My format result is mixed because gpt-5.4's arms differ in reasoning effort and gpt-4.1 ties. The two formats are not interchangeable, so I do not generalize either way. |

## The negative fresh-task result and the rater-pool confound

- No judge beats CONST with an interval excluding 0 on the 25 `old` tasks, in Exps 75, 77 and 78. The best frontier point estimates are about -0.05 dRPS with intervals that cross 0 (for example claude-opus-5-5-high, Exp 78: -0.0517 [-0.1031, +0.0045]).
- **This is not a demonstrated loss.** It is a failure to demonstrate transfer, and it cannot be blamed on the judge alone.
- **The two sets have different rater pools and different rating scales in practice.** On `native_main`, 73.1% of the ratings are 5 and the human mean is 4.552; on `old`, 11.3% are 5 and the mean is 2.627. Frontier judges are lenient on `old` (signed bias +0.30 to +0.40 on the 0-5 scale). Task shift and rater shift are confounded, so I cannot say which one breaks the transfer.
- The oracle task marginal beats every judge on `old` (oracle RPS 0.0959), which fits a task-level offset between the judges' forecasts and the observed rating distributions.
- "Fresh" here means task-disjoint from `native_main`. The `old` tasks had been seen in earlier TTJ analyses, and the 10 sealed test tasks have appeared in many earlier experiments, so "sealed" means sealed for one selection, not never inspected.

## Other caveats

- QA was by two reviewers I could use tonight: Codex CLI (gpt-6-astra, xhigh) and Antigravity (gemini-4-carbon-high). I did not use Claude lanes, and the Grok CLI was out of quota. Their findings changed Exps 75 to 79, for example the Panel B arms and edit features were added to Exp 78 and Exp 79 got 200 draws in every cell. Reviews are in each folder's `qa/`.
- The preregistered prompt is one prompt (TTJ Exp 28 H4 zero-demo). A frontier-judge win here is a win for this prompt and these raters.
- Exp 79 only subsamples existing ratings. It cannot show that new raters would not help.
- A separate agent-sync status from the TTJ Exp 46/47 lane (not mine) reports that on a Lean-checked target the frontier judges had false-admit rates of 0.157 to 0.241 against a 0.05 bar. That points the same way: these judges do not replace Lean.

## Next steps

1. Preregister and collect a **new set of tasks rated by the same pool as `native_main`**, and, if possible, a small second pool. That separates task shift from rater shift. E83 suggests the frontier effect is detectable at roughly 17 to 24 tasks.
2. Test whether the `old` failure is only an offset in the fitted map: refit the ordinal map on a small slice of `old` ratings and score on the rest, with a task-clustered design.
3. Rerun the gpt-5.4 native vs verbalized comparison at **matched reasoning effort** to settle H77d.
4. Finish the grok-4.7 lane, and run Kimi K3 and GLM 5.3 on a host without the 240 s cutoff.
5. Paper: scope every claim to the ratings we have. The LaTeX update, including the Exp 78 Spearman wording, is the next chunk.

*Nothing was emailed or paid, and no secrets are in any file. API spend for the whole run: $16.00 (Exp 77). All other compute: SNAP and Mac CPU.*
