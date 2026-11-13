"""Summarize IBDverse SuSiE credible sets (eQTL Catalogue r8_beta) per cell type.
Defines the candidate positive set (PIP>0.9) for the independent AlphaGenome 2 evaluation."""
import glob, os, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
meta = pd.read_csv("data/selected_datasets.tsv", sep="\t").query("study=='IBDverse'").set_index("dataset_id")
rows, hi = [], []
for f in sorted(glob.glob("data/ibdverse_cs/*.credible_sets.parquet")):
    ds = os.path.basename(f).split(".")[0]
    d = pd.read_parquet(f, columns=["gene_id","variant","cs_id","pip","beta"])
    h = d[d.pip > 0.9]
    rows.append(dict(dataset_id=ds, cell_type=meta.loc[ds,"tissue"], sample_group=meta.loc[ds,"sample_group"],
                     N=int(meta.loc[ds,"N"]), n_cs=d.cs_id.nunique(), n_egenes=d.gene_id.nunique(),
                     n_pip90=len(h)))
    hi.append(h.assign(dataset_id=ds))
s = pd.DataFrame(rows).sort_values("n_pip90", ascending=False)
hi = pd.concat(hi)
pairs = hi.groupby(["variant","gene_id"]).dataset_id.nunique()
hi["n_datasets_pair"] = hi.set_index(["variant","gene_id"]).index.map(pairs)
s = s.merge(hi[hi.n_datasets_pair==1].groupby("dataset_id").size().rename("n_pip90_unique").reset_index(), how="left").fillna({"n_pip90_unique":0})
s.to_csv("results/ibdverse_finemap_summary.tsv", sep="\t", index=False)
hi.to_csv("results/ibdverse_pip90_variants.tsv.gz", sep="\t", index=False)
print(s.head(15).to_string(index=False))
print("datasets", len(s), "| total pip>0.9 rows", len(hi), "| unique variant-gene pairs", len(pairs),
      "| unique variants", hi.variant.nunique(), "| pairs in exactly 1 dataset", int((pairs==1).sum()))
fig, ax = plt.subplots(1, 2, figsize=(12, 9))
t = s.sort_values("n_pip90").tail(30)
ax[0].barh(t.sample_group, t.n_pip90, color="#4c72b0", label="PIP>0.9 variant-gene")
ax[0].barh(t.sample_group, t.n_pip90_unique, color="#dd8452", label="...seen in only this dataset")
ax[0].set_xlabel("count"); ax[0].legend(); ax[0].set_title("IBDverse top 30 datasets: high-confidence fine-mapped eQTLs")
ax[1].scatter(s.N, s.n_pip90); ax[1].set_xlabel("donors (N)"); ax[1].set_ylabel("PIP>0.9 variant-gene"); ax[1].set_title("Power tracks sample size")
plt.tight_layout(); plt.savefig("figures/01_ibdverse_finemap_summary.png", dpi=110)
