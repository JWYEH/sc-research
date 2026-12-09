---
title: "研究計畫書（Proposal）v3：Germline 變異對公開 cfDNA 標記的干擾"
author: "sc-research 專案（O18 + O33 合併題目，v3 草稿）"
---

**工作標題：** GermlineMark — A germline-methylation audit of public cfDNA / tissue-of-origin methylation markers, with a gated sequence-model benchmark for structural-variant methylation effects

（中文：公開 cfDNA／組織來源甲基化標記中，有多少受 germline 變異直接或間接干擾？序列模型能否預測 SV／CGI 增減的甲基化效應？）

# Changes from v2

**必修（四項）**

- **Layer 1 類別改為互斥：** destroy-mimic（A）、destroy-other（B）、create（C）、none（D），以 A > B > C > D 的優先序指派，避免「破壞 CpG」與「bisulfite 模擬型」重複計數；並註明 CpG 由參考序列或由 read 定義。
- **門檻代理的循環性：** 主要指標改為「位移佔動態範圍的比例」（不依賴門檻）；門檻版本降為敏感度分析，並註明健康族群分位數會低估干擾。
- **基因型模擬：** 以 1000G 高覆蓋資料的真實（定相）基因型取代 HWE 獨立抽樣，保留 LD，並依 superpopulation 分層；UXM 的 fragment 最低 CpG 數規則納入模擬。
- **可測性與 callability 回到背景配對：** 背景 (a) 新增 array 覆蓋、gnomAD callability、mappability；array 衍生目錄（GoDMC、Grant）以「可測集合」為主要分析範圍。

**建議修正**

- **座標分流：** Layer 1 在 hg38（gnomAD／1000G 原生座標）；CHM13 只用於 HPRC2／PanCGI 與 SV 相關分析；盡量 lift marker 而非 lift 目錄。
- **背景 (b) 的變異度來源：** 優先用大型全血 array 世代資料；Loyfer／GSE186888 僅作補充。
- **兩種脈絡：** Layer 2 分「背景脈絡（血液／WBC，主要的偽陽性風險來源）」與「目標組織脈絡」。
- **主要終點預先宣告：** P1、P2；其餘為探索性。
- **Gate 條件量化：** 見「時程與 go/no-go gates」表。
- **H3 成功標準單一化：** ΔAUROC 的 locus-level bootstrap 95% CI 下界 ≥ 0.05；baseline 在 dev 子集上預先選定。
- **Haplotype 配對的額外差異：** 依模型視窗內其他差異變異數分層，主分析只用「乾淨」配對。
- **Ancestry：** 納入 gnomAD 全部主要族群群組，不只 EUR／AFR。
- **GSE186888：** 預先定義「支持」的標準，並做 permutation 的最小可偵測效應評估；cfDNA 組成由 cfDNA 自身反卷積得到。

# 摘要

cfDNA 甲基化是多癌早篩（MCED）與組織來源（tissue-of-origin, TOO）判定的核心訊號，但人際甲基化差異有相當比例受 germline 控制。germline 干擾有兩種形式：

- **直接技術性干擾：** SNP 破壞或新增 CpG，或在 CpG 上的 C/T 變異被 bisulfite 定序讀成未甲基化。
- **間接生物性干擾：** mQTL、ASM、SV 斷點 DMR、多型 CGI。

目前沒有研究系統性地把公開 cfDNA／TOO marker panel 與這兩類來源做比對。本計畫有三個 aim：

- **Aim 1：** 以直接技術性干擾為主分析，以 mQTL／ASM 重疊為第二層，用兩套 matched background 與雙尾檢定，估計各 panel 的 confounded marker 比例，以及「germline 造成的 marker 位移佔其動態範圍的比例」。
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

**機會：** 一份目前未見先例的公開 cfDNA／TOO marker 稽核，同時涵蓋直接技術性與間接生物性 germline 干擾，並以「germline 位移佔動態範圍的比例」作為可解釋指標，供 marker 開發者做 blacklist／annotation。

# Specific Aims 與假設

- **Aim 1（主 aim，稽核）：**
  - **第一層（直接技術性干擾）：** 量化各 panel marker 內的 gnomAD 變異，依互斥類別（A／B／C／D，見方法 2）的比例與 MAF，並以真實基因型模擬估計 marker 值的位移。
  - **第二層（間接生物性干擾）：** 量化 marker 與 mQTL、ASM、VMP、CoRSIV、SV-DMR、PanCGI 的重疊。
  - *H1（無方向）：* 各 panel 的 confounded marker 比例與 matched background 不同（雙尾）。富集與 depletion 都是可能結果；depletion 代表 panel 在挑選時避開了 germline 變異區。
- **主要終點（預先宣告，其餘皆為探索性）：**
  - **P1：** 在任一 gnomAD 主要族群群組 MAF > 1% 的條件下，帶有至少一個 A 或 B 類變異的 marker 比例，對照背景 (a)。
  - **P2：** 每個 marker 中，模擬個體（1000G 真實基因型）在「背景情境」下往 target 方向位移 ≥ 20% 動態範圍的比例；報告各 panel 的分布，對照背景 (a)。敏感度：10%、30%。
- **Aim 2（ancestry 描述與支持性 cfDNA 檢查）：** 描述 confounded markers 相關變異在各族群群組的等位頻率差；GSE186888 只作描述性／支持性檢查。
  - *H2（無方向、支持性）：* confounded markers 的族群間偏移與 matched markers 不同，校正血液組成後仍存在。
- **Aim 3（gated secondary aim，序列模型 SV 基準）：** 以 HPRC2 SV-DMR 與 PanCGI 為真值，評估 Wreath、Melody（AG2 選配）對 SV／CGI-gain 甲基化效應的預測。
  - *H3：* 模型方向 AUROC 比預先選定的最佳簡單 baseline 高，且 ΔAUROC 的 locus-level bootstrap 95% CI 下界 ≥ 0.05。
  - **Gate：** 條件見「時程與 go/no-go gates」。未通過時，Aim 3 拆成獨立論文。

# 資料

| Dataset（用途） | 內容 | 來源 | 大小 |
|---|---|---|---|
| UXM_deconv markers（Panel） | U25/U250 TOO marker（fragment-level） | github.com/nloyfer/UXM_deconv (supplemental) | 小 |
| Pan-cancer cfMeDIP DMR（Panel） | 14,202 個 hyper-DMR（region-level） | doi.org/10.5281/zenodo.15191455 | 小 |
| MethylScan Dataset S3（Panel） | 15,155 個區域（hg19） | doi.org/10.1073/pnas.2518347123 | xlsx |
| CancerLocator（Panel） | CpG clusters（hg19） | github.com/jasminezhoulab/CancerLocator | 小 |
| cfMethDB（Panel） | 策展 biomarker／DMC | cfmethdb.hzau.edu.cn | 未查 |
| gnomAD（技術性干擾，hg38 原生） | SNP 與各族群群組 MAF | gnomad.broadinstitute.org | 大（只取目標區域） |
| 1000 Genomes 高覆蓋（定相基因型，hg38） | 真實個體基因型，用於模擬與 superpopulation 分層 | 1000G／IGSR | 大（只取目標區域） |
| Rosenski 2026 SD-ASM（組織配對 germline） | 33,574 個區域，39 種細胞型態（含血球型態） | Nat Commun supp | supp 表 |
| GoDMC mQTL（Germline，血液，array） | 27,750 人 blood cis/trans mQTL | mqtldb.godmc.org.uk/downloads | 5.9 GB（用 API／子集） |
| Grant 2026 VMP（Germline，血液，array） | 34,972 個 VMP；亦作背景 (b) 變異度來源 | doi.org/10.6084/m9.figshare.31986037 | 小 |
| CoRSIV（Germline） | 9,926 個 CoRSIV（hg38） | doi.org/10.6084/m9.figshare.8217572 | 小 |
| HPRC2 methylation resource v1.0.0（Germline／SV 真值，CHM13） | mQTL leads、fine-mapping、population DMR、HVMR/HVDR | github.com/tianjie16/HPRC2_methylation_framework | leads 170 MB；tracks 477 MB |
| PanCGI resource v1.0.0（SV／CGI 真值，CHM13） | 47,039 個 CGI alleles；462 haplotype 狀態矩陣 | github.com/tianjie16/PanCGI | states 2.8 MB；sequences 9.8 MB；catalogue 615 MB |
| GSE186888（支持性） | 23 位健康者配對 WBC／cfDNA WGBS（GEO race：white/black） | GEO GSE186888 | beta.gz 46 檔約 2 GB；raw 不公開 |
| UCSC CHM13 liftover chains | CHM13v2 ↔ hg38／hg19 | hgdownload.soe.ucsc.edu（T2T hgLiftOver） | 每個約 2 MB |
| Wreath／Melody／AG2（Aim 3） | 序列模型與推論碼 | github.com/FunctionLab/wreath-framework；github.com/FakeEnd/Melody；alphagenomedocs.com | 未查 |

Access：全部公開（Galleri panel 未公開）。HPRC2／PanCGI 資料為 CC BY 4.0，座標為 CHM13。AG2 需 API key，其輸出不得用於訓練其他 ML 模型。gnomAD 與 1000G 的 VCF 很大，只擷取 marker 與 background 區域的位點（tabix 區域查詢），不下載全檔。

**待確認：**

- HPRC2 resource release 的檔案清單中沒看到**逐 SV 的 breakpoint DMR 表**。SV-DMR 真值可能需從論文 supplementary 取得，或改用 mQTL leads 中的 SV／indel。
- GSE186888 的 EUR 17／AFR 6 分布引自 Dong 2025，GEO 的 race 欄位為 17 white／6 black，尚未逐樣本核對。
- UXM 對 fragment 的最低 CpG 數規則（預設值）需對照 UXM 文件確認。
- Rosenski 各細胞型態資料屬 array 或 WGBS，決定「可測集合」的定義。

# 方法

## 1. 座標整理（依分析層分流）

- **Layer 1（直接技術性）：** 全程在 hg38（gnomAD、1000G 原生座標）。hg19 的 panel（MethylScan、CancerLocator）以標準 liftOver 轉 hg38。
- **Layer 2：** 優先把 marker lift 到目錄的原生座標，而不是 lift 目錄。GoDMC／Grant／CoRSIV 用其原生座標；HPRC2／PanCGI 與所有 SV 相關分析在 CHM13。
- **CHM13 與 hg38 雙軌：** 僅對 SV／多型 CGI 相關結果，在兩套座標各做一次並比較。
- **Liftover loss 視為偏差：** 依 panel、CpG density、repeat／segmental duplication 分層報告轉換失敗率；比較失敗與成功 marker 的 germline 重疊傾向，判斷損失是否系統性影響結論。

## 2. Aim 1 第一層：直接技術性干擾

**互斥變異類別。** 每個變異只歸入一類，優先序 A > B > C > D（indel 若符合多類，取最高優先）。

| 類別 | 定義 | 與 bisulfite 的關係 |
|---|---|---|
| A：destroy-mimic | CpG 胞嘧啶的 C>T（正股），或配對鳥嘌呤的 G>A（對股 C>T） | CpG 消失，且 bisulfite 後讀成未甲基化（T） |
| B：destroy-other | 其他破壞 CpG 的 SNV（C>A／C>G、G>T／G>C），及破壞 CpG 的 indel | CpG 消失，不模擬未甲基化訊號；改變 fragment 內 CpG 數 |
| C：create | 新增 CpG 的變異 | 在「以參考序列定義 CpG」的流程中多不可見；以 read 定義為敏感度分析 |
| D：none | 不改變 CpG 有無 | — |

- **CpG 定義：** 主分析以參考序列定義 CpG 位置（與 wgbstools／UXM 一致）；以 read 定義為敏感度分析。
- **Marker 層級旗標：** 同時報告「含任一 A」、「含任一 A 或 B」（P1 用此）、以及各類計數。
- **MAF 篩選：** gnomAD 各主要族群群組與總 MAF，報告 MAF > 1% 與 > 5%（P1 以任一族群群組 MAF > 1%）。

**以真實基因型做 fragment-level 模擬（UXM 等）：**

- 從 1000G 高覆蓋定相基因型取每位個體在 marker 區域的兩條單倍型，保留 LD；依 1000G superpopulation 分層。僅對不在 1000G 的位點，才以 MAF 與 HWE 補抽。
- 對每條單倍型，以 REF 序列為底，在變異位置換成該單倍型的等位基因，模擬 bisulfite reads：未甲基化 CpG 轉為 T，甲基化 CpG 保持 C。
- 套用 UXM 的 fragment 最低 CpG 數規則（待確認預設值）：因 CpG 破壞而不合格的 fragment 不計入。
- 依 UXM 定義把 fragment 分為 U／M／X，計算 marker 的 U 比例。
- **兩種情境：** (i) 背景情境：真實甲基化狀態取背景（血液／WBC）的 Loyfer atlas 值，目的是看 germline 是否把健康個體推向 target；(ii) target 情境：取目標組織值，看是否把真實訊號推離 target（漏檢方向，次要）。

**主要指標（P2，不依賴門檻）：**

- 位移 = 個體模擬值 − 全 REF 基準值；動態範圍 = |target 基準值 − 背景基準值|。
- 報告「位移 ≥ 20% 動態範圍」的個體比例（敏感度 10%、30%），依 superpopulation 分層。

**次要（門檻版本）：**

- 門檻優先取原 panel 發表的 cut-off；沒有公開 cut-off 時，以健康參考族群分位數（例如 95%）作代理。
- **循環性警告：** 健康族群的分位數本身已含 germline 變異，因此此版本會**低估**干擾。僅作敏感度分析，並註明偏誤方向。

## 3. Aim 1 第二層：間接生物性干擾（mQTL／ASM 重疊）

- **兩種脈絡：**
  - **背景脈絡（血液／WBC）：** 偽陽性風險主要來自健康血液背景的變異。使用 Rosenski 的血球細胞型態（待確認清單）、GoDMC、Grant。
  - **目標組織脈絡：** 依 marker 的目標組織，選 Rosenski 對應細胞型態。
- **可測集合：** array 衍生目錄（GoDMC、Grant）的主要分析限於 array 可測區域（probe 位於 marker 內或鄰近）；Rosenski 依其資料類型定義可測集合。「未命中」只解讀為「未被已知目錄標記」。
- **重疊規則：** 同時報告 ≥1 bp region overlap 與 CpG-level overlap（marker 內至少一個 CpG 為 catalog 位點）。MeDIP 等 region-level marker 以 CpG-level 為主要解讀。
- **效應量比較：** 取 mQTL 每 allele 的 Δβ，與 marker 的腫瘤–正常 Δβ 相比。兩者單位與來源不同，只作相對量級的描述，不做直接統計比較。
- **MAF 篩選：** 同樣報告 MAF > 1% 與 > 5%。

## 4. Matched background 與統計

- **兩套背景：**
  - **(a)** 配對 CpG 數／density、genomic context（CGI／shore／open sea、repeat）、長度、cell-type specificity（Loyfer atlas 的組織特異度），**以及 array 覆蓋、gnomAD callability（該區域的覆蓋度）、mappability**。
  - **(b)** 在 (a) 之上再配對血液 β 變異度。變異度優先取自大型全血 array 世代資料（例如 Grant 2026 所用資料／VMP 變異度）並限於 array 可測區域；Loyfer 與 GSE186888 因樣本數少、噪音大，僅作補充。
- **為何兩套都要：** 人際 β 變異度本身有一部分是 germline 驅動的，(b) 可能把要找的訊號一起配對掉。(a) 與 (b) 的差距本身就是結果；兩者都報告。
- **主要檢定：** P1、P2 對照背景 (a)，雙尾；(b) 為次要。每套背景抽樣 ≥ 1,000 次，empirical p 的下限約 1/1,001；報告雙尾 p、enrichment ratio 與 95% CI。各主要終點內跨 panel 做 BH 校正。
- **探索性分析：** 其餘組合（Layer 2 的各目錄、座標系、overlap 定義、MAF 門檻、門檻版本等）一律標示為探索性，不做主要結論。
- **Marker 相依性：** 以 locus／LD block 做 block bootstrap 估計 CI。
- **Detection bias：** germline 目錄只會呼叫出有變異且可測的位點。結果解讀為「被已知目錄標記的比例」。

## 5. Aim 2：ancestry 描述與 GSE186888（支持性）

- **等位頻率：** confounded markers 相關變異在 gnomAD 全部主要族群群組（AFR、AMR、EAS、NFE、SAS 等）的頻率；報告兩兩最大 |ΔAF| 與 EUR–AFR |ΔAF|（HPRC2／1000G 作對照）。
- **GSE186888：**
  - 只用 46 個 processed beta.gz，結果定位為描述性。
  - **組成校正：** 以 Loyfer／UXM 反卷積，**由 cfDNA 自身**估計其血液細胞組成（特別是嗜中性球比例），不以配對 WBC 的組成代替，因為 cfDNA 與 WBC 的來源比例不同。n=23，校正變數要少。
  - **檢定：** 樣本層級 label permutation（23 位捐贈者，C(23,6) = 100,947 種 6 人 AFR 指派），保留同一捐贈者的 WBC 與 cfDNA 配對；不做 marker 層級的檢定。
  - **預先定義「支持」：** 組成校正後，confounded 與 matched markers 的 |Δβ(EUR−AFR)| 差異，permutation 雙尾 p < 0.05，且方向與 ΔAF 的預期一致。否則記為「未支持／無法判定」。
  - **檢定力：** 以 permutation 模擬報告最小可偵測效應，使「未支持」可被正確解讀。
  - **Ancestry 定義：** GEO 的 race 為自報 white／black，不等於遺傳 ancestry。

## 6. Aim 3（gated）：序列模型 SV 基準

- **Gate（可行性週）：** 見 gates 表（G3–G5）。
- **真值：** (a) HPRC2 中與 SV／indel 相關的 mQTL leads 或 SV-DMR（若取得）；(b) PanCGI 的 CGI-positive vs CGI-negative 同源 allele 對。
- **Haplotype 配對的額外差異：** 不同單倍型之間除了目標 SV 外還有其他差異，會干擾歸因。對每個事件計算模型視窗（Wreath 2 kb、Melody 10 kb）內的其他差異變異數，分為 0、1–5、> 5 三層。**主分析只用「乾淨」配對（0 或 ≤ 1 個其他差異）**，全部配對為敏感度分析。
- **模型與 baseline：** Wreath、Melody（AG2 選配，只做對照）。簡單 baseline：CpG density 變化、CpG o/e、GC 變化、距斷點距離。**預先選定：** 以 locus 隨機切出約 20% 作 dev 子集，在 dev 上選出最佳簡單 baseline，之後固定，在其餘 80% 上評估，避免在測試集上挑 baseline。
- **成功標準（單一）：** 方向 AUROC 相對最佳簡單 baseline 的 ΔAUROC，locus-level bootstrap 95% CI 下界 ≥ 0.05。
- **分層：** 依 SV 衍生 vs small-variant 衍生、SV 類型、長度、repeat 類別；各層事件數不足 G4 的門檻者只作描述。
- **訓練資料洩漏：** 查 Wreath／Melody 的訓練樣本是否包含 HPRC2／PanCGI 樣本或同一捐贈者（例如 HG002），以及訓練用的 CpG 是否與真值重疊；若有，做排除敏感度分析。

## 7. 產出

- Marker-level annotation 表：互斥類別旗標（A／B／C／D、MAF）、P2 位移比例、間接 germline 旗標（背景脈絡／目標脈絡）、ΔAF（各族群群組）、SV／CGI 重疊、模型 SV 風險分數；附可重跑於新 panel 的流程。

# 預期結果與圖表

- **Fig 1：** 研究設計，分直接技術性與間接生物性兩層，並標示主要終點。
- **Fig 2：** P1：各 panel 的 A／B 類 marker 比例，對照背景 (a)（雙尾、block bootstrap CI）；(b) 為次要。
- **Fig 3：** P2：位移 ≥ 20% 動態範圍的個體比例，依 superpopulation 與 MAF 分層；附 UXM fragment 模擬實例與門檻版本的敏感度。
- **Fig 4：** 第二層（背景脈絡與目標脈絡）；mQTL 每 allele Δβ vs marker 腫瘤–正常 Δβ；confounded markers 的族群群組 ΔAF。
- **Fig 5（支持性）：** GSE186888 的 ancestry 比較，組成校正前後，樣本 label permutation 與最小可偵測效應。
- **Fig 6（gated）：** 序列模型 SV 基準 vs baseline 的 ΔAUROC 與 CI，依乾淨配對分層。
- **Table：** marker × germline 註解資源；liftover loss 分層表。

預期（假設，未驗證）：

- 部分 marker 會帶有 A／B 類變異，其中 MAF 高者才有實質影響。
- 第二層重疊可能高於或低於背景；depletion 同樣可發表。
- 序列模型能否勝過簡單 baseline 未知。

# 可行性與運算

- 全部在現有 Linux box 上完成：8 cores、約 15 GB RAM、磁碟約 109 GB 可用；不需要 GPU 或受控資料。
- Aim 1–2 主要是區間重疊、gnomAD／1000G 位點擷取、reads 模擬與 bootstrap，CPU 可行；≥ 1,000 次背景抽樣與 block bootstrap 以向量化實作。
- 預估下載 < 5 GB：panel 與 catalog 數百 MB；gnomAD／1000G 只取目標區域；HPRC2 leads＋tracks 約 0.65 GB；PanCGI states＋sequences 約 13 MB；GSE186888 beta 約 2 GB；liftover chains 每個約 2 MB。
- Aim 3：Wreath CPU 推論速度待實測；Melody 先小量計時（見 G4）。

# 風險與對策

- **門檻未公開與循環性：** 主要指標改為動態範圍位移；門檻版本只作敏感度，並註明低估方向。**背景 (b) 配對掉訊號：** 同時報告 (a) 與 (b)，以差距作為結果。
- **目錄 detection bias 與可測性：** 可測集合、array 覆蓋與 callability 納入配對；解讀為「被已知目錄標記的比例」。**Marker 間 LD 相依：** locus／LD block bootstrap。
- **多重比較與分岔路徑：** 預先宣告 P1、P2，其餘為探索性。
- **座標：** Layer 1 在 hg38；SV 相關在 CHM13；分層報告 liftover 損失。**GSE186888 n=23、組成混雜、自報 race：** 只作支持性；cfDNA 自身組成校正；樣本 label permutation；報告最小可偵測效應。
- **HPRC2 未直接釋出逐 SV DMR 表：** 查 supplementary；否則用 mQTL leads 的 SV／indel 加 PanCGI allele 對。**Haplotype 配對的額外差異：** 乾淨配對為主分析。**序列模型訓練資料洩漏：** 比對樣本與 CpG 重疊，做排除敏感度分析。
- **Aim 3 與主軸關聯弱：** gated；未通過則拆成獨立論文。**被質疑「沒證明臨床偽陽性」：** 主張限定為 marker 干擾比例，引用 GRAIL／NHS-Galleri 反向證據。**AG2 授權：** AG2 只做評估對照，不用於訓練。

# 目標期刊

依序為 **Genome Biology**（Short Report／Method）、**NAR Genomics and Bioinformatics**（resource 加 benchmark）、**Clinical Epigenetics** 或 **Bioinformatics**。若 Aim 3 拆出，另投方法／benchmark 類短篇。各刊格式限制尚未查證。

# 時程與 go/no-go gates（preprint 目標約 2027 年 2 月）

- **12/8–12/14 可行性週：** 小檔下載；liftover loss；SV-DMR 表可得性；Wreath CPU 速度；panel marker × SV／CGI 重疊數；gnomAD／1000G 區域擷取與 Layer 1 命中率試跑。
- **12/15：** 依下表做 go/no-go，並把定案數值寫回本文件。**表中數值為建議預設，可在 12/15 前調整，但須在看到主分析結果之前定案。**
- **12/16–1/15：** Aim 1 第一層（互斥類別＋真實基因型模擬＋P2）；第二層（兩種脈絡）；背景 (a)／(b)。
- **1/16–1/31：** Aim 2（各族群群組等位頻率）；GSE186888 支持性分析。
- **2/1–2/14：** Aim 3（若通過 gate）或拆出規劃；註解資源表。
- **2/15–2/28：** 撰稿、bioRxiv preprint。

| Gate | 內容 | 通過標準（建議預設） | 未通過時 |
|---|---|---|---|
| G1 | 座標與 liftover | 各 panel 的 marker 轉換成功率 ≥ 90% | 不自動停止；分層分析失敗者的偏差，若 < 70% 則該 panel 只作探索性 |
| G2 | Layer 1 可行性 | gnomAD／1000G 區域擷取跑通；至少 3 個 panel 能取得 target 與背景基準值以計算動態範圍 | P2 降為探索性，P1 照做 |
| G3 | Aim 3 去留 | 跨 panel 合計 ≥ 50 個 marker 與 SV／多型 CGI 重疊，且至少 2 個 panel 有重疊 | Aim 3 拆成獨立論文 |
| G4 | Aim 3 檢定力與運算 | 乾淨配對的真值事件，SV 衍生與 small-variant 衍生各 ≥ 100；Wreath 全部推論預估 ≤ 48 小時 CPU | 事件不足的層只作描述；運算超標則降低事件數或只跑 Melody |
| G5 | SV-DMR 真值 | 取得逐 SV DMR 表，或確認 mQTL leads 中的 SV／indel 加 PanCGI 配對足夠 | 若兩者都不足，Aim 3 終止 |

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
10. AlphaGenome 2 predicts regulatory activity and variant effects across cell states (2026)；文件：https://alphagenomedocs.com（**作者與出版資訊待查**：v2 列為「Gayoso A」，疑有誤，請核對）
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
27. Byrska-Bishop M, et al. High-coverage whole-genome sequencing of the expanded 1000 Genomes Project cohort including 602 trios. *Cell* 185, 3426–3440 (2022)（細節待核對）
