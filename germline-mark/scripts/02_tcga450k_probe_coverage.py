"""P2 feasibility: how many panel markers contain >=1 / >=3 Illumina 450K probes (hg38 manifest, Zhou 2017)?
Also fraction of those probes with common-SNP masks (array line direct-interference proxy)."""
import pandas as pd, numpy as np
m=pd.read_csv('data/misc/HM450.hg38.manifest.tsv.gz',sep='\t',usecols=['CpG_chrm','CpG_beg','probeID','MASK_general','MASK_snp5_common','MASK_snp5_GMAF1p','MASK_extBase'],low_memory=False)
m=m[m.CpG_chrm.notna()]
print('450K probes with hg38 coordinates',len(m),'| MASK_general frac',round(m.MASK_general.astype(str).eq('True').mean(),3),'| snp5_common frac',round(m.MASK_snp5_common.astype(str).eq('True').mean(),3))
P={c:(g.CpG_beg.values.copy(),g.MASK_general.astype(str).eq('True').values) for c,g in m.groupby('CpG_chrm')}
for k in P: o=np.argsort(P[k][0]); P[k]=(P[k][0][o],P[k][1][o])
def cov(name,c,s,e):
    n1=n3=n3u=0
    for ci,si,ei in zip(c,s,e):
        if ci not in P: continue
        pos,mk=P[ci]; i=np.searchsorted(pos,si); j=np.searchsorted(pos,ei); k=j-i
        n1+=k>=1; n3+=k>=3; n3u+=(k-mk[i:j].sum())>=3
    n=len(s); r=dict(panel=name,n=n,ge1_probe=n1,frac_ge1=round(n1/n,3),ge3_probe=n3,frac_ge3=round(n3/n,3),ge3_unmasked=n3u,frac_ge3_unmasked=round(n3u/n,3)); print(r); return r
rows=[]
d=pd.read_csv('data/uxm/Markers.U250.hg38.tsv',sep='\t'); rows.append(cov('UXM_U250_hg38',d.iloc[:,0],d.iloc[:,1],d.iloc[:,2]))
d=pd.read_csv('data/uxm/Atlas.U25.l4.hg38.tsv',sep='\t'); rows.append(cov('UXM_U25_hg38',d.iloc[:,0],d.iloc[:,1],d.iloc[:,2]))
d=pd.read_csv('data/cfmedip/panCancer_Hyper_DMRs.bed',sep='\t',header=None); rows.append(cov('cfMeDIP_panCancer_hyper',d[0],d[1],d[2]))
pd.DataFrame(rows).to_csv('results/02_tcga450k_probe_coverage.tsv',sep='\t',index=False)
