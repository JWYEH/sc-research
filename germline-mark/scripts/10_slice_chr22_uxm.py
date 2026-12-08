#!/usr/bin/env python
"""GermlineMark vertical slice: UXM U250 markers on chr22, end-to-end to P1.

Steps: extract marker CpGs (hg38) -> matched background (CpG n, length, GC, CpG o/e,
CGI, expected mutation rate / CpG-transition rate) -> remote-tabix gnomAD v4.1 genomes
+ 1000G 30x chr22 -> frequency rule -> classify A/B/C/D -> P1-binary, P1-perCpG by polarity.

Run from germline-mark/:  .venv/bin/python scripts/10_slice_chr22_uxm.py
Only remote tabix range queries are made (no full VCF downloads).
"""
import gzip, json, os, random, sys, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd, pysam

CHR = "chr22"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = lambda *p: os.path.join(ROOT, *p)
GNOMAD = "https://storage.googleapis.com/gcp-public-data--gnomad/release/4.1/vcf/genomes/gnomad.genomes.v4.1.sites.chr22.vcf.bgz"
GNOMAD_TBI = D("data/gnomad/gnomad.genomes.v4.1.sites.chr22.vcf.bgz.tbi")
KG = ("https://ftp.1000genomes.ebi.ac.uk/vol1/ftp/data_collections/1000G_2504_high_coverage/working/"
      "20220422_3202_phased_SNV_INDEL_SV/1kGP_high_coverage_Illumina.chr22.filtered.SNV_INDEL_SV_phased_panel.vcf.gz")
KG_TBI = D("data/1kg/1kGP_high_coverage_Illumina.chr22.filtered.SNV_INDEL_SV_phased_panel.vcf.gz.tbi")
FASTA = D("data/ref/chr22.fa")
MU = D("data/mutrate/supplementary_dataset_10_mutation_rates.tsv.gz")
CGI = D("data/misc/cpgIslandExt.hg38.txt.gz")
OUT = D("results/slice_chr22"); FIG = D("figures")
CACHE = D("data/slice_cache"); os.makedirs(OUT, exist_ok=True); os.makedirs(CACHE, exist_ok=True)
GRPMAX_GROUPS = ["afr", "amr", "eas", "nfe", "sas"]          # gnomAD grpmax: excl. ami, asj, fin, mid, remaining
ALL_GROUPS = GRPMAX_GROUPS + ["ami", "asj", "fin", "mid", "remaining"]
KG_SUPER = ["AFR", "AMR", "EAS", "EUR", "SAS"]
K_MATCH, N_CAND, N_ITER, SEED = 5, 6000, 2000, 20261208
rng = np.random.default_rng(SEED); random.seed(SEED)
COMP = str.maketrans("ACGT", "TGCA")
rc = lambda s: s.translate(COMP)[::-1]
fa = pysam.FastaFile(FASTA); CHRLEN = fa.get_reference_length(CHR)
SEQ = fa.fetch(CHR).upper()

# ---------- mutation-rate table (Karczewski 2020 Supp Data 10) ----------
mu_t = pd.read_csv(MU, sep="\t")
MUD = {(r.context, r.alt, int(r.methylation_level)): r.mu_snp for r in mu_t.itertuples()}

def site_mu(i, cgi_mask):
    """Sum of SNV rates at 0-based pos i (all 3 alts); CpG transition rate separately."""
    ctx = SEQ[i-1:i+2]
    if len(ctx) != 3 or "N" in ctx: return 0.0, 0.0
    c, flip = (ctx, False) if ctx[1] in "AC" else (rc(ctx), True)
    tot = cpg_ti = 0.0
    for alt in "ACGT":
        if alt == c[1]: continue
        is_cpg_ti = c[1] == "C" and c[2] == "G" and alt == "T"
        lvl = (0 if cgi_mask[i] else 2) if is_cpg_ti else 0   # methylation proxy: CGI->low, else high (FLAG)
        m = MUD.get((c, alt, lvl), MUD.get((c, alt, 0), 0.0))
        tot += m
        if is_cpg_ti: cpg_ti += m
    return tot, cpg_ti

# ---------- CGI mask ----------
cgi = pd.read_csv(CGI, sep="\t", header=None, usecols=[1, 2, 3], names=["chr", "s", "e"])
cgi = cgi[cgi.chr == CHR]
CGIMASK = np.zeros(CHRLEN, dtype=bool)
for s, e in zip(cgi.s, cgi.e): CGIMASK[s:e] = True

def features(s0, e0):
    seq = SEQ[s0:e0]; L = e0 - s0
    n_cg = seq.count("CG"); gc = (seq.count("G") + seq.count("C")) / L
    c, g = seq.count("C"), seq.count("G")
    oe = n_cg * L / (c * g) if c and g else 0.0
    mus = [site_mu(i, CGIMASK) for i in range(s0, e0)]
    mu_tot = sum(m[0] for m in mus); mu_ti = sum(m[1] for m in mus)
    cpg_pos = [s0 + j for j in range(L - 1) if seq[j:j+2] == "CG"]
    # CpG trinucleotide composition: share of CpGs in ACG/TCG (5' A/T; most mutable) context
    frac_wcg = np.mean([SEQ[p-1] in "AT" for p in cpg_pos]) if cpg_pos else np.nan
    return dict(length=L, n_cpg=n_cg, gc=gc, cpg_oe=oe, cgi=bool(CGIMASK[s0:e0].any()),
                mu_per_bp=mu_tot / L, mu_cpg_ti_per_cpg=(mu_ti / n_cg if n_cg else 0.0),
                frac_wCG=frac_wcg, has_N="N" in seq)

# ---------- 1. markers ----------
m = pd.read_csv(D("data/uxm/Markers.U250.hg38.tsv"), sep="\t")
m = m[m["#chr"] == CHR].copy()
# UXM/wgbstools coords: 1-based inclusive (start = C of first CpG) -> 0-based half-open
m["s0"] = m["start"] - 1; m["e0"] = m["end"]
m["polarity"] = m["direction"]  # all 'U' for U250
assert all(SEQ[s:e].count("CG") == int(n[:-4]) for s, e, n in zip(m.s0, m.e0, m.lenCpG)), "CpG count mismatch"
mf = pd.DataFrame([features(s, e) for s, e in zip(m.s0, m.e0)], index=m.index)
markers = pd.concat([m[["#chr", "s0", "e0", "target", "polarity", "bg_mean", "tg_mean"]].rename(columns={"#chr": "chr"}), mf], axis=1)
markers["id"] = [f"M{i}" for i in range(len(markers))]
print(f"[1] chr22 UXM markers: {len(markers)}", flush=True)

# ---------- 2. background candidates + matching ----------
excl = np.zeros(CHRLEN, dtype=bool)
for s, e in zip(markers.s0, markers.e0): excl[max(0, s-1000):e+1000] = True
lens = markers.length.values; cands = []; tries = 0
while len(cands) < N_CAND and tries < N_CAND * 200:
    tries += 1
    L = int(rng.choice(lens)); s = int(rng.integers(10_500_000, CHRLEN - L - 1))
    if excl[s:s+L].any(): continue
    seq = SEQ[s:s+L]
    if "N" in seq or seq.count("CG") < 5: continue      # UXM markers have >=5 CpGs
    cands.append((s, s + L))
cf = pd.DataFrame([dict(s0=s, e0=e, **features(s, e)) for s, e in cands])
print(f"[2] background candidates: {len(cf)} (tries {tries})", flush=True)
MATCH_COLS = ["n_cpg", "length", "gc", "cpg_oe", "mu_per_bp", "mu_cpg_ti_per_cpg", "frac_wCG"]
def z(df, ref):
    X = df[MATCH_COLS].copy(); X["n_cpg"] = np.log(X.n_cpg); X["length"] = np.log(X.length)
    R = ref[MATCH_COLS].copy(); R["n_cpg"] = np.log(R.n_cpg); R["length"] = np.log(R.length)
    return ((X - R.mean()) / R.std()).fillna(0).values
Zm, Zc = z(markers, pd.concat([markers, cf])), z(cf, pd.concat([markers, cf]))
used = set(); pairs = []
for i in rng.permutation(len(markers)):             # greedy NN within CGI stratum, w/o replacement
    ok = np.where((cf.cgi.values == markers.cgi.values[i]))[0]
    ok = np.array([j for j in ok if j not in used])
    d = ((Zc[ok] - Zm[i]) ** 2).sum(1); best = ok[np.argsort(d)[:K_MATCH]]
    used.update(best.tolist()); pairs += [(markers.id.values[i], int(j)) for j in best]
bg = cf.loc[sorted(used)].copy(); bg["id"] = [f"B{j}" for j in bg.index]
pairmap = pd.DataFrame(pairs, columns=["marker", "cand"]); pairmap["bg"] = "B" + pairmap.cand.astype(str)
bal = pd.DataFrame({"markers": markers[MATCH_COLS + ["cgi"]].astype(float).mean(),
                    "matched_bg": bg[MATCH_COLS + ["cgi"]].astype(float).mean(),
                    "all_candidates": cf[MATCH_COLS + ["cgi"]].astype(float).mean()})
bal["std_diff_matched"] = (bal.markers - bal.matched_bg) / pd.concat([markers, bg])[MATCH_COLS + ["cgi"]].astype(float).std()
bal.to_csv(f"{OUT}/background_balance.tsv", sep="\t", float_format="%.4g")
print(bal.round(4).to_string(), flush=True)

# ---------- 3. remote tabix ----------
def fetch_regions(regions, kind):
    cache = f"{CACHE}/{kind}.jsonl"
    done = {}
    if os.path.exists(cache):
        for l in open(cache): r = json.loads(l); done[r["id"]] = r["v"]
    todo = [r for r in regions if r[0] not in done]
    def worker(chunk):
        vf = (pysam.VariantFile(GNOMAD, index_filename=GNOMAD_TBI) if kind == "gnomad"
              else pysam.VariantFile(KG, index_filename=KG_TBI))
        out = []
        for rid, s0, e0 in chunk:
            vs = []
            for _ in range(3):
                try:
                    vs = []
                    for rec in vf.fetch(CHR, max(0, s0 - 60), e0 + 1):   # pad for deletions spanning in
                        for ai, alt in enumerate(rec.alts or ()):
                            if kind == "gnomad":
                                inf = rec.info
                                g = {k: [inf.get(f"AC_{k}", (0,))[0] if isinstance(inf.get(f"AC_{k}"), tuple) else inf.get(f"AC_{k}", 0),
                                         inf.get(f"AN_{k}", 0)] for k in ALL_GROUPS}
                                vs.append(dict(pos=rec.pos, ref=rec.ref, alt=alt, filt=list(rec.filter.keys()), grp=g))
                            else:
                                inf = rec.info
                                gv = lambda k: (inf.get(k)[ai] if isinstance(inf.get(k), tuple) else inf.get(k, 0)) or 0
                                ac = sum(gv(f"AC_{p}_unrel") for p in KG_SUPER)
                                an = sum((inf.get(f"AN_{p}_unrel") or 0) for p in KG_SUPER)
                                vs.append(dict(pos=rec.pos, ref=rec.ref, alt=alt, ac_unrel=int(ac), an_unrel=int(an),
                                               sv=alt.startswith("<") or abs(len(alt) - len(rec.ref)) >= 50))
                    break
                except Exception as ex:
                    time.sleep(2); vf = (pysam.VariantFile(GNOMAD, index_filename=GNOMAD_TBI) if kind == "gnomad"
                                         else pysam.VariantFile(KG, index_filename=KG_TBI))
            out.append((rid, vs))
            with open(cache, "a") as fh: fh.write(json.dumps({"id": rid, "v": vs}) + "\n")
        return out
    nw = 8; chunks = [todo[i::nw] for i in range(nw)]
    t = time.time()
    with ThreadPoolExecutor(nw) as ex:
        for res in ex.map(worker, chunks):
            for rid, vs in res: done[rid] = vs
    print(f"[3] {kind}: {len(todo)} regions fetched in {time.time()-t:.0f}s", flush=True)
    return done

regions = [(r.id, int(r.s0), int(r.e0)) for r in markers.itertuples()] + [(r.id, int(r.s0), int(r.e0)) for r in bg.itertuples()]
gn = fetch_regions(regions, "gnomad"); kg = fetch_regions(regions, "kg")

# ---------- 4. frequency rules + classification ----------
def rule_new(v):   # grpmax over non-excluded groups, AC>=20 in that group, AF>1%, PASS
    if v["filt"] != ["PASS"]: return False
    best = 0.0
    for k in GRPMAX_GROUPS:
        ac, an = v["grp"][k]
        if an and ac >= 20: best = max(best, ac / an)
    return best > 0.01
def rule_old(v):   # v4: any gnomAD group AF>1%, no AC / FILTER requirement
    return any(an and ac / an > 0.01 for ac, an in v["grp"].values())

def classify(pos1, ref, alt, s0, e0):
    """Return (class, affected CpG C-positions) for a variant vs reference CpGs in [s0,e0)."""
    p = pos1 - 1
    cpgs = {i for i in range(s0, e0 - 1) if SEQ[i:i+2] == "CG"}
    if alt.startswith("<") or "*" in alt: return "SV", set()
    if len(ref) == 1 and len(alt) == 1:
        if p in cpgs:          # C of CpG
            return ("A" if alt == "T" else "B"), {p}
        if p - 1 in cpgs:      # G of CpG
            return ("A" if alt == "A" else "B"), {p - 1}
        if s0 <= p < e0 and ((alt == "C" and SEQ[p+1] == "G") or (alt == "G" and SEQ[p-1] == "C")):
            return "C", set()
        return ("D" if s0 <= p < e0 else None), set()
    # indel / MNV: affected ref bases are p+1 .. p+len(ref)-1 (deletion) or the anchor junction
    if len(ref) > len(alt) or (len(ref) > 1 and len(ref) == len(alt)):
        span = set(range(p + (1 if len(alt) == 1 else 0), p + len(ref)))
        hit = {c for c in cpgs if c in span or c + 1 in span}
        if hit: return "B", hit
        return ("D" if any(s0 <= q < e0 for q in span) else None), set()
    # insertion after anchor p: splits CpG if SEQ[p]=='C' and SEQ[p+1]=='G'
    if p in cpgs: return "B", {p}
    if s0 <= p < e0:
        ins = alt[1:]
        if "CG" in alt + SEQ[p+1] : return "C", set()
        return "D", set()
    return None, set()

rows = []
for rid, s0, e0 in regions:
    kgi = {(v["pos"], v["ref"], v["alt"]): v for v in kg.get(rid, [])}
    for v in gn.get(rid, []):
        cls, hit = classify(v["pos"], v["ref"], v["alt"], s0, e0)
        if cls is None: continue
        k = kgi.get((v["pos"], v["ref"], v["alt"]))
        rows.append(dict(id=rid, pos=v["pos"], ref=v["ref"], alt=v["alt"], cls=cls, hit=",".join(map(str, sorted(hit))),
                         new=rule_new(v), old=rule_old(v), in1kg=bool(k and k["ac_unrel"] > 0),
                         af1kg=(k["ac_unrel"] / k["an_unrel"] if k and k["an_unrel"] else np.nan), pass_=v["filt"] == ["PASS"]))
    for v in kg.get(rid, []):
        if v["sv"]: rows.append(dict(id=rid, pos=v["pos"], ref=v["ref"][:10], alt=v["alt"][:20], cls="SV1kg", hit="", new=False,
                                     old=False, in1kg=True, af1kg=v["ac_unrel"] / max(1, v["an_unrel"]), pass_=True))
V = pd.DataFrame(rows); V["joint"] = V.new & V.in1kg
V.to_csv(f"{CACHE}/variants_classified.tsv", sep="\t", index=False)  # full table (~9 MB) stays local
V[V.old | V.new | V.joint | (V.cls == "SV1kg")].to_csv(f"{OUT}/variants_common.tsv", sep="\t", index=False)

# ---------- 5. per-region P1 ----------
allreg = pd.concat([markers.assign(set="marker"), bg.assign(set="background", polarity="U")], ignore_index=True)
def per_region(rule):
    out = {}
    for rid, g in V[V[rule]].groupby("id"):
        ab = g[g.cls.isin(["A", "B"])]
        hit = set()
        for h in ab.hit: hit |= {int(x) for x in h.split(",") if x}
        out[rid] = dict(anyA=(g.cls == "A").any(), anyB=(g.cls == "B").any(), anyC=(g.cls == "C").any(),
                        anyAB=len(ab) > 0, n_cpg_hit=len(hit))
    return out
summ = []
pair_m = pairmap.groupby("marker").bg.apply(list).to_dict()
for rule in ["joint", "new", "old"]:
    pr = per_region(rule)
    for col in ["anyA", "anyB", "anyC", "anyAB", "n_cpg_hit"]:
        allreg[f"{rule}_{col}"] = [pr.get(i, {}).get(col, 0) for i in allreg.id]
    allreg[f"{rule}_perCpG"] = allreg[f"{rule}_n_cpg_hit"] / allreg.n_cpg
    M = allreg[allreg.set == "marker"].set_index("id"); B = allreg[allreg.set == "background"].set_index("id")
    for metric in ["anyAB", "anyA", "anyB", "anyC", "perCpG"]:
        col = f"{rule}_{metric}"; obs = M[col].astype(float).mean()
        bgmat = np.array([[B.loc[b, col] for b in pair_m[i]] for i in M.index], dtype=float)  # n x K
        null = np.array([bgmat[np.arange(len(M)), rng.integers(0, K_MATCH, len(M))].mean() for _ in range(N_ITER)])
        boot = np.array([M[col].astype(float).values[rng.integers(0, len(M), len(M))].mean() for _ in range(N_ITER)])
        p = min(1.0, 2 * min((null >= obs).mean(), (null <= obs).mean()) + 1 / (N_ITER + 1))
        summ.append(dict(rule=rule, metric=metric, polarity="U", n_markers=len(M), n_bg=len(B), marker_value=obs,
                         marker_ci_lo=np.quantile(boot, .025), marker_ci_hi=np.quantile(boot, .975),
                         bg_value=bgmat.mean(), bg_null_lo=np.quantile(null, .025), bg_null_hi=np.quantile(null, .975),
                         ratio=obs / bgmat.mean() if bgmat.mean() else np.nan, p_two_sided=p))
S = pd.DataFrame(summ); S.to_csv(f"{OUT}/summary_P1.tsv", sep="\t", index=False, float_format="%.4g")
allreg.drop(columns=["has_N"]).to_csv(f"{OUT}/regions_chr22.tsv", sep="\t", index=False, float_format="%.4g")
print(S[S.metric.isin(["anyAB", "anyA", "anyB", "anyC", "perCpG"])].round(4).to_string(), flush=True)

# ---------- 6. QC / pipeline diagnostics ----------
gv = V[~V.cls.isin(["SV1kg"])]
qc = dict(
    n_markers=len(markers), n_bg=len(bg), n_candidates=len(cf),
    gnomad_records=int(len(gv)), gnomad_nonpass_frac=float((~gv.pass_).mean()),
    common_old_rule=int(gv.old.sum()), common_new_rule=int(gv.new.sum()), common_joint=int(gv.joint.sum()),
    new_rule_in_1kg_frac=float(gv[gv.new].in1kg.mean()) if gv.new.any() else None,
    old_not_new=int((gv.old & ~gv.new).sum()),
    markers_with_1kg_SV=int(V[(V.cls == "SV1kg") & V.id.str.startswith("M")].id.nunique()),
    bg_with_1kg_SV=int(V[(V.cls == "SV1kg") & V.id.str.startswith("B")].id.nunique()),
    marker_bg_mean_median=float(markers.bg_mean.median()))
json.dump(qc, open(f"{OUT}/qc.json", "w"), indent=1); print(qc)

# ---------- 7. figure ----------
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 2, figsize=(9, 3.6))
sj = S[S.rule == "joint"].set_index("metric")
mets = ["anyAB", "anyA", "anyB", "anyC"]; x = np.arange(len(mets)); w = .38
ax[0].bar(x - w/2, [sj.loc[k, "marker_value"] * 100 for k in mets], w, label=f"UXM markers (n={len(markers)})", color="#c0392b",
          yerr=[[100*(sj.loc[k, "marker_value"] - sj.loc[k, "marker_ci_lo"]) for k in mets], [100*(sj.loc[k, "marker_ci_hi"] - sj.loc[k, "marker_value"]) for k in mets]])
ax[0].bar(x + w/2, [sj.loc[k, "bg_value"] * 100 for k in mets], w, label=f"matched background (k={K_MATCH})", color="#7f8c8d",
          yerr=[[100*(sj.loc[k, "bg_value"] - sj.loc[k, "bg_null_lo"]) for k in mets], [100*(sj.loc[k, "bg_null_hi"] - sj.loc[k, "bg_value"]) for k in mets]])
ax[0].set_xticks(x, ["A or B", "A\ndestroy-mimic", "B\ndestroy-other", "C create\n(exploratory)"], fontsize=8)
for i, k in enumerate(mets): ax[0].text(i, 2 + 100 * max(sj.loc[k, "marker_ci_hi"], sj.loc[k, "bg_null_hi"]), f"p={sj.loc[k,'p_two_sided']:.2g}", ha="center", fontsize=7)
ax[0].set_ylabel("% regions with >=1 common variant"); ax[0].legend(fontsize=7); ax[0].set_title("P1-binary (joint gnomAD grpmax + 1000G rule)", fontsize=9)
Mv = allreg[allreg.set == "marker"].joint_perCpG * 100; Bv = allreg[allreg.set == "background"].joint_perCpG * 100
ax[1].hist([Mv, Bv], bins=np.arange(0, 45, 5), density=True, label=["markers", "background"], color=["#c0392b", "#7f8c8d"])
ax[1].set_xlabel("% CpGs hit by common A/B variant (P1-perCpG)"); ax[1].set_ylabel("density"); ax[1].legend(fontsize=7)
ax[1].set_title(f"P1-perCpG: mean {Mv.mean():.1f}% vs {Bv.mean():.1f}%", fontsize=9)
fig.suptitle("GermlineMark vertical slice: UXM U250, chr22, hg38 (polarity U)", fontsize=10); fig.tight_layout()
fig.savefig(f"{FIG}/slice_chr22_uxm_P1.png", dpi=130); print("done")
