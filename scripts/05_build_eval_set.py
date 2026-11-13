"""Build the evaluation set: positives = PIP>0.9 variant-gene pairs per IBDverse dataset;
negatives = same dataset + same gene credible-set variants with PIP<0.01 (and max PIP<0.05 in every dataset),
nearest in position to the positive (LD-hard, locus-matched). Attach mapped AG2 condition."""
import glob, os, pandas as pd, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
cols = ["gene_id","variant","position","cs_id","pip","beta"]
d = pd.concat([pd.read_parquet(f, columns=cols).assign(dataset_id=os.path.basename(f).split(".")[0])
               for f in sorted(glob.glob("data/ibdverse_cs/*.parquet"))])
d = d[d.variant.str.match(r"^chr[0-9XY]+_\d+_[ACGT]_[ACGT]$")]  # SNVs only
maxpip = d.groupby(["variant","gene_id"]).pip.max()
d["maxpip"] = d.set_index(["variant","gene_id"]).index.map(maxpip)
pos = d[d.pip > 0.9].copy()
negpool = d[(d.pip < 0.01) & (d.maxpip < 0.05)]
rows = []
for (ds, g), p in pos.groupby(["dataset_id","gene_id"]):
    pool = negpool[(negpool.dataset_id == ds) & (negpool.gene_id == g)]
    used = set()
    for _, r in p.iterrows():
        rows.append(dict(r, label=1, pair=f"{ds}|{r.variant}|{g}"))
        cand = pool[~pool.variant.isin(used)]
        if len(cand):
            n = cand.iloc[(cand.position - r.position).abs().argsort()[:1]].iloc[0]
            used.add(n.variant); rows.append(dict(n, label=0, pair=f"{ds}|{r.variant}|{g}"))
ev = pd.DataFrame(rows)
mp = pd.read_csv("results/ibdverse_to_ag2_conditions.tsv", sep="\t")[["dataset_id","sample_group","ag2_condition","ag2_name","match"]]
ev = ev.merge(mp, on="dataset_id", how="left")
ev = ev[ev.ag2_condition.notna()]
ev.to_csv("results/eval_set_v1.tsv.gz", sep="\t", index=False)
paired = ev.groupby("pair").label.nunique().eq(2).sum()
s = ev.groupby("label").agg(rows=("variant","size"), uniq_variants=("variant","nunique"), genes=("gene_id","nunique"), datasets=("dataset_id","nunique"))
print(s); print("matched pairs:", paired)
dist = ev[ev.label==0].merge(ev[ev.label==1][["pair","position"]], on="pair", suffixes=("","_pos"))
dd = (dist.position - dist.position_pos).abs()
print("neg-pos distance bp median/IQR:", dd.median(), dd.quantile([.25,.75]).tolist())
fig, ax = plt.subplots(1, 2, figsize=(9, 3.2))
ax[0].hist(np.log10(dd + 1), bins=40, color="#4477aa"); ax[0].set_xlabel("log10 |neg - pos| distance (bp)"); ax[0].set_title("Negative-positive distance")
t = ev[ev.label==1].ag2_name.str.split(" ").str[0].value_counts()
ax[1].bar(t.index, t.values, color="#cc6677"); ax[1].set_title("Positives by AG2 tissue condition")
plt.tight_layout(); plt.savefig("figures/05_eval_set_v1.png", dpi=150)
