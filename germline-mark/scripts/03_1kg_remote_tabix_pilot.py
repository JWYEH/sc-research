"""Tiny remote-tabix pilot (no VCF download): 1000G 30x phased SNV/INDEL/SV panel (hg38), chr21 only.
Counts, per panel, markers on chr21 with >=1 variant, >=1 common (AF>=0.01) variant, and any SV/indel>=50bp overlap.
Only index + queried byte ranges are fetched."""
import pysam, pandas as pd, time, sys
URL="https://ftp.1000genomes.ebi.ac.uk/vol1/ftp/data_collections/1000G_2504_high_coverage/working/20220422_3202_phased_SNV_INDEL_SV/1kGP_high_coverage_Illumina.chr21.filtered.SNV_INDEL_SV_phased_panel.vcf.gz"
D='data/'
P={}
d=pd.read_csv(D+'uxm/Markers.U250.hg38.tsv',sep='\t'); P['UXM_U250']=d[d.iloc[:,0]=='chr21'].iloc[:,[0,1,2]].values.tolist()
d=pd.read_csv(D+'cfmedip/panCancer_Hyper_DMRs.bed',sep='\t',header=None); P['cfMeDIP_panCancer_hyper']=d[d[0]=='chr21'][[0,1,2]].values.tolist()
t=time.time(); vf=pysam.VariantFile(URL); print('opened',round(time.time()-t,1),'s; samples',len(vf.header.samples),'info',list(vf.header.info.keys())[:12],flush=True)
rows=[]
for k,regs in P.items():
    n=len(regs); any_v=common=sv=0; nvar=0; t=time.time()
    for c,s,e in regs:
        hit=hitc=hsv=False
        for r in vf.fetch(c,int(s),int(e)):
            nvar+=1; hit=True
            af=r.info.get('AF'); af=af[0] if af else 0
            if af>=0.01: hitc=True
            svt=r.info.get('SVTYPE') if 'SVTYPE' in r.info else None
            if svt or abs(len(r.ref)-max(len(a) for a in r.alts or ['N']))>=50: hsv=True
        any_v+=hit; common+=hitc; sv+=hsv
    r=dict(panel=k,chr='chr21',n_markers=n,with_any_var=any_v,with_common_var=common,with_SV_or_ge50bp_indel=sv,n_var_records=nvar,seconds=round(time.time()-t,1)); print(r,flush=True); rows.append(r)
pd.DataFrame(rows).to_csv('results/03_1kg_remote_tabix_pilot_chr21.tsv',sep='\t',index=False)
