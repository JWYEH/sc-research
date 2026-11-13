"""List AG2 observed single-cell gene expression conditions; flag gut/intestine ones for mapping to IBDverse cell types."""
import os, pandas as pd
from alphagenome.models.v2 import dna_client
m = dna_client.create(os.environ["ALPHAGENOME_API_KEY"])
md = m.observed_metadata()
print([a for a in dir(md) if not a.startswith("_")])
sc = md.sc_gene_expression
sc.to_csv("data/ag2_sc_gene_expression_tracks.tsv", sep="\t", index=False)
cond = sc.groupby(["biosample_curie","biosample_name"]).size().rename("n_tracks").reset_index()
cond.to_csv("results/ag2_sc_conditions.tsv", sep="\t", index=False)
print(len(sc), "tracks;", len(cond), "conditions")
gut = ["UBERON:0001155","UBERON:0000059","UBERON:0002108","UBERON:0001052","UBERON:0000160","UBERON:0002116","UBERON:0002114","UBERON:0002115","UBERON:0001159","UBERON:0001157","UBERON:0001153","UBERON:0012652","UBERON:0001156","UBERON:0001158"]
g = cond[cond.biosample_curie.str.split("_").str[0].isin(gut)]
print(len(g), "gut conditions"); print(g.to_string())
