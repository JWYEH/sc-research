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

## 2026-11-13 PM (America/Los_Angeles) — Analysis step 3: matched negatives (eval set v2)

**Done.**
- Downloaded `lbf_variable.parquet` for 8 representative IBDverse datasets to `data/lbf/` (6.7 GB total; files are 0.3–1.6 GB, larger than the 318 MB estimate; two needed resumed downloads). Classical monocyte QTD000773, Colon goblet MUC2int SPDEFhi QTD000786, Colonocyte RBFOX1 QTD000796, Colonocyte stem LGR5lo QTD000797, Enterocyte progenitor crypt OLFM4lo QTD000800, CD8 TRM TRGC2 QTD000826, Macrophage CD163hi QTD000828, Plasma B CD38int QTD000836.
- `scripts/06_matched_negatives.py`: recompute PIP from SuSiE lbfs (PIP>0.9 counts per dataset match the credible-set files, sanity check OK). Negatives = SNVs for the same gene, PIP<0.01 in all 8 datasets, never a positive anywhere, 1–50 kb from the positive, closest distance bin, 1:2.
- Output `results/eval_set_v2.tsv.gz`, `results/eval_set_v2_summary.tsv`, `figures/06_eval_set_v2.png`: **1,887 SNV positives, 3,751 negatives**; 1,884/1,887 positives have matched negatives; median negative distance 3.0 kb.

**Caveat.** Negatives are matched on distance to the positive, not on distance to the TSS; same-gene, nearby negatives are a hard, LD-adjacent control (good for testing fine-scale resolution). Add a TSS-distance matched set later if reviewers need it.

**Next.** AG2 pilot: score ~100 positive + ~200 matched-negative SNVs in 2 datasets (Colonocyte RBFOX1 -> rectum colonocyte; Classical monocyte -> ileum monocyte), under the matched condition and one mismatched condition; time the calls, then compute AUROC / AUPRC and sign concordance with the eQTL beta.

## 2026-11-13 evening (America/Los_Angeles) — Analysis step 4: AG2 pilot

**Done.**
- `scripts/07_ag2_pilot.py` (installed scikit-learn in `.venv`): 50 positives + up to 2 matched negatives each, in Colonocyte RBFOX1 (QTD000796) and Classical monocyte (QTD000773); `SC_GENE_EXPRESSION` scorer, target-gene score = mean over the condition's tracks, ranked by |score|. Each variant scored under the matched condition and one mismatched condition (rectum colonocyte <-> ileum monocyte).
- 596 calls in ~10 min (~1.0 s/call incl. overhead). 68 scores missing because the target gene was not in AG2's returned gene set; dropped (pairs kept: 46/92 colonocyte, 42/84 monocyte).
- Outputs: `results/ag2_pilot_scores.tsv.gz`, `results/ag2_pilot_summary.tsv`, `results/ag2_pilot.log`.
- Results (base rate 0.33): Colonocyte RBFOX1 matched AUROC 0.763 / AUPRC 0.753 vs mismatched 0.638 / 0.542. Classical monocyte matched 0.654 / 0.603 vs mismatched 0.560 / 0.492. Matched condition beats mismatched in both. Small n, no CIs yet.

**Not done.** Sign concordance with eQTL beta (beta not carried in eval set v2; needs to be pulled from the SuSiE/lbf files).

**Next.** Bootstrap CIs; add beta and sign concordance; scale to all 8 datasets (~11k calls, roughly 3 h at this rate); check why the missing target genes are absent.

## 2026-11-14 AM (America/Los_Angeles) — Analysis step 5: pilot bootstrap CIs (no new AG2 calls)

**Done.**
- `scripts/08_pilot_bootstrap_ci.py`: locus-cluster bootstrap (resample positive loci with their matched negatives, B=2000) on `results/ag2_pilot_scores.tsv.gz`; paired delta AUROC (matched - mismatched) on the same resampled loci; within-locus accuracy (fraction of pos/neg pairs where the positive's |score| is higher).
- Outputs: `results/ag2_pilot_ci.tsv`, `figures/08_ag2_pilot_ci.png`.
- Colonocyte RBFOX1: matched AUROC 0.763 [0.669–0.846] vs mismatched 0.638 [0.552–0.720]; delta 0.124 [0.033–0.211], one-sided bootstrap p=0.005; within-locus acc 0.79 vs 0.70.
- Classical monocyte: matched 0.654 [0.546–0.761] vs mismatched 0.560 [0.459–0.664]; delta 0.092 [-0.024–0.207], p=0.06; within-locus acc 0.67 vs 0.60.

**Interpretation.** The cell-type-specificity signal is significant in colonocytes, but at n≈45 loci it only trends in monocytes. Scaling up is justified.

**Next.** Pull eQTL beta for sign concordance; scale to all 8 datasets (~11k calls, ~3 h; run in background); look into the missing target genes (~11% of calls).

## 2026-11-14 PM (America/Los_Angeles) — Interaction-estimand feasibility (no AG2 calls)

**Done.** The estimand was redefined: for the same variants, delta = AG2 score under the stimulated-cell condition minus the score under the resting condition of the same lineage. Test whether delta is larger for stim-specific eQTLs than for shared eQTLs. Resting controls are same-lineage unstimulated cells, not a mismatched cell type. Both conditions must use `cell_conditioning` with raw UMI counts (AG2 blood T-cell reference conditions have no in-vitro-stimulated state). Definitions use eQTL Catalogue paired datasets, not Soskic's 2,265 dynamic genes. Script `scripts/09_interaction_feasibility.py`; plot `figures/09_interaction_feasibility.png`; tables under `results/09_*`.

**Catalogue pairs (r8 metadata).** QTS000050 (Cytoimmgen_reannotated, 106-donor naive vs anti-CD3/CD28) has 15 gene-expression datasets. Same-cell-type pairs: Regulatory T cells (UNS_16h QTD000907 n=96 vs STIM 16h/40h/5d), CD4+ TCM / Tcm-Naive helper (UNS_16h QTD000914 n=106 vs STIM 16h/40h/5d), CD4+ TEM / Tem-Effector helper (UNS_16h QTD000916 n=93 vs STIM 16h QTD000915, which is an empty SuSiE file). Unpaired: Cycling T cells (STIM 40h/5d) and T agonist (STIM 16h/40h/5d; tissue_label is regulatory T cell but there is no same sample_group unstim; not force-paired with Treg UNS). QTS000046 (Randolph_2021_reannotated) has 22 datasets and 9 same-cell-type NI vs influenza-6h pairs (NK, memory B, naive B, Treg, CD8 TCM, CD4 TCM, CD4 TEM, Tem/Temra cytotoxic, CD8 TEM). Unpaired: alveolar macrophages NI, classical monocytes NI, intermediate macrophages flu, MAIT NI.

**SuSiE counts (SNV, PIP from CS for stim; unstim PIP recomputed from lbf as in script 06).** A stim-specific positive is PIP>0.9 in stim, PIP<0.01 in the paired unstim file, and the gene tested in both. Shared is PIP>0.9 in both. TenK10K filter: public `susie_summary.zip` from Zenodo [18221260](https://zenodo.org/records/18221260) (28 cell-type CS files; 1,022,946 unique CS variants; 11,546 with PIP>0.9). Variant IDs harmonized from `chr1_pos_ref_alt` (Catalogue) and `1:pos:ref:alt` (TenK10K). GTEx / AG2-eval overlap was not applied (feasible later via Catalogue QTS000015; no separate public AG2 evaluation variant list was found).

Unique SNV–gene loci (genes in parentheses):

| Cohort | Stim-specific | Shared | After TenK10K PIP>0.9, stim-specific | After TenK10K, shared |
|---|---:|---:|---:|---:|
| Cytoimmgen (QTS000050) | 19 (19) | 9 (9) | 16 (16) | 3 (3) |
| Randolph (QTS000046) | 19 (14) | 33 (33) | 18 (14) | 20 (20) |
| Combined unique | 38 (31) | 42 (40) | 34 (30) | 23 (23) |

Best-powered pairs: Cytoimmgen CD4 TCM 16h (10 stim-specific, 9 shared before the filter; 9 and 3 after) and Randolph CD4 TCM (10 and 33; 10 and 20 after). Treg in Cytoimmgen is almost unusable: the unstim lbf tests only **10 genes**, so 333/401 stim PIP>0.9 SNVs in the three Treg timepoints are dropped as untested in resting cells. Cytoimmgen TEM stim is empty. Unpaired Cycling + T agonist still have 121+91+139+154 PIP>0.9 SNVs that cannot enter the estimand without a same-cell-type unstim PIP.

**Cytoimmgen counts (public; EGA not required).** “Almost raw data” on the Trynka lab site, not downloaded this run except the two small metadata files. MTX: https://trynkalab.cog.sanger.ac.uk/3obj/phase2_data_qced_cells_cellCycleScored.mtx.gz — HEAD 200, 5,211,165,392 bytes (5.21 GB gzip). Cell metadata: `..._cellMetadata.csv.gz` (60 MB; 713,403 cells, 106 donors). Gene metadata: `..._geneMetadata.csv.gz` (1.2 MB; 23,537 genes, Ensembl IDs in `gene_ids`). `total_counts` / `n_counts` are integer UMIs (stored as float). Do not use the `*_HVGs_processed.h5ad` files or per-cell-type averages. Both resting and stimulated cells must be sampled from this same matrix (≤256 cells per state), so both sides use `cell_conditioning`. Cell table labels are only `CD4_Naive` / `CD4_Memory` × `Cell_state` (stim/uns) × `Time_point` (16h, 40h, 5d). All uns cells are at 16h (culture without beads). Counts:

| Cell_type | Cell_state | Time_point | n_cells | n_donors | median UMIs |
|---|---|---|---:|---:|---:|
| CD4_Memory | stim | 16h | 88,439 | 101 | 5,547 |
| CD4_Memory | stim | 40h | 82,868 | 94 | 14,037 |
| CD4_Memory | stim | 5d | 86,745 | 93 | 9,639 |
| CD4_Memory | uns | 16h | 90,746 | 106 | 2,484 |
| CD4_Naive | stim | 16h | 91,987 | 105 | 6,132 |
| CD4_Naive | stim | 40h | 89,665 | 94 | 18,448 |
| CD4_Naive | stim | 5d | 87,045 | 88 | 10,205 |
| CD4_Naive | uns | 16h | 95,908 | 105 | 2,336 |

**Randolph GEO GSE162632 (replication).** Raw UMI 10x MTX are public: `GSE162632_RAW.tar` is 789 MB (827,238,400 bytes) with 30 captures (B1–B15 × c1/c2), each barcodes + features + matrix.mtx. Not downloaded. Captures are multiplexed mock+IAV; GEO/HCA do not include souporcell donor/condition calls or cell-type labels (HCA project c211fd49-d980-4ba1-8c6a-c24254a3cb52 has the same 30 mtx + 60 tsv + one 100 KB ingest xlsx). Cell_conditioning on Randolph therefore needs author annotations or a re-demux/re-cluster, unlike Cytoimmgen.

**Recommendation.** No-go for a year-end short paper under this strict Catalogue-paired definition: Cytoimmgen does **not** yield several hundred stim-specific loci (only 19 unique, 16 after the TenK10K PIP>0.9 filter). Randolph is also tens, as expected (19 unique stim-specific, 18 after the filter), and is not analysis-ready for cell_conditioning. The interaction estimand is the right question; the sample size is not. Minimum viable design if we still score anything: a Cytoimmgen-first API pilot using the public MTX, sampling ≤256 uns and stim cells of the matching broad lineage (Naive vs Memory; Catalogue Treg/TCM/TEM do not exist as labels in the public cell table), scoring the 16 remaining stim-specific and 3 shared Cytoimmgen loci (optionally pooling Randolph’s 18+20 if labels can be obtained). That is a methods check, not a paper-sized interaction test.

