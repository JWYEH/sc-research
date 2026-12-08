# 03 — HPRC2 逐 SV–DMR pair 表搜尋（2026-12-08）

目標：論文報告 76,977 個 SV–DMR pair（184,300 個 SV）。找有沒有可下載的逐筆表。**結論：沒找到。** 下面兩份草稿**都沒有寄出／貼出**，等使用者同意。

## 論文
- Liu T, Macias-Velasco JF, Zhuo X, Lin J, Porubsky D, Zhang W, Li D, Tomlinson C, Belter EA, Dong Z, Dong S, HPRC, Eichler EE, **Wang T**. *The genetic architecture of human DNA methylome variation.* bioRxiv doi:10.64898/2026.11.01.763325（PMC13780687；PMID 43060168）。
- **通訊作者（論文標示）：Ting Wang，twang@wustl.edu**（來源：Europe PMC 全文 XML 的 `corresp` 欄，`https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13780687/fullTextXML`）。第一作者 Tianjie Liu 與 Evan Eichler 的 email 論文內**未列**（不從其他來源猜）。
- 76,977 / 184,300 出現在 Results（"We tested 184,300 SVs and identified 76,977 SV-DMR pairs"）與 Methods 的 outcome definitions（DMR occurrence／count／magnitude；magnitude＝carrier 與 non-carrier haplotype 的絕對甲基化差，每個 SV–DMR pair 一筆）。

## 找過的地方與結果

| 地方 | 看了什麼 | 結果 |
|---|---|---|
| 論文 Data availability／Code availability（Europe PMC 全文） | 列出的資源 | 只列：HVMR、HVDR、population DMRs、transcript annotation、mQTL leads、fine-mapping、colocalization（都在 HPRC2_methylation_framework）；PanCGI；SV call set 在 `jiadong324/1KG_LongRead_SV`。**沒有 SV–DMR pair 表。** |
| 論文 Supplementary Tables 1–17（內文引用處） | Table 1 樣本；2 HVMR/HVDR；3 parent-of-origin；4 population DMRs（217,637）；5 IFI44L 例；6 SV 亞型／大小 vs DMR 出現；7 DMR 數 vs 局部脈絡；8 重複序列；9–11 CGI；12–14 mQTL/isoQTL/sQTL；15 CenSat；16 GWAS；17 coloc | 內文只說 Table 6、7、8 是 SV–DMR 的**摘要統計**（subtype、context、repeat），沒有任何一張被描述成逐 pair 清單。**但 supplementary PDF／xlsx 本體沒讀到**（見下「未確認」）。 |
| GitHub `tianjie16/HPRC2_methylation_framework`（main @ `0ada23b`，pushed 2026-12-06） | 全部 84 個檔案（git tree）、3 個 release（resource-v1.0.0、v0.1.2rc1、v0.1.2rc2）及 asset 清單、`resources/FILES.tsv`（372 筆逐檔核對）、`docs/INPUTS.md` | `resource-v1.0.0` 的 7 個資料 tar 內**沒有** SV–DMR 檔（只有 molQTL leads、variant_dictionary、fine_mapping、molecular_coloc、GWAS_HyPrColoc、tracks、transcript_annotation）。程式 repo 只有 pipeline、demo（`examples/demo/deletion-sample.tsv` 11.6 KB、`insertion-sample.tsv` 22.7 KB 是 demo 輸入，不是結果）。 |
| 同 repo 的 Issues | GitHub API `issues?state=all`（含已關閉；也涵蓋 PR） | **0 筆**；`has_issues=true`、`open_issues_count=0`；沒有 Discussions。 |
| GitHub `tianjie16/HPRC2_DNA_methylome_variation`（圖表程式；pushed 2026-11-03） | 294 檔 git tree；`figures/SOURCE_PACKAGE_README.md`、`PANEL_MANIFEST.tsv`、`Figure_2/code/plot_fg_SV_DMR_counts.R` | 只有繪圖程式。圖的輸入是 `data/f_SV_counts.tsv`、`data/g_DMR_direction.tsv`（彙總：`sum(counts$n)==184300`、`sum(direction$n_DMR)==76977`）；README 說 "Use the figure source-data package with this code"，`PANEL_MANIFEST.tsv` 指向 `Figure_2/Source_Data_Figure_2.xlsx`、`Extended_Data_Figure_5/Source_Data_Extended_Data_Figure_5.xlsx` 等 **source-data 檔，不在 repo 內**，也沒找到公開連結。Issues 0 筆。 |
| GitHub `tianjie16/PanCGI` | tree、`resources/FILES.tsv`、`ASSETS.tsv` | 只有 CGI calls／catalogue／states／sequences／trajectories；沒有 SV–DMR。Issues 0 筆。 |
| `jiadong324/1KG_LongRead_SV` | 根目錄清單 | 有 `SVs/`、`phewas/` 等 SV call set；非 DMR。（SV ID 定義的來源，之後對 SV ID 時需要。） |
| Zenodo 搜尋（HPRC2 methylation SV DMR；Tianjie Liu methylome haplotype） | 前 5 筆 | 無相關紀錄。 |
| HPRC S3（`human-pangenomics.s3.amazonaws.com`）| `working/` 下四個前綴 `HPP/ HPRC/ HPRC_PLUS/ T2T/`；試 `working/HPRC_PLUS/methylation`、`working/HPRC/methylation`、`submissions/methylation` 前綴；`hprc_intermediate_assembly` README 搜 methyl/DMR | 試的前綴都沒有物件；README 沒提。**只做了淺層檢查，未全面列舉**；AnVIL 未查（無公開目錄 API 可用）。 |

## 未確認（待確認）
1. 論文 supplementary 本體：PMC（bot 檢查頁）、bioRxiv（403）、Europe PMC supplementary 端點（逾時）都沒取到。Supplementary Table 5–8 是否含逐 SV 資料，只能靠內文敘述推測為摘要統計。
2. 上述 `Source_Data_*.xlsx` 是否含逐 pair 資料（Figure 2f/g 只需計數；Extended Data Fig 5e 的 DMR magnitude 圖是 pair 層級，其 source data 可能含逐 pair 的 magnitude 值——**這是最可能的現成來源**，草稿裡有問）。
3. 論文的 DMR 呼叫門檻在內文只看到「DSS，每 CpG P<1e-3」（Day 1 筆記），完整門檻（最小 CpG 數、最小差異、合併距離等）要看 Methods/Supp，草稿裡請對方確認。

## 草稿（**未寄出／未貼出**）

### A. Email（待使用者批准後才寄）
- **To：** twang@wustl.edu（論文標示之通訊作者 Ting Wang）
- **Cc：** （無；第一作者與 Eichler 的 email 論文未列。可請對方轉給 Tianjie Liu。）
- **Subject：** Request: per-SV SV–DMR pair table from "The genetic architecture of human DNA methylome variation" (HPRC2)

```
Dear Dr. Wang,

I am a researcher working on a small public-data project that audits public cfDNA methylation marker panels for germline confounding. Your HPRC2 methylome paper (Liu et al., bioRxiv 10.64898/2026.11.01.763325) and the resource release at github.com/tianjie16/HPRC2_methylation_framework are very useful to us — thank you for making them public.

The paper reports 76,977 SV–DMR pairs for 184,300 SVs. We could not find the per-pair table in the paper's data availability statement, the resource-v1.0.0 release, or the figure-code repository. Could you share it, or point us to where it is deposited? Specifically we would be grateful for:

1. SV ID and CHM13 coordinates (chrom, start, end, SVTYPE, SVLEN), and how the ID maps to the 1KGP long-read SV call set;
2. the genotype or haplotype assignment per sample/haplotype (carrier vs non-carrier), or the carrier haplotype list;
3. the DMR coordinates (CHM13) and the methylation difference (Δmethylation, carrier minus non-carrier) for each SV–DMR pair;
4. the calling thresholds used (DSS settings, minimum CpGs, minimum difference, merging rules, SV filters);
5. permission to redistribute derived results (for example, a small overlap table with our marker panels) under a CC BY 4.0-style license.

If a full table is not available, even the source-data workbook behind Extended Data Fig. 5 (DMR magnitude per pair) would help. We will cite your paper and the resource in any resulting work, and we are happy to share our overlap results back with you.

Thank you for your time.

Best regards,
Jiawei Yeh
```

### B. GitHub issue（`tianjie16/HPRC2_methylation_framework`，待使用者批准後才開）
- **Title：** Per-SV SV–DMR pair table (76,977 pairs) — is it available?
```
Hi, and thank you for releasing the HPRC2 methylome resources (resource-v1.0.0) and the framework.

The paper (Liu et al., bioRxiv 10.64898/2026.11.01.763325) reports 76,977 SV–DMR pairs across 184,300 SVs, but I could not find the per-pair table in resource-v1.0.0 (FILES.tsv lists molQTL, fine_mapping, molecular_coloc, GWAS_HyPrColoc, variant_dictionary, tracks and transcript annotation), or in tianjie16/HPRC2_DNA_methylome_variation (figures use data/f_SV_counts.tsv and g_DMR_direction.tsv; the Source_Data_*.xlsx files listed in PANEL_MANIFEST.tsv are not in the repo).

Would you be able to share it, or tell me where it is? Specifically:
1. SV ID and CHM13 coordinates (and the mapping to the 1KGP long-read SV IDs);
2. genotype/haplotype assignment (carrier vs non-carrier);
3. DMR coordinates and Δmethylation (carrier – non-carrier) per pair;
4. the calling thresholds (DSS settings, min CpGs, min difference, merging, SV filters);
5. permission to redistribute derived results (e.g., a small overlap table with public cfDNA marker panels).

If it is easier, the source-data workbook for Extended Data Fig. 5 would already help. We would cite the paper and this resource. Thanks!

— Jiawei Yeh
```
（issue 內容公開可見；已避免放任何非公開資訊。）

## 計畫
- 不讓回信擋任何事：12/15 前沒回覆 → G5 用退路（mQTL leads 的 SV／indel＋PanCGI allele 對）。
- 使用者批准前：不寄 email、不開 issue。
