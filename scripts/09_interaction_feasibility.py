"""Feasibility of the stimulation x state interaction estimand (no AG2 calls).

For Catalogue-paired datasets in QTS000050 (Cytoimmgen reannotated) and
QTS000046 (Randolph 2021 reannotated):

  stim-specific: PIP>0.9 in the stimulated dataset, PIP<0.01 in the paired
                 unstimulated dataset of the same cell type, gene tested in both
  shared:        PIP>0.9 in both

PIP in the unstimulated dataset is recomputed from lbf_variable files
(same method as scripts/06_matched_negatives.py). Credible-set files supply
PIP>0.9 positives. TenK10K overlap uses the public SuSiE summary on Zenodo
18221260 when present.
"""
from __future__ import annotations

import os, re, glob, zipfile
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
META = "data/ec_meta_r8.tsv"
CS_DIRS = {"QTS000050": "data/cs_qts50", "QTS000046": "data/cs_qts46"}
LBF_DIR = "data/lbf_unstim"
TENK_ZIP = "data/tenk10k/susie_summary.zip"
FTP = "https://ftp.ebi.ac.uk/pub/databases/spot/eQTL/r8_beta/susie"

# Paired unstimulated datasets (same cell type). Stim timepoints share the
# 16 h (Cytoimmgen) or NI (Randolph) unstim file of that cell type.
PAIRS = [
    # study, cell_type, unstim_id, stim_id, stim_condition
    ("QTS000050", "Regulatory T cells", "QTD000907", "QTD000904", "anti-CD3/CD28 16h"),
    ("QTS000050", "Regulatory T cells", "QTD000907", "QTD000905", "anti-CD3/CD28 40h"),
    ("QTS000050", "Regulatory T cells", "QTD000907", "QTD000906", "anti-CD3/CD28 5d"),
    ("QTS000050", "CD4+ TCM (Tcm/Naive helper)", "QTD000914", "QTD000911", "anti-CD3/CD28 16h"),
    ("QTS000050", "CD4+ TCM (Tcm/Naive helper)", "QTD000914", "QTD000912", "anti-CD3/CD28 40h"),
    ("QTS000050", "CD4+ TCM (Tcm/Naive helper)", "QTD000914", "QTD000913", "anti-CD3/CD28 5d"),
    ("QTS000050", "CD4+ TEM (Tem/Effector helper)", "QTD000916", "QTD000915", "anti-CD3/CD28 16h"),
    ("QTS000046", "CD16+ NK cells", "QTD000842", "QTD000843", "influenza 6h"),
    ("QTS000046", "Memory B cells", "QTD000847", "QTD000848", "influenza 6h"),
    ("QTS000046", "Naive B cells", "QTD000849", "QTD000850", "influenza 6h"),
    ("QTS000046", "Regulatory T cells", "QTD000851", "QTD000852", "influenza 6h"),
    ("QTS000046", "CD8+ TCM (Tcm/Naive cytotoxic)", "QTD000853", "QTD000854", "influenza 6h"),
    ("QTS000046", "CD4+ TCM (Tcm/Naive helper)", "QTD000855", "QTD000856", "influenza 6h"),
    ("QTS000046", "CD4+ TEM (Tem/Effector helper)", "QTD000857", "QTD000858", "influenza 6h"),
    ("QTS000046", "Tem/Temra cytotoxic T cells", "QTD000859", "QTD000860", "influenza 6h"),
    ("QTS000046", "CD8+ TEM (Tem/Trm cytotoxic)", "QTD000861", "QTD000862", "influenza 6h"),
]

UNPAIRED = [
    ("QTS000050", "QTD000902", "Cycling T cells", "anti-CD3/CD28 40h", "no same-cell-type unstim in the Catalogue"),
    ("QTS000050", "QTD000903", "Cycling T cells", "anti-CD3/CD28 5d", "no same-cell-type unstim in the Catalogue"),
    ("QTS000050", "QTD000908", "T agonist (labelled regulatory T cell)", "anti-CD3/CD28 16h", "no same-cell-type unstim; not paired with Treg UNS"),
    ("QTS000050", "QTD000909", "T agonist (labelled regulatory T cell)", "anti-CD3/CD28 40h", "no same-cell-type unstim; not paired with Treg UNS"),
    ("QTS000050", "QTD000910", "T agonist (labelled regulatory T cell)", "anti-CD3/CD28 5d", "empty SuSiE file; no same-cell-type unstim"),
    ("QTS000046", "QTD000841", "Alveolar macrophages", "naive", "unstim only"),
    ("QTS000046", "QTD000844", "Classical monocytes", "naive", "unstim only"),
    ("QTS000046", "QTD000845", "Intermediate macrophages", "influenza 6h", "stim only; not the same cell type as classical monocytes NI"),
    ("QTS000046", "QTD000846", "MAIT cells", "naive", "unstim only"),
]


def is_snv(variant: pd.Series) -> pd.Series:
    p = variant.str.split("_")
    return p.str[2].str.len().eq(1) & p.str[3].str.len().eq(1)


def norm_variant(v: str) -> str:
    """Harmonize chr/pos/ref/alt variant IDs across Catalogue and TenK10K."""
    if not isinstance(v, str) or not v:
        return ""
    v = v.strip()
    v = re.sub(r"^chr", "", v, flags=re.I)
    v = v.replace(":", "_").replace("-", "_").replace("/", "_")
    v = v.replace("chr", "")
    return v


def load_cs(dataset_id: str, study: str) -> pd.DataFrame:
    path = os.path.join(CS_DIRS[study], f"{dataset_id}.credible_sets.parquet")
    if not os.path.exists(path) or os.path.getsize(path) < 100:
        return pd.DataFrame(columns=["gene_id", "variant", "pip", "snv"])
    t = pq.read_table(path).to_pandas()
    if len(t) == 0:
        return pd.DataFrame(columns=["gene_id", "variant", "pip", "snv"])
    if "gene_id" not in t.columns:
        t["gene_id"] = t["molecular_trait_id"]
    t = t[["gene_id", "variant", "pip"]].copy()
    t["snv"] = is_snv(t.variant)
    return t


def pip90_pairs(cs: pd.DataFrame, snv_only: bool = True) -> pd.DataFrame:
    if len(cs) == 0:
        return cs.iloc[0:0]
    t = cs[cs.pip > 0.9]
    if snv_only:
        t = t[t.snv]
    return t.drop_duplicates(["gene_id", "variant"])


def pip_from_lbf(path: str, genes: set[str]) -> pd.DataFrame:
    """Recompute PIP from per-component log Bayes factors (script 06 method)."""
    if not os.path.exists(path) or os.path.getsize(path) < 100:
        return pd.DataFrame(columns=["gene_id", "variant", "pip"])
    pf = pq.ParquetFile(path)
    names = pf.schema_arrow.names
    has_gene_col = "molecular_trait_id" in names
    # Read only requested genes when possible
    genes = [g for g in genes if isinstance(g, str)]
    if not genes:
        # still need the tested-gene list; read just the gene column
        t = pq.read_table(path, columns=["molecular_trait_id"]).to_pandas()
        return pd.DataFrame({"gene_id": t.molecular_trait_id.unique(), "variant": pd.NA, "pip": np.nan})
    try:
        t = pq.read_table(path, filters=[("molecular_trait_id", "in", list(genes))]).to_pandas()
    except Exception:
        t = pq.read_table(path).to_pandas()
        t = t[t.molecular_trait_id.isin(genes)]
    if len(t) == 0:
        return pd.DataFrame(columns=["gene_id", "variant", "pip"])
    L = [c for c in t.columns if c.startswith("lbf_variable")]
    pip_comp = np.ones(len(t), dtype=np.float64)
    for c in L:
        g = t.groupby("molecular_trait_id")[c]
        mx = g.transform("max")
        e = np.exp(t[c] - mx)
        a = e / e.groupby(t.molecular_trait_id).transform("sum")
        active = g.transform(lambda x: (x != 0).any())
        pip_comp *= np.where(active, 1 - a, 1.0)
    out = t[["molecular_trait_id", "variant"]].rename(columns={"molecular_trait_id": "gene_id"})
    out["pip"] = 1 - pip_comp
    return out


def tested_genes(path: str) -> set[str]:
    if not os.path.exists(path) or os.path.getsize(path) < 100:
        return set()
    t = pq.read_table(path, columns=["molecular_trait_id"]).to_pandas()
    return set(t.molecular_trait_id.unique())


def load_tenk10k_variants(zip_path: str) -> tuple[set[str], set[str], str]:
    """Return (all CS variants, PIP>0.9 variants, note)."""
    if not os.path.exists(zip_path) or os.path.getsize(zip_path) < 1000:
        return set(), set(), "TenK10K susie_summary.zip not present"
    all_v, hi_v = set(), set()
    note_bits = []
    with zipfile.ZipFile(zip_path) as z:
        names = z.namelist()
        note_bits.append(f"{len(names)} files in susie_summary.zip")
        for name in names:
            if name.endswith("/") or name.startswith("__MACOSX"):
                continue
            with z.open(name) as fh:
                try:
                    peek = pd.read_csv(fh, sep=",", nrows=2)
                except Exception as e:
                    note_bits.append(f"skip {name}: {e}")
                    continue
            with z.open(name) as fh:
                usecols = [c for c in peek.columns if c.lower() in {"snp","variant","variant_id","pip"}]
                df = pd.read_csv(fh, sep=",", usecols=usecols or None)
            cols = {c.lower(): c for c in df.columns}
            # find variant-like and pip-like columns
            vcol = None
            for key in ["variant", "snp", "snpid", "variant_id", "id", "rsid", "varname"]:
                if key in cols:
                    vcol = cols[key]
                    break
            # maybe construct from chrom/pos/ref/alt
            if vcol is None:
                chrom = next((cols[k] for k in ["chrom", "chromosome", "chr", "seqnames"] if k in cols), None)
                pos = next((cols[k] for k in ["pos", "position", "bp", "start"] if k in cols), None)
                ref = next((cols[k] for k in ["ref", "allele1", "a1", "ref_allele"] if k in cols), None)
                alt = next((cols[k] for k in ["alt", "allele2", "a2", "alt_allele"] if k in cols), None)
                if chrom and pos and ref and alt:
                    df["_vid"] = (
                        df[chrom].astype(str).str.replace(r"^chr", "", regex=True)
                        + "_" + df[pos].astype(str) + "_" + df[ref].astype(str) + "_" + df[alt].astype(str)
                    )
                    vcol = "_vid"
            pipcol = next((cols[k] for k in ["pip", "posterior_inclusion_probability", "pip_max"] if k in cols), None)
            if vcol is None:
                note_bits.append(f"{name}: no variant column ({list(df.columns)[:12]})")
                continue
            vs = df[vcol].astype(str).map(norm_variant)
            all_v.update(vs)
            if pipcol is not None:
                hi_v.update(vs[pd.to_numeric(df[pipcol], errors="coerce") > 0.9])
            else:
                # treat every CS member as a filter variant if no PIP column
                hi_v.update(vs)
            note_bits.append(f"{os.path.basename(name)}: {len(df)} rows, variant={vcol}, pip={pipcol}")
    note = "; ".join(note_bits)
    return all_v, hi_v, note


def main():
    os.makedirs("results", exist_ok=True)
    os.makedirs("figures", exist_ok=True)
    meta = pd.read_csv(META, sep="\t")
    inv = meta[meta.study_id.isin(["QTS000050", "QTS000046"])].copy()
    inv.to_csv("results/09_catalogue_datasets.tsv", sep="\t", index=False)

    tenk_all, tenk_hi, tenk_note = load_tenk10k_variants(TENK_ZIP)
    print("TenK10K:", tenk_note)
    print("TenK10K variants:", len(tenk_all), "PIP>0.9 (or all CS if no PIP col):", len(tenk_hi))

    # unpaired PIP>0.9 inventory
    unp_rows = []
    for study, ds, cell, cond, reason in UNPAIRED:
        m = meta[(meta.study_id == study) & (meta.dataset_id == ds)]
        n = int(m.sample_size.iloc[0]) if len(m) else np.nan
        cs = load_cs(ds, study)
        p = pip90_pairs(cs, True)
        unp_rows.append(dict(study=study, dataset_id=ds, cell_type=cell, condition=cond,
                             n_donors=n, pip90_snv=len(p), pip90_genes=p.gene_id.nunique() if len(p) else 0,
                             reason=reason))
    unp = pd.DataFrame(unp_rows)
    unp.to_csv("results/09_unpaired_datasets.tsv", sep="\t", index=False)
    print("\nUnpaired datasets:")
    print(unp.to_string(index=False))

    # cache lbf tested-gene sets and PIP tables per unstim id
    lbf_genes = {}
    lbf_pip = {}  # id -> DataFrame for requested genes (filled per pair)

    rows = []
    pair_loci = []  # long table of classified loci
    for study, cell, uns, stim, stim_cond in PAIRS:
        m_uns = meta[meta.dataset_id == uns].iloc[0]
        m_st = meta[meta.dataset_id == stim].iloc[0]
        cs_uns = load_cs(uns, study)
        cs_st = load_cs(stim, study)
        pos = pip90_pairs(cs_st, True)
        shared_cs = pip90_pairs(cs_uns, True)
        # shared at CS level (PIP>0.9 in both)
        if len(pos) and len(shared_cs):
            sh_keys = set(zip(shared_cs.gene_id, shared_cs.variant))
        else:
            sh_keys = set()
        lbf_path = os.path.join(LBF_DIR, f"{uns}.lbf_variable.parquet")
        if uns not in lbf_genes:
            lbf_genes[uns] = tested_genes(lbf_path)
        genes_tested = lbf_genes[uns]
        need_genes = set(pos.gene_id) | set(shared_cs.gene_id) if len(shared_cs) else set(pos.gene_id)
        cache_key = (uns, frozenset(need_genes))
        if uns not in lbf_pip:
            print(f"  computing unstim PIP from {uns} for {len(need_genes)} genes ({len(genes_tested)} tested in file)...", flush=True)
            lbf_pip[uns] = pip_from_lbf(lbf_path, need_genes if need_genes else genes_tested)
        else:
            have = set(lbf_pip[uns].gene_id) if len(lbf_pip[uns]) else set()
            missing = need_genes - have
            if missing:
                extra = pip_from_lbf(lbf_path, missing)
                lbf_pip[uns] = pd.concat([lbf_pip[uns], extra], ignore_index=True)

        pip_u = lbf_pip[uns]
        pip_map = {}
        if len(pip_u):
            pip_map = {(r.gene_id, r.variant): r.pip for r in pip_u.itertuples()}

        n_stim90 = len(pos)
        n_stim90_genes = pos.gene_id.nunique() if len(pos) else 0
        n_gene_tested_both = int(pos.gene_id.isin(genes_tested).sum()) if len(pos) else 0
        n_gene_not_tested = n_stim90 - n_gene_tested_both

        spec, shared, mid, not_tested_var = [], [], [], []
        for r in pos.itertuples():
            gene_ok = r.gene_id in genes_tested
            key = (r.gene_id, r.variant)
            upip = pip_map.get(key, np.nan)
            rec = dict(study=study, cell_type=cell, stim_id=stim, uns_id=uns,
                       stim_condition=stim_cond, gene_id=r.gene_id, variant=r.variant,
                       pip_stim=r.pip, pip_unstim=upip, gene_tested_unstim=gene_ok,
                       variant_norm=norm_variant(r.variant))
            if (r.gene_id, r.variant) in sh_keys or (gene_ok and not np.isnan(upip) and upip > 0.9):
                rec["class"] = "shared"
                shared.append(rec)
            elif gene_ok and not np.isnan(upip) and upip < 0.01:
                rec["class"] = "stim_specific"
                spec.append(rec)
            elif not gene_ok or np.isnan(upip):
                rec["class"] = "gene_or_variant_not_tested_in_unstim"
                not_tested_var.append(rec)
            else:
                rec["class"] = "intermediate"
                mid.append(rec)
        loci = spec + shared + mid + not_tested_var
        pair_loci.extend(loci)

        def count_filt(recs, tenk):
            if not recs:
                return 0, 0
            df = pd.DataFrame(recs)
            keep = ~df.variant_norm.isin(tenk) if tenk else pd.Series(True, index=df.index)
            return int(keep.sum()), int(df.loc[keep, "gene_id"].nunique())

        # before filter
        n_spec, g_spec = len(spec), len({r["gene_id"] for r in spec})
        n_sh, g_sh = len(shared), len({r["gene_id"] for r in shared})
        # after TenK10K PIP>0.9 (or CS) filter
        n_spec_f, g_spec_f = count_filt(spec, tenk_hi)
        n_sh_f, g_sh_f = count_filt(shared, tenk_hi)
        n_spec_f2, g_spec_f2 = count_filt(spec, tenk_all)
        n_sh_f2, g_sh_f2 = count_filt(shared, tenk_all)

        rows.append(dict(
            study=study, cell_type=cell, stim_condition=stim_cond,
            unstim_id=uns, stim_id=stim,
            n_donors_unstim=int(m_uns.sample_size), n_donors_stim=int(m_st.sample_size),
            n_genes_tested_unstim=len(genes_tested),
            stim_pip90_snv=n_stim90, stim_pip90_genes=n_stim90_genes,
            stim_pip90_gene_tested_in_unstim=n_gene_tested_both,
            stim_pip90_gene_not_tested_in_unstim=n_gene_not_tested,
            n_intermediate=len(mid),
            stim_specific_loci=n_spec, stim_specific_genes=g_spec,
            shared_loci=n_sh, shared_genes=g_sh,
            stim_specific_loci_tenk_pip90=n_spec_f, stim_specific_genes_tenk_pip90=g_spec_f,
            shared_loci_tenk_pip90=n_sh_f, shared_genes_tenk_pip90=g_sh_f,
            stim_specific_loci_tenk_cs=n_spec_f2, shared_loci_tenk_cs=n_sh_f2,
        ))
        print(f"{study} {cell} {stim_cond}: stim PIP>0.9 SNV {n_stim90} ({n_stim90_genes} genes); "
              f"gene tested in uns {n_gene_tested_both}; stim-specific {n_spec}/{g_spec} genes; "
              f"shared {n_sh}/{g_sh}; after TenK10K PIP>0.9 filter spec {n_spec_f} shared {n_sh_f}",
              flush=True)

    out = pd.DataFrame(rows)
    out.to_csv("results/09_interaction_feasibility.tsv", sep="\t", index=False)
    if pair_loci:
        pd.DataFrame(pair_loci).to_csv("results/09_interaction_loci.tsv.gz", sep="\t", index=False)

    # unique loci across pairs (variant-gene, ignoring timepoint duplicates within a cell type)
    def unique_counts(study=None):
        df = out if study is None else out[out.study == study]
        loc = pd.DataFrame(pair_loci)
        if study:
            loc = loc[loc.study == study]
        if len(loc) == 0:
            return {}
        def u(cls, tenk=None):
            s = loc[loc["class"] == cls]
            if tenk is not None and len(s):
                s = s[~s.variant_norm.isin(tenk)]
            return int(s[["gene_id", "variant"]].drop_duplicates().shape[0]), int(s.gene_id.nunique()) if len(s) else 0
        return dict(
            spec=u("stim_specific"),
            shared=u("shared"),
            spec_f=u("stim_specific", tenk_hi),
            shared_f=u("shared", tenk_hi),
        )

    print("\n==== Per-pair table ====")
    cols = ["study", "cell_type", "stim_condition", "n_donors_unstim", "n_donors_stim",
            "n_genes_tested_unstim", "stim_pip90_snv", "stim_pip90_gene_tested_in_unstim",
            "stim_specific_loci", "stim_specific_genes", "shared_loci", "shared_genes",
            "stim_specific_loci_tenk_pip90", "shared_loci_tenk_pip90"]
    print(out[cols].to_string(index=False))
    for label, study in [("ALL", None), ("Cytoimmgen", "QTS000050"), ("Randolph", "QTS000046")]:
        u = unique_counts(study)
        print(f"Unique {label}: stim-specific {u.get('spec')}  shared {u.get('shared')}  "
              f"after TenK10K PIP>0.9 {u.get('spec_f')} / {u.get('shared_f')}")

    with open("results/09_tenk10k_filter_note.txt", "w") as f:
        f.write(tenk_note + "\n")
        f.write(f"n_all={len(tenk_all)} n_pip90_or_cs={len(tenk_hi)}\n")

    # ---- plot ----
    plot_df = out.copy()
    plot_df["pair"] = plot_df.apply(
        lambda r: f"{'Cyto' if r.study=='QTS000050' else 'Rand'} | {r.cell_type} | {r.stim_condition}",
        axis=1,
    )
    # drop the empty TEM 16h pair from the main bars but keep in the table
    show = plot_df[plot_df.stim_pip90_snv + plot_df.shared_loci + plot_df.stim_specific_loci > 0].copy()
    show = show.iloc[::-1]  # top-to-bottom
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 7.2), sharey=True)
    y = np.arange(len(show))
    h = 0.38
    # left: before filter
    axes[0].barh(y + h/2, show.stim_specific_loci, height=h, color="#2874A6", label="stim-specific")
    axes[0].barh(y - h/2, show.shared_loci, height=h, color="#B9770E", label="shared (PIP>0.9 both)")
    axes[0].set_title("Before TenK10K filter")
    axes[0].set_xlabel("SNV–gene loci")
    axes[0].legend(loc="lower right", fontsize=8)
    # right: after
    axes[1].barh(y + h/2, show.stim_specific_loci_tenk_pip90, height=h, color="#2874A6", label="stim-specific")
    axes[1].barh(y - h/2, show.shared_loci_tenk_pip90, height=h, color="#B9770E", label="shared")
    axes[1].set_title("After removing TenK10K PIP>0.9 variants")
    axes[1].set_xlabel("SNV–gene loci")
    for ax in axes:
        ax.set_yticks(y)
        ax.set_yticklabels(show.pair, fontsize=7)
        ax.grid(axis="x", linestyle=":", alpha=0.5)
        ax.set_axisbelow(True)
    fig.suptitle("Interaction-estimand feasibility: stim-specific vs shared eQTLs\n"
                 "(PIP>0.9 stim, PIP<0.01 unstim, gene tested in both; SNVs only)",
                 fontsize=11)
    plt.tight_layout()
    fig.savefig("figures/09_interaction_feasibility.png", dpi=140)
    print("wrote figures/09_interaction_feasibility.png")


if __name__ == "__main__":
    main()
