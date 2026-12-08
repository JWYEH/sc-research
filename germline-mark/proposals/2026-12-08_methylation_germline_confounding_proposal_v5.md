---
title: "研究計畫書（Proposal）v5：Germline 變異對公開 cfDNA 標記的干擾"
author: "sc-research 專案（O18 + O33 合併題目，v5 凍結版，2026-12-08）"
---

**工作標題：** GermlineMark — An assay-stratified germline-methylation audit of public cfDNA / tissue-of-origin methylation markers, with a gated sequence-model benchmark for structural-variant methylation effects

（中文：公開 cfDNA／組織來源甲基化標記中，有多少受 germline 變異直接或間接干擾？依測定方法分三條線稽核；序列模型能否預測 SV／CGI 增減的甲基化效應？）

> **版本狀態（凍結宣告）：** 本版（v5，含 2026-12-08 第二次修訂）凍結為 git tag **`prereg-2026-12-15`**。凍結範圍＝終點定義（P1／P2 與各測定線版本）、頻率規則（A12）、UXM 片段分類（A13）、背景配對因子與 gate 結構。**之後的任何變更一律先記入 `deviations.md`，再重跑受影響的分析。** 12/15 go/no-go 只允許寫入 gate 數值（記為 deviations.md 的 gate 列），不得改終點定義或門檻。（待確認：tag 尚未建立，須在提交本版後由負責人建立；建立前此段為宣告。）

# Changes from v4（v4 → v5，2026-12-08；含同日第二次修訂，見第 9 項）

1. **P2 改為「依極性的不利方向」位移（主要終點）。** U／hypo 標記：背景情境被推向 target（偽陽性方向）；hyper 標記：target 情境的訊號被往下拉（漏檢方向）。兩種情境**一律都報告**；v4 的「背景情境、往 target 方向」只對 U／hypo 有意義，對 hyper 會因設計而接近 0。
2. **背景 (a) 控制突變率（mutability）。** 新增配對因子／共變量：血液 β 與精子 β（germline 甲基化狀態）、trinucleotide／CpG 脈絡組成、gnomAD 依脈絡與甲基化分層的預期變異率（Karczewski 2020 Supp. Data 10）。理由：A 類是 CpG 轉換，頻率本身受 germline 甲基化與局部序列影響；不控制時，P1-perCpG 的差異可能只是突變率差異。
3. **頻率規則改寫（附錄 A12）。** gnomAD v4.1 genomes：grpmax 群組（排除 ami、asj、fin、mid、remaining）、該群組 AC ≥ 20、AF > 1%、FILTER = PASS；1000G 頻率只用 2,504 位無親緣個體（`AC_*_unrel`／`AN_*_unrel`）。保留 gnomAD∩1000G 聯合過濾。
4. **P2／G2 的 probe 覆蓋子集。** probe（450K）覆蓋的 marker 偏向 promoter／CGI，不是隨機子集：P2 背景以「probe 有無」為配對因子，並明寫 TCGA 參考的 P2 只推論到 probe 覆蓋子集。新增**次要指標**：相對健康背景 SD 的 z-score（與「20% 動態範圍」並列；後者是 100% 來源純度，不等於血漿低腫瘤分率）。
5. **G1 拆成 G1a／G1b。** G1a＝liftover 到 hg38（決定 Layer 1）；G1b＝liftover 到 CHM13（只影響 Aim 3 與 SV 相關分析）。G1b 失敗不降級 panel 的 Layer 1。
6. **cfMethDB 不是 panel。** 它是多測定法、多疾病的策展集合：**不進主分析**；探索性分析依每筆紀錄的測定法拆分。**G0 期限 12/12**：屆時 CancerLocator 或 MethylScan 仍未解決的平台問題 → 該 panel 改列探索性。
7. **併入可行性週 Day 1 發現：**
   - MethylScan＝MSRE（HpaII CCGG、HhaI GCGC）＋EM-seq（cfDNA）＋hybrid capture〔PNAS 2025，Results「The MethylScan Method」；Methods「MethylScan Panel Design」「MethylScan Library Construction of Plasma and Tissue Samples」〕。MSRE 位點 SNP 為**捕獲層類別 R**，與 bisulfite A／B／C／D 分開、不互斥（見第 9 項 a 與附錄 A1b）。座標（Dataset S3，15,155 個 hg19 區域；起訖為 1-based 閉區間，每個 120 bp）已取得。
   - UXM：片段 ≥ 4 CpG；U／M 門檻採**文件預設**（U ≤ 25% 甲基化 CpG、M ≥ 75%；見第 9 項 b 與附錄 A13）。v5 初稿曾寫「15%／85%（建 atlas 時用）為敏感度」——**該說法有誤**：15／85 是 Loyfer 2023 為「未甲基化區域目錄」所用的門檻，不是反卷積門檻，已移除。
   - CancerLocator **歸入 bisulfite 線**（以應用測定＝血漿 cfDNA WGBS 歸線）；推導測定＝TCGA 450K array 只作註記與敏感度，不在主要結果重複計算（見第 9 項 c 與附錄 A14）。
   - UXM 標記數落差：repo `Atlas.U25.l4` 為 900 個、`Markers.U250` 為 9,520 個（hg38），論文寫 1,232／1,246 個；主分析用 repo 版本並在附錄說明落差（待對 Supplementary Table 4）。
8. **其他：** 移除 pandoc `{=openxml}` 分頁區塊（GitHub 上顯示為原始文字）；參考文獻 10（AlphaGenome 2）、27（1000G 30×）、28（TCGA）已核對並補齊；新增 `deviations.md` 規則：可行性週的 pilot 命中率只能用來調 gate，不能改終點門檻；本版凍結為 git tag `prereg-2026-12-15`，之後的變更記入 `deviations.md`。

9. **第二次修訂（2026-12-08，凍結前；每項來源見附錄與 `notes/04_v5_revision_sources.md`）：**
   - **(a) MethylScan 的 MSRE 位點＝捕獲層類別 R。** 產生或破壞 HpaII／HhaI 辨識位點的變異造成片段**流失或多留**（缺失資料），**不是 β 位移**；指標＝「失去或獲得該片段的個體比例」；**P2 不適用**。讀出端（cfDNA 為 EM-seq；組織 gDNA 為 bisulfite）也成立，故 marker 內 CpG 仍照常分 A／B（C 探索性）。來源：PNAS 2025 Methods「MethylScan Panel Design」「MethylScan Library Construction…」「Profile Generation for the MethylScan Data」。直接引文見 `notes/04`。
   - **(b) UXM 門檻＝文件預設，不依效應量挑選。** k＝4 CpG／片段；U＝甲基化 CpG 比例 < 0.251（即 ≤ 25%）、M ＝ ≥ 0.75；來源：Loyfer 2023 Methods「UXM fragment-level deconvolution algorithm」，UXM_deconv commit `4a8740c`（`src/homog_mem.py`），wgbs_tools commit `6f24bed`（`src/python/homog.py`）。敏感度＝k ± 1（k＝3、5，門檻依 wgbstools 預設公式重算）。選擇已在任何主分析輸出之前寫下。
   - **(c) CancerLocator 依應用測定（血漿 WGBS）歸 bisulfite 線**；450K 推導側只作註記／敏感度。
   - **(d) 六項前次審查已逐項核對，v5 內一致：** ① 依極性的不利方向 P2（兩種情境）→ 附錄 A5、Fig 3；② 背景 (a) 的突變率配對 → 附錄 A8；③ gnomAD grpmax 群組排除＋AC ≥ 20＋PASS，1000G 僅 2,504 位無親緣 → A12；④ G1a／G1b → Gate 表；⑤ cfMethDB 依測定法拆分／不進主分析 → Panel 前置表；⑥ G0 期限 12/12 → Gate 表。本次另把殘留的「MAF > 1%」舊寫法（A1、A3、A5、A7 各一處）改為「常見（A12）」。
   - **(e) 來源與待確認。** 新增主張附來源（論文＋章節，或 repo＋檔案／commit）；未確認者標「待確認」。
   - **(f) 凍結。** 本版凍結為 git tag `prereg-2026-12-15`；之後變更記入 `deviations.md`（已更新該檔的規則與初始列）。

（v3 → v4 的變更見 v4 文件。）

# 摘要

cfDNA 甲基化是多癌早篩（MCED）與組織來源（tissue-of-origin, TOO）判定的核心訊號，但人際甲基化差異有相當比例受 germline 控制。germline 干擾有兩種形式：

- **直接技術性干擾：** SNP 破壞或新增 CpG，或在 CpG 上的 C/T 變異被 bisulfite 定序讀成未甲基化；array 上則表現為基因型驅動的 β 讀值；富集法（cfMeDIP）則改變 CpG 密度與 pulldown 效率。
- **間接生物性干擾：** mQTL、ASM、SV 斷點 DMR、多型 CGI。

目前沒有研究系統性地把公開 cfDNA／TOO marker panel 與這兩類來源做比對。公開 panel 採用的測定方法不同，直接技術性干擾的機制也不同，因此本計畫把 Aim 1 分成**三條測定線**，而不是對五套 panel 共用一套稽核：

- **bisulfite 定序線（UXM、WGBS 類）：** 完整互斥類別 A／B／C／D，以參考序列定義 CpG；可計算 β 或片段比例的位移。
- **富集法線（cfMeDIP）：** A 類（destroy-mimic）不適用；暴露量改為破壞／新增 CpG 變異造成的 CpG 密度與 pulldown 效率變化；沒有 β 位移。
- **array 線：** 基因型驅動的 β 讀值（Chen 2013 的 polymorphic CpG 效應），另有 probe 結合位點內的 SNP；與 bisulfite 的 A／B／C 分開定義。

三個 aim：

- **Aim 1：** 各測定線以自己的直接技術性指標為第一層，mQTL／ASM 重疊為第二層；用兩套 matched background 與雙尾檢定，依標記極性分層估計干擾比例。
- **Aim 2：** 以族群等位頻率描述 confounded markers 的 ancestry 差異；GSE186888（n=23）只作支持性證據。
- **Aim 3（gated）：** 測試序列模型能否預測 SV／CGI-gain 的甲基化效應。

預先宣告的主要終點為 P1（各測定線版本）與 P2（只限 bisulfite 型 panel，**依極性的不利方向**，兩種情境都報告）。主張限定為「marker 被干擾的比例與可預測性」，**不推論 MCED 的偽陽性率**。

# 研究動機與背景

1. **公開 cfDNA／TOO marker：** Loyfer 正常細胞型態甲基化 atlas 與 UXM 反卷積 marker（Nature 2023）、pan-cancer cfMeDIP 的 14,202 個 DMR（Nat Cancer 2026）、MethylScan 的 15,155 個區域（PNAS 2025）、CancerLocator CpG clusters、cfMethDB biomarkers。Galleri 的 103,456 個區域座標未公開。
   - UXM 以 fragment-level 的 U（unmethylated）／M／X 分類計算 marker 的 unmethylated fragment 比例，因此若 SNP 改變 marker 內 CpG 的有無，會直接改變 fragment 的分類。
   - **測定方法決定干擾機制：** bisulfite 定序讀到的是轉換後的鹼基；array 讀到的是探針螢光比例；富集法讀到的是甲基化 DNA 被抗體拉下的量。同一 SNP 在三種測定下的後果不同（見下節）。
2. **直接技術性干擾的三種機制：**
   - **Bisulfite 定序：** CpG 是突變熱點。位於 CpG 胞嘧啶的 C/T 變異，在 bisulfite 轉換後與未甲基化 C 無法區分。
   - **Array：** CpG 上的 C/C 接近 100% 甲基化、T/T 接近 0%、雜合接近 50%（Chen et al., Epigenetics 2013；Daca-Roszak et al., BMC Genomics 2015）；probe 結合位點內的其他 SNP 也會影響雜交。
   - **富集法（cfMeDIP）：** 不以 bisulfite 轉換讀取，C/T 變異不會被讀成「未甲基化」；變異只透過 CpG 的有無改變 CpG 密度，進而影響 pulldown 效率。
3. **間接生物性干擾：** GoDMC blood mQTL；Rosenski 2026 在 39 種純化細胞型態找到的 33,574 個 SNP 控制 ASM 區域；Grant 2026 全血 34,972 個 VMP（約一半受遺傳控制）；CoRSIV；HPRC2 中 19.10% 的插入和 23.64% 的缺失伴隨至少一個 DMR；PanCGI 的 47,039 個 CGI alleles，其中 8,040 個不存在於 CHM13。
4. **臨床線索：**
   - DeBias（Genome Biol 2026）：健康者 cancer-like 分數有族裔偏差，但最受影響 features 的 race-specific meQTL 富集輕微且不顯著。
   - Dong et al.（GPB 2025）：GSE186888 中 21/101 個 Pop-CMR 有 EUR–AFR 差異，多數與 SNP 相關。
   - BRCA1：2,790 位無癌者中 4.1% 有 cfDNA BRCA1 promoter 甲基化（JCO PO）。
   - Harbinger：以 cfDNA 減去配對 WBC gDNA 的個體內分析提升 specificity。
5. **血液組成的 ancestry 差異：** Duffy-null 變異 rs2814778 在西非裔族群幾乎固定，並造成較低的嗜中性球數（Nalls et al., PLoS Genet 2009）。血液或 cfDNA 的甲基化比例會隨血球組成改變，因此 ancestry 比較必須校正組成。
6. **反向證據：** GRAIL CCGA（Prev Med 2022）與 NHS-Galleri（Nat Med 2026）報告各族裔 specificity 與 PPV 相近。本研究定位為 **marker 層級的風險稽核**，不宣稱臨床偽陽性。
7. **序列模型在 SV 上是空白：** Wreath（Nat Genet 2026，2,048 bp 輸入）只在 GTEx SNV mQTL 上驗證；Melody（Nat Commun 2026，10 kb 輸入）已做三套 meQTL 的 SNV benchmark。兩者都未測 SV 或 CGI 增減。AlphaGenome 2 有 `METHYLATION` 輸出，其 SV 甲基化效應尚未被獨立評估。

# Aim 1 測定方法分層（三條測定線）

| 測定線 | 干擾機制 | Layer 1 類別／暴露量 | 可用的位移指標 | 主要 P1 形式 |
|---|---|---|---|---|
| **Bisulfite 定序**（UXM、WGBS 類） | SNP 破壞／新增 CpG；CpG 上 C/T 被讀成未甲基化 | 完整互斥 A／B／C／D（附錄 A1） | marker β 或 U 片段比例的模擬位移 → **P2** | 短標記：二元 P1；區域型：每 CpG 比例 |
| **富集法**（cfMeDIP） | A 類不成立（無 bisulfite 轉換）；破壞／新增 CpG 改變 CpG 密度與 pulldown 效率 | 暴露量 = 由破壞／新增 CpG 變異造成的 **CpG 密度變化**（附錄 A3） | 無 β 位移 → **無 P2** | 每 CpG 比例（區域型） |
| **Array** | 基因型驅動的 β 讀值（Chen 2013 polymorphic CpG）；probe 結合位點內 SNP | Array 專用類別：probe CpG 位點的 C/T／G/A、其他破壞 CpG 的變異、probe body／延伸位點 SNP（附錄 A4），與 bisulfite A／B／C 分開 | 基因型驅動的 β 讀值位移（array β 尺度；P2 適用性於可行性週評估） | 短標記（single CpG 或 cluster）：二元；依 panel 而定 |

- **可行性週 Day 1 已查實平台：** MethylScan＝MSRE（HpaII／HhaI）＋EM-seq＋capture：讀出端與 bisulfite 同為 C→T 轉換讀法〔PNAS 2025 Methods「MethylScan Library Construction…」：cfDNA 用 NEBNext EM-seq；EM-seq 原理：Vaisvila 2021, Genome Res 31:1280，ref 33〕→ bisulfite 類（A／B 適用），**另加捕獲層類別 R**（附錄 A1b，酶切位點的得失不是 β 位移）；CancerLocator＝推導側 array（TCGA 450K）＋應用側 cfDNA WGBS〔Kang 2017, Genome Biol, Methods「Data collection」「Building features (CpG clusters)」〕→ **以應用測定歸 bisulfite 線**，array 側只作註記與敏感度（附錄 A14）；cfMethDB 為多測定法策展集合，不列為 panel（見 Panel 前置表）。
- 三條線**不合併計算**一個總比例；跨線比較只作描述。

## 標記極性

- **U-fragment 型（UXM）：** 找組織特異的未甲基化片段；A 類把訊號推向「看起來未甲基化」，是**偽陽性方向**（背景情境）。
- **Hypo 型：** 同 U-fragment 型，A 類是偽陽性方向（背景情境）。
- **Hyper 型（例如 cfMeDIP hyper-DMR）：** 找過度甲基化；A 類把訊號往下拉，是**漏檢方向**（target 情境）。
- **P2 依極性取「不利方向」（v5）：** U／hypo 標記看背景情境往 target 的位移（偽陽性方向）；hyper 標記看 target 情境被往下拉的位移（漏檢方向）。v4 的單一「背景情境、往 target 方向」對 hyper 會因設計接近 0，因此改寫；兩種情境一律都報告。P1 與所有主圖仍依極性分層。

# Panel 前置表（panel × 測定法 × 極性 × 標記長度）

本表是其餘分析的前置（G0）。機器可讀版：`resources/panel_table.tsv`（可行性週 Day 1 填入，TBD 允許）。

| Panel | 測定法（已查實） | 極性 | 單位／長度 | 座標 | Layer 1 指標 | P2 |
|---|---|---|---|---|---|---|
| UXM_deconv（U250） | fragment-level bisulfite／EM-seq；片段 ≥ 4 CpG；U ≤ 25%／M ≥ 75%（文件預設，A13） | U | 9,520 markers（hg38）；median 7 CpG、259 bp | hg19／hg38 | 二元 P1 | 可：target＝Loyfer atlas 目標細胞型態（不用 TCGA；450K 覆蓋僅 1.1%） |
| cfMeDIP pan-cancer | 富集法 | hyper（pan-cancer 集合）；癌別專一集合含 hypo | 14,202 個 300-bp bin | hg38 | P1-perCpG（CpG 密度版） | 否 |
| MethylScan（PNAS Dataset S3） | MSRE（HpaII／HhaI）＋EM-seq（cfDNA）＋capture；分子計數〔PNAS Methods〕 | hyper | 15,155 個 120-bp 區域；panel 設計要求 ≥ 4 CpG 且中間 80 bp（位置 21–100）內有 ≥ 1 個選定酶切位點 | hg19 | bisulfite 線：P1-perCpG（A／B）；**捕獲層：類別 R（失去／獲得片段的個體比例，A1b）** | 否（計數型；R 無 P2） |
| CancerLocator | **bisulfite 線（應用測定：血漿 cfDNA WGBS）**；推導測定＝TCGA 450K array（註記／敏感度，A14）〔Kang 2017〕 | mixed | 42,374 clusters（各含 ≥ 3 個 450K probe，±100 bp flank）；median 439 bp | hg19 | P1-perCpG（bisulfite A／B，主要結果只算一次）；array 版為敏感度 | 可：TCGA 450K（限 probe 覆蓋子集，本來即 100%） |
| cfMethDB | WGBS／RRBS／padlock 混合；多疾病 | mixed | 1,048,770 DMC（單 CpG） | hg38 | **不進主分析**；探索性依紀錄測定法拆分 | 否 |

- UXM 標記數：repo 為 9,520（U250）／900（U25 atlas），論文 1,232／1,246；主分析用 repo 版本，落差列為已知差異。
- 腫瘤參考：TCGA 450K 只涵蓋有 probe 的 marker；P2 以 probe 有無為配對因子，結論只推論到 probe 覆蓋子集。

# Gap 與研究機會（novelty vs prior work）

| 既有工作 | 做了什麼 | 沒做什麼（本計畫的空間） |
|---|---|---|
| DeBias 2026 | 一個 panel（MethylScan）的族裔偏差校正，並檢查 meQTL 富集 | 未跨 panel；未處理 CpG 破壞／bisulfite 模擬型 SNP；資料為 controlled access |
| Array SNP 文獻（Chen 2013；Daca-Roszak 2015） | 指出 polymorphic CpG 讓 array β 反映基因型 | 未套用到 cfDNA／TOO marker panel |
| Dong GPB 2025 | 101 個 Pop-CMR 在 cfDNA 的族群差異 | 未針對 MCED/TOO marker panel |
| GRAIL／NHS-Galleri | 臨床層級各族裔表現 | 不揭露 marker；非位點層級 |
| Rosenski 2026、Grant 2026、HPRC2 | 建立 germline 甲基化目錄 | 未對照臨床 cfDNA marker |
| Wreath、Melody | SNV mQTL 預測 | 未測 SV、CGI-gain |

**機會：** 一份目前未見先例的公開 cfDNA／TOO marker 稽核，**依測定方法分三條線**，同時涵蓋直接技術性與間接生物性 germline 干擾，並以「germline 位移佔動態範圍的比例」（bisulfite 線）作為可解釋指標，供 marker 開發者做 blacklist／annotation。依測定法分開定義機制，審稿人較能接受各線結果的解讀。

# Specific Aims 與假設

- **Aim 1（主 aim，稽核，三條測定線）：**
  - **第一層（直接技術性干擾）：** 量化各 panel marker 內的 gnomAD 變異，依該測定線的類別（附錄 A1、A3、A4）計算比例與 MAF；bisulfite 線另以 1000G 真實基因型模擬 marker 值位移。
  - **第二層（間接生物性干擾）：** 量化 marker 與 mQTL、ASM、VMP、CoRSIV、SV-DMR、PanCGI 的重疊（三條線共用）。
  - *H1（無方向）：* 在各測定線內、依極性分層，panel 的受干擾 marker 比例（或受影響 CpG 比例）與 matched background 不同（雙尾）。富集與 depletion 都是可能結果；depletion 代表 panel 在挑選時避開了 germline 變異區。
- **主要終點（預先宣告，其餘皆為探索性）：**
  - **P1-binary（短標記，如 UXM）：** 帶有至少一個該測定線「干擾類別」**常見**變異（附錄 A12 頻率規則：gnomAD grpmax AF > 1%、AC ≥ 20、PASS，且見於 1000G 2,504 位無親緣個體）的 marker 比例，對照背景 (a)；依極性分層。
  - **P1-perCpG（區域型 panel，主要指標）：** 每個 marker 中「受影響 CpG 比例」=（帶有常見干擾類別變異的 CpG 數，A12 規則）／（marker 內總 CpG 數）；以 marker 分布與 panel 平均對照背景 (a)（含突變率控制）；依極性分層。二元 P1 不作為區域型 panel 的主要指標。
  - **P1 飽和：** 背景配對雖控制長度，但長區域標記與其背景若同時接近 100% 含有 ≥1 個 A／B，二元檢定沒有資訊量；這是區域型 panel 改用 P1-perCpG 的理由。
  - **測定線對應：** bisulfite 線用 A 或 B（C 探索性）；MethylScan 另加捕獲層指標 R-loss rate（附錄 A1b；失去／獲得片段的個體比例，無 P2）；CancerLocator 依應用測定歸本線（A14）；富集法線把「破壞 CpG」與「新增 CpG」合併為 CpG 數量變化（不區分 A）；array 線用 array 專用類別。
  - **P2（只限 bisulfite 型 panel；v5 改寫）：** 每個 marker 中，模擬個體（1000G 真實基因型）在**該極性的不利方向**位移 ≥ 20% 動態範圍的比例：U／hypo 標記＝背景情境往 target（偽陽性）；hyper 標記＝target 情境被往下拉（漏檢）。兩種情境都報告；對照背景 (a)；依極性與 superpopulation 分層。敏感度：10%、30%。
  - **P2 次要指標：** 位移相對健康背景 SD 的 z-score（|Δ|／SD_healthy）。「20% 動態範圍」是 100% 來源純度下的尺度，不等於血漿低腫瘤分率，因此兩者並列。
  - **P2 的適用範圍（現在定案）：**
    - cfMeDIP 是富集訊號，沒有 β 位移可算，**不做 P2**。
    - 癌症 panel 的動態範圍需要腫瘤 vs 正常的 target 基準；以 TCGA 450K 取得，但只涵蓋有 probe 的 marker，回到 array 可測性。
    - Array 線的基因型驅動 β 讀值位移是否納入 P2，可行性週評估後定案。
    - **probe 覆蓋子集：** 以 TCGA 450K 當 target 的 P2 只涵蓋有 probe 的 marker（偏向 promoter／CGI）；背景配對納入 probe 有無，且明寫結論只推論到該子集。
- **Aim 2（ancestry 描述與支持性 cfDNA 檢查）：** 描述 confounded markers 相關變異在各族群群組的等位頻率差；GSE186888 只作描述性／支持性檢查。
  - *H2（無方向、支持性）：* confounded markers 的族群間偏移與 matched markers 不同，校正血液組成後仍存在。
- **Aim 3（gated secondary aim，序列模型 SV 基準）：** 以 HPRC2 SV-DMR 與 PanCGI 為真值，評估 Wreath、Melody（AG2 選配）對 SV／CGI-gain 甲基化效應的預測。
  - *H3：* 模型方向 AUROC 比預先選定的最佳簡單 baseline 高，且 ΔAUROC 的 locus-level bootstrap 95% CI 下界 ≥ 0.05。
  - **Gate：** 條件見「時程與 go/no-go gates」。未通過時，Aim 3 拆成獨立論文。

# 資料

| Dataset（用途） | 內容 | 來源 | 大小 |
|---|---|---|---|
| UXM_deconv markers（Panel，bisulfite 線） | U25/U250 TOO marker（fragment-level） | github.com/nloyfer/UXM_deconv (supplemental) | 小 |
| Pan-cancer cfMeDIP DMR（Panel，富集法線） | 14,202 個 hyper-DMR（region-level） | doi.org/10.5281/zenodo.15191455 | 小 |
| MethylScan Dataset S3（Panel，測定法 TBD） | 15,155 個區域（hg19） | doi.org/10.1073/pnas.2518347123 | xlsx |
| CancerLocator（Panel，bisulfite 線；應用測定＝血漿 WGBS，推導＝450K） | CpG clusters（hg19） | github.com/jasminezhoulab/CancerLocator | 小 |
| cfMethDB（**不是 panel**：WGBS／RRBS／padlock 混合、多疾病） | 策展 DMC／biomarker | cfmethdb.hzau.edu.cn | 不進主分析；探索性依紀錄測定法拆分 |
| gnomAD v4.1 genomes（技術性干擾，hg38 原生） | SNV／indel 與各族群群組 AC／AN、grpmax、FILTER（A12 頻率規則） | gnomad.broadinstitute.org | 大（只以 remote tabix 取目標區域） |
| **突變率表（v5 新增）** | Karczewski 2020 Supp. Data 10：trinucleotide × 替換 × 甲基化三級的 μ（104 列） | Nature 補充資料 | 5 KB |
| **血液 β／精子 β（v5 新增，背景 (a) 突變率因子）** | 全基因組 CpG 的平均 β（血液：Loyfer 血球 WGBS 或大型全血世代；精子：公開精子 WGBS） | 來源待定（可行性週 TBD；缺時以 CGI 代理） | 待定（只取 summary） |
| 1000 Genomes 高覆蓋（定相基因型，hg38） | 真實個體基因型，用於模擬與 superpopulation 分層 | 1000G／IGSR | 大（只取目標區域） |
| **gnomAD∩1000G 聯合區域擷取（新增）** | 同一組 marker 與 background 區域，兩邊都擷取；只保留兩邊都有基因型的位點供模擬；報告重疊率 | 上兩列 | 同上 |
| **TCGA 甲基化 450K（新增，腫瘤參考）** | 腫瘤與鄰近正常組織的 450K β，供 bisulfite／array panel 的 target 基準與腫瘤–正常 Δβ | TCGA GDC／UCSC Xena（來源待確認） | 子集 |
| Rosenski 2026 SD-ASM（組織配對 germline） | 33,574 個區域，39 種細胞型態（含血球型態） | Nat Commun supp | supp 表 |
| GoDMC mQTL（Germline，血液，array） | 27,750 人 blood cis/trans mQTL | mqtldb.godmc.org.uk/downloads | 5.9 GB（用 API／子集） |
| Grant 2026 VMP（Germline，血液，array） | 34,972 個 VMP；亦作背景 (b) 變異度來源 | doi.org/10.6084/m9.figshare.31986037 | 小 |
| CoRSIV（Germline） | 9,926 個 CoRSIV（hg38） | doi.org/10.6084/m9.figshare.8217572 | 小 |
| HPRC2 methylation resource v1.0.0（Germline／SV 真值，CHM13） | mQTL leads、fine-mapping、population DMR、HVMR/HVDR | github.com/tianjie16/HPRC2_methylation_framework | leads 170 MB；tracks 477 MB |
| PanCGI resource v1.0.0（SV／CGI 真值，CHM13） | 47,039 個 CGI alleles；462 haplotype 狀態矩陣 | github.com/tianjie16/PanCGI | states 2.8 MB；sequences 9.8 MB；catalogue 615 MB |
| GSE186888（支持性） | 23 位健康者配對 WBC／cfDNA WGBS（GEO race：white/black） | GEO GSE186888 | beta.gz 46 檔約 2 GB；raw 不公開 |
| UCSC CHM13 liftover chains | CHM13v2 ↔ hg38／hg19 | hgdownload.soe.ucsc.edu（T2T hgLiftOver） | 每個約 2 MB |
| Wreath／Melody／AG2（Aim 3） | 序列模型與推論碼 | github.com/FunctionLab/wreath-framework；github.com/FakeEnd/Melody；alphagenomedocs.com | 未查 |

Access：全部公開（Galleri panel 未公開）。HPRC2／PanCGI 資料為 CC BY 4.0，座標為 CHM13。AG2 需 API key，其輸出不得用於訓練其他 ML 模型。gnomAD 與 1000G 的 VCF 很大，只擷取 marker 與 background 區域的位點（tabix 區域查詢），不下載全檔。TCGA 450K 亦只取 panel marker 對應 probe。

**待確認：**

- ~~CancerLocator、MethylScan 的測定平台~~（12/8 已查實，見 Panel 前置表）；cfMethDB 各 DMC 紀錄的測定法與極性仍待確認（G0 期限 12/12；逾期不進主分析）。
- TCGA 450K 的取得來源、腫瘤／正常樣本數，以及對各 panel marker 的 probe 覆蓋率。
- HPRC2 resource release 的檔案清單中沒看到**逐 SV 的 breakpoint DMR 表**。SV-DMR 真值可能需從論文 supplementary 取得，或改用 mQTL leads 中的 SV／indel。
- GSE186888 的 EUR 17／AFR 6 分布引自 Dong 2025，GEO 的 race 欄位為 17 white／6 black，尚未逐樣本核對。
- ~~UXM 對 fragment 的最低 CpG 數規則~~（12/8 已確認：k＝4，由 atlas 檔名 `l4` 推得；見 A13）。**待確認：** MethylScan 流程中「沒有 MSRE 辨識位點的 read」如何計入 hypermethylated read（PNAS SI Appendix 未取得）。
- Rosenski 各細胞型態資料屬 array 或 WGBS，決定「可測集合」的定義。

# 方法概覽（細節見附錄 Analysis Plan）

1. **前置：Panel 前置表（G0）。** 確認每套 panel 的測定線、極性、長度／CpG 數、適用的 Layer 1 指標與腫瘤參考可得性；CancerLocator、MethylScan 平台先查實。
2. **座標分流。** Layer 1 全程在 hg38（gnomAD／1000G 原生座標；**G1a**）；Layer 2 優先把 marker lift 到目錄的原生座標；SV／多型 CGI 相關分析在 CHM13（**G1b**，只影響 Aim 3 與 SV 部分），必要時雙軌。Liftover loss 視為偏差，分層報告（附錄 A6）。
3. **Aim 1 第一層（三條測定線）。**
   - Bisulfite 線：互斥類別 A／B／C／D（A > B > C > D），主分析以參考序列定義 CpG；以 1000G 定相基因型模擬 fragment／β 位移。
   - 富集法線：計算破壞／新增 CpG 變異造成的 CpG 密度變化，作為暴露量。
   - Array 線：probe CpG 位點的基因型效應（Chen 2013）與 probe 結合位點 SNP。
   - **C 類僅探索性：** 主流程以參考序列定義 CpG，因此 C 類在主分析下看不到；對 hyper 型 panel，若改用 read-defined CpG，C 類可能是偽陽性方向，所以保留為探索性，不刪除。
   - **gnomAD∩1000G 聯合可測過濾：** 模擬只納入兩邊都有基因型的位點；報告重疊率；AMR 混血與 AFR 的低頻位點最可能缺。
4. **Aim 1 第二層（間接生物性）。** mQTL／ASM／VMP／CoRSIV／SV-DMR／PanCGI 重疊，分背景脈絡（血液／WBC）與目標組織脈絡；array 衍生目錄限於可測集合；同時報告 region-level 與 CpG-level 重疊。
5. **Matched background 與統計。** 兩套背景：(a) 配對 CpG 數／density、genomic context、長度、cell-type specificity、array（probe）覆蓋、gnomAD callability、mappability，**以及突變率因子：血液 β、精子 β、trinucleotide／CpG 脈絡組成、gnomAD 依脈絡與甲基化分層的預期變異率**；(b) 在 (a) 之上再配對血液 β 變異度。雙尾；≥ 1,000 次背景抽樣；locus／LD block bootstrap；跨 panel BH 校正限於同一測定線內的主要終點。區域型 panel 的背景也配對長度與 CpG 數，並以 P1-perCpG 避免二元飽和。
6. **Aim 2（支持性）。** 各族群群組 ΔAF；GSE186888 以 cfDNA 自身反卷積校正組成、樣本 label permutation、最小可偵測效應。新增敏感度：(i) 排除 confounded UXM 標記後再反卷積；(ii) 一個不依賴 UXM 標記集的反卷積方法作對照。
7. **Aim 3（gated）。** 同 v3：乾淨 haplotype 配對為主分析；dev 子集預先選 baseline；成功標準 ΔAUROC 95% CI 下界 ≥ 0.05；訓練資料洩漏檢查。
8. **產出。** Marker-level annotation 表，依測定線與極性欄位標示各類干擾。

# 預期結果與圖表

- **Fig 1：** 研究設計。Aim 1 畫成**三條測定線**（bisulfite 定序、富集法、array），各自連到其 Layer 1 指標（二元 P1／每 CpG P1／CpG 密度變化／P2），三條線共用第二層（mQTL／ASM 重疊）；再接 Aim 2（支持性）與 Aim 3（gated）。前置的 Panel 前置表放在圖的起點。
- **Fig 2：** P1（依測定線分 panel、依極性分層）：左為短標記的二元 P1，右為區域型 panel 的 P1-perCpG；對照背景 (a)（雙尾、block bootstrap CI）；(b) 為次要。
- **Fig 3：** P2（只限 bisulfite 型 panel）：**不利方向**位移 ≥ 20% 動態範圍的個體比例（U／hypo＝背景情境；hyper＝target 情境），另一情境並列；次要 z-score 面板；依極性、superpopulation 與 MAF 分層；附 UXM fragment 模擬實例與門檻版本（文件預設 k＝4、U ≤ 25%／M ≥ 75% 為主；k＝3、5 為敏感度，A13）。
- **Fig 4：** 第二層（背景脈絡與目標脈絡，依測定線與極性分層）；mQTL 每 allele Δβ vs marker 腫瘤–正常 Δβ（TCGA 450K）；confounded markers 的族群群組 ΔAF；gnomAD∩1000G 重疊率。
- **Fig 5（支持性）：** GSE186888 的 ancestry 比較，組成校正前後，含排除 confounded UXM 標記與非 UXM 反卷積的敏感度；樣本 label permutation 與最小可偵測效應。
- **Fig 6（gated）：** 序列模型 SV 基準 vs baseline 的 ΔAUROC 與 CI，依乾淨配對分層。
- **Table 1：** Panel 前置表（panel × 測定法 × 極性 × 長度／CpG 數 × 指標 × 腫瘤參考）。
- **Table 2：** marker × germline 註解資源；liftover loss 分層表。

預期（假設，未驗證）：

- 部分 marker 會帶有干擾類別變異，其中 MAF 高者才有實質影響；區域型 panel 的受影響 CpG 比例可能很小。
- 極性不同，A 類的臨床意義相反（U／hypo 型偽陽性方向；hyper 型漏檢方向）。
- 第二層重疊可能高於或低於背景；depletion 同樣可發表。
- 序列模型能否勝過簡單 baseline 未知。

# 可行性與運算

- 全部在現有 Linux box 上完成：8 cores、約 15 GB RAM、磁碟約 109 GB 可用；不需要 GPU 或受控資料。
- Aim 1–2 主要是區間重疊、gnomAD／1000G 位點擷取、reads 模擬與 bootstrap，CPU 可行；≥ 1,000 次背景抽樣與 block bootstrap 以向量化實作。測定線分三條只增加分類與彙整步驟，不增加大量運算。
- 預估下載 < 5 GB：panel 與 catalog 數百 MB；gnomAD／1000G 只取目標區域；TCGA 450K 只取 panel probe 子集；HPRC2 leads＋tracks 約 0.65 GB；PanCGI states＋sequences 約 13 MB；GSE186888 beta 約 2 GB；liftover chains 每個約 2 MB。
- Aim 3：Wreath CPU 推論速度待實測；Melody 先小量計時（見 G4）。

# 風險與對策

- **測定法混用：** 三條線分開定義與報告；CancerLocator 依應用測定歸 bisulfite 線、不重複計數；MethylScan 的 MSRE 位點為獨立的捕獲層類別。平台已於 12/8 查實；G0 期限 12/12 仍適用於其餘未決項。
- **區域型 panel 的二元 P1 飽和：** 改用 P1-perCpG。
- **腫瘤參考缺失與 array 可測性：** P2 只限 bisulfite 型 panel；TCGA 450K 只涵蓋有 probe 的 marker（偏 promoter／CGI）→ probe 有無列為配對因子、結論限該子集；另報 z-score 次要指標。**突變率混雜：** 背景 (a) 納入 β、脈絡與預期變異率。
- **gnomAD 與 1000G 位點不一致：** 聯合可測過濾並報告重疊率。
- **反卷積循環：** 排除 confounded UXM 標記的版本，加非 UXM 反卷積對照；風險本身有限，因為 UXM 標記有數百到數千個。
- **門檻未公開與循環性：** 主要指標改為動態範圍位移；門檻版本只作敏感度，並註明低估方向。**背景 (b) 配對掉訊號：** 同時報告 (a) 與 (b)，以差距作為結果。
- **目錄 detection bias 與可測性：** 可測集合、array 覆蓋與 callability 納入配對；解讀為「被已知目錄標記的比例」。**Marker 間 LD 相依：** locus／LD block bootstrap。
- **多重比較與分岔路徑：** 預先宣告 P1、P2，其餘為探索性。
- **座標：** Layer 1 在 hg38；SV 相關在 CHM13；分層報告 liftover 損失。**GSE186888 n=23、組成混雜、自報 race：** 只作支持性；cfDNA 自身組成校正；樣本 label permutation；報告最小可偵測效應。
- **HPRC2 未直接釋出逐 SV DMR 表：** 查 supplementary；否則用 mQTL leads 的 SV／indel 加 PanCGI allele 對。**Haplotype 配對的額外差異：** 乾淨配對為主分析。**序列模型訓練資料洩漏：** 比對樣本與 CpG 重疊，做排除敏感度分析。
- **Aim 3 與主軸關聯弱：** gated；未通過則拆成獨立論文。**被質疑「沒證明臨床偽陽性」：** 主張限定為 marker 干擾比例，引用 GRAIL／NHS-Galleri 反向證據。**AG2 授權：** AG2 只做評估對照，不用於訓練。

# 目標期刊

依序為 **Genome Biology**（Short Report／Method）、**NAR Genomics and Bioinformatics**（resource 加 benchmark）、**Clinical Epigenetics** 或 **Bioinformatics**。若 Aim 3 拆出，另投方法／benchmark 類短篇。各刊格式限制尚未查證。

# 時程與 go/no-go gates（preprint 目標約 2027 年 2 月）

- **12/8–12/14 可行性週（任務）：**
  1. **建立並填寫 Panel 前置表**（panel × 測定法 × 極性 × 長度／CpG 數 × Layer 1 指標 × 腫瘤參考）；**查實 CancerLocator 與 MethylScan 的平台**。
  2. liftover loss（panel 轉 hg38 與 CHM13 兩個方向）。
  3. SV-DMR 表可得性（HPRC2）。
  4. Wreath CPU 速度。
  5. panel marker × SV／多型 CGI 重疊數。
  6. gnomAD／1000G 聯合區域擷取、重疊率與 Layer 1 命中率試跑（依測定線分）。
  7. 確認 UXM fragment 最低 CpG 數規則。
  8. 確認 Rosenski 各細胞型態屬 array 或 WGBS。
  9. 檢查 TCGA 450K 對 bisulfite／array panel 的 probe 覆蓋，判斷 P2 可用範圍。
- **12/15：** 依下表做 go/no-go，並把定案的 gate 數值寫入 `deviations.md`（gate 列）。**終點定義與門檻已隨本版凍結（git tag `prereg-2026-12-15`），12/15 不得更改。** 可行性週 pilot 命中率**只用來調 gate，不改終點門檻**；之後的任何改動記在 `deviations.md`。
- **12/16–1/15：** Aim 1 第一層（三條測定線的 Layer 1 指標＋bisulfite 線真實基因型模擬＋P2）；第二層（兩種脈絡）；背景 (a)／(b)。
- **1/16–1/31：** Aim 2（各族群群組等位頻率）；GSE186888 支持性分析與反卷積敏感度。
- **2/1–2/14：** Aim 3（若通過 gate）或拆出規劃；註解資源表。
- **2/15–2/28：** 撰稿、bioRxiv preprint。

| Gate | 內容 | 通過標準（建議預設） | 未通過時 |
|---|---|---|---|
| G0 | Panel 前置表 | 每套 panel 的測定線、極性、P1 形式已定案；**期限 12/12** | 12/12 仍未解決平台／座標的 panel（CancerLocator、MethylScan）→ 改列探索性；cfMethDB 一律不進主分析 |
| G1a | liftover 到 hg38（決定 Layer 1） | 各 panel 轉換成功率 ≥ 90% | 不自動停止；分層分析失敗者的偏差；< 70% 則該 panel 的 Layer 1 只作探索性 |
| G1b | liftover 到 CHM13（只影響 Aim 3／SV 分析） | 各 panel 轉換成功率 ≥ 90% | 只影響該 panel 在 Aim 3／SV 分析的納入；**不降級 Layer 1** |
| **G2** | Layer 1 與 P2 可行性 | gnomAD／1000G 聯合區域擷取跑通（A12 頻率規則），並報告重疊率；**P2 的條件：UXM 加至少一個有可用腫瘤參考的 bisulfite（或有 β 值的 array）panel**；P2 背景含 probe 有無配對 | 若只有 UXM 可算 P2：P2 降為 UXM 的描述性結果；其餘 panel 只報告 P1（區域型用每 CpG 版本） |
| G3 | Aim 3 去留 | 跨 panel 合計 ≥ 50 個 marker 與 SV／多型 CGI 重疊，且至少 2 個 panel 有重疊 | Aim 3 拆成獨立論文 |
| G4 | Aim 3 檢定力與運算 | 乾淨配對的真值事件，SV 衍生與 small-variant 衍生各 ≥ 100；Wreath 全部推論預估 ≤ 48 小時 CPU | 事件不足的層只作描述；運算超標則降低事件數或只跑 Melody |
| G5 | SV-DMR 真值 | 取得逐 SV DMR 表，或確認 mQTL leads 中的 SV／indel 加 PanCGI 配對足夠 | 若兩者都不足，Aim 3 終止 |

**G2 說明：** v3 的「至少 3 個 panel 能取得 target 與背景基準值」預期達不到，因為 cfMeDIP 沒有 β，TCGA 450K 又只涵蓋有 probe 的 marker。v4 現在就把這點寫進 gate，不等到 12/15 才發現。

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
10. Gayoso A, Mottram A, Karollus A, …, Kohli P, Avsec Ž. AlphaGenome 2 predicts regulatory activity and variant effects across cell states. *bioRxiv* (2026-11-17). doi.org/10.64898/2026.11.11.765857 ；文件：https://alphagenomedocs.com（v5 已核對）
11. DeBias: reducing demographic bias in cfDNA methylation cancer detection. *Genome Biol* (2026-02-25). doi.org/10.1186/s13059-026-04006-0
12. Dong et al. Distinct co-methylation patterns in African and European populations and their genetic associations. *GPB* 23(5), qzaf096 (2025). academic.oup.com/gpb/article/23/5/qzaf096
13. Fox-Fisher I, et al. Remote immune processes revealed by immune-derived circulating cell-free DNA（GSE186888；PMID 34842142）. *eLife* (2021)；doi:10.7554/eLife.70520.
14. Toward the simultaneous detection of multiple diseases with a highly cost-effective cell-free DNA methylome test (MethylScan). *PNAS* (2025). doi.org/10.1073/pnas.2518347123 ；PMC13080018（Results「The MethylScan Method」；Methods「MethylScan Panel Design」「MethylScan Library Construction of Plasma and Tissue Samples」「Profile Generation for the MethylScan Data」「Marker Selection and Predictive Model for Cancer Detection」）；Dataset S3＝pnas.2518347123.sd03.xlsx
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
27. Byrska-Bishop M, et al. High-coverage whole-genome sequencing of the expanded 1000 Genomes Project cohort including 602 trios. *Cell* 185, 3426–3440.e19 (2022). doi.org/10.1016/j.cell.2022.08.004
28. TCGA 腫瘤甲基化參考（450K）：資料經 NCI Genomic Data Commons 取得——Grossman RL, et al. Toward a shared vision for cancer genomic data. *N Engl J Med* 375, 1109–1112 (2016). doi.org/10.1056/NEJMp1607591 ；平台：Bibikova M, et al. High density DNA methylation array with single CpG site resolution. *Genomics* 98, 288–295 (2011). doi.org/10.1016/j.ygeno.2011.07.007 （v5 已核對；個別癌別 TCGA marker 論文視使用的 cohort 再補）
29. gnomAD v4.1 genomes release（chr22 sites VCF，grpmax 定義）。gnomad.broadinstitute.org ；gs://gcp-public-data--gnomad/release/4.1/vcf/genomes/
30. Zhou W, Laird PW, Shen H. Comprehensive characterization, annotation and innovative use of Infinium DNA methylation BeadChip probes. *Nucleic Acids Res* 45, e22 (2017). doi.org/10.1093/nar/gkw967 （450K hg38 manifest、MASK 欄位）
31. UXM_deconv（Loyfer N, Kaplan T）：github.com/nloyfer/UXM_deconv，commit `4a8740ccb4e8316c8f8bd9e68a129439def1b1fd`（2026-11-19；`src/uxm.py` VERSION＝'0.1.0'；無 release tag）。檔案：`src/homog_mem.py`（`DEF_ATLAS`＝`supplemental/Atlas.U25.l4.hg19.tsv`、`deduce_l_from_name`、`wgbstools homog -f --rlen {rlen}`）、`src/deconv.py`。
32. wgbs_tools（Loyfer N, Kaplan T）：github.com/nloyfer/wgbs_tools，commit `6f24bed05ea3d5f0a2121a50e1abee2bf35edf9d`（2026-04-19；pyproject version 0.3.0）。檔案：`src/python/homog.py`（預設門檻公式）、`src/homog/homog.cpp`（`update_m2`：分箱 `[lo, hi)`）。
33. Vaisvila R, et al. Enzymatic methyl sequencing detects DNA methylation at single-base resolution from picograms of DNA. *Genome Res* 31, 1280–1289 (2021). doi.org/10.1101/gr.266551.120 ；PMC8256858（Abstract：TET2／T4-BGT 保護 5mC／5hmC，APOBEC3A 將未修飾 C 轉為 U）。
34. gnomAD help：Group maximum allele frequency（grpmax）。gnomad.broadinstitute.org/help/grpmax（v4 genomes 的 grpmax 排除 ami、asj、fin、rmi，且因群組太小不含 mid）；v4.1.1 Hail Table 註解：gnomad.broadinstitute.org/help/v4-hts。
35. Kang S, et al.（同 ref 16）Methods「Data collection」「Building features (CpG clusters)」：TCGA 450K 腫瘤與 87 個血漿 WGBS 樣本；42,374 個 CpG cluster。程式／清單：github.com/jasminezhoulab/CancerLocator。

# 附錄：Analysis Plan（預先宣告的細節）

## A1. Bisulfite 定序線：互斥變異類別

每個變異只歸入一類，優先序 A > B > C > D（indel 若符合多類，取最高優先）。

| 類別 | 定義 | 與 bisulfite 的關係 | 主分析地位 |
|---|---|---|---|
| A：destroy-mimic | CpG 胞嘧啶的 C>T（正股），或配對鳥嘌呤的 G>A（對股 C>T） | CpG 消失，且 bisulfite 後讀成未甲基化（T） | P1 主分析 |
| B：destroy-other | 其他破壞 CpG 的 SNV（C>A／C>G、G>T／G>C），及破壞 CpG 的 indel | CpG 消失，不模擬未甲基化訊號；改變 fragment 內 CpG 數 | P1 主分析 |
| C：create | 新增 CpG 的變異 | 在「以參考序列定義 CpG」的流程中多不可見 | **僅探索性**（見 A2） |
| D：none | 不改變 CpG 有無 | — | — |

- **CpG 定義：** 主分析以參考序列定義 CpG 位置（與 wgbstools／UXM 一致）；以 read 定義為敏感度分析。
- **Marker 層級旗標：** 同時報告「含任一 A」、「含任一 A 或 B」（二元 P1 用此）、以及各類計數。
- **CpG 層級：** P1-perCpG 以「帶有常見（A12 規則）A 或 B 的 CpG 數／marker 內總 CpG 數」計算。
- **極性：** A 類對 U-fragment／hypo 型標記是偽陽性方向（背景情境）；對 hyper 型標記是漏檢方向（target 情境）。所有 P1 結果依極性分層呈現。
- **頻率篩選（v5）：** 主分析用附錄 A12 規則（gnomAD grpmax AF > 1%、AC ≥ 20、PASS，且見於 1000G 2,504 位無親緣個體）；敏感度：AF > 5%；v4 的「任一族群群組 MAF > 1%」只作對照。

## A1b. MethylScan：捕獲層類別 R（MSRE 辨識位點；v5 修訂）

**測定事實（皆引自 PNAS 2025, doi.org/10.1073/pnas.2518347123；PMC13080018）：**

- **酶與位點：** MSRE＝HpaII（CCGG）與 HhaI（GCGC）。〔Results「The MethylScan Method」：「define target regions … 1) contains at least one recognition site for the MSREs HpaII (CCGG) or HhaI (GCGC)」；Methods「MethylScan Panel Design」。〕Results 的流程段落把 HpaII 誤植為「HpaI」（原文筆誤；同篇其他處皆為 HpaII）。
- **機制：** 接上 adapter 後以 MSRE 切開低甲基化分子；只有未被切的分子兩端仍有 adapter 而能擴增。〔Results「The MethylScan Method」，Fig. 2B 說明：「only undigested cfDNA fragments still have adapters on both ends and can be amplified」。〕
- **panel 設計規則：** 120 bp、≥ 4 CpG、**位置 21–100（中間 80 bp）內至少 1 個選定酶切位點**（該位點在 48 個 WBC WGBS 或 30 個血漿 WGBS 的 ≥ 90% 樣本中 β < 0.2）、24-mer 可映射性 > 0.8。〔Methods「MethylScan Panel Design」。〕
- **讀出端也是轉換法：** cfDNA 樣本用 NEBNext EM-seq；gDNA（組織）樣本用 Epitect bisulfite；組織樣本不做 MSRE 消化。〔Methods「MethylScan Library Construction of Plasma and Tissue Samples」；Results「We applied the MethylScan protocol to 189 pairs of tumor…」：「we omitted the MSRE digestion step」。〕EM-seq 與 bisulfite 的讀法相同（未修飾 C 讀成 T，5mC／5hmC 讀成 C；Vaisvila 2021，ref 33）→ **A／B／C／D 類別對 marker 內 CpG 仍適用**。
- **計數規則：** 「hypermethylated read」＝覆蓋 120-bp 區域 ≥ 30%、其 MSRE 切位點為高甲基化、α ≥ 0.8。〔Methods「Profile Generation for the MethylScan Data」。〕**待確認：** 失去全部辨識位點的 read 如何被計入（PNAS SI Appendix 未取得）；以下 R 指標不依賴這個答案。

**類別 R（capture-layer，與 A／B／C／D 不互斥）：**

- R-destroy：SNV／indel 破壞 marker 內的 CCGG／GCGC 辨識位點 → 該單倍型的該位點不再被切 → **片段多留**（背景未被清除；缺失資料／雜訊，不是 β 位移）。
- R-create：SNV／indel 新增辨識位點 → 未甲基化分子在該位點被切 → **片段流失**。
- **指標（每個 marker；使用 1000G 2,504 位無親緣個體的真實基因型，A12 聯合過濾）：**
  - **R-loss rate＝至少一條單倍型「失去窗口內全部辨識位點」的個體比例**（窗口＝位置 21–100；辨識位點以參考序列 CCGG／GCGC 定義，起點在窗口內者；選定位點清單未公開，以窗口內全部位點代理，敏感度改用整個 120 bp）。**預先宣告為 MethylScan 捕獲層的 P1 指標**（P1 的捕獲層版本；其餘 R 指標皆探索性）。
  - R-partial rate（失去部分但仍有 ≥ 1 個位點）：探索性。
  - **R-gain rate＝至少一條單倍型在 120 bp 內新增辨識位點的個體比例**：探索性。
  - 另報 marker 層級二元旗標（含任一 A12 常見的 R 變異），與背景 (a) 比較（配對辨識位點數、CpG 數、CGI 狀態、突變率因子）。
- **P2 不適用於 R。** R 不假設方向（偽陽性或漏檢）；方向性待上述「計入規則」確認後才討論。
- **與 A／B 的關係：** R 是旗標，不佔用 A／B／C／D 的優先序。同一變異可同時是 R 與 A（例如 CCGG 的 CpG C>T）；marker 內的 CpG 一律照 A／B 分類，MethylScan 的 P1-perCpG 另報「A／B」與「A／B 或 R」兩版。
- 座標：Dataset S3 為 1-based 閉區間（end − start＝119 → 120 bp），liftover 到 hg38 前先轉 BED（0-based 半開）。

## A2. C 類的處理

- C 類不列入主要終點 P1／P2。
- **理由一：** 主流程以參考序列定義 CpG，新增的 CpG 不會被當作 CpG 讀取，因此 C 類在主分析下看不到。
- **理由二：** 對 hyper 型 panel，若改用 read-defined CpG，新增的 CpG 可能被計入並呈現甲基化，形成偽陽性方向，因此值得保留探索。
- 探索性報告：C 類的 marker 比例、CpG 比例與 MAF 分布，read-defined CpG 版本。

## A3. 富集法線（cfMeDIP）

- A 類（destroy-mimic）**不適用**：cfMeDIP 不經 bisulfite 轉換，C/T 變異不會被讀成「未甲基化」。
- 暴露量 = **CpG 密度變化**：marker 內由破壞 CpG 變異與新增 CpG 變異造成的 CpG 數變化（以等位頻率加權），除以參考序列的 CpG 數。
- P1-perCpG（富集法版本）：受常見（A12 規則）破壞／新增 CpG 變異影響的 CpG 比例。
- 不做 P2：富集訊號沒有 β 位移。
- CpG 密度變化與 pulldown 效率的定量關係沒有校正曲線；結果解讀為「暴露程度」，不換算成訊號位移。

## A4. Array 線

- **Array 專用類別**（與 bisulfite A／B／C 分開）：
  1. probe 目標 CpG 位點的 C/T（或對股 G/A）：基因型驅動的 β 讀值，C/C 接近 100%、T/T 接近 0%、雜合接近 50%（Chen 2013；Daca-Roszak 2015）。
  2. 破壞 probe 目標 CpG 的其他 SNV／indel。
  3. probe 結合序列（probe body）或延伸位點內的 SNP：影響雜交效率。
- **指標：** 依基因型頻率估計讀值偏向；是否計算 array 版 P2 於可行性週評估。
- Array 衍生的 germline 目錄（GoDMC、Grant）本身也可能受這些 SNP 影響，第二層解讀時註明。

## A5. Bisulfite 線：真實基因型 fragment-level 模擬與 P2

**模擬：**

- 從 1000G 高覆蓋定相基因型取每位個體在 marker 區域的兩條單倍型，保留 LD；依 1000G superpopulation 分層。
- **gnomAD∩1000G 聯合可測過濾：** 只納入兩邊都有基因型的位點；報告每個 panel 與各族群群組的重疊率（gnomAD 常見位點〔A12 規則〕中也在 1000G 出現者的比例）。AMR 混血與 AFR 的低頻位點最可能缺。只在 gnomAD 出現、不在 1000G 的位點，不納入主模擬；這些位點可另作敏感度分析，沿用 v3 的備援做法（以 gnomAD MAF 與 HWE 補抽）。
- 對每條單倍型，以 REF 序列為底，在變異位置換成該單倍型的等位基因，模擬 bisulfite reads：未甲基化 CpG 轉為 T，甲基化 CpG 保持 C。
- 套用 UXM 的 fragment 規則（**預先宣告，見 A13**）：片段 ≥ 4 個 CpG（裁切到 marker 內再計數）；因 CpG 破壞而不合格的 fragment 不計入。U／M 門檻採 UXM／wgbstools **文件預設**（U ＜ 0.251 即 ≤ 25% 甲基化、M ≥ 75%）；敏感度＝k ± 1。
- 依 UXM 定義把 fragment 分為 U／M／X，計算 marker 的 U 比例。
- **兩種情境（都報告）：** (i) 背景情境：真實甲基化狀態取背景（血液／WBC）的 Loyfer atlas 值，看 germline 是否把健康個體推向 target；(ii) target 情境：取目標組織值（UXM＝Loyfer atlas 目標細胞型態；癌症 panel 以 TCGA 450K 為腫瘤參考，限有 probe 的 marker），看真實訊號是否被拉離 target。**主要 P2 取極性的不利方向：U／hypo → (i)；hyper → (ii)。**

**P2 主要指標（不依賴門檻，只限 bisulfite 型 panel）：**

- 位移 = 個體模擬值 − 全 REF 基準值；動態範圍 = |target 基準值 − 背景基準值|。
- 報告「位移 ≥ 20% 動態範圍」的個體比例（敏感度 10%、30%），依 superpopulation 與極性分層。
- 動態範圍很小的 marker（背景與 target 基準幾乎相同）單獨標示，避免比例爆炸。
- **次要：z-score。** z = 位移／SD_healthy，SD_healthy 取健康背景（Loyfer 血液樣本；array panel 用大型全血世代）在該 marker 的個體間 SD；報告 |z| ≥ 2 的個體比例。理由：「20% 動態範圍」對應 100% 來源純度，與血漿低腫瘤分率不可比；z 直接對應健康背景的雜訊。
- **probe 覆蓋子集：** TCGA 450K 參考的 P2 只對有 probe 的 marker 定義；背景配對納入 probe 有無，結論只推論到該子集。

**次要（門檻版本）：**

- 門檻優先取原 panel 發表的 cut-off；沒有公開 cut-off 時，以健康參考族群分位數（例如 95%）作代理。
- **循環性警告：** 健康族群的分位數本身已含 germline 變異，因此此版本會**低估**干擾。僅作敏感度分析，並註明偏誤方向。

## A6. 座標整理（依分析層分流）

- **Layer 1（直接技術性；G1a）：** 全程在 hg38（gnomAD、1000G 原生座標）。hg19 的 panel（MethylScan、CancerLocator）以標準 liftOver 轉 hg38。UXM／wgbstools 座標為 1-based 閉區間（start＝第一個 CpG 的 C），轉 BED 時 start − 1。
- **Layer 2：** 優先把 marker lift 到目錄的原生座標，而不是 lift 目錄。GoDMC／Grant／CoRSIV 用其原生座標；HPRC2／PanCGI 與所有 SV 相關分析在 CHM13。
- **CHM13 與 hg38 雙軌（G1b）：** 僅對 SV／多型 CGI 相關結果，在兩套座標各做一次並比較；CHM13 轉換失敗只影響該 marker 在 Aim 3／SV 分析的納入，不影響 Layer 1。
- **Liftover loss 視為偏差：** 依 panel、測定線、CpG density、repeat／segmental duplication 分層報告轉換失敗率；比較失敗與成功 marker 的 germline 重疊傾向，判斷損失是否系統性影響結論。

## A7. Aim 1 第二層：間接生物性干擾（mQTL／ASM 重疊）

- **兩種脈絡：**
  - **背景脈絡（血液／WBC）：** 偽陽性風險主要來自健康血液背景的變異。使用 Rosenski 的血球細胞型態（待確認清單）、GoDMC、Grant。
  - **目標組織脈絡：** 依 marker 的目標組織，選 Rosenski 對應細胞型態。
- **可測集合：** array 衍生目錄（GoDMC、Grant）的主要分析限於 array 可測區域（probe 位於 marker 內或鄰近）；Rosenski 依其資料類型定義可測集合。「未命中」只解讀為「未被已知目錄標記」。
- **重疊規則：** 同時報告 ≥1 bp region overlap 與 CpG-level overlap（marker 內至少一個 CpG 為 catalog 位點）。MeDIP 等 region-level marker 以 CpG-level 為主要解讀。
- **效應量比較：** 取 mQTL 每 allele 的 Δβ，與 marker 的腫瘤–正常 Δβ（TCGA 450K）相比。兩者單位與來源不同，只作相對量級的描述，不做直接統計比較。
- **MAF 篩選：** 同樣依 A12 規則（AF > 1%）與敏感度（AF > 5%）報告。
- **呈現：** 依測定線與極性分層。

## A8. Matched background、統計與 bootstrap

- **兩套背景：**
  - **(a)** 配對 CpG 數／density、genomic context（CGI／shore／open sea、repeat）、長度、cell-type specificity（Loyfer atlas 的組織特異度），**以及 array（probe）覆蓋、gnomAD callability（該區域的覆蓋度）、mappability**。區域型 panel 另配對 marker 長度與 CpG 數。
  - **(a) 的突變率因子（v5 新增）：** (i) 血液 β 與精子 β（germline 甲基化決定 CpG 轉換率；精子 β 代表 germline 狀態）；(ii) trinucleotide／CpG 脈絡組成（例如 ACG／TCG 比例）；(iii) gnomAD 依脈絡＋甲基化分層的預期變異率（Karczewski 2020 Supp. Data 10：每個 trinucleotide 替換的 μ，CpG 轉換依甲基化 low／medium／high 三級），以 marker 內逐位點 μ 加總（per bp 與 per CpG 兩版）。**理由：** A 類是 CpG 轉換，其頻率取決於 germline 甲基化與局部序列；不控制時，P1-perCpG 的差異可能只反映突變率。β 取不到時以 CGI 代理（CGI＝low、非 CGI＝high）並標示。配對後報告標準化差（|SMD| < 0.1 目標，> 0.25 視為失衡並以共變量校正）。
  - **(b)** 在 (a) 之上再配對血液 β 變異度。變異度優先取自大型全血 array 世代資料（例如 Grant 2026 所用資料／VMP 變異度）並限於 array 可測區域；Loyfer 與 GSE186888 因樣本數少、噪音大，僅作補充。
- **為何兩套都要：** 人際 β 變異度本身有一部分是 germline 驅動的，(b) 可能把要找的訊號一起配對掉。(a) 與 (b) 的差距本身就是結果；兩者都報告。
- **主要檢定：** P1（二元／每 CpG）、P2 對照背景 (a)，雙尾；(b) 為次要。每套背景抽樣 ≥ 1,000 次，empirical p 的下限約 1/1,001；報告雙尾 p、enrichment ratio 與 95% CI。
- **多重比較：** 各主要終點內，跨 panel 做 BH 校正，限於同一測定線、同一極性層內；跨測定線不合併。
- **Marker 相依性：** 以 locus／LD block 做 block bootstrap 估計 CI。
- **飽和檢查：** 若某區域型 panel 與其背景的二元 P1 同時 > 90%（建議值，12/15 前定案），該 panel 的二元結果標為「無資訊量」，只報告 P1-perCpG。
- **探索性分析：** 其餘組合（Layer 2 的各目錄、座標系、overlap 定義、MAF 門檻、門檻版本、C 類等）一律標示為探索性，不做主要結論。
- **Detection bias：** germline 目錄只會呼叫出有變異且可測的位點。結果解讀為「被已知目錄標記的比例」。

## A9. Aim 2：ancestry 描述與 GSE186888（支持性）

- **等位頻率：** confounded markers 相關變異在 gnomAD 全部主要族群群組（AFR、AMR、EAS、NFE、SAS 等）的頻率；報告兩兩最大 |ΔAF| 與 EUR–AFR |ΔAF|（HPRC2／1000G 作對照）；標示不在 gnomAD∩1000G 的位點。
- **GSE186888：**
  - 只用 46 個 processed beta.gz，結果定位為描述性。
  - **組成校正：** 以 Loyfer／UXM 反卷積，**由 cfDNA 自身**估計其血液細胞組成（特別是嗜中性球比例），不以配對 WBC 的組成代替，因為 cfDNA 與 WBC 的來源比例不同。n=23，校正變數要少。
  - **反卷積循環風險與敏感度：** UXM／Loyfer 反卷積用的 marker 本身可能是被干擾的對象。(i) 排除 confounded UXM 標記後再反卷積；(ii) 另用一個不依賴 UXM 標記集的反卷積方法作對照（方法待選）。風險有限，因為 UXM 標記有數百到數千個。
  - **檢定：** 樣本層級 label permutation（23 位捐贈者，C(23,6) = 100,947 種 6 人 AFR 指派），保留同一捐贈者的 WBC 與 cfDNA 配對；不做 marker 層級的檢定。
  - **預先定義「支持」：** 組成校正後，confounded 與 matched markers 的 |Δβ(EUR−AFR)| 差異，permutation 雙尾 p < 0.05，且方向與 ΔAF 的預期一致。否則記為「未支持／無法判定」。
  - **檢定力：** 以 permutation 模擬報告最小可偵測效應，使「未支持」可被正確解讀。
  - **Ancestry 定義：** GEO 的 race 為自報 white／black，不等於遺傳 ancestry。

## A10. Aim 3（gated）：序列模型 SV 基準

- **Gate（可行性週）：** 見 gates 表（G3–G5）。
- **真值：** (a) HPRC2 中與 SV／indel 相關的 mQTL leads 或 SV-DMR（若取得）；(b) PanCGI 的 CGI-positive vs CGI-negative 同源 allele 對。
- **Haplotype 配對的額外差異：** 不同單倍型之間除了目標 SV 外還有其他差異，會干擾歸因。對每個事件計算模型視窗（Wreath 2 kb、Melody 10 kb）內的其他差異變異數，分為 0、1–5、> 5 三層。**主分析只用「乾淨」配對（0 或 ≤ 1 個其他差異）**，全部配對為敏感度分析。
- **模型與 baseline：** Wreath、Melody（AG2 選配，只做對照）。簡單 baseline：CpG density 變化、CpG o/e、GC 變化、距斷點距離。**預先選定：** 以 locus 隨機切出約 20% 作 dev 子集，在 dev 上選出最佳簡單 baseline，之後固定，在其餘 80% 上評估，避免在測試集上挑 baseline。
- **成功標準（單一）：** 方向 AUROC 相對最佳簡單 baseline 的 ΔAUROC，locus-level bootstrap 95% CI 下界 ≥ 0.05。
- **分層：** 依 SV 衍生 vs small-variant 衍生、SV 類型、長度、repeat 類別；各層事件數不足 G4 的門檻者只作描述。
- **訓練資料洩漏：** 查 Wreath／Melody 的訓練樣本是否包含 HPRC2／PanCGI 樣本或同一捐贈者（例如 HG002），以及訓練用的 CpG 是否與真值重疊；若有，做排除敏感度分析。

## A11. 產出

- Marker-level annotation 表：測定線、極性、干擾類別旗標（bisulfite A／B／C／D；富集法 CpG 密度變化；array 專用類別）、MAF、gnomAD∩1000G 可測旗標、P1-perCpG、P2 位移比例（bisulfite 型）、間接 germline 旗標（背景脈絡／目標脈絡）、ΔAF（各族群群組）、SV／CGI 重疊、模型 SV 風險分數；附可重跑於新 panel 的流程。

## A12. 頻率規則（v5）

- **gnomAD v4.1 genomes：** 對每個變異，在 grpmax 群組（afr、amr、eas、nfe、sas；排除 ami、asj、fin、mid、remaining，與 gnomAD grpmax 定義一致）中，只考慮 AC ≥ 20 的群組，取最大 AF；AF > 1% 且 FILTER = PASS 才算「常見」。理由：小群組（例如 ami、mid）會因抽樣誤差超過 1%。
- **1000G 30×：** 頻率只用 2,504 位無親緣個體（VCF 的 `AC_<superpop>_unrel`／`AN_<superpop>_unrel` 加總；不用含 trio 子代的 3,202 人）。
- **聯合過濾：** 主分析只納入「gnomAD 規則通過，且在 1000G（無親緣）AC > 0」的位點；報告 gnomAD 常見位點在 1000G 的出現率，依族群群組分層。
- **敏感度：** AF > 5%；AC ≥ 10；v4 規則（任一群組 AF > 1%，不限 AC／FILTER）只作對照，報告兩規則的差異位點數。

## A13. UXM 片段分類：預先宣告（v5 修訂，凍結）

- **主分析＝UXM／wgbstools 文件預設，不依效應量挑選：**
  - 每個片段只計裁切到 marker 內、**至少 k＝4 個 CpG** 者。〔UXM_deconv `src/homog_mem.py`：`DEF_ATLAS`＝`Atlas.U25.l4.hg19.tsv`；`deduce_l_from_name` 由檔名 `l4` 推得 rlen＝4；`wrap_cpp_tool` 以 `wgbstools homog -f --rlen {rlen}` 呼叫，**不傳 `--thresholds`**。commit `4a8740c`。論文：Loyfer 2023 Methods「UXM fragment-level deconvolution algorithm」：「Here we used k = 4 and thresholds of less than or equal to 25% methylated CpGs for U reads, and more than or equal to 75% methylated CpGs for M reads」。〕
  - 分類：甲基化 CpG 比例 m；**U：m ＜ 0.251（k＝4 時即 ≤ 25%）；M：m ≥ 0.75；X：其間**。〔wgbs_tools `src/python/homog.py`（第 102–103 行）：`th1 = round(1-(l-1)/l,3)+0.001`、`th2 = round((l-1)/l,3)`；`src/homog/homog.cpp` `update_m2`（第 169–175 行）：分箱 `[lo, hi)`，片段 CpG 數 < `min_cpgs` 者捨棄。commit `6f24bed`。〕
  - 未使用 `--inclusive`，故片段先裁切到 marker 內再計 CpG（與上面「裁切到 marker 內再計數」一致）。
- **敏感度＝k ± 1：** k＝3（U ＜ 0.334、M ≥ 0.667）與 k＝5（U ＜ 0.201、M ≥ 0.8）；兩者的門檻都由上述 wgbstools 預設公式重算（每種 k 仍是「至多 1 個不一致 CpG」的規則），不另挑數值。三種 k 的結果並列報告，主要結論只依 k＝4。
- **不採用 15%／85%：** 它是 Loyfer 2023 Methods「A catalogue of unmethylated loci and putative enhancers for each cell type」為「未甲基化區域目錄」所用（`wgbstools homog --threshold .15,.85`），不是反卷積門檻；v5 初稿誤把它當敏感度，已更正。
- **預先宣告時序：** 此選擇於 2026-12-08 寫下，**早於任何主分析輸出**。可行性週的 chr22 垂直切片（`scripts/10_slice_chr22_uxm.py`）只計算 P1（變異分類與背景比較），不含 U／M 片段分類，因此沒有以輸出結果影響此選擇。
- 版本紀錄：UXM_deconv `4a8740ccb4e8316c8f8bd9e68a129439def1b1fd`；wgbs_tools `6f24bed05ea3d5f0a2121a50e1abee2bf35edf9d`（皆為 2026-12-08 查驗之 main HEAD；`data/uxm/` 中的 `Atlas.U25.l4.hg38.tsv` 與 `Markers.U250.hg38.tsv` 與該 commit 逐位元相同）。若之後改用其他 commit，記入 `deviations.md`。
- **待確認：** UXM 論文 Supplementary Table 4 對 1,232／1,246 個 marker 的落差（repo 為 900／9,520）。

## A14. CancerLocator：測定線歸屬（v5 修訂）

- **歸線依據＝應用測定（cfDNA 的量測方式）：** CancerLocator 的測試資料是血漿 cfDNA 的 WGBS（公開資料 Chan et al.、Sun et al. 與作者自產 9 個樣本；研究使用其中 87 個血漿樣本），特徵＝cluster 平均甲基化。〔Kang 2017, Genome Biol, Methods「Data collection」「Cell-free DNA isolation and whole-genome bisulfite sequencing」。〕→ **歸 bisulfite 線**，主要結果（P1-perCpG：A／B）只計一次。
- **推導測定＝TCGA 450K array：** cluster 邊界由 450K probe 定義（各 probe 上下游 100 bp flank 重疊者合併；每 cluster ≥ 3 個 probe；共 42,374 個）。〔同上，「Building features (CpG clusters)」。〕這只作註記與**敏感度分析**：把 array 線指標（Chen 2013 多型 CpG、probe 結合位點 SNP）限於 cluster 內的 probe CpG 另行報告，**不併入主要結果、不與 bisulfite 版相加或重複計數**。
- P2：腫瘤參考＝TCGA 450K（限 probe 覆蓋子集；cluster 本來即由 probe 定義，覆蓋率 100%）；P2 本身是 bisulfite 型，不屬於推導側的 array 指標。
- **待確認：** cluster 平均 β 在 WGBS 側是否涵蓋 cluster 內全部 CpG，或只用 probe 位置的 CpG（論文寫「all CpG sites located within this region have the same average methylation level」，可讀為全部 CpG）；影響 P1-perCpG 的分母。

