#!/usr/bin/env python
"""G3 check: panel markers x PanCGI polymorphic / SV-linked CGI loci (CHM13 coordinates).
Run from germline-mark/ with germline_env on PATH (liftOver, bedtools).

DEFINITIONS (fixed BEFORE running; not tuned on the result):
  L0 any PanCGI locus overlap (CHM13 locus bounds, 1-based closed -> BED start-1)
  L1 overlaps a polymorphic locus: HPRC positive AND negative haplotypes each >= 5 of 462 (~1%)
  L2 (PRIMARY, "usable SV/PanCGI pair") L1 and the locus has >=1 allele with associated_SV_id (INS/DEL)
     carried by >= 5 HPRC haplotypes (~1%)
     Locus anchor: CHM13 locus bounds when the locus has CHM13 coordinates (n=31,068 loci); loci with no CHM13 coordinates
     (non-reference/insertion loci, 2,395) are anchored at the SV breakpoint (SV id chrom + associated_SV_CHM13_position) +-250 bp.
  sensitivity: flank +-2 kb (CGI shore); SV breakpoint (associated_SV_CHM13_position) within marker +-250 bp
G3 criterion (v5): >= 50 markers across >= 2 panels in the PRIMARY tier L2 (panels counted if >= 1 marker; the
'>=2 panels' needs >=2 panels each with >=1 marker; we also report >=10 markers per panel).
Panels are lifted hg38 -> CHM13 (hs1) with UCSC chain; unmapped markers are counted as non-overlapping (conservative).
"""
import subprocess, os, sys, pandas as pd, numpy as np
B="resources/beds/"; P="data/pancgi/PanCGI_resource_v1.0.0/catalogue/"; OUT="results/g3/"
os.makedirs(OUT, exist_ok=True)
CH="data/chains/hg38ToHs1.over.chain.gz"
def sh(c): subprocess.run(c, shell=True, check=True)
def lift(bed, name):
    o=f"{OUT}tmp_{name}.hs1.bed"; u=f"{OUT}tmp_{name}.unmapped"
    sh(f"liftOver -bedPlus=4 {bed} {CH} {o} {u} 2>/dev/null")
    return pd.read_csv(o,sep="\t",header=None,names=["chrom","start","end","name"]), sum(1 for l in open(u) if not l.startswith("#"))
# ---- panel groups: (panel, bed, filter on name field, polarity function)
cfm=pd.read_csv(B+"cfmedip_dmrs.hg38.bed",sep="\t",header=None,names=["chrom","start","end","name"])
pan=[]
def add(panel, df, pol):
    d=df.copy(); d["panel"]=panel; d["polarity"]=pol(d); d["uid"]=d.panel+":"+d.index.astype(str); pan.append(d)
u=pd.read_csv(B+"uxm_U250.hg38.bed",sep="\t",header=None,names=["chrom","start","end","name"]); add("UXM_U250",u,lambda d:"U")
u=pd.read_csv(B+"uxm_U25_atlas.hg38.bed",sep="\t",header=None,names=["chrom","start","end","name"]); add("UXM_U25_atlas",u,lambda d:"U")
add("cfMeDIP_panCancer",cfm[cfm.name.str.startswith("panCancer")],lambda d:"hyper")
cs=cfm[~cfm.name.str.startswith("panCancer")]; add("cfMeDIP_cancerSpecific",cs,lambda d:d.name.str.split("|").str[1].str.lower())
m=pd.read_csv(B+"methylscan_S3.hg38.bed",sep="\t",header=None,names=["chrom","start","end","name"]); add("MethylScan_S3",m,lambda d:"hyper")
c=pd.read_csv(B+"cancerlocator_clusters.hg38.bed",sep="\t",header=None,names=["chrom","start","end","name"]); add("CancerLocator",c,lambda d:"mixed")
rows=[]; lifted=[]
for d in pan:
    p=d.panel.iloc[0]; n0=len(d)
    # unique id carried in name field so we can map back after liftover
    t=d[["chrom","start","end"]].copy(); t["name"]=d.uid.values
    f=f"{OUT}tmp_{p}.hg38.bed"; t.to_csv(f,sep="\t",header=False,index=False)
    L,un=lift(f,p); L=L.merge(d[["uid","panel","polarity"]],left_on="name",right_on="uid"); lifted.append(L)
    rows.append((p,n0,len(L),un))
mk=pd.concat(lifted,ignore_index=True)
nm=pd.DataFrame(rows,columns=["panel","n_markers","n_lifted_chm13","n_unmapped"])
# ---- PanCGI tables
loc=pd.read_csv(P+"PanCGI_loci.tsv.gz",sep="\t",low_memory=False)
al=pd.read_csv(P+"PanCGI_alleles.tsv.gz",sep="\t",low_memory=False)
loc["poly"]=(loc.HPRC_positive_haplotypes>=5)&(loc.HPRC_negative_haplotypes>=5)
sv=al[al.associated_SV_id.notna()&(al.HPRC_haplotypes_with_allele>=5)]
svloc=sv.groupby("locus_id").agg(n_sv_alleles=("allele_id","size"),sv_types=("associated_SV_type",lambda x:",".join(sorted(set(x)))),
                                 sv_pos=("associated_SV_CHM13_position",lambda x:list(x))).reset_index()
loc=loc.merge(svloc,on="locus_id",how="left"); loc["svlinked"]=loc.n_sv_alleles.notna()
loc["tier"]=np.where(loc.poly&loc.svlinked,"L2",np.where(loc.poly,"L1","L0"))
loc_b=loc[["CHM13_chromosome","CHM13_locus_start","CHM13_locus_end","locus_id"]].copy(); loc_b["CHM13_locus_start"]-=1
loc_b=loc_b.dropna().astype({"CHM13_locus_start":int,"CHM13_locus_end":int}).sort_values(["CHM13_chromosome","CHM13_locus_start"])
loc_b.to_csv(OUT+"tmp_loci.bed",sep="\t",header=False,index=False)
mk=mk.sort_values(["chrom","start"]); mk[["chrom","start","end","uid"]].to_csv(OUT+"tmp_mk.bed",sep="\t",header=False,index=False)
def inter(flank):
    f=OUT+f"tmp_inter_{flank}.tsv"
    sh(f"bedtools slop -i {OUT}tmp_loci.bed -g data/chains/hs1.chrom.sizes -b {flank} > {OUT}tmp_loci_f.bed" if flank else f"cp {OUT}tmp_loci.bed {OUT}tmp_loci_f.bed")
    sh(f"bedtools intersect -a {OUT}tmp_mk.bed -b {OUT}tmp_loci_f.bed -wa -wb > {f}")
    x=pd.read_csv(f,sep="\t",header=None,names=["c","s","e","uid","lc","ls","le","locus_id"])
    return x
if not os.path.exists("data/chains/hs1.chrom.sizes"):
    # derive from the PanCGI assembly contig table? use the loci max as fallback not valid -> fetch chrom sizes locally from hs1 chain header
    sh("zcat data/chains/hg38ToHs1.over.chain.gz | awk '$1==\"chain\"{print $8\"\\t\"$9}' | sort -u > data/chains/hs1.chrom.sizes")
res={}
x0=inter(0); x2=inter(2000)
def tiers(x):
    x=x.merge(loc[["locus_id","tier","poly","svlinked"]],on="locus_id")
    s={}
    s["L0"]=set(x.uid); s["L1"]=set(x[x.poly].uid); s["L2"]=set(x[x.poly&x.svlinked].uid); return s
t0=tiers(x0); t2=tiers(x2)
# SV breakpoints (valid ids only; chrom/pos parsed from SV id), alleles with >=5 haplotypes
sv=sv[(sv.associated_SV_id!=".")&sv.associated_SV_CHM13_position.notna()].copy()
sv["c"]=sv.associated_SV_id.str.split("-").str[0]; sv["p"]=sv.associated_SV_CHM13_position.astype(int)
sv=sv.merge(loc[["locus_id","poly","CHM13_locus_start"]],on="locus_id",suffixes=("","_l"))
svb=sv[["c","p","locus_id","poly","CHM13_locus_start_l"]].drop_duplicates(); svb["s"]=svb.p-1; svb["e"]=svb.p
svb=svb.sort_values(["c","s"]); svb[["c","s","e","locus_id"]].to_csv(OUT+"tmp_svpos.bed",sep="\t",header=False,index=False)
sh(f"bedtools slop -i {OUT}tmp_mk.bed -g data/chains/hs1.chrom.sizes -b 250 | bedtools intersect -a - -b {OUT}tmp_svpos.bed -wa -wb > {OUT}tmp_mk_svpos.tsv")
sp=pd.read_csv(OUT+"tmp_mk_svpos.tsv",sep="\t",header=None,names=["c","s","e","uid","c2","s2","e2","locus_id"])
sp=sp.merge(loc[["locus_id","poly","CHM13_locus_start"]],on="locus_id")
svpos=set(sp.uid)                                   # SV breakpoint within marker +-250 bp (any SV allele >=5 hap)
nocoord=set(sp[sp.poly&sp.CHM13_locus_start.isna()].uid)   # L2 via breakpoint anchor (coordinate-less loci)
t0["L2"]=t0["L2"]|nocoord; t2["L2"]=t2["L2"]|nocoord
mk["L0"]=mk.uid.isin(t0["L0"]); mk["L1"]=mk.uid.isin(t0["L1"]); mk["L2"]=mk.uid.isin(t0["L2"])
mk["L2_flank2kb"]=mk.uid.isin(t2["L2"]); mk["L1_flank2kb"]=mk.uid.isin(t2["L1"]); mk["SVbp_in_marker250"]=mk.uid.isin(svpos)
mk.drop(columns=["name"]).to_csv(OUT+"g3_marker_flags.tsv.gz",sep="\t",index=False)
cols=["L0","L1","L2","L2_flank2kb","SVbp_in_marker250"]
tab=mk.groupby("panel")[cols].sum().reset_index().merge(nm,on="panel")
tab=tab[["panel","n_markers","n_lifted_chm13"]+cols]
tab.to_csv(OUT+"g3_by_panel.tsv",sep="\t",index=False)
pol=mk.groupby(["panel","polarity"]).agg(n=("uid","size"),**{c:(c,"sum") for c in cols}).reset_index()
pol.to_csv(OUT+"g3_by_panel_polarity.tsv",sep="\t",index=False)
# locus-level summary
ll=loc.groupby("tier").size(); print(ll.to_string())
print("PanCGI loci:",len(loc),"poly:",int(loc.poly.sum()),"SV-linked poly (L2):",int((loc.tier=='L2').sum()))
print(tab.to_string(index=False)); print(pol.to_string(index=False))
# G3 call on PRIMARY panels (exclude duplicate/subset panels: U25_atlas is a subset of UXM; cfMeDIP_cancerSpecific listed separately)
prim=["UXM_U250","cfMeDIP_panCancer","MethylScan_S3","CancerLocator","cfMeDIP_cancerSpecific"]
ptab=tab[tab.panel.isin(prim)].set_index("panel")
for c in ["L2","L1","L2_flank2kb"]:
    tot=int(ptab[c].sum()); k=int((ptab[c]>=1).sum()); k10=int((ptab[c]>=10).sum())
    print(f"G3 [{c}] total markers={tot}; panels>=1: {k}; panels>=10: {k10}; PASS={tot>=50 and k>=2}")
# unique-marker count after merging overlapping tiles (MethylScan tiles overlap)
# ---- unique L2 loci per panel and robustness (added after first run; does not change definitions)
x=x0.merge(loc[["locus_id","poly","svlinked"]],on="locus_id"); x=x[x.poly&x.svlinked]
u=x.merge(mk[["uid","panel"]],on="uid").groupby("panel").locus_id.nunique()
print("unique L2 loci (coord-bearing) per panel:\n",u.to_string())
sp2=sp[sp.poly&sp.CHM13_locus_start.isna()].merge(mk[["uid","panel"]],on="uid").groupby("panel").locus_id.nunique()
print("unique L2 loci via SV-breakpoint anchor per panel:\n",sp2.to_string())
nocl=ptab.drop(index="CancerLocator")["L2"].sum(); print("L2 total excluding CancerLocator:",int(nocl))
nocs=ptab.drop(index="cfMeDIP_cancerSpecific")["L2"].sum(); print("L2 total excluding cfMeDIP_cancerSpecific:",int(nocs), "panels>=1:",int((ptab.drop(index='cfMeDIP_cancerSpecific')['L2']>=1).sum()))
