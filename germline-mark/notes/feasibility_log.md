# GermlineMark — feasibility log（可行性週 12/8–12/14）

## 2026-12-08（Day 1）

**上午（v4 下的探針）** — 詳見 `00_panel_assay_table.md`、`01_downloads.md`、`02_feasibility_probes.md`。
- 五個來源平台查實；MethylScan＝MSRE＋EM-seq＋capture；CancerLocator＝450K 參考＋WGBS 測試。
- 小檔下載約 90 MB；liftover／CGI／450K 覆蓋／1000G chr21 remote tabix pilot；Wreath CPU 計時。
- MethylScan Dataset S3 由瀏覽器取得：15,155 個 hg19 區域。

**下午（使用者 v4 審查 → v5＋repo 流程＋chr22 直通）**
- 寫 v5（P2 不利方向、背景突變率控制、grpmax／AC≥20／PASS／1000G 無親緣、probe 子集＋z-score、G1a／G1b、cfMethDB 移出主分析、G0 期限 12/12、MSRE R 類、UXM 25/75 主）。參考文獻 10、27、28 經 Crossref 核對。
- Repo：`resources/panel_table.tsv`、`resources/beds/`（7 個 BED＋SHA256SUMS）、`data/MANIFEST.tsv`（76 列）、`deviations.md`、`tools/pre-commit-size-check.sh`、`env/germline_env.yml`（micromamba 建好：bedtools 2.31.1、bcftools 1.21、htslib、liftOver、pyranges 0.1.7、pysam 0.22.1）。
- 新下載（皆小）：hg38 chr22.fa.gz 12 MB；Karczewski 2020 Supp. Data 10（5 KB，從 59 MB 補充 zip 抽出後刪 zip）；1000G 2,504 人 panel 清單；gnomAD／1000G chr22 tabix index。
- **chr22 UXM 直通流程**（`scripts/10_slice_chr22_uxm.py`，約 7 分鐘，主要花在 1000G remote tabix 322 s）：結果見 `results/slice_chr22/`、`figures/slice_chr22_uxm_P1.png`、STATUS 摘要。

**流程中發現的問題**
1. **UXM 座標是 1-based 閉區間**（wgbstools；start＝第一個 CpG 的 C）。直接當 BED 用，236／236 個 marker 的 CpG 數都會錯（少 1 個）。已在 BED 與 slice 中修正（start−1）；Day-1 的 01／03 腳本有 1 bp 偏移（對重疊率影響可忽略，但正式分析要用 `resources/beds/`）。
2. **MethylScan S3 的 end−start＝119**：判定為 1-based 閉區間 120 bp（BED start−1）；**3,860 對相鄰 tile 重疊**，P1-perCpG 要先合併或去重 CpG。
3. **gnomAD v4.1 genomes 有 23% 的記錄不是 PASS**；舊規則會把 1,809 個變異算成常見，但新規則不算（主要是小群組或 AC 很小）。舊規則會把 marker 的「depletion」誇大成顯著（P1-perCpG p＝0.0015 → 新規則 0.16）。這直接支持使用者的第 3 點。
4. gnomAD 新規則常見位點只有 **88.5%** 見於 1000G 無親緣 2,504 人 → 聯合過濾會丟掉約 11%，要依族群報告。
5. 1000G VCF 已有 `AC_*_unrel`／`AN_*_unrel`（AN＝5,008），實測與 2,504 人基因型計數 48／48 一致 → 不必解析基因型，速度大增。
6. **背景配對仍有失衡**：預期突變率 SMD 0.28、CpG o/e 0.21（目標 < 0.1）。UXM marker 比隨機窗 CpG o/e 高；候選池要更大或改用 caliper／共變量校正。
7. **甲基化代理**：β 來源未取得，CpG 轉換率以 CGI（low）／非 CGI（high）代理；UXM marker 背景 β 中位數 0.90（marker 檔內建），與「非 CGI＝high」一致，但背景窗沒有 β → 標為限制。
8. gnomAD 記錄量：1,416 區約 47 萬 bp 就有 15 萬筆記錄；全基因組 remote tabix 可行（gnomAD 43 s／1,416 區），**1000G 是瓶頸**（322 s）；全 panel 要平行化或核准下載 VCF。
9. 1000G remote 開檔 13 s（下載 index）；已把 `.tbi` 存在 `data/1kg/`、`data/gnomad/` 重複使用。
10. `.venv` 裝 pyranges 失敗（編譯 ncls／sorted_nearest），改由 `germline_env`（conda 版）提供。

**沒做／阻塞**
- 血液 β、精子 β 小檔：未找到可直接下載的小 summary → TBD。
- 沒有 git commit／push（依指示只讓目錄可 commit）。根目錄外的舊研究資料夾未動。


## 2026-12-08 11:00（Day 1 續：大檔下載＋G3 正式計算）

使用者核准約 5 GB 下載（`t31u`）。依 gate 相依性：PanCGI catalogue → G3 → hg38 FASTA → HPRC2 → 1000G chr21。Wreath 權重與 HPRC2 tracks **未下載**。下載清單與驗證見 `notes/01_downloads.md`、`data/MANIFEST.tsv`。

**G3（`scripts/11_g3_pancgi_overlap.py`，定義在跑之前寫死；`results/g3/`）**
- panel marker 從 hg38 liftOver 到 CHM13（UXM U250 99.5%、cfMeDIP pan-cancer 99.6%、MethylScan 99.95%、CancerLocator 99.4%）；未對應者算「無重疊」（保守）。
- PanCGI：33,463 loci；多型（HPRC 陽性與陰性單倍型各 ≥5／462）6,793；多型且有 ≥5 單倍型帶的 SV 等位基因（L2）786。CHM13 無座標的 loci（2,395，多為插入造成的非參考 locus）改用 SV breakpoint ±250 bp 當錨點。
- **L2（主要層）marker 數**：UXM U250 **7**（hyper／hypo 極性＝U）、cfMeDIP pan-cancer **12**（hyper）、MethylScan **2**（hyper）、CancerLocator **63**（mixed）→ 主要 4 panel 合計 **84**；cfMeDIP 癌別專一 46（hyper 29／hypo 17）→ 合計 130。UXM U25 atlas 1（為 U250 子集，不重複計）。
- 判定：**G3 通過**（≥50 markers、≥2 panels）。保留：(1) 63／84 來自 CancerLocator；排除後 21（未達 50）；(2) 獨立 L2 locus 很少（UXM 4＋2、cfMeDIP pan-cancer 7＋3、MethylScan 1、CancerLocator 47＋16）；(3) 放寬到 L1（多型但不要求 SV）有 3,975，加 ±2 kb 側翼 L2＝379，是敏感度分析。
- **1000G chr21 交叉檢查**（`scripts/13_…`，只用 2,504 無親緣的 `*_unrel` 頻率）：chr21 上 SV／≥50 bp indel 共 3,184（無親緣中有出現 3,149；AF_unrel ≥1%：534）。與 marker 重疊（任何出現）：UXM 9.2%、cfMeDIP pan-cancer 5.3%、MethylScan 2.1%、CancerLocator 11.8%；**AF_unrel ≥1% 時：UXM 0／141、cfMeDIP pan-cancer 0／209、MethylScan 1／189、CancerLocator 8／389**。這修正了早先「chr21 外推 >880／>750 個」的樂觀估計——該估計用的是「任何出現」。
- 結論：G3 形式上過關，但 Aim 3 的 SV 事件池偏小且集中在 CancerLocator／cfMeDIP；是否值得下載 Wreath 權重要看這個，**需使用者確認再下載**。

**hg38 FASTA 與 contig 檢查**
- NCBI GRCh38 no-alt analysis set（UCSC 命名，195 條序列；chr1–22、X、Y、M 加 unlocalized／unplaced／random）；bgzip＋`samtools faidx` 完成。
- gnomAD v4.1 chr22 表頭與 1000G 30× chr22 表頭各列 24 條 contig（chr1–22、X、Y）：名稱與長度與 FASTA **全部一致（24／24，0 不符）**；兩者都沒有 chrM。
- 1000G chr21 本地 VCF：3,202 樣本；2,504 無親緣清單全部在內；frequencies 一律用 `*_unrel` INFO，模擬時用 `data/1kg/unrelated_2504.samples.txt` 篩樣本。

**HPRC2 dictionary → hg38（`scripts/12_…`，`results/g5/`）**
- dictionary 8,086,336 變異（SNV 6.68M、indel<50 bp 1.25M、complex 105k、SV 49,454、≥50 bp indel 1,906）。
- liftover（CHM13→hg38，UCSC hs1ToHg38 chain）breakpoint（1 bp）：全部 98.62%；SNV 99.13%；indel<50 96.44%；complex 96.26%；**SV 91.02%**；≥50 bp indel 89.45%。span 全長（minMatch 0.95）：SV 78.05%、≥50 bp indel 82.69%、complex 94.74%。
- mQTL leads 1,641,874 筆（全部對得上 dictionary）：SV 32,097（15,252 個 SV）、≥50 bp indel 472、complex 14,332、indel<50 300,480、SNV 1,294,493。可用於 hg38 的 pair（200 bp bin 與 breakpoint 都 lift 成功）：SV 28,934、≥50 bp indel 400。AF 介於 1–99%（230 人）：SV 22,842。→ G5 退路事件數遠超過 100。
- 注意：SV 的 span 在 hg38 lift 失敗率 22%（多為重複／非 syntenic 區），分析時 breakpoint 與 span 要分開處理。
- dictionary 的 AF 來自 230 位 HPRC 個體，與 1000G 的頻率不可混用。

**問題／待辦**
- MANIFEST 先前有 `TBD` 列（v5src、hprc2search 快照），已補來源；`data/` 根目錄兩個重複 `.tbi` 保留未刪。
- 1000G 其他染色體、gnomAD 其他染色體尚未下載或取 index。
- 未做：Wreath 權重、HPRC2 tracks（依指示）。
