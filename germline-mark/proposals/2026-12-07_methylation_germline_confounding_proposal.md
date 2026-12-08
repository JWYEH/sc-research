---
title: "研究計畫書（Proposal）：Germline 變異對公開 cfDNA／組織來源甲基化標記的干擾"

author: "sc-research 專案（O18 + O33 合併題目，草稿）"
---

**工作標題：** GermlineMark — A germline-methylation audit of public cfDNA / tissue-of-origin methylation markers, with a sequence-model benchmark for structural-variant methylation effects

（中文：公開 cfDNA／組織來源甲基化標記中有多少落在 germline 驅動的甲基化區？序列模型能否預測 SV／插入／CGI 增減的甲基化效應？）

# 摘要

cfDNA 甲基化是多癌早篩（MCED）與組織來源（tissue-of-origin, TOO）判定的核心訊號，但人際甲基化變異有相當比例受 germline 控制：GoDMC blood mQTL、33,574 個 sequence-dependent ASM 區域（Rosenski 2026）、約一半受遺傳控制的 34,972 個 blood VMP（Grant 2026），以及 HPRC2 長讀長甲基化組中與插入／缺失相關的 DMR 和 PanCGI（47,039 個 CGI alleles，62% 來自 SV）。目前沒有研究系統性地把公開 cfDNA marker panel 與這些 germline 甲基化目錄做比對。本計畫分三部分：(1) 用 matched-background 的富集統計，估計五套公開 panel 中「germline-confounded marker 的比例」；(2) 以族群等位頻率差異評估其族裔依賴性，並在 GSE186888（17 EUR + 6 AFR 健康血漿 cfDNA WGBS）中做小樣本驗證；(3) 以 HPRC2 SV-DMR 與 PanCGI 為真值，測試 CPU 可跑的序列模型（Wreath、Melody；AlphaGenome 2 為選配）能否預測 SV 與 CGI-gain 的甲基化效應，作為 SNV 以外變異的 marker 風險標註工具。產出為可重用的 marker × germline 註解表與基準。主張限定為「marker 被干擾的比例與可預測性」，**不推論 MCED 的偽陽性率**。

# 研究動機與背景

1. **公開 cfDNA／TOO marker：** Loyfer 正常細胞型態甲基化 atlas 與 UXM 反卷積 marker（Nature 2023）、pan-cancer cfMeDIP 的 14,202 個 DMR（Nat Cancer 2026）、MethylScan 的 15,155 個區域（PNAS 2025）、CancerLocator CpG clusters、cfMethDB biomarkers。Galleri 的 103,456 個區域座標未公開。
2. **甲基化有可觀的 germline 成分：** GoDMC（27,750 位歐洲族裔全血樣本）的 cis/trans mQTL；Rosenski 2026 在 39 種純化細胞型態找到的 33,574 個 SNP 控制 ASM 區域；Grant 2026 全血 34,972 個 VMP（約一半受遺傳控制）；全身一致的 CoRSIV。HPRC2：19.10% 的插入（107,040 個中）和 23.64% 的缺失（77,260 個中）伴隨至少一個 DMR，集中在斷點附近。PanCGI 有 47,039 個 CGI alleles（33,463 個 loci），其中 8,040 個不存在於 CHM13，顯示 CGI 本身是多型性特徵。
3. **臨床線索：** DeBias（Genome Biol 2026）發現健康者 cancer-like 分數有族裔偏差，但最受影響 features 的 race-specific meQTL 富集輕微且不顯著；Dong et al.（GPB 2025）在 GSE186888 發現 21/101 個 Pop-CMR 有 EUR–AFR 差異，多數與 SNP 相關；2,790 位無癌者中 4.1% 有 cfDNA BRCA1 promoter 甲基化，屬體質性 mosaic epimutation（JCO PO）；Harbinger 以 cfDNA 減去配對 WBC gDNA 的個體內分析提升 specificity。
4. **反向證據：** GRAIL CCGA（Prev Med 2022）與 NHS-Galleri（Nat Med 2026）報告各族裔 specificity 與 PPV 相近，所以族裔依賴效應即使存在也可能很小。本研究定位為 **marker 層級的風險稽核**，不宣稱臨床偽陽性。
5. **序列模型在 SV 上是空白：** Wreath（Nat Genet 2026，2,048 bp 輸入）只在 GTEx SNV mQTL 上驗證（變異距 CpG ±1 kb）。Melody（Nat Commun 2026，10 kb 輸入）已做三套 meQTL 的 SNV benchmark。兩者都未測 SV、插入或 CGI 增減。AlphaGenome 1 沒有甲基化輸出；AlphaGenome 2 有 `METHYLATION` 輸出與 `MethylationScorer`，其 SV 甲基化效應尚未被獨立評估。

# Gap 與研究機會（novelty vs prior work）

| 既有工作 | 做了什麼 | 沒做什麼（本計畫的空間） |
|---|---|---|
| DeBias 2026 | 一個 panel（MethylScan）的族裔偏差校正，並檢查 meQTL 富集 | 未跨 panel；未用 SV/CGI/ASM/VMP 目錄；資料為 controlled access |
| Dong GPB 2025 | 101 個 Pop-CMR 在 cfDNA 的族群差異 | 未針對 MCED/TOO marker panel |
| GRAIL／NHS-Galleri | 臨床層級各族裔表現 | 不揭露 marker；非位點層級 |
| Rosenski 2026、Grant 2026、HPRC2 | 建立 germline 甲基化目錄 | 未對照臨床 cfDNA marker |
| Wreath、Melody | SNV mQTL 預測 | 未測 SV、插入、CGI-gain |

**機會：** 一份目前未見先例的「公開 cfDNA／TOO marker × 全類型 germline 甲基化目錄」系統稽核，附上可為新 marker 做 SV 風險預測的序列模型基準，並提供 marker 開發者可直接使用的 blacklist／annotation。

# Specific Aims 與假設

- **Aim 1（稽核）：** 量化各公開 panel 落在 germline 驅動甲基化區（mQTL、ASM、VMP、CoRSIV、SV-DMR、PanCGI 多型 CGI）的比例，並與 matched background 比較。
  - *H1：* TOO／細胞型態特異 marker（UXM）比 cancer-vs-normal DMR 有更高的 germline 重疊，因為少數 marker 承擔大量判別權重。
- **Aim 2（族裔依賴與 cfDNA 驗證）：** 以 1000 Genomes／HPRC2 族群等位頻率，估計 confounded markers 的 EUR–AFR 頻率差；並在 GSE186888 檢驗 confounded markers 在 EUR 與 AFR 健康血漿 cfDNA 中的偏移是否較大。
  - *H2：* confounded markers 的族群間 methylation 偏移顯著大於 matched non-confounded markers（效應方向一致即可，n=23 不追求精確估計）。
- **Aim 3（序列模型 SV 基準）：** 以 HPRC2 SV-DMR 與 PanCGI 的 CGI-positive／negative allele 為真值，評估 Wreath、Melody（AG2 選配）對 SV／插入／CGI-gain 的甲基化效應預測。
  - *H3：* 模型對 CGI-gain／CGI 內插入的方向預測優於隨機（AUROC > 0.5），但對大插入或重複序列插入的表現顯著下降。模型分數可作為新 marker 的 SV 風險旗標。

# 資料

| Dataset（用途） | 內容 | 來源 | 大小 |
|---|---|---|---|
| UXM_deconv markers（Panel） | U25/U250 TOO marker | github.com/nloyfer/UXM_deconv (supplemental) | 小 |
| Pan-cancer cfMeDIP DMR（Panel） | 14,202 個 hyper-DMR | doi.org/10.5281/zenodo.15191455 | 小 |
| MethylScan Dataset S3（Panel） | 15,155 個區域（hg19） | doi.org/10.1073/pnas.2518347123 | xlsx |
| CancerLocator（Panel） | CpG clusters（hg19） | github.com/jasminezhoulab/CancerLocator | 小 |
| cfMethDB（Panel） | 策展 biomarker／DMC | cfmethdb.hzau.edu.cn | 未查 |
| GoDMC mQTL（Germline） | 27,750 人 blood cis/trans mQTL | mqtldb.godmc.org.uk/downloads | 5.9 GB（用 API／子集） |
| Rosenski 2026 SD-ASM（Germline） | 33,574 個區域（Supp Data 4–5） | Nat Commun supp | supp 表 |
| Grant 2026 VMP（Germline） | 34,972 個 VMP | doi.org/10.6084/m9.figshare.31986037 | 小 |
| CoRSIV（Germline） | 9,926 個 CoRSIV（hg38） | doi.org/10.6084/m9.figshare.8217572 | 小 |
| HPRC2 methylation resource v1.0.0（Germline／SV 真值） | mQTL leads、fine-mapping、population DMR、HVMR/HVDR | github.com/tianjie16/HPRC2_methylation_framework | leads 170 MB；tracks 477 MB |
| PanCGI resource v1.0.0（SV／CGI 真值） | 47,039 個 CGI alleles；462 haplotype 狀態矩陣 | github.com/tianjie16/PanCGI | states 2.8 MB；sequences 9.8 MB；catalogue 615 MB |
| GSE186888（驗證） | 23 位健康者配對 WBC／cfDNA WGBS（GEO race：white/black） | GEO GSE186888 | beta.gz 46 檔約 2 GB；raw 不公開 |
| Wreath／Melody／AG2（Aim 3） | 序列模型與推論碼 | github.com/FunctionLab/wreath-framework；github.com/FakeEnd/Melody；alphagenomedocs.com | 未查 |

Access：全部公開（Galleri panel 未公開）。HPRC2／PanCGI 資料為 CC BY 4.0，座標為 CHM13。AG2 需 API key，其輸出不得用於訓練其他 ML 模型。

**待確認：** HPRC2 resource release 的檔案清單中沒看到**逐 SV 的 breakpoint DMR 表**，只有 population DMR、HVMR／HVDR 與 mQTL leads。SV-DMR 真值可能需要從論文 supplementary 取得，或用 mQTL leads 中的 SV／indel 變異代替，需在 feasibility check 時確認。GSE186888 的 ancestry 標註依 GEO「race」欄位：cfDNA 樣本的 EUR 17／AFR 6 分布引自 Dong 2025，尚未逐樣本核對。

# 方法

1. **座標整理：** 所有 panel 統一到 hg38（liftOver）；HPRC2／PanCGI 由 CHM13 轉到 hg38，並報告轉換損失率。
2. **Overlap 與富集（Aim 1）：** marker 與 germline 區域重疊（≥1 bp 或 ≥1 CpG），或 marker 內的 CpG 為 cis-mQTL target（GoDMC clumped）。每個 marker 抽 100–1,000 個 matched background 區域，配對 CpG 數／密度、CGI／shore／open sea 類別、長度、平均甲基化、array 可測性與 mappability。以背景分布計算 enrichment OR 與 empirical p，做 BH 校正，並以 bootstrap 估計 confounded fraction 的 95% CI。另依 array 可測性分層以避免覆蓋偏差。
3. **族裔分層（Aim 2a）：** 取 confounded markers 之 lead SNV／SV 的 1000G／gnomAD／HPRC2 EUR 與 AFR 等位頻率，比較 |ΔAF| 分布，並報告「confounded 且 |ΔAF| > 0.2」的比例（會報告多個閾值）。
4. **GSE186888 cfDNA 檢查（Aim 2b）：** 只用 46 個 processed beta.gz（約 2 GB）。比較 confounded 與 matched non-confounded markers 的 |Δβ(EUR−AFR)|（Wilcoxon 加 label permutation），並以配對 WBC 區分血球來源與 germline 效應，校正年齡與性別。AFR 只有 6 人，結果定位為方向性支持。
5. **序列模型 SV 基準（Aim 3）：**
   - 真值：(a) HPRC2 中與 SV／indel 相關的 mQTL leads 或 SV-DMR（若取得）；(b) PanCGI 的 CGI-positive vs CGI-negative 同源 allele 對（SV 衍生與 small-variant 衍生分開）。
   - 預測與評估：在模型輸入長度內（Wreath 2 kb、Melody 10 kb）計算 REF／ALT haplotype 間目標 CpG 的預測甲基化差（插入以同源 flanking CpG 對齊）；報告方向 AUROC 與效應量 Spearman 相關，依 SV 類型、長度與 repeat 類別分層，並與 baseline（CpG density 變化、GC 變化、距斷點距離）比較。
   - 規模：數百至數千個事件的 CPU 推論；AG2 只做小量對照，輸出不用於訓練任何模型。
6. **產出：** marker-level annotation 表（germline 旗標、lead variant、ΔAF、模型 SV 風險分數），附可重跑於新 panel 的 Python 流程。

# 預期結果與圖表

**Fig 1** 研究設計（panel × catalog 矩陣）；**Fig 2** 各 panel 的 confounded fraction 與 OR 熱圖（含 CI）；**Fig 3** confounded markers 的 EUR–AFR ΔAF 分布與 UXM TOO marker 實例；**Fig 4** GSE186888 confounded vs non-confounded 的 |Δβ|（附 WBC 對照）；**Fig 5** 序列模型 SV 基準，依 SV 類型與長度分層的 AUROC 與 baseline；**Table** marker × germline 註解資源。

預期（假設，未驗證）：多數 panel 會有非零但中低比例的 confounded markers；TOO marker 可能較高；序列模型對 CGI-gain 有部分預測力，對大型與重複序列插入表現差。陰性結果（例如 confounded fraction 不高於背景）也有報告價值，可作為 panel 穩健性的證據。

# 可行性與運算

- 全部在現有 Linux box 上完成：8 cores、約 15 GB RAM、磁碟約 109 GB 可用；不需要 GPU 或受控資料。
- Aim 1–2 主要是 BED overlap 與 bootstrap，CPU 輕量。
- 預估下載 < 5 GB：panel 與 catalog 數百 MB；HPRC2 leads＋tracks 約 0.65 GB；PanCGI states＋sequences 約 13 MB；GSE186888 beta 約 2 GB。GoDMC 走 API 或 clumped 子集，不下載 5.9 GB 全檔。
- Aim 3：Wreath 的 CPU 推論速度待實測；Melody（10 kb）先做小量計時。

# 風險與對策

- **HPRC2 未直接釋出逐 SV 的 DMR 表：** 先查 supplementary；否則用 mQTL leads 中的 SV／indel，加上 PanCGI allele 對。
- **座標轉換損失／catalog 覆蓋偏差：** 報告損失率；依 array 可測性分層的 matched background。
- **GSE186888 n=23（AFR 6）：** 定位為方向性支持，用 permutation 檢定，不做位點層級宣稱。
- **被質疑「沒證明臨床偽陽性」：** 主張限定為 marker 干擾比例，並引用 GRAIL／NHS-Galleri 的反向證據。
- **序列模型輸入長度限制：** 依 SV 長度分層；長插入只評估 flanking 與內部新 CpG。
- **Novelty 中弱；AG2 授權：** 強調跨 panel、跨 variant 類型與可重用資源；AG2 只做評估對照，不用於訓練。

# 目標期刊

依序為 **Genome Biology**（Short Report／Method；與 DeBias、Grant 同刊，契合但門檻較高）、**NAR Genomics and Bioinformatics**（resource 加 benchmark）、**Clinical Epigenetics** 或 **Bioinformatics**（若以工具與註解表為主）。各刊格式限制尚未查證。

# 時程（目標：2026 年底完成 preprint 草稿；2027 年 1–2 月投稿）

**12/8–12/14** Feasibility check：panel 與 catalog 小檔、座標與 SV-DMR 可得性、Wreath 小量計時 → **12/15–12/24** Aim 1 富集與 Aim 2a ΔAF（Fig 2–3） → **12/26–1/4** Aim 2b GSE186888 與 Aim 3 基準主跑（Fig 4–5） → **1/5–1/18** 撰稿、資源表與程式碼，bioRxiv preprint → **1/19–1/31** 投稿。

每個需要下載或分析的步驟都要先取得使用者同意。

# 參考文獻（附 URL／DOI；「待查」＝細節未逐一核對）


1. Loyfer N, et al. A DNA methylation atlas of normal human cell types. *Nature* 613, 355–364 (2023). UXM markers：github.com/nloyfer/UXM_deconv
2. Rosenski J, et al. The genetic basis for DNA methylation variation across tissues and development. *Nat Commun* (2026). https://nature.com/articles/s41467-026-71693-5
3. Grant et al. Systematic investigation of interindividual variation of DNA methylation in human whole blood. *Genome Biol* (2026). doi.org/10.1186/s13059-026-04021-1
4. The genetic architecture of human DNA methylome variation (HPRC2). *bioRxiv* (2026). doi.org/10.64898/2026.11.01.763325
5. Human panepigenome represents epigenomic diversity. *bioRxiv* (2026). doi.org/10.64898/2026.08.19.745838
6. Min JL, Hemani G, et al. Genomic and phenotypic insights from an atlas of genetic effects on DNA methylation. *Nat Genet* 53, 1311–1321 (2021). doi.org/10.1038/s41588-021-00923-x
7. Gunasekara CJ, et al. A genomic atlas of systemic interindividual epigenetic variation in humans. *Genome Biol* (2019). PMC6545702
8. A framework for genome-wide characterization of DNA methylation and variant effect prediction (Wreath). *Nat Genet* 58, 2859–2868 (2026). doi.org/10.1038/s41588-026-02807-4
9. Decoding the sequence determinants of locus-specific DNA methylation across human tissues (Melody). *Nat Commun* (2026). https://nature.com/articles/s41467-026-76744-5
10. Gayoso A, et al. AlphaGenome 2 predicts regulatory activity and variant effects across cell states (2026)；文件：https://alphagenomedocs.com（出版資訊待查）
11. DeBias: reducing demographic bias in cfDNA methylation cancer detection. *Genome Biol* (2026-02-25). doi.org/10.1186/s13059-026-04006-0
12. Dong et al. Distinct co-methylation patterns in African and European populations and their genetic associations. *GPB* 23(5), qzaf096 (2025). academic.oup.com/gpb/article/23/5/qzaf096
13. Fox-Fisher I, et al. Remote immune processes revealed by immune-derived circulating cell-free DNA（GSE186888；PMID 34842142）. *eLife* (2021)；doi:10.7554/eLife.70520.
14. Toward the simultaneous detection of multiple diseases with a highly cost-effective cell-free DNA methylome test (MethylScan). *PNAS* (2025). doi.org/10.1073/pnas.2518347123
15. A pan-cancer compendium of 1,294 plasma cell-free DNA methylomes and fragmentomes enabling multicancer detection. *Nat Cancer* (2026). https://nature.com/articles/s43018-026-01116-3 ；DMR：doi.org/10.5281/zenodo.15191455
16. Kang S, et al. CancerLocator: non-invasive cancer diagnosis and tissue-of-origin prediction using methylation profiles of cell-free DNA. *Genome Biol* (2017). PMC5364586
17. cfMethDB. *GPB* (2026). https://cfmethdb.hzau.edu.cn
18. GRAIL MCED performance by race/ethnicity. *Prev Med* (2022). doi.org/10.1016/j.ypmed.2022.107384 ；AACR SCHD 2023 C139：doi.org/10.1158/1538-7755.disp23-c139
19. NHS-Galleri trial secondary endpoints. *Nat Med* (2026). PMC13668664
20. Sharpening the signal: enhancing liquid biopsy specificity through intra-individual methylation analysis (Harbinger). *Cancer Res* 85(8 Suppl 2), LB254 (2025). doi.org/10.1158/1538-7445.am2025-lb254
21. Prevalence of BRCA1 promoter methylation in cohorts of individuals with and without cancer assessed by circulating cell-free DNA. *JCO Precis Oncol*. doi.org/10.1200/PO-25-00854
