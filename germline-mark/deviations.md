# GermlineMark — deviations log

**Rule (set 2026-12-08, before any main analysis):**
- Feasibility-week (12/8–12/14) pilot hit rates — including the chr22 UXM vertical slice — **inform the go/no-go gates only (G0–G5), never the endpoint definitions or thresholds** (P1/P2 definitions, AF > 1%, AC ≥ 20, 20% dynamic range, |z| ≥ 2, matching factors).
- **Frozen design = proposal v5 (`proposals/2026-12-08_methylation_germline_confounding_proposal_v5.md`, including its 2026-12-08 second revision), to be tagged `prereg-2026-12-15`** (tag not yet created — to be created by the maintainer right after v5 is committed). Frozen: endpoint definitions (P1/P2 per assay line, polarity-aware P2, MethylScan capture-layer R-loss rate), frequency rule A12, UXM fragment classification A13 (k = 4, U < 0.251 i.e. ≤ 25 % methylated, M ≥ 75 %; sensitivity k ± 1; UXM_deconv `4a8740c`, wgbs_tools `6f24bed`), CancerLocator → bisulfite line (A14), matching factors, gate structure.
- On 12/15 only the **gate numbers** may be written down (add a row with Section = "Gate table", "Seen any main-analysis results" = n). Gate rows must not touch endpoint definitions or thresholds.
- Anything else that changes after the tag is a deviation: add the row **before** the affected analysis is run.
- Every later change to the frozen design gets a row below **before** the affected analysis is (re)run.

| # | Date | Section changed | What changed | Why | Seen any main-analysis results before the change? (y/n) | Effect on endpoints |
|---|---|---|---|---|---|---|
| 0 | 2026-12-08 | A1b, A13, A14, Changes §9 | Pre-freeze revision (not a deviation): MethylScan MSRE class → capture-layer R; UXM thresholds set to documented default (k=4, 25/75), ±1 sensitivity; CancerLocator assigned to bisulfite line | User conditions of 2026-12-08; written before any main-analysis output | n (only the chr22 P1 pilot existed; it uses no U/M classification) | None on endpoint values; fixes definitions before the freeze |
| — | — | — | (no deviations since freeze) | — | — | — |
