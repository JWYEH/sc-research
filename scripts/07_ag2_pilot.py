"""AG2 pilot: score matched positives/negatives under matched vs mismatched condition.
AG outputs are non-commercial and must not be used to train other ML models."""
import os, time, numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score, average_precision_score
from alphagenome.data import genome
from alphagenome.models.v2 import dna_client, variant_scorers as vs
COLO, MONO = "UBERON:0001052_CL:0011108", "UBERON:0002116_CL:0000576"
PLAN = {"QTD000796": (COLO, MONO), "QTD000773": (MONO, COLO)}
rng = np.random.default_rng(0)
d = pd.read_csv("results/eval_set_v2.tsv.gz", sep="\t")
rows = []
for ds in PLAN:
    x = d[d.dataset_id == ds]
    pos = x[x.label == 1]; pos = pos[pos.variant.isin(x[x.label == 0].matched_to)]
    pos = pos.sample(50, random_state=0)
    neg = x[(x.label == 0) & x.matched_to.isin(pos.variant)].groupby("matched_to").head(2)
    rows.append(pd.concat([pos, neg]))
ev = pd.concat(rows).reset_index(drop=True)
m = dna_client.create(os.environ["ALPHAGENOME_API_KEY"])
sc = [vs.RECOMMENDED_VARIANT_SCORERS["SC_GENE_EXPRESSION"]]
out, t0 = [], time.time()
for i, r in ev.iterrows():
    ch, p, ref, alt = r.variant.split("_")
    v = genome.Variant(chromosome=ch, position=int(p), reference_bases=ref, alternate_bases=alt)
    iv = v.reference_interval.resize(dna_client.SEQUENCE_LENGTH_1MB)
    for kind, cond in zip(("matched", "mismatched"), PLAN[r.dataset_id]):
        s = np.nan
        try:
            a = m.score_variant(iv, v, condition=cond, variant_scorers=sc)[0]
            g = a.obs.gene_id.str.split(".").str[0] == r.gene_id
            if g.any(): s = float(np.nanmean(a.X[g.values]))
        except Exception as e:
            print("ERR", r.variant, kind, e, flush=True)
        out.append(dict(row=i, kind=kind, condition=cond, score=s))
    if i % 25 == 0: print(i, len(ev), round(time.time() - t0), flush=True)
sc_df = pd.DataFrame(out).merge(ev, left_on="row", right_index=True)
sc_df.to_csv("results/ag2_pilot_scores.tsv.gz", sep="\t", index=False)
res = []
for (ds, kind), g in sc_df.groupby(["dataset_id", "kind"]):
    g = g.dropna(subset=["score"])
    res.append(dict(dataset_id=ds, sample_group=g.sample_group.iloc[0], kind=kind, n_pos=int(g.label.sum()),
                    n_neg=int((g.label == 0).sum()), auroc=roc_auc_score(g.label, g.score.abs()),
                    auprc=average_precision_score(g.label, g.score.abs()), base_rate=g.label.mean()))
res = pd.DataFrame(res); res.to_csv("results/ag2_pilot_summary.tsv", sep="\t", index=False)
print(res.to_string()); print("calls", len(out), "sec", round(time.time() - t0), "missing", sc_df.score.isna().sum())
