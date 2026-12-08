# 01 — 下載清單（2026-12-08）

全部在 `germline-mark/data/`（gitignored，不進 git）。沒有任何單檔 >50 MB；沒有下載完整 gnomAD／1000G。

| 項目 | 本地路徑 | 大小 | 來源 | 備註 |
|---|---|---|---|---|
| UXM U250 markers hg38／hg19 | `data/uxm/Markers.U250.hg38.tsv`、`…hg19.tsv` | 1.24 MB／1.39 MB | github.com/nloyfer/UXM_deconv `supplemental/` | 9,520／9,538 markers |
| UXM U25 atlas hg38／hg19 | `data/uxm/Atlas.U25.l4.hg38.tsv`、`…hg19.tsv` | 224 KB／220 KB | 同上 | 900 markers，檔名 `l4`＝片段 ≥4 CpG |
| UXM `Markers.U25.bed`（tutorial）＋原始碼 | `data/uxm/Markers.U25.bed`、`*.py`、`README.md` | 246 KB＋約 30 KB | 同上 | 952 markers |
| PanCGI states（allele／locus × 462 haplotypes） | `data/pancgi/PanCGI_resource_v1.0.0/genotypes/` | 2.18 MB＋0.72 MB | github.com/tianjie16/PanCGI release `resource-v1.0.0` | md5 已核對 |
| PanCGI allele sequences | `…/sequences/PanCGI_alleles.fa.gz` | 9.8 MB（解壓前 tar 9.77 MB） | 同上 | md5 已核對；**>5 MB，只在 data/（gitignored）** |
| PanCGI trajectories | `…/evolution/PanCGI_trajectories.tsv.gz` | 57 KB | 同上 | |
| PanCGI／HPRC2 `FILES.tsv`、`README`、`SCHEMA.json` | `data/pancgi/`、`data/hprc2/` | 約 0.4 MB | 同上 | 用來確認檔案清單 |
| cfMeDIP DMR BED（pan-cancer ＋ 各癌別 hyper／hypo ＋ blood／age／sex 區域；共 27 檔） | `data/cfmedip/*.bed` | 2.4 MB 合計 | Zenodo 15191455（1.9 GB zip，**只用 HTTP range 抽出小 BED，沒下載整包**） | 沒抽 `PBL_depleted_regions_in_hg38.bed`（76 MB）與 RDS（每個約 60 MB） |
| CancerLocator cluster 邊界＋probe 對應表 | `data/misc/cancerlocator/*.tsv.gz` | 0.45 MB＋2.07 MB | github.com/jasminezhoulab/CancerLocator `data/` | 42,374 clusters |
| UCSC liftOver chains（hg19→hg38、hg19↔hs1、hg38↔hs1） | `data/chains/*.over.chain.gz`（5 檔） | 0.23／2.51／2.68／2.86／2.88 MB | hgdownload.soe.ucsc.edu | hs1＝T2T‑CHM13 v2.0 |
| UCSC CpG island hg19／hg38 | `data/misc/cpgIslandExt.*.txt.gz` | 0.68／0.72 MB | UCSC | 用於 G3 上限代理 |
| Illumina 450K hg38 manifest（Zhou 2017） | `data/misc/HM450.hg38.manifest.tsv.gz` | **28.9 MB** | zhouserver.research.chop.edu/InfiniumAnnotation | 用於 P2 的 450K probe 覆蓋與 probe SNP mask；<50 MB |
| Wreath repo（程式，無權重） | `data/misc/wreath-framework/` | 2.2 MB | github.com/FunctionLab/wreath-framework | 權重 `wreath.pth` 597 MB **未下載** |
| Melody repo（程式，無權重） | `data/misc/Melody/` | 16 MB（含 .git） | github.com/FakeEnd/Melody | 權重在 Google Drive，未取 |
| Python venv（torch CPU 2.15、pyliftover、pysam…） | `.venv/` | 1.2 GB | pip | 僅本機計時／分析用，gitignored |

總計 `data/` 約 90 MB。

## 因 >50 MB 或需帳號而**未下載**（需使用者核准）

| 項目 | 大小 | 為什麼需要 | 備註 |
|---|---|---|---|
| HPRC2 `HPRC2_molQTL_leads_v1.0.0.tar.gz`（mQTL 領先變異，1,641,874 筆） | 170 MB | G5 退路：以 mQTL leads 中的 SV／indel 當真值 | 單一檔案不能個別下載，只有整包 tar |
| HPRC2 `HPRC2_variant_dictionary_v1.0.0.tar.gz`（含 `variant_type`、`SVLEN`） | 150 MB | 解析 mQTL leads 的 variant_id；也可做 SV 與 panel 重疊 | 同上 |
| HPRC2 `HPRC2_methylome_tracks_v1.0.0.tar.gz`（含 `population_DMRs.bed.gz` 10.9 MB、HVMR 1.1 MB、HVDR 0.18 MB） | 477 MB | **population DMRs（superpopulation 專一，217,637 筆）對 Aim 2 很直接**；HVMR 可當 mQTL 之外的間接干擾目錄 | 其餘 tracks 為 100+ MB bedGraph／bigWig，不需要 |
| PanCGI `PanCGI_catalogue_v1.0.0.tar.gz`（含 `loci.tsv.gz` 0.56 MB、`alleles.tsv.gz` 4.3 MB，**但同包有 254 MB 與 387 MB 的 membership／members**） | 615 MB | G3：PanCGI loci 座標與關聯 SV 位置；沒有它不能算 panel × PanCGI 重疊 | 建議下載後只留 loci＋alleles，其餘刪除 |
| Wreath 權重 `wreath.pth` | 597 MB | 真正推論（本次只用隨機權重計時） | `HEAD` 回 200；README 提到可能要帳密，未驗證實際下載 |
| 1000G 30× 高覆蓋 phased VCF（含 SV） | chr21 427 MB、chr22 446 MB、chr1 2.39 GB（全部 22 條約 20 GB 級，未逐條加總） | Aim 1 bisulfite 線的真實基因型模擬 | 本次只用 remote tabix 範圍查詢（chr21 pilot，見 02） |
| MethylScan Dataset S3 | 小（xlsx） | MethylScan panel 座標 | **PNAS 回 403**；需瀏覽器或使用者下載 |
| hg38 FASTA | 約 0.9 GB（gz） | 算每個 marker 的 CpG 數、判斷 CpG 內變異類別（A／B／C／D） | Layer 1 必備，建議核准 |

## 2026-12-08 下午新增（皆在已核准範圍內）
| 項目 | 本地路徑 | 大小 | 來源 |
|---|---|---|---|
| hg38 chr22 FASTA（＋解壓與 .fai） | `data/ref/chr22.fa.gz`、`chr22.fa` | 12 MB（解壓 51 MB） | UCSC hg38 chromosomes |
| gnomAD 突變率表（Karczewski 2020 Supp. Data 10） | `data/mutrate/supplementary_dataset_10_mutation_rates.tsv.gz` | 5 KB | Nature 補充 zip（59 MB，抽出後已刪；sha256 在 `data/mutrate/zip.sha256`） |
| 1000G 2,504 人清單 | `data/1kg/integrated_call_samples_v3.20130502.ALL.panel` | 55 KB | IGSR |
| gnomAD v4.1 chr22／1000G 30× chr22 tabix index | `data/gnomad/*.tbi`、`data/1kg/*.tbi` | 37 KB 各 | 原始 VCF 只做 remote tabix |
| chr22 slice 快取 | `data/slice_cache/` | 約 55 MB | 衍生 |

完整清單（含 sha256）：`data/MANIFEST.tsv`（committed）。
