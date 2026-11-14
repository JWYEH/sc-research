"""Build matched negatives from eQTL Catalogue SuSiE lbf_variable files (8 IBDverse datasets).
PIP recomputed from per-component log Bayes factors (uniform prior): alpha_l = softmax(lbf_l);
PIP = 1 - prod_l (1 - alpha_l), using only components with any non-zero lbf.
Negative = SNV tested for the same gene, PIP < 0.01 in every downloaded dataset where tested,
1-50 kb from its positive, not a positive anywhere; distance-binned 1:2 matching.
"""
import glob, os, numpy as np, pandas as pd, pyarrow.parquet as pq
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
rng = np.random.default_rng(0)
ev = pd.read_csv("results/eval_set_v1.tsv.gz", sep="\t")
pos_all = ev[ev.label == 1]
pos_variants = set(pos_all.variant)
files = sorted(glob.glob("data/lbf/*.lbf_variable.parquet"))
ds_ids = [os.path.basename(f).split(".")[0] for f in files]
pos = pos_all[pos_all.dataset_id.isin(ds_ids)].copy()
genes = set(pos.gene_id)
is_snv = lambda v: v.str.split("_").str[2].str.len().eq(1) & v.str.split("_").str[3].str.len().eq(1)
maxpip = {}  # (gene, variant) -> max PIP across datasets
per_ds = {}
for f, ds in zip(files, ds_ids):
    t = pq.read_table(f, filters=[("molecular_trait_id", "in", list(genes))]).to_pandas()
    L = [c for c in t.columns if c.startswith("lbf_variable")]
    pip_comp = np.ones(len(t))
    for c in L:
        g = t.groupby("molecular_trait_id")[c]
        if True:
            mx = g.transform("max"); e = np.exp(t[c] - mx); a = e / e.groupby(t.molecular_trait_id).transform("sum")
            active = g.transform(lambda x: (x != 0).any())
            pip_comp *= np.where(active, 1 - a, 1.0)
    t["pip"] = 1 - pip_comp
    t = t[["molecular_trait_id", "variant", "position", "pip"]].rename(columns={"molecular_trait_id": "gene_id"})
    per_ds[ds] = t
    print(ds, len(t), "rows;", (t.pip > 0.9).sum(), "PIP>0.9", flush=True)
allv = pd.concat(per_ds.values()).groupby(["gene_id", "variant", "position"], as_index=False).pip.max()
cand = allv[(allv.pip < 0.01) & is_snv(allv.variant) & ~allv.variant.isin(pos_variants)]
pos = pos[is_snv(pos.variant)]
bins = [1e3, 5e3, 10e3, 20e3, 50e3]
neg_rows, used = [], set()
for r in pos.itertuples():
    c = cand[cand.gene_id == r.gene_id]
    d = (c.position - r.position).abs()
    c = c[(d >= 1e3) & (d <= 50e3)]
    c = c[~c.variant.isin(used)]
    if len(c) == 0: continue
    # prefer the closest distance bin
    db = np.digitize((c.position - r.position).abs(), bins)
    c = c[db == db.min()]
    pick = c.sample(min(2, len(c)), random_state=int(rng.integers(1e9)))
    for p in pick.itertuples():
        used.add(p.variant)
        neg_rows.append(dict(gene_id=r.gene_id, variant=p.variant, position=p.position, pip=p.pip,
                             dataset_id=r.dataset_id, label=0, matched_to=r.variant, dist=abs(p.position - r.position),
                             sample_group=r.sample_group, ag2_condition=r.ag2_condition, ag2_name=r.ag2_name))
neg = pd.DataFrame(neg_rows)
pos2 = pos.assign(matched_to=pos.variant, dist=0)[neg.columns]
out = pd.concat([pos2, neg])
out.to_csv("results/eval_set_v2.tsv.gz", sep="\t", index=False)
summ = out.groupby(["dataset_id", "sample_group", "label"]).size().unstack(fill_value=0).rename(columns={0: "neg", 1: "pos"})
summ["pos_with_neg"] = pos.groupby("dataset_id").apply(lambda x: x.variant.isin(neg.matched_to).sum())
summ.to_csv("results/eval_set_v2_summary.tsv", sep="\t"); print(summ.to_string())
print("total pos", len(pos2), "neg", len(neg), "median neg dist", neg.dist.median())
fig, ax = plt.subplots(1, 2, figsize=(10, 4))
s = summ.reset_index(); ax[0].barh(s.sample_group, s.pos, label="positives (PIP>0.9)"); ax[0].barh(s.sample_group, -s.neg, label="negatives (PIP<0.01)")
ax[0].set_xlabel("count (neg shown left)"); ax[0].legend(fontsize=7); ax[0].set_title("Eval set v2 per dataset")
ax[1].hist(neg.dist / 1e3, bins=40); ax[1].set_xlabel("neg-to-positive distance (kb)"); ax[1].set_title("Negative distance")
plt.tight_layout(); plt.savefig("figures/06_eval_set_v2.png", dpi=130)
