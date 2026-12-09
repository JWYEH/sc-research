#!/usr/bin/env python
"""HPRC2 variant dictionary (CHM13 v2.0) -> hg38 liftover + mQTL-lead SV/indel counts (alternative truth for G5).
Run from germline-mark/ with germline_env on PATH. Dictionary 'position' is 1-based VCF POS; 'vcf_END' 1-based.
Breakpoint lift: [POS-1,POS) 1 bp. Span lift (SV or >=50bp indel): [POS-1, END) with liftOver -minMatch=0.95 (default).
Derived (non-committed): data/hprc2/derived/*.  Summary (committed): results/g5/hprc2_liftover_summary.tsv"""
import glob, os, subprocess, pandas as pd, numpy as np
R="data/hprc2/HPRC2_resources_v1.0.0/"; D="data/hprc2/derived/"; O="results/g5/"; os.makedirs(D,exist_ok=True); os.makedirs(O,exist_ok=True)
CH="data/chains/hs1ToHg38.over.chain.gz"
dic=pd.concat([pd.read_parquet(f,columns=["variant_id","chromosome","position","ref_length","variant_type","SVLEN","vcf_END","AF","AC","AN"]) for f in sorted(glob.glob(R+"variant_dictionary/*.parquet"))],ignore_index=True)
dic["span_end"]=np.where(dic.vcf_END.notna(),dic.vcf_END,dic.position-1+dic.ref_length).astype("int64")
dic["span_end"]=np.maximum(dic.span_end,dic.position)
dic["len_bp"]=np.where(dic.SVLEN.notna(),dic.SVLEN.abs(),0)
# class: SV (SV_*), indel>=50bp, small indel (<50), SNV, complex
def cls(r):
    t=r.variant_type
    if t.startswith("SV_"): return "SV"
    if t in("SmallVar_INS","SmallVar_DEL"): return "indel>=50bp" if max(r.ref_length,r.alt_len)>=50 else "indel<50bp"
    if t=="SmallVar_SNV": return "SNV"
    return "complex"
al=pd.concat([pd.read_parquet(f,columns=["variant_id","alt_length"]) for f in sorted(glob.glob(R+"variant_dictionary/*.parquet"))],ignore_index=True)
dic=dic.merge(al,on="variant_id"); dic["alt_len"]=dic.alt_length.fillna(0)
dic["vclass"]=[("SV" if t.startswith("SV_") else "SNV" if t=="SmallVar_SNV" else ("indel>=50bp" if max(a,b)>=50 else "indel<50bp") if t in("SmallVar_INS","SmallVar_DEL") else "complex") for t,a,b in zip(dic.variant_type,dic.ref_length,dic.alt_len)]
print(dic.vclass.value_counts().to_string())
def lift(df,start,end,tag):
    b=pd.DataFrame({"c":df.chromosome,"s":start,"e":end,"n":df.index}); b.to_csv(D+f"{tag}.in.bed",sep="\t",header=False,index=False)
    subprocess.run(f"liftOver {D}{tag}.in.bed {CH} {D}{tag}.out.bed {D}{tag}.unm 2>/dev/null",shell=True,check=True)
    o=pd.read_csv(D+f"{tag}.out.bed",sep="\t",header=None,names=["c","s","e","n"]); return o.drop_duplicates("n").set_index("n")
bp=lift(dic,dic.position-1,dic.position,"bp"); dic["hg38_chrom_bp"]=bp.c; dic["hg38_pos_bp"]=bp.e   # 1-based POS in hg38
big=dic.vclass.isin(["SV","indel>=50bp","complex"])|(dic.ref_length>=50)
sp=lift(dic[big],(dic.position-1)[big],dic.span_end[big],"span"); dic["hg38_span_start"]=sp.s; dic["hg38_span_end"]=sp.e
dic["bp_ok"]=dic.hg38_pos_bp.notna(); dic["span_ok"]=dic.hg38_span_start.notna()
dic["same_chrom"]=dic.hg38_chrom_bp.eq(dic.chromosome)|dic.hg38_chrom_bp.isna()
rows=[]
for c,g in dic.groupby("vclass"):
    rows.append((c,len(g),int(g.bp_ok.sum()),round(100*g.bp_ok.mean(),2), int(g.span_ok.sum()) if c!="SNV" and c!="indel<50bp" else "", round(100*g.span_ok.mean(),2) if c!="SNV" and c!="indel<50bp" else ""))
rows.append(("ALL",len(dic),int(dic.bp_ok.sum()),round(100*dic.bp_ok.mean(),2),"",""))
summ=pd.DataFrame(rows,columns=["variant_class","n","breakpoint_lifted","breakpoint_rate_pct","span_lifted","span_rate_pct"])
# leads
lead=pd.read_csv(R+"molQTL/mQTL.significant_feature_leads.tsv.gz",sep="\t",usecols=["phenotype_id","variant_id","pval_nominal","slope","qval","distance_to_feature_bp"])
lead=lead.merge(dic[["variant_id","vclass","variant_type","len_bp","AF","bp_ok","span_ok","hg38_chrom_bp","hg38_pos_bp","hg38_span_start","hg38_span_end"]],on="variant_id",how="left")
ph=lead.phenotype_id.str.extract(r"^(chr[^:]+):(\d+)-(\d+)$"); lead["bin_c"]=ph[0]; lead["bin_s"]=ph[1].astype(float); lead["bin_e"]=ph[2].astype(float)
b=lift(lead.assign(chromosome=lead.bin_c),lead.bin_s.fillna(0).astype(int),lead.bin_e.fillna(1).astype(int),"bin"); lead["bin_ok"]=lead.index.isin(b.index)&lead.bin_c.notna()
print("leads:",len(lead),"unmatched to dictionary:",int(lead.vclass.isna().sum()))
L=[]
for c,g in lead.groupby("vclass"):
    L.append((c,len(g),g.variant_id.nunique(),int(g.bin_ok.sum()),int((g.bin_ok&g.bp_ok).sum()),int((g.bin_ok&g.bp_ok&((g.span_ok)|g.vclass.isin(["SNV","indel<50bp"]))).sum())))
Ls=pd.DataFrame(L,columns=["variant_class","n_leads","n_unique_variants","bin_lifted","bin_and_breakpoint_lifted","bin_and_breakpoint_and_span_lifted"])
print(summ.to_string(index=False)); print(Ls.to_string(index=False))
summ.to_csv(O+"hprc2_dictionary_liftover_summary.tsv",sep="\t",index=False); Ls.to_csv(O+"hprc2_mqtl_leads_by_variant_class.tsv",sep="\t",index=False)
# non-SNV derived lookup + lead pairs (not committed: data/hprc2/derived)
dic[dic.vclass!="SNV"].drop(columns=["alt_length"]).to_csv(D+"dictionary_nonSNV_hg38.tsv.gz",sep="\t",index=False)
lead[lead.vclass.isin(["SV","indel>=50bp","indel<50bp","complex"])].to_csv(D+"mQTL_leads_nonSNV_hg38.tsv.gz",sep="\t",index=False)
# AF>=1% sensitivity (frequency panel n=230 individuals / 460 haplotypes)
for c in ["SV","indel>=50bp","indel<50bp"]:
    g=lead[(lead.vclass==c)]; print(c,"leads",len(g),"AF>=0.01 & AF<=0.99:",int(((g.AF>=.01)&(g.AF<=.99)).sum()),"bin&bp lifted:",int((g.bin_ok&g.bp_ok).sum()))
