#!/usr/bin/env python
"""G3 cross-check on chr21 with the local 1000G 30x VCF; frequencies from the 2,504 UNRELATED samples only
(AC_*_unrel / AN_*_unrel INFO fields; verified against genotype counts on chr22 earlier, 48/48).
SV/large indel = SVTYPE present or |len(REF)-len(ALT)|>=50 (symbolic alleles use END/SVLEN). Overlap = marker interval (hg38) vs variant span."""
import subprocess, io, pandas as pd, numpy as np, os
V="data/1kg/1kGP_high_coverage_Illumina.chr21.filtered.SNV_INDEL_SV_phased_panel.vcf.gz"; B="resources/beds/"; O="results/g3/"
fmt="%CHROM\t%POS\t%REF\t%ALT\t%INFO/SVTYPE\t%INFO/SVLEN\t%INFO/END\t%INFO/AC_EUR_unrel\t%INFO/AC_EAS_unrel\t%INFO/AC_AMR_unrel\t%INFO/AC_SAS_unrel\t%INFO/AC_AFR_unrel\t%INFO/AN_EUR_unrel\t%INFO/AN_EAS_unrel\t%INFO/AN_AMR_unrel\t%INFO/AN_SAS_unrel\t%INFO/AN_AFR_unrel\n"
t=subprocess.run(["bcftools","query","-f",fmt,V],capture_output=True,text=True,check=True).stdout
d=pd.read_csv(io.StringIO(t),sep="\t",header=None,names="c pos ref alt svtype svlen end ac1 ac2 ac3 ac4 ac5 an1 an2 an3 an4 an5".split(),na_values=".")
d=d[~d.alt.str.contains(",")]  # multiallelic rows not expected; drop safety
d["ac"]=d[["ac1","ac2","ac3","ac4","ac5"]].sum(axis=1); d["an"]=d[["an1","an2","an3","an4","an5"]].sum(axis=1); d["af_unrel"]=d.ac/d.an
dl=np.where(d.alt.str.startswith("<"),d.svlen.abs().fillna((d.end-d.pos).abs()),(d.ref.str.len()-d.alt.str.len()).abs())
d["len"]=dl; big=d[(d.svtype.notna())|(d.len>=50)].copy()
big["start"]=big.pos-1; big["end2"]=np.where(big.end.notna(),big.end,big.pos-1+big.ref.str.len()); big["end2"]=np.maximum(big.end2,big.start+1)
print("chr21 variants:",len(d),"SV/>=50bp:",len(big),"present in unrelated (AC>=1):",int((big.ac>=1).sum()),"AF_unrel>=1%:",int((big.af_unrel>=.01).sum()), "SVTYPE counts:",big.svtype.fillna("indel>=50").value_counts().to_dict())
def mk(p,name,flt=None):
    x=pd.read_csv(B+name,sep="\t",header=None,names=["c","s","e","n"]); x=x[x.c=="chr21"]
    if flt is not None: x=x[flt(x)]
    return p,x
panels=[mk("UXM_U250","uxm_U250.hg38.bed"),mk("cfMeDIP_panCancer","cfmedip_dmrs.hg38.bed",lambda x:x.n.str.startswith("panCancer")),
        mk("cfMeDIP_cancerSpecific","cfmedip_dmrs.hg38.bed",lambda x:~x.n.str.startswith("panCancer")),mk("MethylScan_S3","methylscan_S3.hg38.bed"),mk("CancerLocator","cancerlocator_clusters.hg38.bed")]
rows=[]
for tag,sub in [("any_present",big[big.ac>=1]),("AF_unrel>=1%",big[big.af_unrel>=.01])]:
    sub=sub.sort_values("start")
    for p,x in panels:
        s=sub.start.values; e=sub.end2.values
        hit=[(((s<r.e)&(e>r.s)).any()) for r in x.itertuples()]
        rows.append((p,tag,len(x),int(np.sum(hit)),round(100*np.mean(hit),1)))
r=pd.DataFrame(rows,columns=["panel","SV_set","n_chr21_markers","n_overlap_SV","pct"]); print(r.to_string(index=False)); r.to_csv(O+"g3_1kg_chr21_sv_overlap.tsv",sep="\t",index=False)
