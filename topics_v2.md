# Topic reset after reading the AlphaGenome 2 paper

Date: 2026-11-14 (America/Los_Angeles). The current IBDverse evaluation is **not** an independent AG2 benchmark. This note records what the 78-page paper actually evaluates, what is therefore not independent, and three replacement topic candidates that must each pass: (1) public data, (2) doable on our box with the non-commercial AG2 API in about 4–6 weeks of lean work, (3) not already done properly, including not in the AG2 paper, and publishable.

Paper file: `papers/alphagenome-2.pdf` (also `papers/alphagenome-2.txt`). Source: https://storage.googleapis.com/deepmind-media/DeepMind.com/Blog/alphagenome-2-deciphering-how-cells-read-dna-to-better-understand-disease/alphagenome-2.pdf (78 pages; pdfTeX date 10 Nov 2026). Page numbers below are the printed PDF pages.

---

## 1. Verification of the IBDverse claims

All of the user’s claims are confirmed in the text. One methodological detail is slightly broader than stated.

| Claim | Verdict | Where |
|---|---|---|
| IBDverse is the third eQTL benchmark, alongside GTEx and TenK10K | Confirmed | p. 35: “an eQTL benchmark suite from three resources: (1) bulk tissue eQTLs from GTEx v11, (2) single-cell immune eQTLs from the TenK10K study, and (3) single-cell intestinal eQTLs from IBDverse.” Also p. 4. |
| Data are eQTL Catalogue r8, study QTS000045 | Confirmed | p. 35–36: “as processed by the eQTL Catalogue (release r8; study QTS000045).” |
| Started from 72 cell types in terminal ileum, rectum, and peripheral blood; dropped types whose donor-majority site was blood; kept intestine | Confirmed | p. 35–36. After also dropping cell types with fewer than 10 PIP>0.9 variants, they retained **47 intestinal cell types** (34 ileum: 15 epithelial + 19 immune; 13 rectal epithelial). |
| All three tasks were run: causality, direction, effect size | Confirmed | p. 35 (task list); p. 36 (IBDverse *n* = 3,524 positives for all three tasks). The main figure shows IBDverse **sign** only (Fig. 2e, right). Causality and coefficient for IBDverse are in Supplementary Fig. 5 (p. 63–64). |
| Direction: recall at 90% sign accuracy rose from 31% to 45%; AUC 0.86 vs 0.81 | Confirmed, vs AG1-sc | p. 4: “from 31% to 45% for IBDverse sc-eQTL sign (overall AUC 0.86 vs. 0.81; Fig. 2e).” Fig. 2e legend (p. 5) gives *n* = 3,524 causal sc-eQTLs, 47 cell types, 48.5% positive. |
| Results are genome-wide, not on held-out test chromosomes, because high-confidence variants were fewer | Confirmed | p. 20 and p. 36. All other variant benchmarks used test chromosomes 3, 6, 9, 12, 16, 18, 19, and 21. |
| Variants already in GTEx or TenK10K causal evals on non-test chromosomes were removed | Confirmed, and slightly broader | p. 36: they excluded positives **and** negatives appearing on non-test chromosomes in the **GTEx eQTL, GTEx sQTL, TenK10K sc-eQTL, and TenK10K sc-caQTL** causality benchmarks. |
| IBDverse was not used for model or scorer selection | Confirmed | p. 20: “The IBDverse sc-eQTL study was not used for model nor scorer selection.” Repeated p. 36. |

So a paper whose main contribution is “an independent evaluation of AG2 on IBDverse sc-eQTL” is not a new evaluation. Our scripts and matched-negative / cell-type-mismatch analyses can still be reused as methods, but they cannot be the primary claim.

AG2 was also **not trained** on IBDverse or TenK10K QTL data (p. 35). Intestinal reference conditions come from Elmentaite et al. 2021 (Human Gut Cell Atlas) and ENCODE colon; blood conditions mainly from Kock et al. 2025 (AIDA). They later used IBDverse scRNA only to test **expression conditioning** against reference conditioning (p. 37, Supplementary Fig. 10c,d). That still counts as a formal evaluation of the study.

---

## 2. Full list of AG2 evaluations and benchmarks

### Track and condition prediction (held-out genomic intervals, fold-1)

- GTEx bulk RNA cross-tissue log-fold change (52 tissues, 1,885 genes).
- Within-tissue cross-cell-type variation: scRNA (*n* = 51 comparison groups) and scATAC peaks (*n* = 27 groups), human and mouse.
- Conditioning-path ablations vs an unconditioned AG1 retrained on matched bulk data.

### Variant-effect eQTL suite (the three-resource suite on p. 35)

- **GTEx v11** bulk eQTL, 49 tissues, SuSiE, held-out test chromosomes. Causality (33,837 unique variant–tissue–gene positives, 1:1 distance-matched negatives), sign, and coefficient. Tissue-specific vs nonspecific split (Fig. 2d).
- **TenK10K** sc-eQTL, 28 PBMC cell types, same three tasks (6,346 causal sc-eQTLs). Also used to calibrate the genome-wide GWAS call threshold (Fig. 5d,e; 26 conditions).
- **IBDverse** sc-eQTL, 47 intestinal cell types, same three tasks (3,524 causal sc-eQTLs), **all chromosomes** after the filters above.

### Other variant-effect QTL benchmarks

- TenK10K **sc-caQTL**, 24 PBMC cell types, held-out chromosomes: causality (5,116 in-peak PIP>0.9 vs 4:1 in-peak negatives) and effect-size correlation.
- Bulk benchmarks shared with AG1 (Supplementary Fig. 2): GTEx sQTL, rare splicing outliers, chromatin accessibility and DNase QTLs (including ancestry-labelled “caQTL African”, “caQTL European”, “dsQTL Yoruba”), and GTEx polyadenylation QTLs.
- Distance × peak-overlap stratification of eQTL sign and effect size on TenK10K, GTEx, and IBDverse (Supplementary Fig. 6).

### Imputation

- 184 held-out bulk tracks across 30 conditions (accessibility, RNA-seq, histone and TF ChIP), vs Avocado and mean/closest-track baselines.
- Primary-cell H3K27ac enhancer imputation from scRNA/scATAC after holding out bulk PBMC and astrocyte tracks.
- “AG2 (no bulk PBMC)” and “AG2 (no bulk astrocytes)” sensitivity checks.

### Expression conditioning

- CELLxGENE LFC prediction: 147 evaluation groups in the autoencoder training split and 20 chronologically held-out groups (datasets published after 1 October 2025), vs per-dataset fine-tuning.
- Expression vs reference conditioning on TenK10K and IBDverse sc-eQTL (sign and causality); TenK10K also with 128, 16, or 1 cell per type (Supplementary Fig. 10).
- **Unseen study 1:** Zhang et al. SARS-CoV-2 vaccination PBMCs — impute scATAC in rare vaccine-induced CD8+ T cells (Pearson *r* = 0.46) and a locus vignette (rs13066062 / CXCR6).
- **Unseen study 2:** Sigalova et al. Parkinson’s disease substantia nigra and cingulate cortex multiome — caQTL-ASCA sign (AUC 0.892 vs 0.850 for cohort-trained CREsted) and overlapping eQTL sign (41% vs 17% recall at Scooby’s 87.3% sign-accuracy operating point).

### Enhancer–gene linking

- Held-out ENCODE-rE2G CRISPRi, five cell lines (*n* = 4,378 pairs, 190 positives), AUPRC 0.78, with a distance split including 100–2,500 kb.
- Human astrocyte CRISPRi screen (*n* = 1,902 pairs, 122 positives), including a no-bulk-astrocyte model.
- K562 CRISPRi in the supplement.
- Genome-wide E2G atlas across **640** primary single-cell reference conditions.
- BCL11A / MYC / Parkinson’s caQTL-ASCA Jaccard vignettes.

### Complex-trait / rare-disease interpretation

- ETS2 / IBD 21q22 macrophage vignette (Stankey et al.; MPRA + CRISPR used as a retrospective check, not a systematic MPRA benchmark).
- Genome-wide scores for ~7 million SNVs (Open Targets fine-mapped GWAS credible sets + gnomAD MAF>5%) across **510** conditions.
- Cell-type enrichment for 28 traits; 17 traits with at least one significant condition (including prostate cancer, atrial fibrillation, Alzheimer’s / microglia, autoimmune diseases).
- TraitGym (cell-type-agnostic) comparison with AG1 and GPN-Star.
- Direction concordance with rare-variant LoF burden (*n* = 65 pairs, 75.4%).
- Height rs2038740 / SCUBE3 in embryonic limb mesenchyme; congenital hyperinsulinism HK1 in pancreatic β cells; IL20RA and FBXO31 mechanistic vignettes; further loci in Supplementary Note 1 (including the MUC5B pulmonary-fibrosis risk variant as a cell-type example, not a lung eQTL benchmark).

---

## 3. Training data (what is therefore not independent)

- Bulk functional genomics, including GTEx coverage via recount3, ENCODE, and related compendia (AG1 corpus plus additions).
- 3,977 scRNA-seq and scATAC-seq pseudobulk tracks from **36 human and mouse studies** (Supplementary Table 1, p. 75), indexed as ontology-defined reference conditions. Notable human atlases: ENCODE multiome and unpaired sc, Human Gut Cell Atlas (Elmentaite 2021), Human Lung Cell Atlas (Madissoon 2023), heart, liver, kidney, breast, adipose, thymus, skeletal muscle, retina, SEA-AD cortex, developing cortex and immune atlases, HDMA, early pregnancy, **Asian Immune Diversity Atlas PBMCs (Kock et al. 2025)**, Benaglio et al. PBMC snATAC, and others listed in Table 1.
- Cell-type-resolved CpG methylation for 185 human reference conditions.
- Post-training on single cells sampled from **107 million** human scRNA-seq profiles (CELLxGENE + the human single-cell pre-training corpus).
- The full-genome (all-folds) model used for almost all variant benchmarks was trained on **all genomic intervals** and all reference tracks, then evaluated zero-shot on held-out **test chromosomes** (except IBDverse).

Implication: a dataset can still be a fair *variant-effect* test if AG2 never saw its QTL labels, even if a related atlas supplied reference expression (as with gut / Elmentaite vs IBDverse eQTLs). It is a weaker test if the **same cohort’s** scRNA was used to learn reference conditions (AIDA / Kock). Stimulated, transient, and disease states are explicitly called underrepresented (p. 14). Cytoimmgen, Randolph, Jerber, Natri, MAGE, and MacroMap are not mentioned as training or evaluation resources.

---

## 4. Stated limitations (p. 14, Discussion)

Quoted and paraphrased from the Discussion:

1. At high precision, AG2 “recovers only a minority of fine-mapped eQTLs and putatively causal GWAS variants.”
2. It can “underestimate causal variant effects, particularly for variants outside accessible chromatin, at very distal elements, or acting through post-transcriptional mechanisms.”
3. “Low recall also limits gene expression prediction across individuals.”
4. “Transient, stimulated, and disease states are underrepresented in training and in the precomputed GWAS panel.”
5. The model “can still struggle to distinguish fine-grained states such as neuronal subpopulations.”
6. Condition embeddings come from “observational, steady-state profiles” and “reflect correlational rather than causal relationships.”
7. “It remains unclear whether AlphaGenome 2 can predict regulatory responses to gene knockout, overexpression, or dynamic” cell-state changes (the printed sentence is cut at “dynamic”).
8. Suggested next steps: why models fail outside accessible chromatin (vs fine-mapping error); more modalities (e.g. Fiber-seq); deeper brain atlases; additional species; cis and trans perturbation training; adapters for spatial, language, or perturbation profiles; rare variants and thousands of transient/disease states.

These limitations are the most useful guide for a topic that the paper itself has not already closed.

---

## 5. Three candidate topics

Each topic below is written to the three gates. API constraints assumed throughout: non-commercial AG2 API, at most 256 cells per conditioning call, and AG outputs must not be used to train other ML models (scoring and evaluation only). Existing IBDverse code that can be reused lives in `/workspace/sc-research/scripts/`: `01` fine-mapping summary, `02` API smoke test, `03–04` reference-condition mapping, `05` evaluation-set construction, `06` distance-matched negatives, `07` AG2 scoring, `08` bootstrap CIs. Data parsers target eQTL Catalogue r8 SuSiE credible-set files, now also available as parquet under https://ftp.ebi.ac.uk/pub/databases/spot/eQTL/r8_beta/susie/.

### Topic 1 (recommended). Can AG2 predict stimulation-specific (response) sc-eQTLs if conditioned on the stimulated state?

**Question.** The paper says stimulated states are underrepresented and that it is unclear whether AG2 can predict responses to dynamic state changes. Test whether conditioning AG2 on stimulated vs resting expression (or the closest reference condition) improves causality, sign, and effect-size prediction for response eQTLs, compared with a resting-state condition.

**Datasets (public, SuSiE already on the r8_beta FTP).**

- Primary: **Cytoimmgen / Soskic et al., Nat Genet 2022** (PMID 35618845), eQTL Catalogue **QTS000050** (`Cytoimmgen_reannotated`). Naive vs anti-CD3/CD28-stimulated CD4 T cells at 16 h, 40 h, and 5 days, ~59–106 donors. Paper: https://www.nature.com/articles/s41588-022-01066-3 . SuSiE: https://ftp.ebi.ac.uk/pub/databases/spot/eQTL/r8_beta/susie/QTS000050/ . On 14 Nov 2026 we counted **2,073 PIP>0.9 variant–gene pairs** (1,457 unique SNVs, 935 genes) across 13 non-empty gene-expression datasets; two files are empty. Stimulated datasets are often better powered than naive ones (e.g. Treg at 5 days: 384 PIP>0.9; naive Treg: 8).
- Replication: **Randolph et al. Science 2021** influenza-exposed PBMCs (PMID 34822289), **QTS000046**. SuSiE: https://ftp.ebi.ac.uk/pub/databases/spot/eQTL/r8_beta/susie/QTS000046/ . Smaller: **287 PIP>0.9 pairs** (175 SNVs). Only the CD4 TCM naive/flu pair is well powered (98 and 78 PIP>0.9); use it as a second stimulus, not as the main cohort.
- Optional later bulk check, not required: MacroMap iPSC-macrophages, 24 stimuli (Nat Commun 2025; QTS000059; https://www.macromapqtl.org.uk/), SuSiE not yet on the r8_beta FTP.

**Gate 1.** Yes. Catalogue metadata, SuSiE credible sets, and betas are public. Expression conditioning can use published scRNA if access is open, or the 256-cell API cap on a public subset; otherwise score with T-cell reference conditions only.

**Gate 2.** Yes. Same SuSiE-and-score design as scripts 01–08; add a naive-vs-stimulated pairing and, if scRNA is usable, expression conditioning. Restrict first to the best-powered Cytoimmgen conditions (stimulated Treg / “T agonist” / cycling T, plus naive TCM), then Randolph CD4 TCM. API volume is on the same order as a medium IBDverse run, not a 7-million-variant atlas.

**Gate 3.** The AG2 paper does not mention Cytoimmgen, Soskic, Randolph, reQTLs, or MacroMap. TenK10K and the vaccination vignette are resting or post-vaccine PBMCs, not paired naive-vs-stimulus eQTL maps. A 2026 Signal Transduction and Targeted Therapy commentary on AlphaGenome (AG1-era) notes that the model is not trained for stimulus-specific immune states. Valencia et al., Nat Genet 2025, improve reQTL *detection*, but do not evaluate AG2. No bioRxiv AG2-on-reQTL paper was found (AG2 appeared 10–11 Nov 2026). Closest prior work is Soskic 2022 itself, plus Enformer/Borzoi-style bulk reQTL analyses, not a cell-state-conditioned AG2 test.

**Main risk.** Naive blood T-cell types overlap the TenK10K / GTEx evaluation space, so variants on AG2’s validation chromosomes must be filtered the way the paper filtered IBDverse, and the claim must be about *stimulation-specific* effects, not a second PBMC eQTL leaderboard. Some Catalogue files are empty or sparsely fine-mapped. Donor counts (~100) are modest; after filters, some contrasts may need PIP>0.5 or a sign-only task. Expression-conditioning scRNA may sit behind EGA for Cytoimmgen (EGAD00001008197); the study still works with reference conditions if that access is slow.

### Topic 2. AG2 in iPSC-derived dopaminergic neurons, including a rotenone challenge

**Question.** The paper says AG2 can struggle with fine-grained neuronal states, and its only neuronal *QTL* evaluation is the adult Parkinson’s multiome cohort (Sigalova et al.). Test AG2 on a different, public neuronal sc-eQTL resource: iPSC dopaminergic differentiation, with a chemical perturbation.

**Dataset.** **Jerber et al., Nat Genet 2021** (PMID 33790464), eQTL Catalogue **QTS000039**, 194 donors, multiple lineages (dopaminergic neurons, floor-plate progenitors, serotonergic neurons, ependymal cells, astrocytes) at days 11/30/52, naive vs rotenone at day 52. Paper: https://www.nature.com/articles/s41588-021-00801-6 . SuSiE is already on the r8_beta FTP: https://ftp.ebi.ac.uk/pub/databases/spot/eQTL/r8_beta/susie/QTS000039/ . Two sampled datasets: DA naive D52 has 89 PIP>0.9 pairs (65 genes); DA rotenone D52 has 45. Pooling across the 25 gene-expression datasets should be enough for a compact benchmark; a full count was not run.

**Gate 1.** Yes, same Catalogue/SuSiE route.

**Gate 2.** Yes. Reuse scripts 01–08; map cell types to midbrain / neuron / astrocyte reference conditions (the paper already used midbrain UBERON:0001891 for substantia nigra cell types). Do not need the EGA raw counts unless we also try expression conditioning.

**Gate 3.** Jerber is not in the AG2 paper (0 mentions). Sigalova et al. is an unseen *adult brain* cohort, not iPSC differentiation or rotenone. Training includes developing cortex, SEA-AD, first-trimester neurodevelopment, and CNS glia, but not this study. No independent AG2-on-Jerber evaluation was found.

**Main risk.** iPSC-derived neurons may match primary midbrain reference conditions poorly, which could look like model failure when it is a condition-mapping problem; expression conditioning would help but raw data are in EGA. Several day-11/30 datasets have smaller donor numbers. After chromosome and TenK10K/GTEx variant filters, per-cell-type *n* may be close to our AG2 pilot, so pooling and honest CIs are required. Parkinson’s disease relevance is attractive but must stay observational.

### Topic 3. Does AG2 eQTL accuracy differ by ancestry? A MAGE LCL test

**Question.** AG2’s eQTL suite is GTEx, TenK10K, and IBDverse (all predominantly European). The only ancestry-labelled variant benchmarks in the paper are the older AG1-style bulk chromatin QTLs (“caQTL African”, “caQTL European”, “dsQTL Yoruba”; Supplementary Fig. 2). Test whether AG2 gene-expression variant scores, in a single cell type, transfer across continental ancestries.

**Dataset.** **MAGE** (Taylor et al., Nature 2024, PMID 39020179): lymphoblastoid cell lines from 731 people in 26 populations (Catalogue *n* = 675). eQTL Catalogue **QTS000044**, SuSiE for gene expression already on FTP (QTD000764, 10 MB credible-set file): https://ftp.ebi.ac.uk/pub/databases/spot/eQTL/r8_beta/susie/QTS000044/ and https://www.ebi.ac.uk/eqtl/Studies/ . Paper and data: https://www.nature.com/articles/s41586-024-07708-2 , https://zenodo.org/records/10535719 , https://github.com/mccoy-lab/MAGE . Ancestry labels and any ancestry-stratified summary statistics come from the MAGE release (the Catalogue SuSiE is a **pooled** LCL analysis).

**Gate 1.** Yes, public Catalogue + Zenodo.

**Gate 2.** Yes. One cell type (LCL), large *n*, standard causality/sign/coefficient tasks, split or stratified by ancestry using MAGE metadata. API load is modest if we score the PIP>0.9 set once and analyse subgroups. Scripts 05–08 adapt with little change; condition mapping is a single LCL / B-lymphocyte reference.

**Gate 3.** MAGE is not used in the AG2 paper. A 2026 paper, “Practical utility of sequence-to-omics models for improving the reproducibility of genetic fine-mapping” (PubMed 41676556), already uses **AlphaGenome (almost certainly AG1, given timing) and Borzoi on MAGE and GTEx** to build functionally informed PIPs. That is the closest prior work. It is not an AG2 evaluation and, from the available abstract, not an ancestry-stratified accuracy study. Feng et al. have reported ancestry-dependent biases in 52 other variant-effect predictors, not AG2. No AG2-on-MAGE or AG2-by-ancestry paper was found.

**Main risk.** This is bulk LCL, not single-cell, so it is slightly off the lab’s sc focus. LCLs are heavily represented in bulk training; overall accuracy may be high and the interesting signal is the *ancestry gap*, which may be small if effects truly replicate (MAGE itself reported largely consistent cis-eQTL effects across groups). The Catalogue file is pooled, so ancestry-specific fine-maps or leave-one-ancestry replication must come from MAGE’s own release. Some MAGE samples overlap classic GEUVADIS 1000 Genomes LCLs; that overlap should be documented.

---

## 6. Topics considered and set aside

- **IBDverse as an “independent” AG2 eQTL evaluation.** Rejected; it is already a formal paper benchmark.
- **TenK10K / OneK1K (QTS000048).** DeepMind’s own blood benchmark, or a cohort that overlaps it.
- **AIDA sc-eQTL (QTS000069 / QTS000070, upcoming).** Attractive non-European immune atlas, but Kock et al. 2025 was used to build AG2’s blood **reference conditions**, and SuSiE is not on the r8_beta FTP yet.
- **Natri 2024 lung sc-eQTL and disease-interaction eQTLs (QTS000051).** Still a strong future option (disease states; lung; 21 Catalogue cell types). It is in r8 metadata but **SuSiE returns 404** on the r8_beta FTP, which is why we previously stalled. Revisit when fine-mapped files appear. AG2 already used a MUC5B pulmonary-fibrosis *vignette*, not this eQTL map.
- **Perez 2022 SLE PBMCs (QTS000047).** Public, but resting blood cell types largely duplicate TenK10K unless we can do a clean case-vs-control ieQTL analysis with public fine-maps.
- **A systematic MPRA / new CRISPRi leaderboard.** Possible, but AG2 already reports multiple CRISPRi E2G benchmarks and uses the Stankey macrophage MPRA as a vignette; AG1-era MPRA comparisons are crowded. Only reopen with a large, cell-type-specific variant MPRA that the paper clearly did not use.
- **Re-analysis of the 7M × 510 GWAS atlas alone.** The paper already did trait enrichment, PIP calibration, TraitGym, and LoF-direction checks. Not a primary topic.

---

## 7. Recommendation

**Move to Topic 1** (stimulation / response sc-eQTLs on Cytoimmgen, with Randolph influenza CD4 TCM as a second stimulus). It hits a limitation the authors themselves highlight, uses public SuSiE we can already parse, has enough PIP>0.9 variants in stimulated T-cell states, tests the distinctive expression-conditioning feature, and is not in the AG2 paper. Topics 2 (Jerber neurons ± rotenone) and 3 (MAGE ancestry) are the best backups: both public and doable, with Topic 2 closer to the single-cell brief and Topic 3 broader in population-genetics impact but further from single-cell data and closer to existing AlphaGenome 1 / MAGE work.

Do not treat a more refined IBDverse re-analysis as the paper. Keep scripts 01–08 as the scoring template; do not push this topic-reset note until the user asks.

---

## 8. 2026-11-14 update: interaction estimand and feasibility (no AG2 calls)

The previous “enough PIP>0.9 in stimulated T cells” count does **not** pass Gate 2 for this topic. Scripts 01–08 (high-PIP vs nearby-negative AUROC, or matched vs mismatched cell-type conditions) would only add another causal-eQTL cohort. The publishable estimand, as redefined, is a stimulation × state **interaction**:

> For the same variants, delta = AG2 score under the stimulated-cell condition minus the score under the resting condition of the same lineage. Is delta larger for stimulation-specific eQTLs than for eQTLs already present at rest? Shared eQTLs should not show the same condition difference.

Resting controls must be unstimulated cells of the same lineage (not monocytes as a mismatch). AG2 blood T-cell reference conditions are only naive, memory, and effector memory; “activated” T cells in the reference table sit in gut, heart, and bone marrow. Both sides must therefore use `cell_conditioning` with raw UMI counts, at most 256 cells per state, sampled from the **same** count matrix.

Definitions (Catalogue pairs only; do not use Soskic’s 2,265 dynamic genes):

- QTS000050 is the Catalogue’s 106-donor naive vs anti-CD3/CD28 reannotation.
- Stim-specific: PIP>0.9 in the stimulated dataset, PIP<0.01 in the paired unstimulated dataset of the same cell type, gene expressed/tested in both states.
- Shared: PIP>0.9 in both.
- Remove TenK10K variants (public SuSiE CS, Zenodo 18221260). Note GTEx / AG2-eval overlap if feasible; not applied in this pass.

**Feasibility counts (SNV–gene loci).** Full per-pair table: `results/09_interaction_feasibility.tsv`; plot: `figures/09_interaction_feasibility.png`.

| Cohort | Stim-specific loci (genes) | Shared | After TenK10K PIP>0.9, stim-specific | After TenK10K, shared |
|---|---:|---:|---:|---:|
| Cytoimmgen QTS000050 | 19 (19) | 9 (9) | 16 (16) | 3 (3) |
| Randolph QTS000046 | 19 (14) | 33 (33) | 18 (14) | 20 (20) |
| Combined unique | 38 (31) | 42 (40) | 34 (30) | 23 (23) |

Cytoimmgen does **not** yield several hundred stim-specific loci. The collapse is power, not a coding error: Treg UNS (QTD000907) tests only 10 genes in the lbf file; TEM STIM 16h (QTD000915) is empty; TCM STIM is weakly fine-mapped (25, 7, and 8 PIP>0.9 SNVs at 16h/40h/5d) even though TCM UNS tests 1,359 genes. Cycling T and T-agonist still have hundreds of stim PIP>0.9 SNVs but have no same-cell-type unstim dataset and were not force-paired. Randolph is also tens, dominated by CD4 TCM (10 stim-specific, 33 shared before the filter).

**Counts access.** Cytoimmgen per-cell counts are public (“Almost raw data” on [trynkalab.sanger.ac.uk](https://trynkalab.sanger.ac.uk/)): MTX https://trynkalab.cog.sanger.ac.uk/3obj/phase2_data_qced_cells_cellCycleScored.mtx.gz (HEAD 200, 5.21 GB gzip; not downloaded this run), plus cell and gene metadata. 713,403 cells, 106 donors, 23,537 genes (Ensembl IDs). `total_counts` are integer UMIs. Labels: `Cell_type` ∈ {CD4_Naive, CD4_Memory}, `Cell_state` ∈ {stim, uns}, `Time_point` ∈ {16h, 40h, 5d}; all uns cells are at 16h. Do not use `*_HVGs_processed.h5ad` or per-cell-type averages. Catalogue Treg/TCM/TEM labels are finer than this public `Cell_type`. EGA is not needed for cell_conditioning. Randolph GEO GSE162632 has public raw 10x MTX (`GSE162632_RAW.tar`, 789 MB) but no deposited souporcell donor/condition calls or cell-type labels, so it is not yet ready for cell_conditioning.

**Revised recommendation.** Topic 1 as a Catalogue-paired interaction test is a **no-go** for a year-end short paper: Gate 1 still passes, Gate 2 fails on sample size (tens of loci, not hundreds). The minimum viable design, if anything is scored, is a Cytoimmgen-first API pilot: sample ≤256 uns and stim cells of the matching broad lineage from the public MTX, score the 16 remaining stim-specific and 3 shared Cytoimmgen loci (optionally add Randolph 18+20 if labels can be obtained). That can check whether the interaction is even visible; it is not a paper-sized evaluation. Topics 2 (Jerber ± rotenone) and 3 (MAGE ancestry) should be reconsidered as the primary backups.
