# Work log

## 2026-11-11 (America/Los_Angeles) — Day 1 literature

**Done.** First reading report. Created this project folder (`README.md`, `log.md`, `topics.md`).

**Seed sources (read today):**

- DeepMind blog, 11 Nov 2026: [AlphaGenome 2: Deciphering how cells read DNA to better understand disease](https://deepmind.google/blog/alphagenome-2-deciphering-how-cells-read-dna-to-better-understand-disease/)
  - Conditional DNA model for variant effects in specific human cell types/states.
  - Trained on bulk + single-cell data, including over 107 million cell profiles, more than 100 million across 68 tissues.
  - Cell encoder: condition on a user’s own scRNA-seq (even a few dozen cells) without retraining; also supports cross-modality imputation (e.g. gene activity → chromatin accessibility) and DNA methylation.
  - On TenK10K (28 primary immune cell types): identified nearly twice as many causal variants (30% vs 16%) and directional gene effects (43% vs 23%) as the original AlphaGenome fine-tuned on single-cell data and other specialized tools.
  - Computationally reproduced the IBD ETS2 enhancer variant in gut macrophages; COVID-19 vaccine example: a severe-COVID-linked variant had a stronger effect in activated T cells.
  - Precomputed scores for trait-associated variants across hundreds of cell/tissue conditions. Available via AlphaGenome API for non-commercial research; research use only, not for clinical/diagnostic use.
  - Nature news (11 Nov 2026) mentions a preprint on DeepMind’s site; the official paper URL was not confirmed in today’s pass: https://www.nature.com/articles/d41586-026-03673-0

- Curean, Brown, Mahale, Berindan-Neagoe, Seal, Szalay, Veres, Bender. [Single-cell foundation models in perturbation prediction: progress, pitfalls and moving forward](https://pubs.rsc.org/dd/article/doi/10.1039/d6dd00209a/1378779/Single-cell-foundation-models-in-perturbation). *Digital Discovery*, first published 9 Nov 2026. DOI: 10.1039/d6dd00209a. Received 20 Apr 2026; accepted 15 Oct 2026.
  - Original scFM papers often claim SOTA (sometimes with wet-lab validation); later systematic benchmarks frequently contradict this when baselines, datasets, and metrics are broadened.
  - Pretraining alignment to perturbation data matters at least as much as corpus size or parameter count. Models that included Tahoe-100M-style perturbation screens (e.g. State-Embedding, Tahoe-X1, GeneJepa) were reported to fare better than scFMs pretrained only on observational atlases.
  - Three adaptation routes: in silico perturbation, feature extraction into a downstream model, and end-to-end/adapter training. Downstream model choice can change scores substantially.
  - Evaluation is biased toward Norman / Replogle / Adamson (often large effects, mostly cancer cell lines, especially K562). Metrics are inconsistent across papers.

**Related 2025–2026 papers (verified; real links only):**

- Ahlmann-Eltze, Huber, Anders. [Deep-learning-based gene perturbation effect prediction does not yet outperform simple linear baselines](https://www.nature.com/articles/s41592-025-02772-6). *Nature Methods*, 4 Aug 2025.
  - Five foundation models plus GEARS/CPA vs simple baselines on Norman (double) and Adamson/Replogle (unseen single) data.
  - None consistently beat the mean or a simple linear model. For double perturbations, all deep models had higher error than an additive baseline; none beat a “no change” baseline at calling genetic interactions; models rarely got synergistic interactions right.
  - A linear model with perturbation embeddings pretrained on Replogle data was the approach that consistently outperformed the others. Atlas-style pretraining helped little vs training-data embeddings.

- Wenteler et al. [PertEval-scFM: Benchmarking Single-Cell Foundation Models for Perturbation Effect Prediction](https://proceedings.mlr.press/v267/wenteler25a.html). ICML 2025, PMLR 267:66633–66677. Code: https://github.com/aaronwtr/PertEval
  - Zero-shot scFM embeddings give limited gains over simple baselines, especially under distribution shift.

- Li, You, Fu, et al. [A systematic comparison of single-cell perturbation response prediction models](https://www.science.org/doi/10.1126/sciadv.aed3414). *Science Advances*, 2026. bioRxiv: https://www.biorxiv.org/content/10.1101/2024.12.23.630036v3
  - 13 methods, 25 datasets (including primary immune-cell drug-response resources), 24 metrics, three tasks: unseen single-gene perturbations, combinatorial interactions, cross-cell-type transfer.
  - Performance depends strongly on effect size and which metric is used. Fine-tuned foundation models often compress variance and underestimate synergy. PerturbNet recovered DE signatures better on tasks 1–2; no method consistently transferred across cell types.

**Decisions.** None locked. Code location still pending (see README). Topic candidates in `topics.md` are preliminary.

**Tomorrow (2026-11-12).** Close-read Ahlmann-Eltze methods/splits and Li et al. dataset/task list. Check AlphaGenome 2 API access and whether a preprint PDF is public. Look up TenK10K data access. No new large-model training.

## 2026-11-12 (America/Los_Angeles) — Day 2: feasibility check for topic A

**Done.** Checked AlphaGenome 2 (AG2) API access, preprint status, and TenK10K data access. Close-reading of Ahlmann-Eltze / Li et al. deferred (token budget).

**Findings (sources verified today):**

- API: [alphagenome GitHub](https://github.com/google-deepmind/alphagenome), [AG2 API docs](https://google-deepmind-alphagenome.readthedocs-hosted.com/api/models_v2.html), [Getting started](https://google-deepmind-alphagenome.readthedocs-hosted.com/getting_started.html)
  - `pip install alphagenome`; free API key for non-commercial use. Live predictions suit small-scale analyses; precomputed **AlphaGenome Atlas** lookups (9 billion variants, AVI score) allow higher query rates.
  - One condition per call: a reference condition (e.g. `UBERON:0000178_CL:0001054`) or `cell_conditioning` with up to 256 cells (raw integer UMI AnnData, Ensembl IDs). `encode_cells()` gives cell embeddings without running the sequence model; docs warn the encoder does not correct batch effects.
  - Terms: outputs are non-commercial only and **must not be used to train other ML models**; not for clinical decisions.
- Preprint: no AG2 preprint PDF found in today's search; only blog + secondary coverage of the TenK10K numbers (self-reported). Recheck later.
- TenK10K: [data page](https://browser.tenk10k.org/data). Summary stats free (sc-eQTL CC BY 4.0 on [Zenodo](https://zenodo.org/records/17474113); caQTL on Hugging Face; tandem-repeat eQTL CC BY-NC-ND). Individual-level scRNA/WGS are EGA managed access ([EGAS50000001653](https://ega-archive.org/studies/EGAS50000001653)).
  - SuSiE credible sets (`susie_summary.zip`) and coloc with 60 traits are downloadable. Full 1 Mb stats are ~130 GB, avoid.

**Key implication.** TenK10K is DeepMind's own headline benchmark (6,346 causal sc-eQTLs, 28 immune cell types), so re-running it is not independent. A credible independent check of AG2 needs a sc-eQTL / disease set outside its reported evaluation, and a cheap design: score fine-mapped variants via Atlas lookups + a few hundred live calls.

| Item | Status | Cost |
|---|---|---|
| AG2 API key | Free, non-commercial; user must request key | 0 |
| Atlas precomputed scores | Available, higher rate | low |
| Live AG2 + cell conditioning (≤256 cells) | Available, small-scale only | low–medium |
| TenK10K SuSiE + coloc | Public, CC BY 4.0 | small download |
| TenK10K single-cell counts | EGA managed access | slow (DAC) |
| AG2 preprint | Not found yet | — |

**Next (2026-11-13).** Identify 1–2 public sc-eQTL or disease scRNA-seq resources not used in the AG2 announcement (check eQTL Catalogue single-cell studies), then draft the 2–3 topic proposal for the user to pick.

## 2026-11-12 PM (America/Los_Angeles) — Analysis step 1: pick independent sc-eQTL set

**Done.** Listed all single-cell eQTL studies in eQTL Catalogue r8 metadata (`data/ec_meta_r8.tsv`). Chose **IBDverse** (eQTL Catalogue QTS000045, PMID 42236949; 72 gut immune + epithelial cell-type datasets, N 45–359 donors) as the primary independent benchmark: gut tissue, IBD-relevant, non-blood, and not TenK10K. OneK1K excluded (overlaps the TenK10K cohort). Natri_2024 (lung, QTS000051) is the planned replication set, but its SuSiE files are not on the FTP yet (r8_beta has IBDverse, not Natri).
- Downloaded 72 SuSiE `credible_sets.parquet` files (175 MB) from https://ftp.ebi.ac.uk/pub/databases/spot/eQTL/r8_beta/susie/QTS000045/
- Script `scripts/01_ibdverse_finemap_summary.py` -> `results/ibdverse_finemap_summary.tsv`, `results/ibdverse_pip90_variants.tsv.gz`, `figures/01_ibdverse_finemap_summary.png`
- Result: 9,589 PIP>0.9 variant–gene rows; 4,760 unique variant–gene pairs (4,502 variants); 3,639 pairs appear in only one dataset (candidate cell-type-specific positives). Top: Colonocyte RBFOX1 772, Colonocyte CEACAM7lo 677, Enterocyte progenitor crypt OLFM4lo 583. Blood-like monocyte datasets (N≈93–95) show unusually high counts relative to N; check before use.
- ALPHAGENOME_API_KEY is now set in the environment (not yet tested).

**Next.** Build matched negatives (low-PIP variants in same credible regions / distance-matched), map IBDverse cell types to AG2 reference conditions (CL/UBERON terms), and test the API key with one Atlas lookup.

## 2026-11-13 AM (America/Los_Angeles) — Analysis step 2: AG2 API live, condition mapping, eval set v1

**Done.**
- Installed `alphagenome` 2.0.0 in `.venv` (uv). API key works: `scripts/02_ag2_smoketest.py` scored chr3_32245299_G_A (CMTM8, PIP 1.0) with the `SC_GENE_EXPRESSION` scorer under `UBERON:0000178_CL:0001054` (24 genes x 7 tracks returned). Every call needs a `condition` or `cell_conditioning`.
- `scripts/03_ag2_conditions.py`: pulled AG2 observed sc gene-expression metadata -> `data/ag2_sc_gene_expression_tracks.tsv`, `results/ag2_sc_conditions.tsv` (1,300+ tissue x cell-type conditions; many gut ones: ileum 66, colon 48, sigmoid 18, ascending 15, rectum 9 ...).
- `scripts/04_map_conditions.py` -> `results/ibdverse_to_ag2_conditions.tsv`: 71/72 IBDverse datasets mapped (33 exact CL name, 38 to a parent/closest CL term); 33 unique AG2 conditions; Paneth cells have no AG2 condition. Note: many fine IBDverse subtypes collapse onto one AG2 condition (e.g. 4 macrophage states -> ileum macrophage), which limits "fine cell-state specificity" tests.
- `scripts/05_build_eval_set.py` -> `results/eval_set_v1.tsv.gz`, `figures/05_eval_set_v1.png`: 6,319 positive rows (3,107 SNVs, 2,388 genes, 65 datasets) but only 805 negatives. Reason: PIP>0.9 credible sets are tiny, so low-PIP same-gene negatives mostly come from other credible sets (median 47 kb away). Not good enough.

**Fix for next run.** eQTL Catalogue also ships `*.lbf_variable.parquet` per dataset with every cis variant (~318 MB each; 23 GB for all 72, too much). Download ~8 representative datasets (top colonocyte, enterocyte, goblet, stem, T, B/plasma, macrophage, monocyte), take negatives = PIP<0.01 in all, distance-matched to positives (±10 kb bins), 1:1 or 1:2. Then pilot-score ~100 pairs with AG2 (matched condition vs mismatched condition) to estimate call time before scaling.
