"""GermlineMark feasibility: (1) liftover loss of panel markers hg19/hg38 -> CHM13 (hs1) / hg38;
(2) upper-bound proxy for G3: fraction of markers overlapping any UCSC CpG island (not PanCGI itself).
Inputs: data/ (gitignored). Output: results/01_liftover_cgi_pilot.tsv (small)."""
import pandas as pd, numpy as np, gzip, bisect, os
from pyliftover import LiftOver
D='data/'
lo={k:LiftOver(D+f'chains/{k}.over.chain.gz') for k in ['hg19ToHg38','hg38ToHs1','hg19ToHs1','hs1ToHg38']}
def lift(lov,chrom,s,e):
    a=lov.convert_coordinate(chrom,s); b=lov.convert_coordinate(chrom,e-1)
    if not a or not b: return False
    if a[0][0]!=b[0][0]: return False
    L=abs(b[0][1]-a[0][1])+1; return 0.5<=L/max(1,(e-s))<=2.0
def panel(name):
    if name=='UXM_U250_hg38':
        d=pd.read_csv(D+'uxm/Markers.U250.hg38.tsv',sep='\t'); return d.iloc[:,0],d.iloc[:,1],d.iloc[:,2],'hg38'
    if name=='UXM_U25_hg38':
        d=pd.read_csv(D+'uxm/Atlas.U25.l4.hg38.tsv',sep='\t'); return d.iloc[:,0],d.iloc[:,1],d.iloc[:,2],'hg38'
    if name=='cfMeDIP_panCancer_hyper':
        d=pd.read_csv(D+'cfmedip/panCancer_Hyper_DMRs.bed',sep='\t',header=None); return d[0],d[1],d[2],'hg38'
    if name=='CancerLocator_clusters':
        d=pd.read_csv(D+'misc/cancerlocator/cpg_clusters_boundaries.tsv.gz',sep='\t'); return d.chr,d.start-1,d.end,'hg19'
def cgis(build):
    d=pd.read_csv(D+f'misc/cpgIslandExt.{build}.txt.gz',sep='\t',header=None,usecols=[1,2,3])
    out={}
    for c,g in d.groupby(1): g=g.sort_values(2); out[c]=(g[2].values,g[3].values)
    return out
cg={b:cgis(b) for b in ['hg19','hg38']}
def in_cgi(build,c,s,e):
    if c not in cg[build]: return False
    st,en=cg[build][c]; i=np.searchsorted(st,e)  # islands starting before e
    return bool(i>0 and (en[:i]>s).any()) if i<400 else bool((en[max(0,i-60):i]>s).any())
rows=[]
for name in ['UXM_U250_hg38','UXM_U25_hg38','cfMeDIP_panCancer_hyper','CancerLocator_clusters']:
    c,s,e,b=panel(name); c=c.astype(str); c=np.where(pd.Series(c).str.startswith('chr'),c,'chr'+pd.Series(c))
    n=len(s); targets={'hg38':['hg38ToHs1'],'hg19':['hg19ToHg38','hg19ToHs1']}[b]
    r={'panel':name,'build':b,'n':n}
    for t in targets:
        ok=sum(lift(lo[t],ci,int(si),int(ei)) for ci,si,ei in zip(c,s,e)); r[f'lift_{t}_ok']=ok; r[f'lift_{t}_frac']=round(ok/n,4)
    cgi=sum(in_cgi(b,ci,int(si),int(ei)) for ci,si,ei in zip(c,s,e)); r['overlap_any_UCSC_CGI']=cgi; r['frac_in_CGI']=round(cgi/n,4)
    rows.append(r); print(r,flush=True)
pd.DataFrame(rows).to_csv('results/01_liftover_cgi_pilot.tsv',sep='\t',index=False)
