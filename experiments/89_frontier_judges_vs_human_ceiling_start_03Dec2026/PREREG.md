# PREREG: Experiment 89 — Frontier Judges Against the Human Noise Ceiling (`12-03-2026`)

**Date:** `12-03-2026` (`America/Los_Angeles`).
**Repository:** `https://github.com/brando90/cert-judge` (`main` branch only; no branches or pull requests).
**Experiment folder:** `experiments/89_frontier_judges_vs_human_ceiling_start_03Dec2026/`
**Doc link:** <https://github.com/brando90/cert-judge/blob/main/experiments/89_frontier_judges_vs_human_ceiling_start_03Dec2026/PREREG.md>
**Author / Orchestrator:** `ub9sc` (`ultimate brando9 scalable coworker` for Brando Miranda), running on `skampere1` via lane `agy-gemini` (`Antigravity CLI`, `Gemini 4 Carbon (High)`).
**Evaluation type:** Model readings and de-identified human rating distributions only (**not** Lean-checked proofs; **`no DT`** [differential testing not applicable]; **`no internet`** inside isolated CLI sandboxes / empty working directories during judge inference; offline deterministic CPU scoring).
**Budget & spend cap:** Included plan CLI usage first (`$0.00` direct API spend expected; hard experiment cap `$25.00` USD on counted pay-per-call keys if ever needed; **Vals Claude is strictly off limits**).

**Pre-registration attestation:** Written and committed to `main` on `12-03-2026` **before** collecting any Experiment 89 judge forecasts and **before** running any Experiment 89 outcome scoring script against human ratings. This file will never be edited after push; any subsequent change will be appended only in a timestamped `AMENDMENTS.md` (or an `AMENDMENTS` section via a separate commit before re-scoring, with exact time and reason).

---

## 1. Disclosure of Prior Public Outcomes Before Writing This Pre-Registration

Per Frontier Rule F2, earlier outcomes on these datasets and cached judge forecasts are already public in `cert-judge` (`Experiments 67–84`) and `trustworthy-theorem-judges` (`Experiments 09, 25–28, 36, 38`):
1. **Human rating data & ceiling (`Experiment 73`, `12-01-2026`):** On the `100` `native_main` (`VBV2`-style) Lean candidate files across `25` tasks with `316` non-`A1` human ratings (`T05:100, T08:100, T10:53, T12:30, T06:16, V04:16, V02:1`; sealed `10` train / `5` validation / `10` test task split of `Experiment 69C`), `Experiment 73` published:
   - Overall `25`-task empirical Leave-One-Rater-Out (`LORO`) Ranked Probability Score (`RPS`): `0.0524 [0.0322, 0.0734]` (`width = 0.0412`, implied bootstrap standard deviation `SD_boot ≈ 0.0105`); Laplace-smoothed (`alpha = 0.5`) `LORO` `RPS / CE / TVD`: `0.1194 / 1.0941 / 0.6143`; `25`-task Leave-One-Task-Out (`LOTO`) constant marginal baseline (`CONST`): `0.0740 / 0.9038 / 0.3614`; unbiased finite-rater disagreement floor $\frac{m_i}{m_i - 1}\mathrm{disag}_i$: `0.0330` (`empirical disagreement = 0.0213`).
   - Sealed `10`-task `test` split (`40` files, `124` ratings): empirical `LORO` `RPS = 0.0258 [0.0033, 0.0567]` (`width = 0.0533`, implied `SD_boot ≈ 0.0136`); smoothed `LORO` `RPS / CE / TVD = 0.1162 / 0.9072 / 0.5572`; `LOTO CONST = 0.0483` (`train`-fitted `CONST = 0.0558 / 0.7341 / 0.3846` in `Exp 72` / `E80`); unbiased disagreement floor: `0.0150`.
2. **Prior judge outcomes (`Experiments 72, 75, 77, 78, 80, 82, 83, 84`):**
   - `ref_gpt41_cemap` (`GPT-4.1` single-token digit probabilities + `train`-fitted cumulative-logit `ce_map`) no longer beats `CONST` on the `10` sealed test tasks at `N=316` (`dRPS = -0.0029 [-0.0089, +0.0018]`) and loses to `CONST` under `25`-task `LOTO` (`+0.0050 [+0.0004, +0.0109]`).
   - Cached `TTJ Experiment 28` zero-demo `H4` frontier verbalized distributions (`h4_codex_astra`, `h4_agy_opus`, `h4_agy_argon`) beat `CONST` on `native_main` (`25`-task `LOTO` `RPS = 0.0379` to `0.0417` vs `0.0740`; `10`-task `test` `RPS = 0.0220` to `0.0339` vs `0.0558`), but none beats `CONST_LOTO_old` (`0.1825`) with a 95% interval excluding `0` on the `75` task-disjoint `old` (`VBV1`) files (`195` expert ratings across `25` tasks; `gpt-6-astra` `dRPS = +0.0023 [-0.0618, +0.0663]`, `claude-opus-5-5` `-0.0517 [-0.1059, +0.0015]`). The two task sets have different rater pools and empirical score means (`4.55` vs `2.63`).

Because prior outcomes are public:
- Confirmatory testing in Experiment 89 uses **brand-new live frontier judge calls made today (`12-03-2026`)**, hashed and pinned with SHA-256 in `results/FROZEN_FORECASTS_MANIFEST.json` **before** outcome scoring runs; cached `TTJ Exp 28` / `E77` / `E84` files are retained strictly as `CACHED:` and `EXTRA:` comparison rows.
- Every ensemble weight vector, hyperparameter, and ordinal map is fitted **strictly on training tasks** (nested inner cross-validation inside `train` tasks only; sealed `test` tasks are never used for selection or fitting).

---

## 2. Research Question

Is a frontier judge configuration's probability forecast—alone or combined in a training-fitted convex proper-score ensemble—as accurate on Ranked Probability Score (`RPS`, primary), Cross-Entropy (`CE`), and Total Variation Distance (`TVD`) as a held-out human rater's forecast of the remaining human raters on identical files and identical leave-one-rater-out targets, i.e., **inside human-rater error**, and what fraction of the `CONST`-to-ceiling gap does the frontier ensemble close across rater pools?

---

## 3. One-Token Host Probe Results (`12-03-2026`, Pre-Scoring)

Executed via `work_E89/probe_lanes.py` and `work_E89/probe_lanes_extra.py` (zero keys printed or logged; `$0.00` spend):
- `codex` CLI (`CODEX_HOME=~/.codex-stanford`, `--sandbox read-only`, `--ignore-user-config`, `gpt-6-astra`, `model_reasoning_effort="high"`): **ANSWERED (`ok=true`, `$0.00` included plan)**. (`CODEX_HOME=~/.codex-vals` returned `HTTP 401`; `gpt-6.1-sol` on `.codex-stanford` returned `model_not_found`.)
- `agy` CLI (`--sandbox --disable-slash-commands`, `claude-opus-5-5-high`): **ANSWERED (`ok=true`, `5.76s`, `$0.00` included plan)**. Backup `claude-stanford -p --model opus --effort high --tools ""` also **ANSWERED (`ok=true`, `$0.00` included plan)** (`--model claude-opus-5-5` string was rejected by CLI alias check; `opus` resolves to Opus 5.5 on the Stanford lane; Vals Claude was not touched per Rule F3).
- `agy` CLI (`--sandbox --disable-slash-commands`, `gemini-4-carbon-high`): **ANSWERED (`ok=true`, `10.18s`, `$0.00` included plan)**. (`gemini-4-argon` is superseded in `agy models` by `gemini-4-carbon-high` and `gemini-4-neon-high`.)
- `grok` CLI (`grok-4.7`, `--effort high --tools ""`): answered 1-token probe (`12.71s`), but hit free-tier quota exhaustion at `19/175` items in `Exp 77`; excluded from the primary 3-family ensemble so completeness is not bottlenecked by a 19-call free-tier cap.
- `stanford_gateway` (`https://aiapi-prod.stanford.edu`): `/v1/models` listed `gpt-6-astra, gpt-6.1-sol, claude-opus-5-5, claude-fable-5-1`, while `/v1/chat/completions` timed out at `45s` (`URLError`). Because all **three primary requested frontier models (`gpt-6-astra`, `claude-opus-5-5` high, `gemini-4-carbon-high`)** answer on `$0.00` included plan CLI harnesses, no fallback model drop and no paid API spend are needed.

---

## 4. Data, Rater Pools, Splits, and Input SHA-256 Pins

### 4.1 Primary Dataset & Rater Sub-Pools (`native_main`, `100` files / `25` tasks)
- **Canonical code reused verbatim:**
  - `experiments/69_proxy_target_proper_score/69b/scripts/common.py` (`SHA-256: 92e4e708ffae4c269f94a1d1e0fb1d40e0dbe43f21b1f95d44f135bbbe823c7b`) — sealed `10` `train` / `5` `validation` / `10` `test` task split (`SPLIT`) from `Exp 69C`.
  - `experiments/68_proper_scoring_expansion_e39_e63_and_vb_ratings_start_24Nov2026/scripts/metrics.py` (`SHA-256: e3b0e986cf8511e5f87f0d27f4fca7b324be581f20ca359b91a864b3dcbcfbb7`).
- **De-identified human rating histograms & rater pools (zero rater names, zero `(rater_id, item_id)` rows in any output):**
  1. **`Pool_native_all316` (Primary confirmatory pool):** `316` non-`A1` human ratings across `100` files / `25` tasks (`train`: `10` tasks, `40` files, `129` ratings; `validation`: `5` tasks, `20` files, `63` ratings; `test`: `10` tasks, `40` files, `124` ratings; rater depth `m_i` in `{2:24, 3:42, 4:28, 5:6}`), read from `experiments/72_rescore_frozen_forecasts_316_vb_ratings_start_01Dec2026/results/ratings_item_hist_N_live.csv` (`SHA-256: c018516428bb471b7fa462435d9e5841938fc2d0a0c69ad52c839b797c5afcea`) and verified identical to `experiments/73_human_agreement_loro_ceiling_316_vb_ratings_start_01Dec2026/results/item_score_histograms_N_live.csv`.
  2. **`Pool_native_attested231` (`native_main` non-blank attestation pool):** `231` ratings across all `100` files / `25` tasks (`m_i >= 2` on `100/100` files; excludes the `85` blank-attestation rows), read from `experiments/73_human_agreement_loro_ceiling_316_vb_ratings_start_01Dec2026/results/item_score_histograms_N_live_drop_blank.csv`.
  3. **`Pool_native_T_core200` (`T`-team complete-pair pool):** `200` ratings (`m_i = 2` on `100/100` files from roster IDs `T05` and `T08` in `ttj/experiments/09_.../ratings/`, aggregated into de-identified item histograms in memory; zero names or rater-item rows written).
  4. **`Pool_native_T_only247` (`T`-prefix roster pool at `N=251`):** `247` ratings from `T`-prefix roster IDs (`T05, T08, T12, T06, T10`) excluding `V`-prefix IDs (`V02, V04`), compared against `N251` (`251` ratings).
- **Task-disjoint external rater pool (`Pool_old_expert195`, `75` files / `25` tasks, `VBV1`):**
  5. **`Pool_old_expert195`:** `195` three-expert VeriBench ratings across `75` files / `25` task-disjoint `old` tasks (`m_i` in `{2, 3}` on `75/75` files), read from `ttj/experiments/28_multi_family_distributional_judge_and_open_weight_lora_on_new_ratings_start_26Nov2026/data_11-26-2026/human_ratings_old_11-26-2026.csv`.
- **Prompt & file packet (`175` files = `100 native_main + 75 old`):**
  - Exact `TTJ Experiment 28` zero-demo distributional `H4` prompt (`build_h4_system()` + `build_user_prompt()`), rebuilt from `ttj/experiments/09_.../rating_task_packet/main_rating_task` (`100` `native_main` files) and `/lfs/skampere1/0/brando9/vb100/experiments/100_karpathy_recipe_tc_judge_search_human_train_val_test/inputs/items.jsonl` (`SHA-256: ad9ed552fc2ffac6328e6010bf6be82215dd791622d433126877a96c`, `75` `old` files), verified byte-for-byte against `input_hash_audit_11-26-2026.json` (`requests_h4_all175.jsonl` `SHA-256: 542bd9c42f45b3251d9a78e7732d55d33c4eec08c0221f87e9f620fa0b69ae77`). Prompt/solver source text is cached only outside Git in `/lfs/skampere1/0/brando9/at3866/work_E89/cache/` and never committed.

---

## 5. Mathematical Definitions: Human Ceilings, Same-Target Judge Scoring, and Ensembles

### 5.1 Proper Scoring Rules & Secondary Diagnostics (Order Fixed Everywhere)
For a 6-category forecast $q \in \Delta^5$ ($F_q(k) = \sum_{c=0}^k q(c)$) and target rating multiset $R = (y_1, \dots, y_m)$ ($y_\ell \in \{0..5\}$, empirical distribution $\hat{p}_R$):
1. **`RPS` (primary, `[0, 1]`, lower is better):** $\mathrm{RPS}(q, R) = \frac{1}{m}\sum_{\ell=1}^m \frac{1}{5}\sum_{k=0}^4 \bigl(F_q(k) - \mathbf{1}\{y_\ell \le k\}\bigr)^2 = \mathrm{RPS}_{\text{dist}}(q, \hat{p}_R) + \mathrm{disag}(R)$.
2. **`CE` (secondary proper score, nats, floor `1e-12`, lower is better):** $\mathrm{CE}(q, R) = -\sum_{c=0}^5 \hat{p}_R(c)\log\max(q(c), 10^{-12})$.
3. **`TVD` (secondary distributional distance, `[0, 1]`, lower is better):** $\mathrm{TVD}(q, R) = \frac{1}{2}\sum_{c=0}^5 |q(c) - \hat{p}_R(c)|$.
4. **Secondary scalar diagnostics (rightmost columns only, never headline):** `Spearman` and `Pearson` of expected score $\mathbb{E}_q[Y] = \sum_{c=0}^5 c\,q(c)$ against mean human score $\bar{y}_R$ (plus `MAE_05` and signed `bias_05 = judge - human` in detailed JSON/CSV outputs).

Aggregation weights items equally within each task ($4$ files/task on `native_main`, $3$ files/task on `old`) and weights tasks equally across the evaluation set.

### 5.2 Leave-One-Rater-Out (`LORO`) Human Ceilings & Identical-Target Judge Comparison
For item $i$ with $m_i \ge 2$ ratings $R_i = (r_{i,1}, \dots, r_{i,m_i})$, fold $j \in \{1, \dots, m_i\}$ holds out rating $y_{i,j} = r_{i,j}$ and defines the **remaining-raters target multiset** $R_{i,-j} = (r_{i,\ell})_{\ell \ne j}$ ($m_{\text{rem}, i} = m_i - 1$, empirical distribution $\hat{p}_{i,-j}$):
1. **Judge / baseline evaluation on the exact LORO target (`L_loro`):**
   Every judge or baseline forecast $q_i \in \Delta^5$ is scored against $R_{i,-j}$ and averaged equally over $j = 1, \dots, m_i$:
   $$L_{\text{loro}}(q_i, R_i) = \frac{1}{m_i} \sum_{j=1}^{m_i} L(q_i, R_{i,-j}), \quad L \in \{\mathrm{RPS}, \mathrm{CE}, \mathrm{TVD}\}.$$
   *(Exact identity: because every rating $r_{i,\ell}$ appears in $m_i - 1$ of the $m_i$ multisets $R_{i,-j}$ of size $m_i - 1$, $L_{\text{loro}}(q_i, R_i) \equiv L(q_i, R_i)$ identically for linear individual-rating proper scores `RPS` and `CE`, while $\mathrm{TVD}_{\text{loro}}(q_i, R_i) = \frac{1}{m_i}\sum_{j=1}^{m_i} \frac{1}{2}\|q_i - \hat{p}_{i,-j}\|_1$ evaluates `TVD` against the exact same $(m_i - 1)$-rater histograms $\hat{p}_{i,-j}$ as the held-out human rater.)*
2. **Human ceiling variants (all computed and reported; `CEIL_exp73_emp` is the primary headline ceiling for `H1`/`F1`/`H2`, with `CEIL_1rater_cemap` as co-primary same-target 1-rater calibrated check):**
   - **`CEIL_exp73_emp` (Primary Headline Ceiling — `Experiment 73` empirical `LORO` ceiling verbatim):** `metrics.py:leave_one_rater_out_ceiling` unsmoothed empirical remaining-rater distribution $\hat{p}_{i,-j}$ scored against $[y_{i,j}]$ (`Gate G0`: must reproduce `Exp 73` `N=316` `0.0524` overall and `0.0258` on `test` within `<= 1e-6`). Reported beside **`CEIL_exp73_smooth`** (`Laplace alpha = 0.5`, finite `CE`).
   - **`CEIL_1rater_cemap` (Co-Primary Same-Target Single-Rater Distributional Ceiling):** Held-out rater $j$'s scalar rating $y_{i,j}/5$ is mapped to a 6-category forecast $q^{\text{hum-cemap}}(y_{i,j}) \in \Delta^5$ via `metrics.py:fit_ce_ordinal` fitted **strictly on training-task LORO folds** (`10` `train` tasks on `TEST10`; `24` non-held-out tasks per fold on `LOTO25` and `LOTO25_old`), and scored directly against $R_{i,-j}$ (`RPS`, `CE`, `TVD` all finite and evaluated on identical $R_{i,-j}$ targets as the judges).
   - **`CEIL_1rater_pointmass` & `CEIL_1rater_laplace`:** Held-out single rater's raw point mass $\delta_{y_{i,j}}$ and `Laplace(0.5)` vector $(\delta_{y_{i,j}} + 0.5)/4.0$ scored directly against $R_{i,-j}$.
   - **`CEIL_split_half` (`emp`, `smooth`, `cemap`):** Over `200` seeded random partitions (`seed = 89`) of $R_i$ into disjoint halves $R_{i,A}$ ($\lfloor m_i/2\rfloor$) and $R_{i,B}$ ($\lceil m_i/2\rceil$), score half $A$ forecasting $R_{i,B}$ and half $B$ forecasting $R_{i,A}$ (reported on all `m_i >= 2` items and on the `m_i >= 4` subset where both halves have `>= 2` raters, with judges scored on the exact same half-targets).
   - **`CEIL_consensus_unbiased` ($m_{\text{rem}} \to \infty$ infinite-rater consensus floor):** $\sigma^2_{\text{unbiased}, i} = \frac{m_i}{m_i - 1}\mathrm{disag}(R_i)$. By `rps_decomp`, $\mathbb{E}[\mathrm{RPS}(q_i, R_i) - \sigma^2_{\text{unbiased}, i}] = \frac{1}{5}\sum_{k=0}^4 (Q_i(k) - F^*_i(k))^2 \ge 0$ is an exact unbiased estimator of squared CDF distance to an infinite pool of human raters.

### 5.3 Fresh Frontier Judge Configurations & Nested Convex Proper-Score Ensemble
1. **Fresh frontier judge configurations (`12-03-2026`, `175` items each, `8`–`10` parallel workers with exponential backoff, max `3` attempts/item, cached per `(lane, item_id, prompt_sha256)`):**
   - `fresh_gpt6_astra`: `gpt-6-astra` (`high` reasoning), `Codex CLI` (`CODEX_HOME=~/.codex-stanford`, `--sandbox read-only --ignore-user-config`).
   - `fresh_claude_opus55`: `claude-opus-5-5-high`, `Antigravity CLI` (`agy --sandbox --disable-slash-commands`; declared fallback `claude-stanford -p --model opus --effort high --tools ""` only on persistent `agy` CLI error).
   - `fresh_gemini4_carbon`: `gemini-4-carbon-high`, `Antigravity CLI` (`agy --sandbox --disable-slash-commands`).
   - **Parsing & completeness gate:** Identical `TTJ Exp 28` / `Exp 77 Amendment 2` parser (`final_score_0_5 in 0..5`, non-negative `score_distribution`, `|sum - 1| <= 0.05 + 1e-9`, renormalized to sum `1`). Primary `native_main` inclusion requires `100/100` valid items (`old` requires `>= 72/75`, target `75/75`, evaluated on common valid items if `72..74`). Missing items are never imputed.
2. **Primary Nested Train-Only Convex Proper-Score Ensemble (`ENS_frontier_nested`):**
   Let $\{q^{(1)}_i, \dots, q^{(J)}_i\}$ ($J = 3$ complete fresh frontier judges) be the raw forecast vectors. On any training task set $\mathcal{T}_{\text{fit}}$:
   - For each ridge parameter $\lambda \in \Lambda = \{0.0, 0.001, 0.01, 0.05, 10^6\}$ (where $10^6$ yields exact equal weights $1/J$), solve via `scipy.optimize.minimize(..., method="SLSQP")` (`ftol=1e-12, maxiter=300`, multi-start from uniform $1/J$, all $J$ vertices, and $8$ `Dirichlet(1,...,1)` draws with `seed = 89`):
     $$w^*(\lambda; \mathcal{T}_{\text{fit}}) = \arg\min_{w \in \Delta^{J-1}} \left[ \frac{1}{|\mathcal{T}_{\text{fit}}|} \sum_{t \in \mathcal{T}_{\text{fit}}} \mathrm{RPS}_t\Bigl(\sum_{m=1}^J w_m q^{(m)}\Bigr) + \lambda \sum_{m=1}^J \Bigl(w_m - \frac{1}{J}\Bigr)^2 \right].$$
   - **Nested $\lambda$ selection (strictly `train` tasks only):**
     - On **`TEST10`** (`10` sealed test tasks): select $\lambda^*$ by `5`-fold inner task cross-validation (`2` tasks/fold, `seed = 89`) over the **`10` `train` tasks only**, refit $w^*(\lambda^*)$ on all `10` `train` tasks, and evaluate once on the `10` `test` tasks. (Ties within `1e-9` break toward larger $\lambda$.)
     - On **`LOTO25`** (`25` `native_main` tasks) and **`LOTO25_old`** (`25` `old` tasks): for each held-out task $t$, select $\lambda^*_{-t}$ by `6`-fold inner task cross-validation (`4` tasks/fold, `seed = 89`) over the **`24` training tasks** $\mathcal{T}_{-t}$, refit $w^*(\lambda^*_{-t})$ on $\mathcal{T}_{-t}$, and predict task $t$.
   - **Secondary ensemble variants reported alongside `ENS_frontier_nested`:** `ENS_frontier_equal` ($w_m = 1/J$), `ENS_frontier_unreg` ($\lambda = 0$), `ENS_frontier_val_sel` (`Formulation ③`: select $(\lambda, \text{raw vs ce\_map})$ on the `5` `validation` tasks for `TEST10`), `ENS_frontier_cemap` (nested simplex over `train`-fitted `ce_map` judge distributions), and `FROZEN_native_ens` (weights fitted on all `25` `native_main` tasks evaluated zero-shot on `old`).
3. **Baselines, Cached Frontier Reference Configurations, and `EXTRA ARMS`:**
   - **Baselines:** `CONST` (`fit_const` with `alpha = 0.5` on `10` `train` tasks for `TEST10`, `24` tasks for `LOTO25`), `STRONG_SIMPLE` (`length_ratio_capped:ce_map` fit on `train` tasks only), and `levenshtein_cemap` (`edit_similarity_levenshtein:ce_map`).
   - **Cached frontier comparison configurations (`CACHED:`, non-confirmatory):** `CACHED:h4_codex_astra` (`11-26`), `CACHED:h4_codex_astra_rerun_1202` (`12-02`), `CACHED:h4_agy_opus` (`11-26`), `CACHED:h4_agy_argon` (`11-26`), and `CACHED:ens_frontier_nested`.
   - **Non-frontier `EXTRA ARMS` (`EXTRA:`, never headline, no Llama 4):** `EXTRA:ref_gpt41_cemap` (`Exp 71A` GPT-4.1 reference), `EXTRA:api_verbal_gpt_5_4` (`Exp 77`), `EXTRA:Qwen3-32B__PH4_F1` (`Exp 84`), and `EXTRA:Kimi_K3__PH4_F1` (`Exp 84`).

---

## 6. Hypotheses, Falsifiers, Resampling, and Literal Numeric Decision Rules

- **Resampling & seeds:** Task-cluster percentile bootstrap with **`B = 10,000` draws**, **`seed = 89`** (`numpy.random.default_rng(89)`), resampling whole tasks with replacement (`10` tasks on `TEST10`, `25` tasks on `LOTO25` and `LOTO25_old`). Permutation controls use **`P = 2,000` draws**, **`seed = 89`**.
- **Pre-registered noninferiority margin $\Delta_{\text{NI}}$ (from the ceiling's own bootstrap SD):**
  For any evaluation frame and ceiling, let $\mathrm{SD}_{\text{boot}}(\mathrm{RPS}_{\text{ceil}})$ be the standard deviation across the `B = 10,000` (`seed = 89`) task-bootstrap draws of $\overline{\mathrm{RPS}}_{\text{ceil}}$. Fix:
  $$\Delta_{\text{NI}} := 0.50 \times \mathrm{SD}_{\text{boot}}(\mathrm{RPS}_{\text{ceil}}).$$
  From `Experiment 73`'s published `N=316` intervals, for primary ceiling `CEIL_exp73_emp` this equals **`~ +0.0068` RPS on `TEST10`** and **`~ +0.0053` RPS on `LOTO25`** (exact float computed deterministically from the `B = 10,000, seed = 89` ceiling draws prior to comparison).

### 6.1 Primary Hypothesis `H1` & Falsifier `F1` (Frontier Ensemble Within Human-Rater Error)
Let $d_t = \mathrm{RPS}(\text{ENS\_frontier\_nested})_t - \mathrm{RPS}(\text{CEIL\_exp73\_emp})_t$ on `Pool_native_all316`, with 95% task-bootstrap interval $[L_{95}(d), U_{95}(d)]$:
- **`H1` (`SUPPORTED`):** $U_{95}(d) < \Delta_{\text{NI}}$ holds on **BOTH** `TEST10` (`10` sealed test tasks) **AND** `LOTO25` (`25`-task leave-one-task-out).
- **`F1` (`FIRES` when $U_{95}(d) \ge \Delta_{\text{NI}}$ on `TEST10` OR `LOTO25`):**
  - Literal `H1` verdict is **`REFUTED`** if $L_{95}(d) > 0$ on either `TEST10` or `LOTO25` (the 95% CI lies strictly above zero: the frontier ensemble is statistically worse than the human ceiling even at zero margin, stated plainly in line 1 of `results.md`).
  - Literal `H1` verdict is **`NOT SUPPORTED (INCONCLUSIVE — F1 UPPER BOUND EXCEEDS MARGIN)`** if $L_{95}(d) \le 0$ on both frames while $U_{95}(d) \ge \Delta_{\text{NI}}$ on at least one frame (`F1` fires under the preregistered upper-bound rule, and `results.md` states both that `F1` fired and whether `0` lies inside $[L_{95}, U_{95}]$).
- **Co-primary check (reported immediately beside `H1`):** Identical test against `CEIL_1rater_cemap` (same-target calibrated single human rater), `CEIL_split_half_emp`, and `CEIL_consensus_unbiased` ($\sigma^2_{\text{unbiased}}$).

### 6.2 Primary Hypothesis `H2` (Fraction of `CONST`-to-Ceiling Gap Closed)
Fix preregistered target fraction **$\gamma = 0.50$** (`50%` of the `CONST`-to-ceiling `RPS` gap closed). Define point Gap Closed:
$$G(\text{method}) := \frac{\overline{\mathrm{RPS}}_{\text{CONST}} - \overline{\mathrm{RPS}}_{\text{method}}}{\overline{\mathrm{RPS}}_{\text{CONST}} - \overline{\mathrm{RPS}}_{\text{ceil}}}$$
and the exact zero-division-free Fieller linear contrast on task $t$:
$$M_{0.50, t}(\text{method}) := \mathrm{RPS}_{\text{method}, t} - \bigl(0.50\,\mathrm{RPS}_{\text{CONST}, t} + 0.50\,\mathrm{RPS}_{\text{ceil}, t}\bigr).$$
- **`H2` (`SUPPORTED`):** On `Pool_native_all316`, $\overline{\mathrm{RPS}}_{\text{CONST}} > \overline{\mathrm{RPS}}_{\text{ceil}}$, $G(\text{ENS\_frontier\_nested}) \ge 0.50$, **AND** the 95% task-bootstrap upper bound $U_{95}(M_{0.50}) < 0$ on **BOTH** `TEST10` and `LOTO25`.
- **`H2` (`REFUTED`):** $L_{95}(\mathrm{RPS}_{\text{ens}} - \mathrm{RPS}_{\text{CONST}}) \ge 0$ on either frame; otherwise **`NOT SUPPORTED (INCONCLUSIVE)`**.
- Also report $G$ (with positive-denominator bootstrap 95% CI and `n_pos_denom / 10000`, plus $M_{0.50}$ 95% CI) **per rater pool** (`Pool_native_all316`, `Pool_native_attested231`, `Pool_native_T_core200`, `Pool_native_T_only247`, `Pool_old_expert195`) and **per individual judge**.

### 6.3 External Rater-Pool Falsifier `F2` (`Pool_old_expert195`, `75` Task-Disjoint Files)
Evaluate `FROZEN_native_ens` (zero-shot from `native_main`), `ENS_frontier_nested` (`LOTO25_old`), and `ENS_frontier_cemap` (`LOTO25_old`, testing whether rater-pool scale recalibration closes the gap) against `CEIL_exp73_emp` and `CEIL_1rater_cemap` on `Pool_old_expert195`. If `FROZEN_native_ens` violates $U_{95}(d) < \Delta_{\text{NI, old}}$ or fails `H2` on `old`, `F2` fires and `results.md` states plainly that reaching the human ceiling on `native_main` does **not** transfer zero-shot to a new task set and rater pool.

---

## 7. Required Controls, Remaining-Rater Sensitivity, Power Note, and Exact Scripts

1. **Controls (`P = 2,000`, `seed = 89`):**
   - **`CTRL_ceil_shuffle_global` & `CTRL_ceil_shuffle_within_task`:** Hold each item $i$'s held-out human forecast fixed and permute target item rating lists globally across all items and within each task across its candidate files; report null mean, 5th/95th percentiles, and lower-tail permutation $p = (1 + \#\{\text{null} \le \text{obs}\}) / (P + 1)$ for the human ceiling itself.
   - **`CTRL_ceil_permuted_rater_global` & `CTRL_ceil_permuted_rater_within_task`:** Pool individual integer ratings globally (and within each task) and redeal them preserving exact per-item rater counts $m_i$, recomputing `CEIL_exp73_emp` and `CEIL_1rater_cemap` on each redealt dataset to verify collapse toward `CONST` / task-marginal noise.
   - **`CTRL_noise_judge` (`NOISE:Dirichlet_seed89`):** Pre-seeded `Dirichlet(1,1,1,1,1,1)` random forecast per item (plus expectation over `1,000` draws).
   - **`CTRL_oracle_task_mean` (`ORACLE:per_task_loo_marginal`):** Leave-one-file-out within-task human rating marginal (`Laplace alpha = 0.5` and empirical).
2. **Sensitivity to Remaining Rater Count (`m_rem in {1, 2, 3, 4}` and `m_rem -> infinity`):**
   - Compute human ceilings and `(judge RPS - ceiling RPS)` (a) stratified by observed item rater count $m_i \in \{2, 3, 4, 5\}$ ($m_{\text{rem}} = 1, 2, 3, 4$), (b) under controlled within-item subsampling of $r_{\text{rem}} \in \{1, 2\}$ on fixed `m_i >= 3` items (`n=76`), $r_{\text{rem}} \in \{1, 2, 3\}$ on fixed `m_i >= 4` items (`n=34`), and $r_{\text{rem}} \in \{1, 2, 3, 4\}$ on fixed `m_i = 5` items (`n=6`), and (c) via the exact finite-$m_{\text{rem}}$ inflation formula $\frac{1}{m_{\text{rem}}}\sigma^2_{\text{unbiased}}$ relative to `CEIL_consensus_unbiased` ($m_{\text{rem}} \to \infty$), quantifying what share of any gap/shortfall is explained by finite rater depth.
3. **Power Note:**
   From `Exp 73` and `Exp 83` on `N=316`, `CEIL_exp73_emp` has $\mathrm{SD}_{\text{boot}} \approx 0.0105$ (`LOTO25`, $\Delta_{\text{NI}} \approx +0.0053$) and $\approx 0.0136$ (`TEST10`, $\Delta_{\text{NI}} \approx +0.0068$). For a paired difference $d = \mathrm{RPS}_{\text{ens}} - \mathrm{RPS}_{\text{ceil}}$ with `SE_diff ≈ 0.007–0.010` on `LOTO25` (`K=25`) and `SE_diff ≈ 0.009–0.013` on `TEST10` (`K=10`), `80%` power for $U_{95}(d) < \Delta_{\text{NI}}$ requires true $\mathbb{E}[d] \lesssim \Delta_{\text{NI}} - 2.80\,\mathrm{SE}_{\text{diff}}$, i.e., `E[d] <= -0.014` to `-0.022` on `LOTO25` (achievable if `ENS_RPS ≈ 0.036` vs `CEIL_exp73_emp = 0.0524`) and `E[d] <= -0.018` to `-0.029` on `TEST10` (which is **not** achievable against `CEIL_exp73_emp = 0.0258` since `RPS >= 0`, meaning `TEST10` has modest power ~`25–55%` when true `E[d] ≈ -0.003` to `0.000`!). Thus `TEST10` is genuinely strict and could yield `NOT SUPPORTED (INCONCLUSIVE)` due to `K=10` task sampling variance even if point `ENS_RPS <= CEIL_RPS`. For `H2` ($\gamma = 0.50$, midpoint `RPS ≈ 0.0632` on `LOTO25` and `0.0408` on `TEST10`), `80%` power requires `ENS_RPS <= 0.043` (`LOTO25`) and `<= 0.024` (`TEST10`).
4. **Exact Scripts to Run (`experiments/89_frontier_judges_vs_human_ceiling_start_03Dec2026/scripts/`):**
   - `scripts/build_requests89.py` — deterministically builds `175`-item `H4` request bundle in external scratch cache and verifies `SHA-256 = 542bd9c42f45b3251d9a78e7732d55d33c4eec08c0221f87e9f620fa0b69ae77`.
   - `scripts/run_frontier89.py` — runs parallel resumable fresh CLI inference (`fresh_gpt6_astra`, `fresh_claude_opus55`, `fresh_gemini4_carbon`), writes de-identified forecast JSONLs (`forecasts/*.jsonl`), and freezes `results/FROZEN_FORECASTS_MANIFEST.json` (`SHA-256` per file) **before** scoring.
   - `scripts/score89.py` — verifies all input and forecast `SHA-256` pins, runs `Gate G0`, computes all human ceilings, nested ensembles, `H1`/`F1`/`H2`/`F2` verdicts, controls, rater-depth sensitivities, and matplotlib figures (`ax.grid(True)` on every axis).
   - `scripts/render_results89.py` & `scripts/verify89.py` — renders `results.md` + LaTeX derivation PDF (`derivation/exp89_human_ceiling_derivation.tex/.pdf`), reruns `score89.py` from scratch into a clean temp directory to confirm exact reproduction, checks every number in `results.md` against `results/summary89.json`, and scans all tracked files for zero secret or rater-name leaks.
   - `tests/test_exp89.py` — unit tests for proper-score identities, LORO target equivalence, unbiased floor algebra, Fieller contrast equivalence, and leak-free nested simplex fitting.
