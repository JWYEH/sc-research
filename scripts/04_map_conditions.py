"""Map each IBDverse dataset (cell type) to the closest AlphaGenome 2 sc reference condition (gut tissue first)."""
import pandas as pd
c = pd.read_csv("results/ag2_sc_conditions.tsv", sep="\t")
c["tissue"] = c.biosample_curie.str.split("_").str[0]
c["cell"] = c.apply(lambda r: r.biosample_name.split(" ", 1)[1] if " " in r.biosample_name else "", axis=1)
ILEUM, COLON, TCOLON, BLOOD = "UBERON:0002116", "UBERON:0001155", "UBERON:0001157", "UBERON:0000178"
# coarse fallbacks for IBDverse labels with no exact AG2 cell name (parent / closest CL term)
fallback = {"BEST4+ colonocyte":"colonocyte","BEST4+ enterocyte":"enterocyte","anorectum goblet cell":"intestine goblet cell",
 "ileal goblet cell":"intestine goblet cell","early colonocyte":"transit amplifying cell","enterocyte of epithelium proper of ileum":"enterocyte",
 "intestinal crypt stem cell of colon":"stem cell","intestinal crypt stem cell of small intestine":"stem cell",
 "enterochromaffin-like cell":"type EC enteroendocrine cell","intestinal enteroendocrine cell":"enteroendocrine cell",
 "paneth cell of epithelium of small intestine":"paneth cell","tissue-resident macrophage":"macrophage",
 "classical monocyte":"monocyte","intermediate monocyte":"monocyte","non-classical monocyte":"monocyte",
 "CD4-positive, CD25-positive, alpha-beta regulatory T cell":"regulatory T cell","CD4-positive, alpha-beta memory T cell":"CD4-positive, alpha-beta T cell",
 "CD4-positive, alpha-beta memory T cell, CD45RO-positive":"CD4-positive, alpha-beta T cell","central memory CD4-positive, alpha-beta T cell":"CD4-positive, alpha-beta T cell",
 "CD8-positive, alpha-beta memory T cell, CD45RO-positive":"CD8-positive, alpha-beta memory T cell","effector memory CD8-positive, alpha-beta T cell":"CD8-positive, alpha-beta memory T cell",
 "effector memory CD8-positive, alpha-beta T cell, terminally differentiated":"CD8-positive, alpha-beta T cell","granzyme K-associated CD8 T cell":"CD8-positive, alpha-beta T cell",
 "naive thymus-derived CD8-positive, alpha-beta T cell":"CD8-positive, alpha-beta T cell","innate lymphoid cell":"group 3 innate lymphoid cell",
 "plasmablast":"plasma cell","memory B cell":"memory B cell","B cell":"B cell","fibroblast":"stromal cell","platelet":"platelet"}
d = pd.read_csv("data/selected_datasets.tsv", sep="\t").query("study=='IBDverse'")
rows = []
for _, r in d.iterrows():
    epi_colon = any(k in (r.tissue + r.sample_group).lower() for k in ["colon", "anorectum"])
    CSEG = [COLON, TCOLON, "UBERON:0001159", "UBERON:0001156", "UBERON:0001052"]
    tissues = CSEG + [ILEUM, BLOOD] if epi_colon else [ILEUM] + CSEG + [BLOOD]
    hit, how = None, None
    for name, kind in [(r.tissue, "exact"), (fallback.get(r.tissue), "parent")]:
        if not name: continue
        for t in tissues:
            m = c[(c.tissue == t) & (c.cell == name)]
            if len(m): hit, how = m.iloc[0], kind; break
        if hit is not None: break
    rows.append(dict(dataset_id=r.dataset_id, ibd_cell=r.tissue, sample_group=r.sample_group, N=r.N,
                     ag2_condition=None if hit is None else hit.biosample_curie,
                     ag2_name=None if hit is None else hit.biosample_name, match=how or "none"))
out = pd.DataFrame(rows); out.to_csv("results/ibdverse_to_ag2_conditions.tsv", sep="\t", index=False)
print(out.match.value_counts()); print(out[out.match != "exact"][["sample_group","ibd_cell","ag2_name","match"]].to_string())
