---
title: "研究計畫書（Proposal）v2：Germline 變異對公開 cfDNA 標記的干擾"
author: "sc-research 專案（O18 + O33 合併題目，v2 草稿）"
---

**工作標題：** GermlineMark — A germline-methylation audit of public cfDNA / tissue-of-origin methylation markers, with a gated sequence-model benchmark for structural-variant methylation effects

（中文：公開 cfDNA／組織來源甲基化標記中，有多少受 germline 變異直接或間接干擾？序列模型能否預測 SV／CGI 增減的甲基化效應？）

# Changes from v1

- **Aim 1 主分析改為直接技術性干擾：** gnomAD SNP 中破壞／新增 CpG 者，以及 CpG 上 C/T（對股 G/A）且與 bisulfite 轉換無法區分者；fragment-level marker（如 UXM）以等位頻率模擬 reads 估計效應。mQTL／ASM 重疊降為第二層。
- **Matched background 兩套：** (a) 配對 CpG density、genomic context、cell-type specificity；(b) 再加血液 β 變異度（變異度部分由 germline 驅動，可能配對掉訊號）。雙尾檢定；depletion 為合理且可發表的結果；明列 detection bias。
- **H1：** 移除方向性假設與「少數 marker 承擔權重」推論；改用組織配對的 Rosenski（39 種細胞型態）。
- **Overlap ≠ interference：** 新增 mQTL 每 allele Δβ vs marker 腫瘤–正常 Δβ、MAF >1%／>5% 篩選，以及主要可解釋指標「marker 值被推過判定門檻的個體比例」。
- **Aim 3 改為 gated secondary aim：** 依 panel marker × SV／多型 CGI 重疊數決定是否拆成獨立論文；成功標準改為勝過 CpG density／CpG o/e＋GC baseline ≥0.05 ΔAUROC；檢查訓練資料洩漏。
- **座標與統計：** 優先 lift 到 CHM13，liftover loss 當偏差分析；CpG-level 與 ≥1 bp region overlap 並報；locus／LD block bootstrap；背景抽樣 ≥1,000 次。
- **GSE186888：** 降為支持性；校正血液組成（Duffy-null 相關嗜中性球差異）；樣本 label permutation；自報 race ≠ 遺傳 ancestry。
- **時程：** 放緩，可行性週後設 go/no-go gates；preprint 目標約 2027 年 2 月。

# 摘要

cfDNA 甲基化是多癌早篩（MCED）與組織來源（tissue-of-origin, TOO）判定的核心訊號，但人際甲基化差異有相當比例受 germline 控制。germline 干擾有兩種形式：
- **直接技術性干擾：** SNP 破壞或新增 CpG，或在 CpG 上的 C/T 變異被 bisulfite 定序讀成未甲基化。
- **間接生物性干擾：** mQTL、ASM、SV 斷點 DMR、多型 CGI。

目前沒有研究系統性地把公開 cfDNA／TOO marker panel 與這兩類來源做比對。本計畫有三個 aim：
- **Aim 1：** 以直接技術性干擾為主分析，以 mQTL／ASM 重疊為第二層，用兩套 matched background 與雙尾檢定，估計各 panel 的 confounded marker 比例，以及「marker 值被推過判定門檻的個體比例」。
- **Aim 2：** 以族群等位頻率描述 confounded markers 的 ancestry 差異；GSE186888（n=23）只作支持性證據。
- **Aim 3（gated）：** 測試序列模型能否預測 SV／CGI-gain 的甲基化效應。

主張限定為「marker 被干擾的比例與可預測性」，**不推論 MCED 的偽陽性率**。

# 研究動機與背景

1. **公開 cfDNA／TOO marker：** Loyfer 正常細胞型態甲基化 atlas 與 UXM 反卷積 marker（Nature 2023）、pan-cancer cfMeDIP 的 14,202 個 DMR（Nat Cancer 2026）、MethylScan 的 15,155 個區域（PNAS 2025）、CancerLocator CpG clusters、cfMethDB biomarkers。Galleri 的 103,456 個區域座標未公開。
   - UXM 以 fragment-level 的 U（unmethylated）／M／X 分類計算 marker 的 unmethylated fragment 比例，因此若 SNP 改變 marker 內 CpG 的有無，會直接改變 fragment 的分類。
2. **兩種 germline 干擾：**
   - **直接技術性：** CpG 是突變熱點。位於 CpG 胞嘧啶的 C/T 變異，在 bisulfite 轉換後與未甲基化 C 無法區分；array 上 C/C 接近 100% 甲基化、T/T 接近 0%、雜合接近 50%（Chen et al., Epigenetics 2013；Daca-Roszak et al., BMC Genomics 2015）。
   - **間接生物性：** GoDMC blood mQTL；Rosenski 2026 在 39 種純化細胞型態找到的 33,574 個 SNP 控制 ASM 區域；Grant 2026 全血 34,972 個 VMP（約一半受遺傳控制）；CoRSIV；HPRC2 中 19.10% 的插入和 23.64% 的缺失伴隨至少一個 DMR；PanCGI 的 47,039 個 CGI alleles，其中 8,040 個不存在於 CHM13。
3. **臨床線索：**
   - DeBias（Genome Biol 2026）：健康者 cancer-like 分數有族裔偏差，但最受影響 features 的 race-specific meQTL 富集輕微且不顯著。
   - Dong et al.（GPB 2025）：GSE186888 中 21/101 個 Pop-CMR 有 EUR–AFR 差異，多數與 SNP 相關。
   - BRCA1：2,790 位無癌者中 4.1% 有 cfDNA BRCA1 promoter 甲基化（JCO PO）。
   - Harbinger：以 cfDNA 減去配對 WBC gDNA 的個體內分析提升 specificity。
4. **血液組成的 ancestry 差異：** Duffy-null 變異 rs2814778 在西非裔族群幾乎固定，並造成較低的嗜中性球數（Nalls et al., PLoS Genet 2009）。血液或 cfDNA 的甲基化比例會隨血球組成改變，因此 ancestry 比較必須校正組成。
5. **反向證據：** GRAIL CCGA（Prev Med 2022）與 NHS-Galleri（Nat Med 2026）報告各族裔 specificity 與 PPV 相近。本研究定位為 **marker 層級的風險稽核**，不宣稱臨床偽陽性。
6. **序列模型在 SV 上是空白：** Wreath（Nat Genet 2026，2,048 bp 輸入）只在 GTEx SNV mQTL 上驗證；Melody（Nat Commun 2026，10 kb 輸入）已做三套 meQTL 的 SNV benchmark。兩者都未測 SV 或 CGI 增減。AlphaGenome 2 有 `METHYLATION` 輸出，其 SV 甲基化效應尚未被獨立評估。

# Gap 與研究機會（novelty vs prior work）

| 既有工作 | 做了什麼 | 沒做什麼（本計畫的空間） |
|---|---|---|
| DeBias 2026 | 一個 panel（MethylScan）的族裔偏差校正，並檢查 meQTL 富集 | 未跨 panel；未處理 CpG 破壞／bisulfite 模擬型 SNP；資料為 controlled access |
| Array SNP 文獻（Chen 2013；Daca-Roszak 2015） | 指出 polymorphic CpG 讓 array β 反映基因型 | 未套用到 cfDNA／TOO marker panel |
| Dong GPB 2025 | 101 個 Pop-CMR 在 cfDNA 的族群差異 | 未針對 MCED/TOO marker panel |
| GRAIL／NHS-Galleri | 臨床層級各族裔表現 | 不揭露 marker；非位點層級 |
| Rosenski 2026、Grant 2026、HPRC2 | 建立 germline 甲基化目錄 | 未對照臨床 cfDNA marker |
| Wreath、Melody | SNV mQTL 預測 | 未測 SV、CGI-gain |

**機會：** 一份目前未見先例的公開 cfDNA／TOO marker 稽核，同時涵蓋直接技術性與間接生物性 germline 干擾，並以「被推過判定門檻的個體比例」作為可解釋指標，供 marker 開發者做 blacklist／annotation。

# Specific Aims 與假設

- **Aim 1（主 aim，稽核）：**
  - **第一層（直接技術性干擾）：** 量化各 panel marker 內的 gnomAD SNP 中，破壞／新增 CpG 者，以及 CpG 上 C/T（對股 G/A）且模擬 bisulfite 轉換者的比例與 MAF。
  - **第二層（間接生物性干擾）：** 量化 marker 與 mQTL、ASM、VMP、CoRSIV、SV-DMR、PanCGI 的重疊。
  - *H1（無方向）：* 各 panel 的 confounded marker 比例與 matched background 不同（雙尾）。富集與 depletion 都是可能結果；depletion 代表 panel 在挑選時避開了 germline 變異區。
- **Aim 2（ancestry 描述與支持性 cfDNA 檢查）：** 描述 confounded markers 相關變異的 EUR–AFR 等位頻率差；GSE186888 只作描述性／支持性檢查。
  - *H2（無方向、支持性）：* confounded markers 的族群間偏移與 matched markers 不同，校正血液組成後仍存在。
- **Aim 3（gated secondary aim，序列模型 SV 基準）：** 以 HPRC2 SV-DMR 與 PanCGI 為真值，評估 Wreath、Melody（AG2 選配）對 SV／CGI-gain 甲基化效應的預測。
  - *H3：* 模型方向 AUROC 至少比 CpG density／CpG o/e＋GC baseline 高 0.05，且 bootstrap 95% CI 不含 0。
  - **Gate：** 若與 SV／多型 CGI 重疊的 panel marker 太少，Aim 3 拆成獨立論文（以 SV／CGI 效應基準本身為主題）。

# 資料

| Dataset（用途） | 內容 | 來源 | 大小 |
|---|---|---|---|
| UXM_deconv markers（Panel） | U25/U250 TOO marker（fragment-level） | github.com/nloyfer/UXM_deconv (supplemental) | 小 |
| Pan-cancer cfMeDIP DMR（Panel） | 14,202 個 hyper-DMR（region-level） | doi.org/10.5281/zenodo.15191455 | 小 |
| MethylScan Dataset S3（Panel） | 15,155 個區域（hg19） | doi.org/10.1073/pnas.2518347123 | xlsx |
| CancerLocator（Panel） | CpG clusters（hg19） | github.com/jasminezhoulab/CancerLocator | 小 |
| cfMethDB（Panel） | 策展 biomarker／DMC | cfmethdb.hzau.edu.cn | 未查 |
| gnomAD（技術性干擾） | SNP 與各族群 MAF | gnomad.broadinstitute.org | 大（只取目標區域） |
| Rosenski 2026 SD-ASM（組織配對 germline） | 33,574 個區域，39 種細胞型態 | Nat Commun supp | supp 表 |
| GoDMC mQTL（Germline，血液） | 27,750 人 blood cis/trans mQTL | mqtldb.godmc.org.uk/downloads | 5.9 GB（用 API／子集） |
| Grant 2026 VMP（Germline，血液） | 34,972 個 VMP | doi.org/10.6084/m9.figshare.31986037 | 小 |
| CoRSIV（Germline） | 9,926 個 CoRSIV（hg38） | doi.org/10.6084/m9.figshare.8217572 | 小 |
| HPRC2 methylation resource v1.0.0（Germline／SV 真值） | mQTL leads、fine-mapping、population DMR、HVMR/HVDR | github.com/tianjie16/HPRC2_methylation_framework | leads 170 MB；tracks 477 MB |
| PanCGI resource v1.0.0（SV／CGI 真值） | 47,039 個 CGI alleles；462 haplotype 狀態矩陣 | github.com/tianjie16/PanCGI | states 2.8 MB；sequences 9.8 MB；catalogue 615 MB |
| GSE186888（支持性） | 23 位健康者配對 WBC／cfDNA WGBS（GEO race：white/black） | GEO GSE186888 | beta.gz 46 檔約 2 GB；raw 不公開 |
| UCSC CHM13 liftover chains | CHM13v2 ↔ hg38／hg19 | hgdownload.soe.ucsc.edu（T2T hgLiftOver） | 每個約 2 MB |
| Wreath／Melody／AG2（Aim 3） | 序列模型與推論碼 | github.com/FunctionLab/wreath-framework；github.com/FakeEnd/Melody；alphagenomedocs.com | 未查 |

Access：全部公開（Galleri panel 未公開）。HPRC2／PanCGI 資料為 CC BY 4.0，座標為 CHM13。AG2 需 API key，其輸出不得用於訓練其他 ML 模型。gnomAD 全基因體 VCF 很大，只擷取 marker 與 background 區域的位點（以 tabix 或站點子集），不下載全檔。

**待確認：** HPRC2 resource release 的檔案清單中沒看到**逐 SV 的 breakpoint DMR 表**。SV-DMR 真值可能需從論文 supplementary 取得，或改用 mQTL leads 中的 SV／indel。GSE186888 的 EUR 17／AFR 6 分布引自 Dong 2025，GEO 的 race 欄位為 17 white／6 black，尚未逐樣本核對。

# 方法

## 1. 座標整理（CHM13 優先）

- 以 UCSC T2T liftover chain，把各 panel 與 array 衍生目錄 lift 到 CHM13v2；HPRC2／PanCGI 本身就是 CHM13。
- 同步在 hg38 重做一次，比較兩套座標系的重疊結果。
- **Liftover loss 視為偏差：** 依 panel、CpG density、repeat／segmental duplication 分層報告轉換失敗率。另比較失敗 marker 與成功 marker 的 germline 重疊傾向，以判斷 liftover loss 是否系統性影響結論。

## 2. Aim 1 第一層：直接技術性干擾

- **CpG 破壞／新增：** 對 marker 內每個 gnomAD SNP／indel，比較 REF 與 ALT 序列中 CpG dinucleotide 的有無，分為 destroy、create、none。
- **Bisulfite 模擬型：** CpG 胞嘧啶上的 C>T，以及對股鳥嘌呤上的 G>A，標記為「bisulfite-mimicking」。
- **MAF 篩選：** 依 gnomAD 各族群與總 MAF 分層，報告 MAF >1% 與 >5% 兩個門檻。
- **Fragment-level 模擬（UXM 等）：** 依 Hardy–Weinberg 由 MAF 產生個體基因型，對每個 marker 模擬 bisulfite reads：
  - 以 REF 序列為底，在變異位置依基因型替換；
  - 未甲基化 CpG 依 bisulfite 規則轉為 T；
  - 依 UXM 定義把 fragment 分為 U／M／X，計算 marker 的 U 比例。
- **主要可解釋指標（threshold metric）：** 模擬族群中，marker 值因 germline 變異而被推過判定門檻的個體比例。
  - 門檻優先取原 panel 發表的 cut-off；沒有公開 cut-off 時，以健康參考族群的分位數（例如 95%）作代理，並做敏感度分析。
  - 真實甲基化狀態以 Loyfer atlas 的組織值代入。

## 3. Aim 1 第二層：間接生物性干擾（mQTL／ASM 重疊）

- **組織配對：** 以 Rosenski 的 39 種細胞型態 ASM 為主，依 marker 的目標組織選對應細胞型態；GoDMC、Grant 作為血液補充。
- **重疊規則：** 同時報告 ≥1 bp region overlap 與 CpG-level overlap（marker 內至少一個 CpG 為 catalog 位點）。MeDIP 等 region-level marker 以 CpG-level 為主要解讀。
- **效應量比較：** 取 mQTL 每 allele 的 Δβ，與 marker 的腫瘤–正常 Δβ 相比。兩者單位與來源不同，只作相對量級的描述，不做直接統計比較。
- **MAF 篩選：** 同樣報告 MAF >1% 與 >5%。

## 4. Matched background 與統計

- **兩套背景：**
  - **(a)** 配對 CpG 數／density、genomic context（CGI／shore／open sea、repeat）、長度、cell-type specificity（Loyfer atlas 的組織特異度）。
  - **(b)** 在 (a) 之上再配對血液 β 變異度（Loyfer 或 GSE186888 樣本間 SD）。
- **為何兩套都要：** 人際 β 變異度本身有一部分是 germline 驅動的，(b) 可能把要找的訊號一起配對掉。(a) 與 (b) 的差距本身就是結果；兩者都報告。
- **檢定：** 雙尾。每套背景抽樣 ≥1,000 次，empirical p 的下限約為 1/1,001；報告雙尾 p、enrichment ratio 與 95% CI。
- **Marker 相依性：** marker 在同一 locus 或 LD 區塊內可能不獨立。以 locus／LD block 做 block bootstrap 估計 CI。
- **Detection bias：** germline 目錄只會呼叫出有變異的位點，因此 catalog 的「未命中」不等於「沒有 germline 效應」。結果解讀為「被已知目錄標記的比例」。

## 5. Aim 2：ancestry 描述與 GSE186888（支持性）

- **等位頻率：** confounded markers 相關變異在 gnomAD／1000G／HPRC2 的 EUR 與 AFR 頻率差。
- **GSE186888：**
  - 只用 46 個 processed beta.gz，結果定位為描述性。
  - **組成校正：** 以 Loyfer／UXM 反卷積估計各樣本的血液細胞組成，特別是嗜中性球比例，因為 Duffy-null 相關的嗜中性球數差異可能造成 ancestry 相關偏移。
  - **檢定：** 在樣本層級做 label permutation（打亂 23 位捐贈者的 ancestry 標籤），保留同一捐贈者的 WBC 與 cfDNA 配對；不做 marker 層級的檢定。
  - **Ancestry 定義：** GEO 的 race 為自報 white／black，不等於遺傳 ancestry。

## 6. Aim 3（gated）：序列模型 SV 基準

- **Gate（可行性週）：** 計算 panel marker 與 HPRC2 SV／PanCGI 多型 CGI 的重疊數。
  - 若足夠：Aim 3 留在本論文。
  - 若太少：Aim 3 拆成獨立論文，以 SV／CGI 效應基準為主題。
- **真值：** (a) HPRC2 中與 SV／indel 相關的 mQTL leads 或 SV-DMR（若取得）；(b) PanCGI 的 CGI-positive vs CGI-negative 同源 allele 對。
- **模型與 baseline：** Wreath、Melody（AG2 選配，只做對照）；baseline 為 CpG density 變化、CpG o/e、GC 變化，另加距斷點距離。
- **成功標準：** 方向 AUROC 比最佳簡單 baseline 高 ≥0.05，且 locus-level bootstrap 95% CI 不含 0。
- **訓練資料洩漏：** 查 Wreath／Melody 的訓練樣本是否包含 HPRC2／PanCGI 樣本或同一捐贈者（例如 HG002），以及訓練用的 CpG 是否與真值重疊；若有，做排除敏感度分析。

## 7. 產出

- Marker-level annotation 表：直接技術性旗標（CpG 破壞／新增、bisulfite 模擬型、MAF）、間接 germline 旗標、threshold metric、ΔAF、SV／CGI 重疊、模型 SV 風險分數；附可重跑於新 panel 的流程。

# 預期結果與圖表

- **Fig 1：** 研究設計，分直接技術性與間接生物性兩層。
- **Fig 2：** 各 panel 第一層與第二層的 confounded fraction，分別對照背景 (a) 與 (b)（雙尾、block bootstrap CI）。
- **Fig 3：** threshold metric：marker 值被推過判定門檻的個體比例，依 MAF >1%／>5% 分層；附 UXM fragment 模擬實例。
- **Fig 4：** 效應量比較：mQTL 每 allele Δβ vs marker 腫瘤–正常 Δβ；confounded markers 的 EUR–AFR ΔAF。
- **Fig 5（支持性）：** GSE186888 的 ancestry 比較，組成校正前後，樣本 label permutation。
- **Fig 6（gated）：** 序列模型 SV 基準 vs baseline 的 ΔAUROC 與 CI。
- **Table：** marker × germline 註解資源；liftover loss 分層表。

預期（假設，未驗證）：
- 部分 marker 會帶有破壞 CpG 或 bisulfite 模擬型 SNP，其中 MAF 高者才有實質影響。
- 第二層重疊可能高於或低於背景；depletion 同樣可發表。
- 序列模型能否勝過簡單 baseline 未知。

# 可行性與運算

- 全部在現有 Linux box 上完成：8 cores、約 15 GB RAM、磁碟約 109 GB 可用；不需要 GPU 或受控資料。
- Aim 1–2 主要是區間重疊、gnomAD 位點擷取、reads 模擬與 bootstrap，CPU 可行；≥1,000 次背景抽樣與 block bootstrap 以向量化實作。
- 預估下載 < 5 GB：panel 與 catalog 數百 MB；gnomAD 只取目標區域；HPRC2 leads＋tracks 約 0.65 GB；PanCGI states＋sequences 約 13 MB；GSE186888 beta 約 2 GB；liftover chains 每個約 2 MB。
- Aim 3：Wreath CPU 推論速度待實測；Melody 先小量計時。

# 風險與對策

- **判定門檻未公開：** 以健康參考分位數作代理，做多門檻敏感度分析。**背景 (b) 配對掉訊號：** 同時報告 (a) 與 (b)，以差距作為結果。
- **目錄 detection bias：** 解讀為「被已知目錄標記的比例」。**Marker 間 LD 相依：** locus／LD block bootstrap。
- **Liftover loss 偏差：** CHM13 與 hg38 雙軌，分層報告損失。**GSE186888 n=23、組成混雜、自報 race：** 只作支持性；組成校正；樣本 label permutation。
- **HPRC2 未直接釋出逐 SV DMR 表：** 查 supplementary；否則用 mQTL leads 的 SV／indel 加 PanCGI allele 對。**序列模型訓練資料洩漏：** 比對樣本與 CpG 重疊，做排除敏感度分析。
- **Aim 3 與主軸關聯弱：** gated；太少時拆成獨立論文。**被質疑「沒證明臨床偽陽性」：** 主張限定為 marker 干擾比例，引用 GRAIL／NHS-Galleri 反向證據。**AG2 授權：** AG2 只做評估對照，不用於訓練。

# 目標期刊

依序為 **Genome Biology**（Short Report／Method）、**NAR Genomics and Bioinformatics**（resource 加 benchmark）、**Clinical Epigenetics** 或 **Bioinformatics**。若 Aim 3 拆出，另投方法／benchmark 類短篇。各刊格式限制尚未查證。

# 時程與 go/no-go gates（preprint 目標約 2027 年 2 月）

- **12/8–12/14 可行性週：** 小檔下載；CHM13／hg38 liftover loss；SV-DMR 表可得性；Wreath CPU 速度；panel marker × SV／CGI 重疊數；gnomAD 直接技術性命中率。
- **12/15：** Go/no-go gates（見下）。
- **12/16–1/15：** Aim 1 第一層（直接技術性＋fragment 模擬＋threshold metric）；第二層（組織配對 mQTL／ASM）；背景 (a)/(b)。
- **1/16–1/31：** Aim 2（等位頻率描述）；GSE186888 支持性分析（組成校正、label permutation）。
- **2/1–2/14：** Aim 3（若通過 gate）或拆出規劃；註解資源表。
- **2/15–2/28：** 撰稿、bioRxiv preprint。

每個需要下載或分析的步驟都要先取得使用者同意。

# 參考文獻（附 URL／DOI；「待查」＝細節未逐一核對）

1. Loyfer N, et al. A DNA methylation atlas of normal human cell types. *Nature* 613, 355–364 (2023). doi.org/10.1038/s41586-022-05580-6 ；UXM：github.com/nloyfer/UXM_deconv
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
22. Chen YA, et al. Discovery of cross-reactive probes and polymorphic CpGs in the Illumina Infinium HumanMethylation450 microarray. *Epigenetics* 8(2), 203–209 (2013). PMC3592906
23. Daca-Roszak P, et al. Impact of SNPs on methylation readouts by Illumina Infinium HumanMethylation450 BeadChip Array: implications for comparative population studies. *BMC Genomics* (2015). doi.org/10.1186/s12864-015-2202-0 ；PMC4659175
24. Karczewski KJ, et al. The mutational constraint spectrum quantified from variation in 141,456 humans (gnomAD). *Nature* 581, 434–443 (2020). doi.org/10.1038/s41586-020-2308-7
25. Nalls MA, et al. Reduced neutrophil count in people of African descent is due to a regulatory variant in the Duffy antigen receptor for chemokines gene. *PLoS Genet* 5(1), e1000360 (2009). doi.org/10.1371/journal.pgen.1000360
26. UCSC Genome Browser. T2T-CHM13v2.0 liftOver chain files. hgdownload.soe.ucsc.edu/gbdb/hs1/hubs/public/hgLiftOver.html
