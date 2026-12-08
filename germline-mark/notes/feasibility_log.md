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
