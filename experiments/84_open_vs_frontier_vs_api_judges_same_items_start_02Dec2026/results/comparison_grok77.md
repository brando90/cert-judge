## 12-02-2026 — Comparison with Grok Bot’s Exp 77

Date: 12-02-2026. As of 23:07 PST. First read after E84 results.md had been generated. At fetched main commit `30fe0b6`, Exp 77 has a PREREG.md but no results.md, so agreement of verdicts and numerical differences cannot yet be evaluated. E84’s verdicts remain unchanged.

The designs differ: Exp 77 includes 75 old files as well as these 100 native files, uses a 0.05 probability-sum tolerance and 2,000 bootstrap draws, and compares different API/open-weight arms. E84 uses a 0.02 strict tolerance, 10,000 draws, validation-selected Qwen3-32B versus cached Opus, and a +0.003 noninferiority margin. Its separately labeled normalization sensitivity can help inspect parser effects. Exp 77’s proposed native-format hypothesis concerns API models; E84 H2 concerns a local model, so opposite directions would not alone be a direct contradiction.
