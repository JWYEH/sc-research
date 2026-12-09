# GermlineMark — STATUS

**更新：2026-12-08 晚（可行性週 Day 1，12/8–12/14；PanCGI catalogue 下載＋G3 正式計算完成）**。提案現行版本：`proposals/2026-12-08_..._v5.md`。G 狀態是初判，正式決定在 12/15。
日誌：`notes/feasibility_log.md`；偏離紀錄：`deviations.md`（設計凍結後才開始記）。

## 可行性週九項任務（v5 編號）
- [x] **1. Panel 前置表（G0）**：五個來源的測定平台全部查實；`resources/panel_table.tsv`、`notes/00_panel_assay_table.md`。MethylScan Dataset S3 已取得（15,155 個 hg19 120-bp 區域）。cfMethDB 依 v5 不列為 panel。**G0 期限 12/12**。仍 TBD：UXM 標記數落差（repo 9,520／900 vs 論文 1,232／1,246）、cfMeDIP BED 第 5 欄、CancerLocator 最終 14,429 cluster 子集、MethylScan 座標慣例（假設 1-based 閉區間）。
- [x] **2. Liftover（G1a／G1b）**：G1a hg38：CancerLocator 99.95%、MethylScan 99.99%；G1b CHM13：UXM 99.7%、cfMeDIP 99.8%、CancerLocator 99.4%、MethylScan 99.96%。失敗者偏差分析未做。
- [~] **3. SV-DMR 表（G5）**：公開資源沒有逐 SV DMR 表（等作者回覆，不擋任何事；12/15 無回覆則用退路）。**退路資料已下載**：HPRC2 mQTL leads＋variant dictionary（CHM13）→ hg38 liftover 完成（`scripts/12_hprc2_dictionary_liftover.py`、`results/g5/`）：SV lead 32,097 筆（15,252 個 SV；breakpoint 91.0%、span 78.1% 可 lift），其中 bin＋breakpoint 都可 lift 的 28,934 筆；≥50 bp indel lead 472 筆。
- [x] **4. Wreath CPU 速度（G4 運算）**：約 72 ms／序列（batch 32）；權重未下載。Melody 計時 TBD。
- [x] **5. Panel × SV／多型 CGI 重疊（G3）**：PanCGI catalogue 已下載並用實際資料計算（`scripts/11_g3_pancgi_overlap.py`，`results/g3/`）。**主要層（L2＝多型且帶 SV 等位基因的 CGI locus）：UXM U250 7、cfMeDIP pan-cancer 12、MethylScan 2、CancerLocator 63（四個主要 panel 合計 84；加上 cfMeDIP 癌別專一 46＝130）→ 通過**，但 63／84 來自 CancerLocator，若排除則只剩 21（未達 50）。1000G chr21 交叉檢查：AF_unrel≥1% 的 SV 與 UXM／cfMeDIP pan-cancer marker 的重疊是 0，所以先前「chr21 外推」偏樂觀。
- [x] **6. gnomAD∩1000G 聯合擷取、Layer 1 命中率試跑（G2）**：**UXM chr22 直通流程完成**（`scripts/10_slice_chr22_uxm.py`，見下）。其他 panel／測定線未跑。
- [x] **7. UXM fragment 規則**：≥4 CpG；v5 主分析 25/75，15/85 為敏感度。
- [x] **8. Rosenski 資料類型**：WGBS。
- [x] **9. TCGA 450K 覆蓋（P2 範圍）**：UXM 1.1%（不可用，改用 Loyfer atlas）；CancerLocator 100%。

## chr22 直通流程（UXM U250，極性 U）結果摘要
- 236 個 marker；配對背景 1,180 區（每 marker 5 個，同 CGI 層，配對 CpG 數、長度、GC、CpG o/e、預期突變率、CpG 轉換率、ACG/TCG 比例）。
- 主規則（gnomAD grpmax AF>1%、AC≥20、PASS，且見於 1000G 無親緣 2,504 人）：
  - P1-binary（A 或 B）：**51.7%** vs 背景 55.2%（比值 0.94，p＝0.24）
  - A：49.2% vs 50.9%（p＝0.57）；B：8.1% vs 12.3%（p＝0.03）；C（探索性）：29.7% vs 27.5%
  - P1-perCpG：**9.3%** vs 10.3%（比值 0.90，p＝0.16）
- 舊（v4）頻率規則會誇大「marker 避開變異」：P1-perCpG 11.3% vs 14.2%（p＝0.0015）。新規則刪掉 1,809 個「舊規則算常見」的變異。
- **試跑結果只用來調 gate，不改終點門檻**（`deviations.md`）。

## G0–G5 初判（更新）
| Gate | 初判 | 依據 |
|---|---|---|
| G0 | 條件式通過（期限 12/12） | 平台全查實；剩少數 TBD 欄位 |
| G1a | 通過 | 所有 panel hg38 ≥ 99.9%（UXM／cfMeDIP 原生 hg38） |
| G1b | 通過 | 所有 panel CHM13 ≥ 99.4% |
| G2 | 傾向通過 | UXM chr22 聯合擷取跑通（gnomAD 常見位點 88.5% 見於 1000G）；第二個 P2 panel＝CancerLocator |
| G3 | **通過（有保留）** | L2 主要層 84 markers／4 panels（含癌別專一 130／5）；63 來自 CancerLocator；排除後 21；1000G chr21 常見 SV（AF_unrel≥1%）與 UXM／cfMeDIP pan-cancer 重疊為 0。細節 `results/g3/`、`notes/feasibility_log.md` |
| G4 | 運算通過；事件數待 G5 | — |
| G5 | 條件式（退路已可用） | HPRC2 mQTL leads＋dictionary 已下載並 liftover 到 hg38：SV lead 32,097 筆（15,252 個 SV），≥50 bp indel 472 筆；SV-DMR pair 表仍待作者 |

## 需要使用者決定
1. 大檔下載：**已核准並完成** PanCGI catalogue、hg38 no-alt FASTA、HPRC2 leads＋dictionary、1000G chr21 VCF。**Wreath 權重未下載（等 G3 判斷並再確認）；HPRC2 methylome tracks 跳過。**
2. 是否寫信向 HPRC2 作者索取 SV-DMR pair 表（只會先擬稿）。
3. 血液 β／精子 β 的來源（小檔 summary 尚未找到；目前以 CGI 代理）。

## 下一步（不需大檔）
- 修正背景失衡（預期突變率 SMD 0.28、CpG o/e 0.21）→ 改用 caliper 或共變量校正。
- 找血液／精子 β 小檔；cfMeDIP chr22 富集法線試跑；MethylScan R 類（CCGG／GCGC）chr22 試跑。
- 12/12 G0 收尾；12/15 前整理 gate 數值並凍結（tag）。
