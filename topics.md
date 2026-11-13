# Preliminary topic candidates

All items below are **preliminary**. They are hypotheses about gaps, not claims that the literature is empty. Each must be checked against papers we have not fully read before any topic is locked. Preference: public data, free or API compute, plots/tables, no from-scratch foundation-model training.

## A. Independent check of AlphaGenome 2 on public single-cell genetics data

**Why it might matter.** AlphaGenome 2 (announced 11 Nov 2026) is a conditional sequence model for variant effects in specific cell types/states, with an API for non-commercial research and a cell encoder that conditions on a user’s scRNA-seq without retraining. DeepMind reports large gains on TenK10K vs a fine-tuned AlphaGenome 1, plus disease examples (IBD ETS2 in gut macrophages; a severe-COVID variant stronger in vaccine-activated T cells). An independent, smaller-scale evaluation on public sc-eQTL or disease datasets does not yet exist because the model is new.

**Doable?** Possibly, if the API is usable without heavy compute and if a public single-cell eQTL / GWAS-linked scRNA-seq dataset is accessible. Need to confirm API terms, rate limits, TenK10K access, and the official preprint.

**Update 2026-11-12.** API is free (non-commercial), Atlas lookups are cheap, live calls are small-scale, cell conditioning ≤256 cells. TenK10K summary stats + SuSiE are public, but TenK10K is DeepMind's own benchmark, so an independent check must use other sc-eQTL/disease data. AG outputs cannot be used to train other ML models.

**Risks.** Precomputed DeepMind panels may already cover the obvious traits. Data access may be the bottleneck. Research-use only; not a clinical claim.

## B. Link sequence-based cell-type-specific variant effects to public Perturb-seq

**Why it might matter.** The two seed threads are usually separate: DNA models predict how variants change regulation in a cell type; expression models (and simple baselines) predict CRISPR/drug transcriptome shifts. A concrete question: genes or enhancers that AlphaGenome 2 flags as cell-type-specific, do their CRISPR (or drug) effects also differ across cell types in public Perturb-seq? If yes, sequence scores could help prioritize perturbations in the right cell type; if no, that is also a useful negative result.

**Doable?** Public Perturb-seq (e.g. Replogle and later multi-line screens cited in the Curean review) plus AG2 API or precomputed scores. Start with a small gene set and simple tables/plots.

**Risks.** Overlap between variant-effect genes and screened CRISPR targets may be thin. Cell-type labels may not match. Li et al. already showed that cross-cell-type transfer of perturbation models is unsolved; this angle is about sequence scores, not about beating those models on expression reconstruction.

## C. Clinically oriented metrics on primary / disease cells, not the K562 leaderboard

**Why it might matter.** Ahlmann-Eltze, Wenteler, and the Curean review show that scFMs often fail to beat mean/linear baselines on Norman/Adamson/Replogle. Li et al. already broadened datasets (including primary immune drug responses) and showed that metrics disagree and cell-type transfer fails. A narrower remaining question is whether *clinically motivated* readouts — direction of known disease DE genes, overlap with GWAS target genes, patient or disease-state holdouts — change which simple methods look useful.

**Doable?** Reuse public primary-cell perturbation sets listed by Li et al. / Curean et al. and lightweight baselines. No need to fine-tune large scFMs first.

**Risks.** Higher overlap with Li et al. 2026 than topics A–B. Only pursue if we can name a metric or cohort they did not already emphasize. Marked more preliminary until that check is done.

## Explicitly deprioritized (for now)

- Training a new large single-cell foundation model.
- Re-running the full K562/Norman “does FM beat the mean?” leaderboard without a new question.
- Clinical or diagnostic use of AlphaGenome 2.
