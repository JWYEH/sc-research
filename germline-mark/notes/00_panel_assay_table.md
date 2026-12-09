# 00 — Panel × 測定法 × 極性 × 長度／CpG 數 表（G0）

日期：2026-12-08（可行性週 Day 1）。來源皆為本次實際查證；查不到的欄位寫 TBD，不猜。
本地檔案與計算：`data/`（gitignored）、`results/01–03_*.tsv`、`scripts/01–03_*.py`。

## 主表

| Panel | 測定法（實際） | 屬於哪條線 | 極性 | 標記數／單位 | 長度／CpG 數 | P1 形式 | P2 可行？（腫瘤／目標參考） | 座標版本 | 狀態 |
|---|---|---|---|---|---|---|---|---|---|
| **UXM_deconv**（Loyfer, Nature 2023） | Fragment-level，bisulfite **或** enzymatic conversion 後的定序（WGBS）；片段須 ≥4 CpG | bisulfite 線 | **U**（目標細胞型態未甲基化；repo 內 U250 全為 direction=U） | repo：`Markers.U250` hg38 9,520／hg19 9,538；`Atlas.U25.l4` hg38/hg19 各 900；`Markers.U25.bed` 952。論文寫 1,246／1,232 個，與 repo 的 900 不一致（TBD，見下） | U250：CpG 數 min 5／median 7／max 77；bp min 11／median 259／max 1,499。U25 atlas：CpG median 7、bp median 260 | **二元 P1**（短標記） | **可**：目標＝Loyfer atlas 的目標細胞型態（正常組織 WGBS），背景＝血液；**不能**靠 TCGA 450K（見 02 筆記：UXM 標記只有 1.1% 含 ≥3 個 450K probe） | hg19／hg38 皆有 | ✅ 已填 |
| **Pan-cancer cfMeDIP DMR**（Nat Cancer 2026；Zenodo 15191455） | **富集法**（cfMeDIP-seq，抗體 pulldown，非 bisulfite） | 富集法線 | `panCancer_Hyper_DMRs.bed`＝**Hyper**（14,202 個）；`panCancer_Hypo_DMRs.bed` 為空。另有各癌別專一 hyper／hypo DMR BED（hypo 集合在 brain、H&N、pancreas 等不小，故**極性不是全 hyper**，只有 pan-cancer 集合是） | 14,202（pan-cancer hyper）；癌別專一檔 11 hyper + 11 hypo | 固定 300-bp bin（長度 299 bp，14,202 筆全同）；CpG 數 TBD（第 5 欄 min 6／med 16／max 60，**含意未確認**，不可當 CpG 數） | **每 CpG 比例**（區域型，P1-perCpG；CpG 密度變化版） | **否**（無 β） | hg38（BED；附帶 `PBL_depleted_regions_in_hg38.bed` 等） | ✅ 已填；僅 CpG 數 TBD |
| **MethylScan**（Nat Commun 2022；PNAS 2025 的 Dataset S3 標記集） | **MSRE 酶切（HpaII CCGG、HhaI GCGC）＋ EM-seq 酶促轉換 ＋ hybrid capture**；輸出是帶甲基化型態的**分子計數**，不是 β | **混合型**：EM-seq 部分屬 bisulfite 類（C→T 偽未甲基化適用），另有**新機制：MSRE 辨識位點被變異破壞／新增** | **Hyper**（目標區域須在背景 WBC／健康血漿中一致低甲基化；marker＝腫瘤特異 hyper） | 全 panel 154,028 個 120-bp 區域（1,600,725 CpG）；PNAS 多癌 marker 15,155 個（每癌別取 top 5,000 腫瘤特異 hyper 區域後合併，hg19） | 固定 120 bp；panel 區域須含 ≥1 MSRE 位點且 **≥4 CpG**（87.4% 在 CGI、61.3% 在 promoter）| **每 CpG 比例** ＋ **MSRE 位點變異旗標**（新類別，需寫進提案） | **否／不適用**（計數型；論文用 TCGA 450K 與自家 tissue MethylScan 資料交叉驗證，但這不是 β 位移指標）| hg19 | ⚠️ 平台已查實；**Dataset S3 座標檔抓不到（PNAS 回 403）**，需瀏覽器／使用者手動下載 |
| **CancerLocator**（Kang, Genome Biol 2017） | **訓練＝TCGA Illumina 450K array（腫瘤）；測試＝血漿 cfDNA WGBS（bisulfite）**；以 cluster 平均 β 為特徵 | 混合：測試側 bisulfite 線、參考側 array 線 | **混合**（cluster 平均 β；特徵依甲基化範圍挑選，hyper／hypo 皆可；論文最終使用 14,429 個 cluster，清單 repo 未附） | 42,374 個 CpG cluster（各含 ≥3 個 450K probe，約涵蓋 450K 一半的 CpG）；repo 含 cluster 邊界與 probe 對應表 | cluster 寬度 min 205／median 439／max 3,818 bp；每 cluster 450K probe 數 median 4（3–86）；總 CpG 數 TBD（需 hg19 序列） | **每 CpG 比例**（區域型） | **可（天然）**：腫瘤參考＝TCGA 450K，且 cluster 依 probe 定義，覆蓋率 100%；P2 候選第二 panel | hg19（1-based） | ✅ 已填 |
| **cfMethDB**（GPB 2025） | **WGBS、RRBS、padlock（皆 bisulfite 類）**；4,828 個公開 cfDNA 資料集；**無 array** | bisulfite 線 | **混合**（DMC 有 hyper／hypo）；癌別 7 種 | 1,048,770 個 DMC（**單一 cytosine**，hg38）；另有文獻整理的 2,611 筆 biomarker 紀錄 | 單位＝1 CpG | **二元 P1（單 CpG）**；每 CpG 比例不適用 | **TBD**：DMC 是否附 Δβ 表尚未確認；網站下載功能未嘗試 | hg38 | ⚠️ 平台已查實；DMC 表是否可批次下載 TBD |

## 結論（對提案的影響）

1. **五個 panel 的測定法全部查實**（只剩 MethylScan 座標檔、cfMethDB 下載、cfMeDIP 第 5 欄含意）。G0 的「CancerLocator、MethylScan 平台查明」條件**已達成**。
2. **「三條線」不夠用，建議 v5 改成「測定法 × 角色」**：
   - MethylScan 是 **MSRE ＋ EM-seq ＋ capture**。EM-seq 讀法與 bisulfite 相同（C→T 變異被讀成未甲基化，A 類適用），但 **HpaII／HhaI 位點變異** 會直接改變酶切、進而改變「背景有沒有被清掉」，方向是**偽陽性**（hyper marker）。這是此 panel 最直接的 germline 機制，目前提案沒有。
   - CancerLocator 是**跨測定**：訓練（array）與測試（WGBS）各有自己的干擾機制。
3. **P2 候選 panel：UXM ＋ CancerLocator**（G2 第二個有腫瘤參考的 panel 現在有人選）。cfMeDIP、MethylScan 只報告 P1-perCpG；cfMethDB 視 DMC 表而定。
4. **UXM 規則與 repo 的不一致（要在提案固定）：**
   - 片段至少 **4 個 CpG**（`-l 4`，atlas 檔名 `l4`；Nature 方法）。標記區域至少 5 CpG（U250 實測最小 5）。
   - U／M 門檻：**Nature 補充資料同時出現兩種**：deconvolution 用 U ≤25%、M ≥75%（X 為中間）；建 atlas 時用 0.15/0.85（`wgbstools homog --threshold .15,.85`）。提案須指定一個為主、另一個為敏感度分析。
   - repo 的 atlas 是 900 個標記，論文為 1,232／1,246 個（36 vs 39 cell types？）；採用哪份需要回頭對 Supplementary Table 4。**TBD。**
5. **cfMeDIP 極性要改寫：** 只有 *pan-cancer* 集合是全 hyper；癌別專一集合含相當多 hypo（Brain 7,856、H&N 9,026）。提案寫「v3 記載 14,202 個 hyper-DMR」沒錯，但極性分層時應把癌別專一 hypo 集合當第二個子 panel 或明確排除。

## 仍為 TBD
- MethylScan Dataset S3（15,155 個 hg19 區域）：PNAS 403。→ `NEEDS_BROWSER`
- cfMethDB DMC 表：網站是否提供批次下載、是否含 Δβ。
- cfMeDIP BED 第 5 欄含意；各 panel 的總 CpG 數（需參考基因組序列，hg38 FASTA 未下載）。
- UXM atlas 900 vs 1,232／1,246 的來源差異。
