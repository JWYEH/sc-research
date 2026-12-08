#!/usr/bin/env python
"""Build small derived panel BEDs (0-based half-open) in resources/beds/ + liftover hg19->hg38.
Run: .venv/bin/python scripts/04_build_panel_beds.py   (needs germline_env liftOver)"""
import os, subprocess, glob, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
O = "resources/beds"; os.makedirs(O, exist_ok=True)
LIFT = "/home/box/micromamba/envs/germline_env/bin/liftOver"; CH = "data/chains/hg19ToHg38.over.chain.gz"
def w(df, name): df.to_csv(f"{O}/{name}", sep="\t", header=False, index=False); print(name, len(df))
# UXM (wgbstools coords are 1-based inclusive; start = C of first CpG) -> BED start-1
u = pd.read_csv("data/uxm/Markers.U250.hg38.tsv", sep="\t")
w(pd.DataFrame({"c": u["#chr"], "s": u.start - 1, "e": u.end, "n": u.target + "|" + u.direction}), "uxm_U250.hg38.bed")
a = pd.read_csv("data/uxm/Atlas.U25.l4.hg38.tsv", sep="\t")
w(pd.DataFrame({"c": a.chr, "s": a.start - 1, "e": a.end, "n": a.target + "|" + a.direction}), "uxm_U25_atlas.hg38.bed")
# cfMeDIP (already BED, hg38): pan-cancer hyper + all cancer-specific sets in one file with set label
rows = []
for f in sorted(glob.glob("data/cfmedip/*specific*DMRs.bed")) + ["data/cfmedip/panCancer_Hyper_DMRs.bed"]:
    d = pd.read_csv(f, sep="\t", header=None, usecols=[0, 1, 2])
    lab = os.path.basename(f).replace(" specific ", "|").replace("_DMRs.bed", "").replace(" DMRs.bed", "").replace(" ", "_").replace("panCancer_", "panCancer|")
    d[3] = lab; rows.append(d)
w(pd.concat(rows), "cfmedip_dmrs.hg38.bed")
# MethylScan Dataset S3 (hg19; end-start = 119 -> 1-based inclusive 120 bp -> BED start-1)
m = pd.read_excel("data/methylscan/pnas.2518347123.sd03.xlsx", skiprows=1); m.columns = ["chr", "start", "end"]
print("MethylScan width counts:", (m.end - m.start).value_counts().head(3).to_dict())
w(pd.DataFrame({"c": m.chr, "s": m.start - 1, "e": m.end, "n": [f"MS{i}" for i in range(len(m))]}), "methylscan_S3.hg19.bed")
# CancerLocator clusters (hg19, 1-based) -> BED
c = pd.read_csv("data/misc/cancerlocator/cpg_clusters_boundaries.tsv.gz", sep="\t")
w(pd.DataFrame({"c": c.chr, "s": c.start - 1, "e": c.end, "n": "CL" + c.marker_index.astype(str)}), "cancerlocator_clusters.hg19.bed")
for b in ["methylscan_S3", "cancerlocator_clusters"]:
    subprocess.run([LIFT, f"{O}/{b}.hg19.bed", CH, f"{O}/{b}.hg38.bed", f"/tmp/{b}.unmapped"], check=True)
    n19 = sum(1 for _ in open(f"{O}/{b}.hg19.bed")); n38 = sum(1 for _ in open(f"{O}/{b}.hg38.bed"))
    print(f"liftover {b}: {n38}/{n19} = {n38/n19:.4%}")
    subprocess.run([LIFT, f"{O}/{b}.hg19.bed", "data/chains/hg19ToHs1.over.chain.gz", f"/tmp/{b}.hs1.bed", f"/tmp/{b}.hs1.unmapped"], check=True)
    print(f"liftover {b} -> CHM13 (G1b, not committed): {sum(1 for _ in open(f'/tmp/{b}.hs1.bed'))}/{n19}")
subprocess.run(f"cd {O} && sha256sum *.bed > SHA256SUMS", shell=True, check=True)
