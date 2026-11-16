"""Summary-statistic definition of the stimulation x state interaction (no AG2 calls).

For each Catalogue same-cell-type pair (stim vs unstim; see script 09 PAIRS):
  candidates = lead variant (max PIP) of every SuSiE 95% CS in the stim dataset
               and in the paired unstim dataset (symmetry)
  for each candidate variant-gene pair tested in both full sumstats:
      z_int      = (b_stim - b_uns) / sqrt(se_s^2 + se_u^2)
      z_int_corr = (b_stim - b_uns) / sqrt(se_s^2 + se_u^2 - 2 rho se_s se_u)
  rho = correlation of (z_stim, z_uns) on null variant-gene pairs (|z|<1 in both,
        deterministic position subsample), corrected for the |z|<1 truncation by
        simulation; the raw truncated estimate and a |z|<2 version are reported.
  collapse to one lead per gene per pair (min p_int among the gene's candidates)
  stim-specific: BH FDR (per pair, across genes) < 5/10/20 %, |b_stim| > |b_uns|
  shared:        p_stim < 1e-5 and p_uns < 1e-5 and p_int > 0.5
TenK10K PIP>0.9 variants (Zenodo 18221260) removed from candidates in the
"after" counts.

Full sumstats (r8 *.all.parquet, 2-5 GB each, sorted by position) are fetched
with parallel HTTP range requests into a sparse local file: only the key
columns of every row group, then beta/se only for row groups that contain a
candidate. The extracted rows are cached in data/sumstats10/ and the sparse
file is deleted.
"""
from __future__ import annotations
import os, sys, struct, time, importlib.util
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd, requests
import pyarrow.parquet as pq, pyarrow.compute as pc
from scipy import stats
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
spec = importlib.util.spec_from_file_location("s09", "scripts/09_interaction_feasibility.py")
s09 = importlib.util.module_from_spec(spec); spec.loader.exec_module(s09)
PAIRS, load_tenk = s09.PAIRS, s09.load_tenk10k_variants
SS = "https://ftp.ebi.ac.uk/pub/databases/spot/eQTL/r8_beta/sumstats/{s}/{d}/{d}.all.parquet"
CACHE = "data/sumstats10"; TMP = "data/sumstats10/_tmp.parquet"
KEYCOLS = ["molecular_trait_id", "chromosome", "position", "ref", "alt"]
NULL_MOD = 37  # keep positions with pos % 37 == 0 as the null sample
os.makedirs(CACHE, exist_ok=True)
sess_local = {}

def _get(url, a, b):
    import threading
    s = sess_local.setdefault(threading.get_ident(), requests.Session())
    for k in range(6):
        try:
            r = s.get(url, headers={"Range": f"bytes={a}-{b-1}"}, timeout=120)
            if r.status_code == 206 and len(r.content) == b - a:
                return a, r.content
        except Exception:
            pass
        time.sleep(2 * (k + 1))
    raise RuntimeError(f"range failed {url} {a}-{b}")

def fetch_ranges(url, path, ranges, piece=4 << 20, workers=32):
    jobs = []
    for a, b in ranges:
        for x in range(a, b, piece):
            jobs.append((x, min(b, x + piece)))
    fd = os.open(path, os.O_RDWR)
    with ThreadPoolExecutor(workers) as ex:
        for a, data in ex.map(lambda j: _get(url, *j), jobs):
            os.pwrite(fd, data, a)
    os.close(fd)
    return sum(b - a for a, b in jobs)

def chunk_span(rg, cols):
    idx = {rg.column(j).path_in_schema: j for j in range(rg.num_columns)}
    a = b = None
    for c in cols:
        m = rg.column(idx[c])
        st = m.dictionary_page_offset if m.dictionary_page_offset is not None else m.data_page_offset
        en = st + m.total_compressed_size
        a = st if a is None else min(a, st); b = en if b is None else max(b, en)
    return a, b

def leads(cs):
    t = cs.sort_values("pip", ascending=False).drop_duplicates("cs_id")
    return t[["molecular_trait_id", "variant", "chromosome", "position", "cs_id", "pip"]]

def load_cs(study, ds):
    p = f"{s09.CS_DIRS[study]}/{ds}.credible_sets.parquet"
    if os.path.getsize(p) < 1000:
        return pd.DataFrame(columns=["molecular_trait_id", "variant", "chromosome", "position", "cs_id", "pip"])
    return pq.read_table(p).to_pandas()

def extract(study, ds, cand):
    """cand: DataFrame molecular_trait_id, variant. Returns cached rows."""
    out = f"{CACHE}/{ds}.parquet"
    if os.path.exists(out):
        return pd.read_parquet(out)
    url = SS.format(s=study, d=ds)
    t0 = time.time()
    size = int(requests.head(url, timeout=60).headers["Content-Length"])
    tail = _get(url, size - 8, size)[1]
    flen = struct.unpack("<i", tail[:4])[0]
    with open(TMP, "wb") as f:
        f.truncate(size)
    nb = fetch_ranges(url, TMP, [(size - 8 - flen, size)])
    pf = pq.ParquetFile(TMP); md = pf.metadata
    nb += fetch_ranges(url, TMP, [chunk_span(md.row_group(i), KEYCOLS) for i in range(md.num_row_groups)])
    keys = set(zip(cand.molecular_trait_id, cand.variant))
    cpos = set(zip(cand.variant.str.split("_").str[0].str[3:], cand.variant.str.split("_").str[1].astype(int)))
    hit = []
    for i in range(md.num_row_groups):
        k = pf.read_row_group(i, columns=["chromosome", "position"]).to_pandas()
        if any((c, p) in cpos for c, p in zip(k.chromosome, k.position)):
            hit.append(i)
    nb += fetch_ranges(url, TMP, [chunk_span(md.row_group(i), ["beta", "se"]) for i in hit])
    pf = pq.ParquetFile(TMP)
    parts = []
    for i in hit:
        t = pf.read_row_group(i, columns=KEYCOLS + ["beta", "se"]).to_pandas()
        t["variant"] = "chr" + t.chromosome + "_" + t.position.astype(str) + "_" + t.ref + "_" + t.alt
        is_c = pd.Series([k in keys for k in zip(t.molecular_trait_id, t.variant)], index=t.index)
        is_n = (t.position % NULL_MOD == 0) & (t.ref.str.len() == 1) & (t.alt.str.len() == 1)
        t = t[is_c | is_n].copy(); t["is_cand"] = is_c[t.index]
        parts.append(t[["molecular_trait_id", "variant", "beta", "se", "is_cand"]])
    res = pd.concat(parts, ignore_index=True)
    res["n_genes_tested"] = len(set().union(*[set(pf.read_row_group(i, columns=["molecular_trait_id"]).column(0).unique().to_pylist()) for i in range(md.num_row_groups)]))
    res.to_parquet(out, index=False)
    os.remove(TMP)
    print(f"  {ds}: {size/1e9:.2f} GB file, fetched {nb/1e9:.2f} GB, {len(hit)}/{md.num_row_groups} row groups, "
          f"{int(res.is_cand.sum())} candidate rows, {time.time()-t0:.0f}s", flush=True)
    return res

def trunc_corr_correct(r_obs, lim=1.0, n=400000, seed=1):
    """Invert the attenuation of a bivariate-normal correlation by |x|,|y|<lim."""
    rng = np.random.default_rng(seed)
    grid = np.linspace(-0.95, 0.95, 77); obs = []
    x0, e = rng.standard_normal(n), rng.standard_normal(n)
    for r in grid:
        y = r * x0 + np.sqrt(1 - r * r) * e
        m = (np.abs(x0) < lim) & (np.abs(y) < lim)
        obs.append(np.corrcoef(x0[m], y[m])[0, 1])
    return float(np.interp(r_obs, obs, grid))

def bh(p):
    p = np.asarray(p); n = len(p)
    if n == 0: return p
    o = np.argsort(p); q = p[o] * n / np.arange(1, n + 1)
    q = np.minimum.accumulate(q[::-1])[::-1]; out = np.empty(n); out[o] = np.minimum(q, 1); return out

def main():
    analyze = "--analyze" in sys.argv  # use cached extracts only; skip pairs not downloaded
    only = [a for a in sys.argv[1:] if a != "--analyze"]  # optional dataset filter for staged downloads
    tenk_all, tenk_hi, _ = load_tenk("data/tenk10k/susie_summary.zip")
    # candidates per dataset = union over the pairs it is in
    pair_cand, ds_cand = {}, {}
    for study, cell, uns, stim, cond in PAIRS:
        c = pd.concat([leads(load_cs(study, stim)).assign(src="stim"),
                       leads(load_cs(study, uns)).assign(src="uns")], ignore_index=True)
        pair_cand[(study, uns, stim)] = c
        for d in (uns, stim):
            ds_cand.setdefault((study, d), []).append(c[["molecular_trait_id", "variant"]])
    ss = {}
    order = sorted(ds_cand, key=lambda k: (k[0] != "QTS000050", k[1]))
    for study, d in order:
        if only and d not in only: continue
        if analyze:
            if os.path.exists(f"{CACHE}/{d}.parquet"): ss[d] = pd.read_parquet(f"{CACHE}/{d}.parquet")
            continue
        cand = pd.concat(ds_cand[(study, d)]).drop_duplicates()
        ss[d] = extract(study, d, cand)
    if only and not analyze: return
    skipped = [(st, ce, co) for st, ce, u, sm, co in PAIRS if u not in ss or sm not in ss]
    pd.DataFrame(skipped, columns=["study", "cell_type", "stim_condition"]).to_csv(
        "results/10_pairs_not_done.tsv", sep="\t", index=False)

    rows, loci, scat = [], [], {}
    for study, cell, uns, stim, cond in PAIRS:
        if uns not in ss or stim not in ss: continue
        c = pair_cand[(study, uns, stim)]
        U, S = ss[uns], ss[stim]
        m = S.merge(U, on=["molecular_trait_id", "variant"], suffixes=("_s", "_u"))
        m = m[(m.se_s > 0) & (m.se_u > 0)]
        m["z_s"], m["z_u"] = m.beta_s / m.se_s, m.beta_u / m.se_u
        nul = m[~m.is_cand_s & ~m.is_cand_u]
        n1 = nul[(nul.z_s.abs() < 1) & (nul.z_u.abs() < 1)]
        n2 = nul[(nul.z_s.abs() < 2) & (nul.z_u.abs() < 2)]
        r1 = n1.z_s.corr(n1.z_u) if len(n1) > 100 else np.nan
        r2 = n2.z_s.corr(n2.z_u) if len(n2) > 100 else np.nan
        rho = trunc_corr_correct(r1, 1.0) if np.isfinite(r1) else 0.0
        k = m[m.is_cand_s & m.is_cand_u].copy()
        k = k.merge(c.drop_duplicates(["molecular_trait_id", "variant"])[["molecular_trait_id", "variant", "src"]],
                    on=["molecular_trait_id", "variant"])
        d = k.beta_s - k.beta_u
        k["z_int"] = d / np.sqrt(k.se_s**2 + k.se_u**2)
        k["z_int_corr"] = d / np.sqrt(np.maximum(k.se_s**2 + k.se_u**2 - 2 * rho * k.se_s * k.se_u, 1e-12))
        for z in ["z_s", "z_u", "z_int", "z_int_corr"]:
            k["p" + z[1:]] = 2 * stats.norm.sf(k[z].abs())
        k["tenk_pip90"] = k.variant.map(s09.norm_variant).isin(tenk_hi)
        k["snv"] = s09.is_snv(k.variant)
        k = k.assign(study=study, cell_type=cell, stim_condition=cond, uns_id=uns, stim_id=stim)
        if (study, uns, stim) == ("QTS000050", "QTD000914", "QTD000911") or not scat:
            scat[(study, cell, cond)] = k
        rec = dict(study=study, cell_type=cell, stim_condition=cond, uns_id=uns, stim_id=stim,
                   n_genes_tested_uns=int(U.n_genes_tested.iloc[0]), n_genes_tested_stim=int(S.n_genes_tested.iloc[0]),
                   n_cand=len(c.drop_duplicates(["molecular_trait_id", "variant"])),
                   n_cand_tested_both=len(k), n_null=len(n1), rho_trunc1_raw=r1, rho_trunc2_raw=r2, rho_corrected=rho,
                   median_se_ratio_stim_over_uns=float((k.se_s / k.se_u).median()) if len(k) else np.nan)
        for tag, kk in [("", k), ("_noTenK", k[~k.tenk_pip90])]:
            for zc in ["z_int", "z_int_corr"]:
                pcol = "p" + zc[1:]
                g = kk.sort_values(pcol).drop_duplicates("molecular_trait_id").copy()
                g["q"] = bh(g[pcol].values)
                big = g.beta_s.abs() > g.beta_u.abs()
                suf = ("" if zc == "z_int" else "_corr") + tag
                rec["genes_tested" + suf] = len(g)
                for f in (0.05, 0.10, 0.20):
                    rec[f"stim_fdr{int(f*100)}{suf}"] = int(((g.q < f) & big).sum())
                rec[f"uns_fdr5{suf}"] = int(((g.q < 0.05) & ~big).sum())
                rec[f"stim_nomp01{suf}"] = int(((g[pcol] < 0.01) & big).sum())
                sh = kk[(kk.p_s < 1e-5) & (kk.p_u < 1e-5) & (kk[pcol] > 0.5)]
                rec[f"shared{suf}"] = sh.molecular_trait_id.nunique()
                if zc == "z_int_corr":
                    g["class"] = np.where((g.q < 0.20) & big, "stim_fdr20", np.where((g.q < 0.20) & ~big, "uns_fdr20", "ns"))
                    g.loc[(g.q < 0.10) & big, "class"] = "stim_fdr10"; g.loc[(g.q < 0.05) & big, "class"] = "stim_fdr5"
                    if tag == "":
                        g["shared"] = g.molecular_trait_id.isin(sh.molecular_trait_id)
                        loci.append(g)
        rows.append(rec)
        print(f"{study} {cell} {cond}: rho_raw={r1:.3f} rho={rho:.3f} genes={rec['genes_tested_corr']} "
              f"stimFDR5={rec['stim_fdr5_corr']} FDR20={rec['stim_fdr20_corr']} shared={rec['shared_corr']}", flush=True)
    out = pd.DataFrame(rows); out.to_csv("results/10_interaction_sumstats_pairs.tsv", sep="\t", index=False)
    L = pd.concat(loci, ignore_index=True)
    keep = ["study", "cell_type", "stim_condition", "uns_id", "stim_id", "molecular_trait_id", "variant", "src", "snv",
            "tenk_pip90", "beta_s", "se_s", "beta_u", "se_u", "z_s", "z_u", "z_int", "z_int_corr", "p_int_corr", "q", "class", "shared"]
    L[keep].to_csv("results/10_interaction_sumstats_loci.tsv.gz", sep="\t", index=False)

    # unique counts per cohort
    U = []
    for study, lab in [("QTS000050", "Cytoimmgen"), ("QTS000046", "Randolph")]:
        s = L[L.study == study]
        for filt in ["all", "noTenK"]:
            t = s if filt == "all" else s[~s.tenk_pip90]
            def cnt(mask):
                x = t[mask]; return x[["molecular_trait_id", "variant"]].drop_duplicates().shape[0], x.molecular_trait_id.nunique()
            for cls, mask in [("stim_fdr5", t["class"] == "stim_fdr5"),
                              ("stim_fdr10", t["class"].isin(["stim_fdr5", "stim_fdr10"])),
                              ("stim_fdr20", t["class"].isin(["stim_fdr5", "stim_fdr10", "stim_fdr20"])),
                              ("stim_nominal_p01", (t.p_int_corr < 0.01) & (t.beta_s.abs() > t.beta_u.abs())),
                              ("shared", t.shared)]:
                nl, ng = cnt(mask)
                U.append(dict(cohort=lab, tenk_filter=filt, cls=cls, unique_loci=nl, unique_genes=ng))
    U = pd.DataFrame(U); U.to_csv("results/10_interaction_sumstats_unique.tsv", sep="\t", index=False)
    print(U.pivot_table(index=["cohort", "cls"], columns="tenk_filter", values=["unique_loci", "unique_genes"]).to_string())

    # plot
    fig = plt.figure(figsize=(14, 7.5)); ax = fig.add_axes([0.25, 0.08, 0.38, 0.84])
    o = out.iloc[::-1].reset_index(drop=True)
    lab = [f"{'Cyto' if r.study=='QTS000050' else 'Rand'} | {r.cell_type[:28]} | {r.stim_condition.replace('anti-CD3/CD28 ','aCD3/28 ')}" for r in o.itertuples()]
    y = np.arange(len(o)); h = 0.2
    for j, (col, colr, nm) in enumerate([("stim_fdr5_corr_noTenK", "#1B4F72", "stim-larger FDR 5%"),
                                        ("stim_fdr20_corr_noTenK", "#5DADE2", "stim-larger FDR 20%"),
                                        ("stim_nomp01_corr_noTenK", "#AED6F1", "stim-larger p<0.01"),
                                        ("shared_corr_noTenK", "#B9770E", "shared")]):
        ax.barh(y + (1.5 - j) * h, o[col], height=h, color=colr, label=nm)
    ax.set_yticks(y); ax.set_yticklabels(lab, fontsize=7); ax.set_xlabel("genes (one lead per gene), TenK10K PIP>0.9 removed")
    ax.legend(fontsize=8, loc="lower right"); ax.grid(axis="x", ls=":", alpha=.5); ax.set_title("Interaction loci per pair (rho-corrected z_int)")
    (key, k), = list(scat.items())[:1] if len(scat) == 1 else [(kk, scat[kk]) for kk in scat if kk[0] == "QTS000050" and "TCM" in kk[1]][:1]
    ax2 = fig.add_axes([0.70, 0.12, 0.28, 0.76])
    g = L[(L.study == key[0]) & (L.cell_type == key[1]) & (L.stim_condition == key[2])]
    col = g["class"].map({"stim_fdr5": "#C0392B", "stim_fdr10": "#E67E22", "stim_fdr20": "#F5B041", "uns_fdr20": "#7D3C98"}).fillna("#AAB7B8")
    col[g.shared.values] = "#B9770E"
    ax2.scatter(g.z_u, g.z_s, s=6, c=col, alpha=.7, lw=0)
    lim = np.nanpercentile(np.abs(np.r_[g.z_u, g.z_s]), 99.5); ax2.plot([-lim, lim], [-lim, lim], "k:", lw=.8)
    ax2.set_xlabel("z unstim (16h)"); ax2.set_ylabel("z stim"); ax2.set_title(f"{key[1]} | {key[2]}\nlead per gene; red=stim FDR5, orange=FDR10/20,\npurple=uns-larger FDR20, brown=shared", fontsize=8)
    fig.savefig("figures/10_interaction_sumstats.png", dpi=140); print("wrote figure")

if __name__ == "__main__":
    main()
