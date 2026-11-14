# Step 5: locus-cluster bootstrap CIs for the AG2 pilot (no new AG2 calls)
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from sklearn.metrics import roc_auc_score, average_precision_score
d = pd.read_csv("results/ag2_pilot_scores.tsv.gz", sep="\t").dropna(subset=["score"])
d["abs"] = d.score.abs()
rng = np.random.default_rng(0); B = 2000; rows = []; boots = {}
def pairwise(g):  # within-locus: fraction of (pos, neg) pairs where pos |score| > neg
    acc = []
    for _, s in g.groupby("matched_to"):
        p = s[s.label == 1]["abs"].values; n = s[s.label == 0]["abs"].values
        if len(p) and len(n): acc += [(pp > nn) + 0.5 * (pp == nn) for pp in p for nn in n]
    return np.mean(acc) if acc else np.nan
for ds, g0 in d.groupby("sample_group"):
    loci = g0.matched_to.unique()
    for kind, g in g0.groupby("kind"):
        idx = {l: s for l, s in g.groupby("matched_to")}
        au, ap, pw = [], [], []
        for b in range(B):
            s = pd.concat([idx[l] for l in rng.choice(loci, len(loci)) if l in idx])
            if s.label.nunique() < 2: continue
            au.append(roc_auc_score(s.label, s["abs"])); ap.append(average_precision_score(s.label, s["abs"]))
        boots[(ds, kind)] = np.array(au)
        rows.append(dict(sample_group=ds, kind=kind, n_loci=g.matched_to.nunique(),
            auroc=roc_auc_score(g.label, g["abs"]), auroc_lo=np.percentile(au, 2.5), auroc_hi=np.percentile(au, 97.5),
            auprc=average_precision_score(g.label, g["abs"]), auprc_lo=np.percentile(ap, 2.5), auprc_hi=np.percentile(ap, 97.5),
            within_locus_acc=pairwise(g)))
    # paired difference matched - mismatched, same locus resample
    gm = {l: s for l, s in g0[g0.kind == "matched"].groupby("matched_to")}
    gx = {l: s for l, s in g0[g0.kind == "mismatched"].groupby("matched_to")}
    common = [l for l in loci if l in gm and l in gx]; diff = []
    for b in range(B):
        pick = rng.choice(common, len(common))
        a = pd.concat([gm[l] for l in pick]); c = pd.concat([gx[l] for l in pick])
        if a.label.nunique() < 2 or c.label.nunique() < 2: continue
        diff.append(roc_auc_score(a.label, a["abs"]) - roc_auc_score(c.label, c["abs"]))
    diff = np.array(diff)
    rows.append(dict(sample_group=ds, kind="delta(matched-mismatched)", n_loci=len(common),
        auroc=np.median(diff), auroc_lo=np.percentile(diff, 2.5), auroc_hi=np.percentile(diff, 97.5),
        p_one_sided=float((diff <= 0).mean())))
out = pd.DataFrame(rows); out.to_csv("results/ag2_pilot_ci.tsv", sep="\t", index=False)
print(out.round(3).to_string())
fig, ax = plt.subplots(figsize=(6, 3.6))
sub = out[out.kind != "delta(matched-mismatched)"].reset_index(drop=True)
for i, r in sub.iterrows():
    c = "tab:blue" if r.kind == "matched" else "tab:gray"
    ax.errorbar(r.auroc, i, xerr=[[r.auroc - r.auroc_lo], [r.auroc_hi - r.auroc]], fmt="o", color=c, capsize=3)
ax.set_yticks(range(len(sub))); ax.set_yticklabels(sub.sample_group + " / " + sub.kind)
ax.axvline(0.5, ls="--", c="k", lw=0.8); ax.set_xlabel("AUROC (|AG2 score|), 95% locus-bootstrap CI")
ax.set_title("AG2 pilot: matched vs mismatched cell-type condition", fontsize=9)
plt.tight_layout(); plt.savefig("figures/08_ag2_pilot_ci.png", dpi=150)
