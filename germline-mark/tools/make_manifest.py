#!/usr/bin/env python
"""Regenerate data/MANIFEST.tsv: url, date, sha256, size, version for every file in data/.
Cloned code repos are listed as one row each (sha256 field = git HEAD commit). Run from germline-mark/."""
import hashlib, os, subprocess, time
SRC = [  # (path prefix, url, version)
 ("data/misc/hprc2search/", "web/API snapshots of bioRxiv 10.64898/2026.11.01.763325, Europe PMC/PMC and GitHub API (tianjie16/*) used to check for a per-SV DMR table", "snapshot 2026-12-08"),
 ("data/misc/v5src/loyfer", "Loyfer et al. 2023 Nature (HTML/text snapshot used for v5 citations)", "snapshot 2026-12-08"),
 ("data/misc/v5src/pmc_methylscan", "MethylScan PNAS paper PMC copy (HTML/text snapshot used for v5 citations)", "snapshot 2026-12-08"),
 ("data/misc/v5src/v5_before_rev2", "local copy of proposal draft before revision 2 (derived, not a download)", "derived"),
 ("data/misc/1kGP_high_coverage_Illumina.chr21", "https://ftp.1000genomes.ebi.ac.uk/vol1/ftp/data_collections/1000G_2504_high_coverage/working/20220422_3202_phased_SNV_INDEL_SV/ (chr21 tabix index; duplicate of data/1kg/*.chr21.vcf.gz.tbi)", "20220422"),
 ("data/1kGP_high_coverage_Illumina.chr22", "https://ftp.1000genomes.ebi.ac.uk/vol1/ftp/data_collections/1000G_2504_high_coverage/working/20220422_3202_phased_SNV_INDEL_SV/ (chr22 tabix index; byte-identical duplicate of data/1kg/ copy)", "20220422"),
 ("data/gnomad.genomes.v4.1.sites.chr22", "https://storage.googleapis.com/gcp-public-data--gnomad/release/4.1/vcf/genomes/ (chr22 tabix index; byte-identical duplicate of data/gnomad/ copy)", "gnomAD v4.1"),
 ("data/pancgi/PanCGI_catalogue_v1.0.0.tar.gz", "https://github.com/tianjie16/PanCGI/releases/download/resource-v1.0.0/PanCGI_catalogue_v1.0.0.tar.gz (md5 1242d947... verified vs MD5SUMS.txt)", "v1.0.0"),
 ("data/hprc2/HPRC2_molQTL_leads_v1.0.0.tar.gz", "https://github.com/tianjie16/HPRC2_methylation_framework/releases/download/resource-v1.0.0/HPRC2_molQTL_leads_v1.0.0.tar.gz", "v1.0.0 (CHM13 v2.0)"),
 ("data/hprc2/HPRC2_variant_dictionary_v1.0.0.tar.gz", "https://github.com/tianjie16/HPRC2_methylation_framework/releases/download/resource-v1.0.0/HPRC2_variant_dictionary_v1.0.0.tar.gz", "v1.0.0 (CHM13 v2.0)"),
 ("data/hprc2/HPRC2_resources_v1.0.0/", "extracted from HPRC2_molQTL_leads + HPRC2_variant_dictionary tars (module md5 checksums verified)", "v1.0.0 (CHM13 v2.0)"),
 ("data/hprc2/derived/", "derived: scripts/12_hprc2_dictionary_liftover.py (CHM13 -> hg38 via data/chains/hs1ToHg38.over.chain.gz)", "derived"),
 ("data/ref/GCA_000001405.15_GRCh38_no_alt_analysis_set.fna.gz", "https://ftp.ncbi.nlm.nih.gov/genomes/all/GCA/000/001/405/GCA_000001405.15_GRCh38/seqs_for_alignment_pipelines.ucsc_ids/GCA_000001405.15_GRCh38_no_alt_analysis_set.fna.gz (md5 a08035b6... verified vs md5checksums.txt)", "GRCh38 no-alt analysis set, UCSC chr naming (GCA_000001405.15)"),
 ("data/ref/md5checksums.txt", "https://ftp.ncbi.nlm.nih.gov/genomes/all/GCA/000/001/405/GCA_000001405.15_GRCh38/seqs_for_alignment_pipelines.ucsc_ids/md5checksums.txt", "GCA_000001405.15"),
 ("data/ref/GRCh38_no_alt_analysis_set.fa.gz", "derived: gunzip | bgzip of GCA_000001405.15_GRCh38_no_alt_analysis_set.fna.gz (+ samtools faidx .fai/.gzi)", "GRCh38 no-alt analysis set"),
 ("data/1kg/1kGP_high_coverage_Illumina.chr21.filtered.SNV_INDEL_SV_phased_panel.vcf.gz", "https://ftp.1000genomes.ebi.ac.uk/vol1/ftp/data_collections/1000G_2504_high_coverage/working/20220422_3202_phased_SNV_INDEL_SV/ (full chr21 VCF; use only the 2,504 unrelated samples)", "20220422 (3,202 samples; filter to unrelated_2504.samples.txt)"),
 ("data/1kg/unrelated_2504.samples.txt", "derived: column 1 of integrated_call_samples_v3.20130502.ALL.panel (2,504 unrelated; all present in the 30x VCF header)", "20130502 / 30x 20220422"),
 ("data/chains/hs1.chrom.sizes", "derived: from query sizes in data/chains/hg38ToHs1.over.chain.gz", "T2T-CHM13 v2.0"),
 ("data/gnomad/gnomad.genomes.v4.1.sites.chr21", "https://storage.googleapis.com/gcp-public-data--gnomad/release/4.1/vcf/genomes/gnomad.genomes.v4.1.sites.chr21.vcf.bgz.tbi (index only; VCF queried remotely)", "gnomAD v4.1"),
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
REPOS = {"data/misc/v5src/uxm_repo": "https://github.com/nloyfer/UXM_deconv", "data/misc/v5src/wgbs_repo": "https://github.com/nloyfer/wgbs_tools", "data/misc/wreath-framework": "https://github.com/FunctionLab/wreath-framework", "data/misc/Melody": "https://github.com/FakeEnd/Melody"}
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
        rows.append((rp + "/", url + " (clone; no weights)", time.strftime("%Y-%m-%d", time.localtime(os.path.getmtime(rp))), "git:" + c, sz, "git HEAD " + c[:10]))
for dp, dn, fn in os.walk("data"):
    if any(dp.startswith(r) for r in REPOS): continue
    for f in sorted(fn):
        p = os.path.join(dp, f)
        if p == "data/MANIFEST.tsv": continue
        url, ver = next(((u, v) for pre, u, v in SRC if p.startswith(pre)), ("TBD", "TBD"))
        rows.append((p, url, time.strftime("%Y-%m-%d", time.localtime(os.path.getmtime(p))), sha(p), str(os.path.getsize(p)), ver))

# remote tabix sources (VCF not downloaded): path = "remote:<url>", sha256 = sha256 of the local index file, size = remote VCF Content-Length
GN="https://storage.googleapis.com/gcp-public-data--gnomad/release/4.1/vcf/genomes/gnomad.genomes.v4.1.sites.%s.vcf.bgz"
KG="https://ftp.1000genomes.ebi.ac.uk/vol1/ftp/data_collections/1000G_2504_high_coverage/working/20220422_3202_phased_SNV_INDEL_SV/1kGP_high_coverage_Illumina.%s.filtered.SNV_INDEL_SV_phased_panel.vcf.gz"
REMOTE=[("remote:"+GN%"chr21", "data/gnomad/gnomad.genomes.v4.1.sites.chr21.vcf.bgz.tbi","7758981978","gnomAD v4.1 genomes chr21 (remote VCF, Last-Modified 2024-04-17; ETag 9b6584cf...)"),
        ("remote:"+GN%"chr22", "data/gnomad/gnomad.genomes.v4.1.sites.chr22.vcf.bgz.tbi","8731339280","gnomAD v4.1 genomes chr22 (remote VCF, Last-Modified 2024-04-17; ETag a7bcf712...)"),
        ("remote:"+KG%"chr22", "data/1kg/1kGP_high_coverage_Illumina.chr22.filtered.SNV_INDEL_SV_phased_panel.vcf.gz.tbi","445701977","1000G 30x 20220422 chr22 (remote VCF, Last-Modified 2022-04-25; frequencies = *_unrel INFO fields = 2,504 unrelated)")]
for u,idx,sz,ver in REMOTE:
    if os.path.exists(idx): rows.append((u, u[7:], time.strftime("%Y-%m-%d"), sha(idx), sz, ver+" ; sha256 is of the index file "+idx))
with open("data/MANIFEST.tsv", "w") as o:
    o.write("path\turl\tdate\tsha256\tsize_bytes\tversion\n")
    for r in sorted(rows): o.write("\t".join(r) + "\n")
print(len(rows), "rows")
