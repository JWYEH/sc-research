#!/usr/bin/env python
"""Regenerate data/MANIFEST.tsv: url, date, sha256, size, version for every file in data/.
Cloned code repos are listed as one row each (sha256 field = git HEAD commit). Run from germline-mark/."""
import hashlib, os, subprocess, time
SRC = [  # (path prefix, url, version)
 ("data/uxm/", "https://github.com/nloyfer/UXM_deconv (supplemental/, src/)", "repo main @ 2026-12-08"),
 ("data/pancgi/PanCGI_resource_v1.0.0/", "https://github.com/tianjie16/PanCGI/releases/tag/resource-v1.0.0 (extracted from tar)", "v1.0.0"),
 ("data/pancgi/", "https://github.com/tianjie16/PanCGI/releases/tag/resource-v1.0.0", "v1.0.0"),
 ("data/hprc2/", "HPRC2 methylome resource v1.0.0 file listing (FILES.tsv/README/SCHEMA only)", "v1.0.0"),
 ("data/cfmedip/", "https://zenodo.org/records/15191455 (HTTP-range extraction of BEDs from zip)", "Zenodo 15191455"),
 ("data/chains/", "https://hgdownload.soe.ucsc.edu/ (liftOver chains)", "UCSC as of 2026-12-08"),
 ("data/misc/cancerlocator/", "https://github.com/jasminezhoulab/CancerLocator (data/)", "repo master @ 2026-12-08"),
 ("data/misc/cpgIslandExt", "https://hgdownload.soe.ucsc.edu/goldenPath/{hg19,hg38}/database/cpgIslandExt.txt.gz", "UCSC as of 2026-12-08"),
 ("data/misc/HM450.hg38.manifest.tsv.gz", "https://zhouserver.research.chop.edu/InfiniumAnnotation (HM450.hg38.manifest)", "Zhou 2017 annotation"),
 ("data/misc/1kGP_", "https://ftp.1000genomes.ebi.ac.uk/vol1/ftp/data_collections/1000G_2504_high_coverage/working/20220422_3202_phased_SNV_INDEL_SV/ (index only)", "20220422"),
 ("data/methylscan/", "https://www.pnas.org/doi/10.1073/pnas.2518347123 Dataset S3 (browser download)", "PNAS 2025 SI"),
 ("data/ref/chr22.fa.gz", "https://hgdownload.soe.ucsc.edu/goldenPath/hg38/chromosomes/chr22.fa.gz", "hg38"),
 ("data/ref/chr22.fa", "derived: gunzip of chr22.fa.gz (+ samtools faidx)", "hg38"),
 ("data/mutrate/", "https://static-content.springer.com/esm/art%3A10.1038%2Fs41586-020-2308-7/MediaObjects/41586_2020_2308_MOESM4_ESM.zip (Supp Data 10 extracted; zip deleted)", "Karczewski 2020"),
 ("data/1kg/integrated_call_samples", "https://ftp.1000genomes.ebi.ac.uk/vol1/ftp/release/20130502/integrated_call_samples_v3.20130502.ALL.panel", "20130502 (2504 unrelated)"),
 ("data/1kg/", "https://ftp.1000genomes.ebi.ac.uk/vol1/ftp/data_collections/1000G_2504_high_coverage/working/20220422_3202_phased_SNV_INDEL_SV/ (tabix index only; VCF queried remotely)", "20220422"),
 ("data/gnomad/", "https://storage.googleapis.com/gcp-public-data--gnomad/release/4.1/vcf/genomes/ (tabix index only; VCF queried remotely)", "gnomAD v4.1"),
 ("data/slice_cache/", "derived: remote-tabix cache written by scripts/10_slice_chr22_uxm.py", "derived"),
]
REPOS = {"data/misc/wreath-framework": "https://github.com/FunctionLab/wreath-framework", "data/misc/Melody": "https://github.com/FakeEnd/Melody"}
rows = []
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()
for rp, url in REPOS.items():
    if os.path.isdir(rp):
        c = subprocess.run(["git", "-C", rp, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        sz = subprocess.run(["du", "-sb", rp], capture_output=True, text=True).stdout.split()[0]
        rows.append((rp + "/", url + " (shallow clone, no weights)", time.strftime("%Y-%m-%d", time.localtime(os.path.getmtime(rp))), "git:" + c, sz, "git HEAD " + c[:10]))
for dp, dn, fn in os.walk("data"):
    if any(dp.startswith(r) for r in REPOS): continue
    for f in sorted(fn):
        p = os.path.join(dp, f)
        if p == "data/MANIFEST.tsv": continue
        url, ver = next(((u, v) for pre, u, v in SRC if p.startswith(pre)), ("TBD", "TBD"))
        rows.append((p, url, time.strftime("%Y-%m-%d", time.localtime(os.path.getmtime(p))), sha(p), str(os.path.getsize(p)), ver))
with open("data/MANIFEST.tsv", "w") as o:
    o.write("path\turl\tdate\tsha256\tsize_bytes\tversion\n")
    for r in sorted(rows): o.write("\t".join(r) + "\n")
print(len(rows), "rows")
