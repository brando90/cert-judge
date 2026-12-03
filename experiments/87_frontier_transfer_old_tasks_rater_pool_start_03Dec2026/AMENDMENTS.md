# 12-03-2026 — E87 implementation clarifications
As of 2026-12-03T08:09:38.966481-08:00

No hypothesis, selection rule or threshold changed. The preregistration header mistakenly said 08:10; Git records its authorship at 07:59:49 PST and push preceded all E87 outcome computation. The actual start was observed at 07:55; deadline remains 14:55.

Historical reference recovery uses veribench commit 7d44faa22a, whose six recovered references match the frozen TTJ E28 hashes. The initially attempted be287d9 versions did not match and were rejected. First batch loaded 157 matched requests while recovery proceeded; remaining 18 are added by the same resumable driver without changing any earlier request. Every eligible model must still complete all 175.

Native per-rater data in TTJ E09 contains 251 ratings, not the frozen 316. Full N316 pool comparisons use E72 histograms. Identity-aware strictness and balanced-rater reliability are labelled the verified 251 subset; no assignment is invented for 65 missing records. Old p1/p2/p3 records from cert-judge archive44 reproduce all 195 old ratings exactly. No verified cross-pool identity crosswalk exists in these inputs.

The requested pool-standardised T1 is implemented by train-only moment calibration back onto the original rating support, as preregistered, avoiding incomparable score scales. Target-pool adaptation uses target TRAIN/other-task labels and is explicitly not source-only transfer.

## Transport recovery, 2026-12-03T08:11:49.799355-08:00
Before any judge-outcome scoring: Carbon returned empty stdout with exit 3 repeatedly under its 180-second native print timeout. Increase native timeout to 550 seconds within the preregistered 600-second subprocess bound; permit at most one additional completed attempt (three total) per failed Carbon item. Interrupted in-flight calls have unavailable token receipts and are counted separately. Stop Opus on explicit included-plan limit. Add immediate per-attempt checkpointing and a provider-limit circuit breaker. No forecast or selection outcome motivated these changes.

## Gateway recovery, 2026-12-03T08:12:54.969289-08:00
Before judge-outcome scoring, Stanford model/info provides Opus 5.5 input/output prices $2/$5 per million tokens, Sol $1/$5, Fable $5/$25. Probe these existing gateway models with max_tokens=1; then recover missing Opus forecasts at high effort, max_tokens4096, at most two gateway attempts per item beyond subscription attempts. The same model/prompt/seed cache retains successful subscription forecasts; report mixed harness explicitly. Conservative byte-count reservations plus output allowance and 10% margin enforce an aggregate $25 cap, including failed requests at their full reservation. Full one-pass 175-Opus request upper bound is approximately $17 (six MB input plus bounded output), actual token billing likely lower; exact reservation computed per request. No Vals Claude, overflow or purchased credits. Gateway driver is scripts/gateway87.py --probe, then --model claude-opus-5-5.
