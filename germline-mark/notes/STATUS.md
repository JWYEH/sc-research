# GermlineMark — STATUS

**更新：2026-12-08（可行性週 Day 1，12/8–12/14）**。以下 G 狀態是**初判，不是 12/15 的正式決定**。

## 今天完成
- [x] Panel × 測定法 × 極性 × 長度表（`00_panel_assay_table.md`）：UXM、cfMeDIP、MethylScan、CancerLocator、cfMethDB 的測定平台**全部查實**。
- [x] 小檔案下載共約 90 MB（`01_downloads.md`）：UXM markers、PanCGI states／sequences／trajectories、cfMeDIP 全套 BED、CancerLocator clusters、liftover chains、CGI、450K manifest。無任何 >50 MB 單檔。
- [x] 探針（`02_feasibility_probes.md`）：SV‑DMR 表、panel×SV／CGI 重疊、Wreath CPU 計時、UXM 最低 CpG 規則、TCGA 450K 覆蓋、liftover 損失、1000G remote tabix pilot。
- [x] 腳本 `scripts/01–03`、結果表 `results/01–03`（皆很小）。

## G0–G5 初判

| Gate | 初判 | 依據（一行） | 還缺什麼 |
|---|---|---|---|
| **G0** Panel 表 | **條件式通過** | 5 個 panel 的測定平台都查實；MethylScan 與 CancerLocator 皆為**混合測定** | MethylScan Dataset S3 座標（PNAS 403）、cfMethDB DMC 表、cfMeDIP 第 5 欄含意；v5 要把「三條線」改寫並新增 **MSRE 位點類別** |
| **G1** Liftover | **通過** | 各 panel→CHM13 成功率 99.4–99.8%（CancerLocator hg19→hg38 99.97%）| 失敗標記是否偏向多型區（偏差分析）；MethylScan 未測 |
| **G2** Layer 1／P2 | **傾向通過** | P2 panel＝**UXM ＋ CancerLocator**（腫瘤參考＝TCGA 450K，覆蓋 100%）；UXM 不能用 TCGA 450K（僅 1.1% 含 ≥3 probe），改用 Loyfer atlas | gnomAD∩1000G 聯合擷取尚未跑（1000G remote tabix 已通，chr21：UXM 141 markers 212 s）；需要 hg38 FASTA 才能分類 A／B／C／D |
| **G3** Aim 3 去留 | **很可能通過** | chr21 pilot：UXM 9%、cfMeDIP 5% 的 marker 與 1000G SV／≥50 bp indel 重疊，外推 >50 個且 ≥2 panel；cfMeDIP／CancerLocator 約 56% 在 CGI | 直接對 PanCGI loci／SV 的重疊（需 615 MB catalogue，待核准） |
| **G4** 檢定力與運算 | **運算通過；事件數待定** | Wreath CPU 約 72 ms／序列（隨機權重、2,048 bp、8 threads）；5,000 事件×10 CpG≈2 小時 | Wreath 權重（597 MB）未下載；官方碼不支援 indel／SV，要自組序列；事件數取決於 G5；Melody 計時 TBD |
| **G5** SV‑DMR 真值 | **條件式** | 公開資源**沒有**逐 SV DMR 表（論文有 76,977 個 SV‑DMR pair，未釋出）；退路＝mQTL leads＋variant dictionary（共 320 MB）或向作者索取 | 需使用者核准下載，或決定是否聯絡作者 |

## 需要使用者決定（我沒有擅自做）
1. **核准下載（>50 MB）：** HPRC2 mQTL leads 170 MB＋variant dictionary 150 MB（G5）；PanCGI catalogue 615 MB（G3，之後只留 loci＋alleles）；hg38 FASTA 約 0.9 GB（Layer 1）；Wreath 權重 597 MB（G4）；1000G VCF（chr21 427 MB 起）。另外 HPRC2 tracks 477 MB（含 population DMRs，對 Aim 2 很直接）。
2. **MethylScan Dataset S3：** PNAS 對本機回 403，需要瀏覽器（或使用者從 PNAS 頁面下載 `pnas.2518347123.sd03.xlsx`）。
3. **是否寫信向 HPRC2 作者索取 SV‑DMR pair 表**（我不會寄；需要你明確指示）。

## 對提案的建議修改（v5，待使用者同意）
- 把 Aim 1 的「三條測定線」改成「測定法 × 角色」：新增 **MSRE 酶切位點變異** 類別（MethylScan，方向＝偽陽性）；CancerLocator 標示為跨測定（array 參考＋WGBS 測試）。
- G2 第二個 P2 panel 指定為 **CancerLocator**；UXM 的 P2 目標參考＝Loyfer atlas，不是 TCGA。
- UXM 規則固定：片段 ≥4 CpG；U／M 門檻選一個為主（25/75 或 15/85），另一個敏感度。
- cfMeDIP 的極性分層：pan‑cancer＝hyper；癌別專一集合含大量 hypo。
- Wreath 官方碼只支援 SNV：SV 事件需自建 ref／alt 序列與中心 CpG 定義，寫進 Aim 3 方法。

## 下一步（已獲准範圍內、不需下載大檔）
- 在 UXM U250／cfMeDIP chr21 以外的染色體繼續 remote tabix（或等核准後下載 VCF）。
- 對 PanCGI states 做 locus 層級統計（多型 CGI 比例），不需座標。
- 持續更新本檔；12/15 前整理正式 G0–G5 建議。
