# Build v5 from v4 by line-anchored replacements (each anchor is asserted).
import sys
src = "proposals/2026-12-07_methylation_germline_confounding_proposal_v4.md"
dst = "proposals/2026-12-08_methylation_germline_confounding_proposal_v5.md"
L = open(src, encoding="utf-8").read().split("\n")
R = {}  # 1-based line -> list of replacement lines ([] deletes)
def rep(n, prefix, new):
    assert L[n-1].startswith(prefix), (n, L[n-1][:40])
    R[n] = new if isinstance(new, list) else new.split("\n")

rep(2, 'title: "研究計畫書（Proposal）v4', 'title: "研究計畫書（Proposal）v5：Germline 變異對公開 cfDNA 標記的干擾"')
rep(3, 'author:', 'author: "sc-research 專案（O18 + O33 合併題目，v5 草稿，2026-12-08）"')
# changelog replaces "# Changes from v3" block (lines 10-18)
rep(10, "# Changes from v3", """# Changes from v4（v4 → v5，2026-12-08）

1. **P2 改為「依極性的不利方向」位移（主要終點）。** U／hypo 標記：背景情境被推向 target（偽陽性方向）；hyper 標記：target 情境的訊號被往下拉（漏檢方向）。兩種情境**一律都報告**；v4 的「背景情境、往 target 方向」只對 U／hypo 有意義，對 hyper 會因設計而接近 0。
2. **背景 (a) 控制突變率（mutability）。** 新增配對因子／共變量：血液 β 與精子 β（germline 甲基化狀態）、trinucleotide／CpG 脈絡組成、gnomAD 依脈絡與甲基化分層的預期變異率（Karczewski 2020 Supp. Data 10）。理由：A 類是 CpG 轉換，頻率本身受 germline 甲基化與局部序列影響；不控制時，P1-perCpG 的差異可能只是突變率差異。
3. **頻率規則改寫（附錄 A12）。** gnomAD v4.1 genomes：grpmax 群組（排除 ami、asj、fin、mid、remaining）、該群組 AC ≥ 20、AF > 1%、FILTER = PASS；1000G 頻率只用 2,504 位無親緣個體（`AC_*_unrel`／`AN_*_unrel`）。保留 gnomAD∩1000G 聯合過濾。
4. **P2／G2 的 probe 覆蓋子集。** probe（450K）覆蓋的 marker 偏向 promoter／CGI，不是隨機子集：P2 背景以「probe 有無」為配對因子，並明寫 TCGA 參考的 P2 只推論到 probe 覆蓋子集。新增**次要指標**：相對健康背景 SD 的 z-score（與「20% 動態範圍」並列；後者是 100% 來源純度，不等於血漿低腫瘤分率）。
5. **G1 拆成 G1a／G1b。** G1a＝liftover 到 hg38（決定 Layer 1）；G1b＝liftover 到 CHM13（只影響 Aim 3 與 SV 相關分析）。G1b 失敗不降級 panel 的 Layer 1。
6. **cfMethDB 不是 panel。** 它是多測定法、多疾病的策展集合：**不進主分析**；探索性分析依每筆紀錄的測定法拆分。**G0 期限 12/12**：屆時 CancerLocator 或 MethylScan 仍未解決的平台問題 → 該 panel 改列探索性。
7. **併入可行性週 Day 1 發現：**
   - MethylScan＝MSRE（HpaII CCGG、HhaI GCGC）＋EM-seq＋hybrid capture：新增 **MSRE 酶切位點 SNP 類別**（破壞酶切位點 → 背景未被清除 → hyper marker 的**偽陽性方向**）。座標（Dataset S3，15,155 個 hg19 120-bp 區域）已取得。
   - UXM：片段 ≥ 4 CpG；**主分析 U ≤ 25%／M ≥ 75%**（UXM 反卷積實際使用的門檻），**15%／85%**（建 atlas 時用）為敏感度分析。
   - CancerLocator **跨兩種測定**：參考側＝TCGA 450K array，測試側＝血漿 WGBS；兩側干擾機制分別處理。
   - UXM 標記數落差：repo `Atlas.U25.l4` 為 900 個、`Markers.U250` 為 9,520 個（hg38），論文寫 1,232／1,246 個；主分析用 repo 版本並在附錄說明落差（待對 Supplementary Table 4）。
8. **其他：** 移除 pandoc `{=openxml}` 分頁區塊（GitHub 上顯示為原始文字）；參考文獻 10（AlphaGenome 2）、27（1000G 30×）、28（TCGA）已核對並補齊；新增 `deviations.md` 規則：可行性週的 pilot 命中率只能用來調 gate，不能改終點門檻；prereg git tag 於 12/15 go/no-go 後建立。

（v3 → v4 的變更見 v4 文件。）""")
for n in range(11, 19): R[n] = []
rep(39, "預先宣告的主要終點", "預先宣告的主要終點為 P1（各測定線版本）與 P2（只限 bisulfite 型 panel，**依極性的不利方向**，兩種情境都報告）。主張限定為「marker 被干擾的比例與可預測性」，**不推論 MCED 的偽陽性率**。")
rep(68, "- CancerLocator、MethylScan 的平台", """- **可行性週 Day 1 已查實平台：** MethylScan＝MSRE（HpaII／HhaI）＋EM-seq＋capture → bisulfite 類（EM-seq 讀法與 bisulfite 相同，A 類適用）**加上 MSRE 位點類別**（附錄 A1b）；CancerLocator＝參考側 array（TCGA 450K）＋測試側 WGBS → 兩側機制分開處理；cfMethDB 為多測定法策展集合，不列為 panel（見 Panel 前置表）。""")
rep(76, "- **P2 已部分處理極性", """- **P2 依極性取「不利方向」（v5）：** U／hypo 標記看背景情境往 target 的位移（偽陽性方向）；hyper 標記看 target 情境被往下拉的位移（漏檢方向）。v4 的單一「背景情境、往 target 方向」對 hyper 會因設計接近 0，因此改寫；兩種情境一律都報告。P1 與所有主圖仍依極性分層。""")
rep(80, "本表是其餘分析的前置", """本表是其餘分析的前置（G0）。機器可讀版：`resources/panel_table.tsv`（可行性週 Day 1 填入，TBD 允許）。

| Panel | 測定法（已查實） | 極性 | 單位／長度 | 座標 | Layer 1 指標 | P2 |
|---|---|---|---|---|---|---|
| UXM_deconv（U250） | fragment-level bisulfite／EM-seq；片段 ≥ 4 CpG | U | 9,520 markers（hg38）；median 7 CpG、259 bp | hg19／hg38 | 二元 P1 | 可：target＝Loyfer atlas 目標細胞型態（不用 TCGA；450K 覆蓋僅 1.1%） |
| cfMeDIP pan-cancer | 富集法 | hyper（pan-cancer 集合）；癌別專一集合含 hypo | 14,202 個 300-bp bin | hg38 | P1-perCpG（CpG 密度版） | 否 |
| MethylScan（PNAS Dataset S3） | MSRE＋EM-seq＋capture；分子計數 | hyper | 15,155 個 120-bp 區域（≥ 4 CpG） | hg19 | P1-perCpG＋MSRE 位點類別 | 否（計數型） |
| CancerLocator | 參考＝TCGA 450K array；測試＝血漿 WGBS | mixed | 42,374 clusters；median 439 bp | hg19 | P1-perCpG（兩側分開） | 可：TCGA 450K（限 probe 覆蓋子集，本來即 100%） |
| cfMethDB | WGBS／RRBS／padlock 混合；多疾病 | mixed | 1,048,770 DMC（單 CpG） | hg38 | **不進主分析**；探索性依紀錄測定法拆分 | 否 |

- UXM 標記數：repo 為 9,520（U250）／900（U25 atlas），論文 1,232／1,246；主分析用 repo 版本，落差列為已知差異。
- 腫瘤參考：TCGA 450K 只涵蓋有 probe 的 marker；P2 以 probe 有無為配對因子，結論只推論到 probe 覆蓋子集。""")
for n in range(81, 92): R[n] = []
rep(113, "  - **P1-binary", "  - **P1-binary（短標記，如 UXM）：** 帶有至少一個該測定線「干擾類別」**常見**變異（附錄 A12 頻率規則：gnomAD grpmax AF > 1%、AC ≥ 20、PASS，且見於 1000G 2,504 位無親緣個體）的 marker 比例，對照背景 (a)；依極性分層。")
rep(114, "  - **P1-perCpG", "  - **P1-perCpG（區域型 panel，主要指標）：** 每個 marker 中「受影響 CpG 比例」=（帶有常見干擾類別變異的 CpG 數，A12 規則）／（marker 內總 CpG 數）；以 marker 分布與 panel 平均對照背景 (a)（含突變率控制）；依極性分層。二元 P1 不作為區域型 panel 的主要指標。")
rep(117, "  - **P2（只限 bisulfite", """  - **P2（只限 bisulfite 型 panel；v5 改寫）：** 每個 marker 中，模擬個體（1000G 真實基因型）在**該極性的不利方向**位移 ≥ 20% 動態範圍的比例：U／hypo 標記＝背景情境往 target（偽陽性）；hyper 標記＝target 情境被往下拉（漏檢）。兩種情境都報告；對照背景 (a)；依極性與 superpopulation 分層。敏感度：10%、30%。
  - **P2 次要指標：** 位移相對健康背景 SD 的 z-score（|Δ|／SD_healthy）。「20% 動態範圍」是 100% 來源純度下的尺度，不等於血漿低腫瘤分率，因此兩者並列。""")
rep(121, "    - Array 線的基因型", """    - Array 線的基因型驅動 β 讀值位移是否納入 P2，可行性週評估後定案。
    - **probe 覆蓋子集：** 以 TCGA 450K 當 target 的 P2 只涵蓋有 probe 的 marker（偏向 promoter／CGI）；背景配對納入 probe 有無，且明寫結論只推論到該子集。""")
rep(136, "| cfMethDB", "| cfMethDB（**不是 panel**：WGBS／RRBS／padlock 混合、多疾病） | 策展 DMC／biomarker | cfmethdb.hzau.edu.cn | 不進主分析；探索性依紀錄測定法拆分 |")
rep(137, "| gnomAD", L[136] + "（v5：v4.1 genomes，grpmax 群組、AC ≥ 20、PASS；附錄 A12）" if not L[136].endswith("|") else L[136][:-1] + "；v5：v4.1 genomes，grpmax、AC ≥ 20、PASS（A12） |")
rep(165, "2. **座標分流。**", "2. **座標分流。** Layer 1 全程在 hg38（gnomAD／1000G 原生座標；**G1a**）；Layer 2 優先把 marker lift 到目錄的原生座標；SV／多型 CGI 相關分析在 CHM13（**G1b**，只影響 Aim 3 與 SV 部分），必要時雙軌。Liftover loss 視為偏差，分層報告（附錄 A6）。")
rep(173, "5. **Matched background", "5. **Matched background 與統計。** 兩套背景：(a) 配對 CpG 數／density、genomic context、長度、cell-type specificity、array（probe）覆蓋、gnomAD callability、mappability，**以及突變率因子：血液 β、精子 β、trinucleotide／CpG 脈絡組成、gnomAD 依脈絡與甲基化分層的預期變異率**；(b) 在 (a) 之上再配對血液 β 變異度。雙尾；≥ 1,000 次背景抽樣；locus／LD block bootstrap；跨 panel BH 校正限於同一測定線內的主要終點。區域型 panel 的背景也配對長度與 CpG 數，並以 P1-perCpG 避免二元飽和。")
rep(182, "- **Fig 3：**", "- **Fig 3：** P2（只限 bisulfite 型 panel）：**不利方向**位移 ≥ 20% 動態範圍的個體比例（U／hypo＝背景情境；hyper＝target 情境），另一情境並列；次要 z-score 面板；依極性、superpopulation 與 MAF 分層；附 UXM fragment 模擬實例與門檻版本（25/75 主、15/85 敏感度）。")
rep(207, "- **腫瘤參考缺失", "- **腫瘤參考缺失與 array 可測性：** P2 只限 bisulfite 型 panel；TCGA 450K 只涵蓋有 probe 的 marker（偏 promoter／CGI）→ probe 有無列為配對因子、結論限該子集；另報 z-score 次要指標。**突變率混雜：** 背景 (a) 納入 β、脈絡與預期變異率。")
rep(233, "- **12/15：**", "- **12/15：** 依下表做 go/no-go，並把定案數值寫回本文件。**表中數值為建議預設，可在 12/15 前調整，但須在看到主分析結果之前定案。** 可行性週 pilot 命中率**只用來調 gate，不改終點門檻**；定案後打 git tag（例如 `prereg-2026-12-15`），之後的任何改動記在 `deviations.md`。")
rep(241, "| G0", "| G0 | Panel 前置表 | 每套 panel 的測定線、極性、P1 形式已定案；**期限 12/12** | 12/12 仍未解決平台／座標的 panel（CancerLocator、MethylScan）→ 改列探索性；cfMethDB 一律不進主分析 |")
rep(242, "| G1 |", """| G1a | liftover 到 hg38（決定 Layer 1） | 各 panel 轉換成功率 ≥ 90% | 不自動停止；分層分析失敗者的偏差；< 70% 則該 panel 的 Layer 1 只作探索性 |
| G1b | liftover 到 CHM13（只影響 Aim 3／SV 分析） | 各 panel 轉換成功率 ≥ 90% | 只影響該 panel 在 Aim 3／SV 分析的納入；**不降級 Layer 1** |""")
rep(243, "| **G2", "| **G2** | Layer 1 與 P2 可行性 | gnomAD／1000G 聯合區域擷取跑通（A12 頻率規則），並報告重疊率；**P2 的條件：UXM 加至少一個有可用腫瘤參考的 bisulfite（或有 β 值的 array）panel**；P2 背景含 probe 有無配對 | 若只有 UXM 可算 P2：P2 降為 UXM 的描述性結果；其餘 panel 只報告 P1（區域型用每 CpG 版本） |")
rep(263, "10. AlphaGenome 2", "10. Gayoso A, Mottram A, Karollus A, …, Kohli P, Avsec Ž. AlphaGenome 2 predicts regulatory activity and variant effects across cell states. *bioRxiv* (2026-11-17). doi.org/10.64898/2026.11.11.765857 ；文件：https://alphagenomedocs.com（v5 已核對）")
rep(280, "27. Byrska-Bishop", "27. Byrska-Bishop M, et al. High-coverage whole-genome sequencing of the expanded 1000 Genomes Project cohort including 602 trios. *Cell* 185, 3426–3440.e19 (2022). doi.org/10.1016/j.cell.2022.08.004")
rep(281, "28.", """28. TCGA 腫瘤甲基化參考（450K）：資料經 NCI Genomic Data Commons 取得——Grossman RL, et al. Toward a shared vision for cancer genomic data. *N Engl J Med* 375, 1109–1112 (2016). doi.org/10.1056/NEJMp1607591 ；平台：Bibikova M, et al. High density DNA methylation array with single CpG site resolution. *Genomics* 98, 288–295 (2011). doi.org/10.1016/j.ygeno.2011.07.007 （v5 已核對；個別癌別 TCGA marker 論文視使用的 cohort 再補）
29. gnomAD v4.1 genomes release（chr22 sites VCF，grpmax 定義）。gnomad.broadinstitute.org ；gs://gcp-public-data--gnomad/release/4.1/vcf/genomes/
30. Zhou W, Laird PW, Shen H. Comprehensive characterization, annotation and innovative use of Infinium DNA methylation BeadChip probes. *Nucleic Acids Res* 45, e22 (2017). doi.org/10.1093/nar/gkw967 （450K hg38 manifest、MASK 欄位）""")
for n in (282, 283, 284, 285, 286): R[n] = []
rep(305, "- **MAF 篩選", """- **頻率篩選（v5）：** 主分析用附錄 A12 規則（gnomAD grpmax AF > 1%、AC ≥ 20、PASS，且見於 1000G 2,504 位無親緣個體）；敏感度：AF > 5%；v4 的「任一族群群組 MAF > 1%」只作對照。

## A1b. MethylScan：MSRE 酶切位點類別（v5 新增）

- MethylScan 以甲基化敏感限制酶（HpaII：CCGG；HhaI：GCGC）切除未甲基化背景 DNA，再做 EM-seq 與 capture。
- **類別 R（restriction-site）：** 破壞 marker 內任一 CCGG／GCGC 辨識位點的 SNV／indel（不論是否同時屬 A／B）。後果：該位點不再被切，未甲基化背景分子留下來 → 對 hyper marker 是**偽陽性方向**。新增辨識位點的變異（R-create）列為探索性。
- R 與 A／B 不互斥：同時報告 R 旗標與 A／B／C／D 類別；MethylScan 的 P1-perCpG 另報「R 或 A／B」版本。""")
rep(338, "- 套用 UXM", "- 套用 UXM 的 fragment 規則：片段 ≥ 4 個 CpG（裁切到 marker 內再計數）；因 CpG 破壞而不合格的 fragment 不計入。U／M 門檻：**主分析 U ≤ 25%、M ≥ 75%**（UXM 反卷積實際使用）；**敏感度 15%／85%**（建 atlas 時使用）。")
rep(340, "- **兩種情境", "- **兩種情境（都報告）：** (i) 背景情境：真實甲基化狀態取背景（血液／WBC）的 Loyfer atlas 值，看 germline 是否把健康個體推向 target；(ii) target 情境：取目標組織值（UXM＝Loyfer atlas 目標細胞型態；癌症 panel 以 TCGA 450K 為腫瘤參考，限有 probe 的 marker），看真實訊號是否被拉離 target。**主要 P2 取極性的不利方向：U／hypo → (i)；hyper → (ii)。**")
rep(346, "- 動態範圍很小", """- 動態範圍很小的 marker（背景與 target 基準幾乎相同）單獨標示，避免比例爆炸。
- **次要：z-score。** z = 位移／SD_healthy，SD_healthy 取健康背景（Loyfer 血液樣本；array panel 用大型全血世代）在該 marker 的個體間 SD；報告 |z| ≥ 2 的個體比例。理由：「20% 動態範圍」對應 100% 來源純度，與血漿低腫瘤分率不可比；z 直接對應健康背景的雜訊。
- **probe 覆蓋子集：** TCGA 450K 參考的 P2 只對有 probe 的 marker 定義；背景配對納入 probe 有無，結論只推論到該子集。""")
rep(355, "- **Layer 1（直接技術性）", "- **Layer 1（直接技術性；G1a）：** 全程在 hg38（gnomAD、1000G 原生座標）。hg19 的 panel（MethylScan、CancerLocator）以標準 liftOver 轉 hg38。UXM／wgbstools 座標為 1-based 閉區間（start＝第一個 CpG 的 C），轉 BED 時 start − 1。")
rep(357, "- **CHM13 與 hg38 雙軌", "- **CHM13 與 hg38 雙軌（G1b）：** 僅對 SV／多型 CGI 相關結果，在兩套座標各做一次並比較；CHM13 轉換失敗只影響該 marker 在 Aim 3／SV 分析的納入，不影響 Layer 1。")
rep(374, "  - **(a)**", """  - **(a)** 配對 CpG 數／density、genomic context（CGI／shore／open sea、repeat）、長度、cell-type specificity（Loyfer atlas 的組織特異度），**以及 array（probe）覆蓋、gnomAD callability（該區域的覆蓋度）、mappability**。區域型 panel 另配對 marker 長度與 CpG 數。
  - **(a) 的突變率因子（v5 新增）：** (i) 血液 β 與精子 β（germline 甲基化決定 CpG 轉換率；精子 β 代表 germline 狀態）；(ii) trinucleotide／CpG 脈絡組成（例如 ACG／TCG 比例）；(iii) gnomAD 依脈絡＋甲基化分層的預期變異率（Karczewski 2020 Supp. Data 10：每個 trinucleotide 替換的 μ，CpG 轉換依甲基化 low／medium／high 三級），以 marker 內逐位點 μ 加總（per bp 與 per CpG 兩版）。**理由：** A 類是 CpG 轉換，其頻率取決於 germline 甲基化與局部序列；不控制時，P1-perCpG 的差異可能只反映突變率。β 取不到時以 CGI 代理（CGI＝low、非 CGI＝high）並標示。配對後報告標準化差（|SMD| < 0.1 目標，> 0.25 視為失衡並以共變量校正）。""")
out = []
for i, line in enumerate(L, 1):
    out += R.get(i, [line])
txt = "\n".join(out)
# A12 appended before A11? append at end as new section
txt = txt.rstrip("\n") + """

## A12. 頻率規則（v5）

- **gnomAD v4.1 genomes：** 對每個變異，在 grpmax 群組（afr、amr、eas、nfe、sas；排除 ami、asj、fin、mid、remaining，與 gnomAD grpmax 定義一致）中，只考慮 AC ≥ 20 的群組，取最大 AF；AF > 1% 且 FILTER = PASS 才算「常見」。理由：小群組（例如 ami、mid）會因抽樣誤差超過 1%。
- **1000G 30×：** 頻率只用 2,504 位無親緣個體（VCF 的 `AC_<superpop>_unrel`／`AN_<superpop>_unrel` 加總；不用含 trio 子代的 3,202 人）。
- **聯合過濾：** 主分析只納入「gnomAD 規則通過，且在 1000G（無親緣）AC > 0」的位點；報告 gnomAD 常見位點在 1000G 的出現率，依族群群組分層。
- **敏感度：** AF > 5%；AC ≥ 10；v4 規則（任一群組 AF > 1%，不限 AC／FILTER）只作對照，報告兩規則的差異位點數。
"""
open(dst, "w", encoding="utf-8").write(txt + "\n")
print("wrote", dst, len(txt))
