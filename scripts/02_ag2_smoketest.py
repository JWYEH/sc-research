"""Smoke test: one AlphaGenome 2 live variant score for a top IBDverse PIP>0.9 variant.
AG outputs are non-commercial and must not be used to train other ML models."""
import os, pandas as pd
from alphagenome.data import genome
from alphagenome.models.v2 import dna_client, variant_scorers as vs
print(sorted(vs.RECOMMENDED_VARIANT_SCORERS))
p = pd.read_csv("results/ibdverse_pip90_variants.tsv.gz", sep="\t")
r = p.sort_values("pip", ascending=False).iloc[0]
ch, pos, ref, alt = r.variant.split("_"); pos = int(pos)
print("variant", r.variant, r.gene_id, r.dataset_id, r.pip)
m = dna_client.create(os.environ["ALPHAGENOME_API_KEY"])
var = genome.Variant(chromosome=ch, position=pos, reference_bases=ref, alternate_bases=alt)
iv = var.reference_interval.resize(dna_client.SEQUENCE_LENGTH_1MB)
out = m.score_variant(iv, var, condition="UBERON:0000178_CL:0001054", variant_scorers=[vs.RECOMMENDED_VARIANT_SCORERS["SC_GENE_EXPRESSION"]])
a = out[0]; print(a)
print(a.obs.head()); print(a.var.head())
