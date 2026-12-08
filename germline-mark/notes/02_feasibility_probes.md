# 02 — 可行性探針（2026-12-08，Day 1）

腳本：`scripts/01_liftover_cgi_pilot.py`、`02_tcga450k_probe_coverage.py`、`03_1kg_remote_tabix_pilot.py`；結果表：`results/01–03_*.tsv`。

## P1. SV-DMR 表可得嗎？（G5）

**結論：公開資源裡沒有逐 SV 的 DMR 表。** 有的是：
- 論文（bioRxiv 10.64898/2026.11.01.763325，PMC13780687）：測試 184,300 個 SV，得 76,977 個 SV‑DMR pair；107,040 insertions 中 19.10%（20,443）、77,260 deletions 中 23.64%（18,261）至少有 1 個 DMR（DSS，每 CpG P<1e‑3）。**這些 pair 的逐筆表不在資源 release 的檔案清單裡**（`FILES.tsv` 逐檔核對，共 372 筆，無此表）。
- Data availability 只列：HVMR、HVDR、population DMRs、transcript annotation、mQTL leads、fine‑mapping、colocalization。SV 呼叫集來自 1KGP long‑read SV 資源（github.com/jiadong324/1KG_LongRead_SV）。
- 圖表程式 repo（tianjie16/HPRC2_DNA_methylome_variation）的 Extended Data Fig 5／Fig 2 只放摘要統計（Shapley、OR），沒有 per‑SV DMR 表；原始 SV‑DMR 輸入可能在其「source workbook」或 `data/`，**未能確認**。
- **可用退路（G5 的第二條）：** `molQTL/mQTL.significant_feature_leads.tsv.gz`（1,641,874 筆 lead）＋ `variant_dictionary`（有 `variant_type`、`SVLEN`、`vcf_END`、AF）可篩出 SV／indel lead，但需下載 170＋150 MB（待核准）。
- 另一條：向作者索取 SV‑DMR pair 表（email；需要使用者決定，我不會寄）。

**G5 初判：條件式。** 論文層面真值事件數足夠（遠超 100），但取得逐 SV 表需要 (a) 核准下載 mQTL leads＋variant dictionary 或 (b) 作者提供。PanCGI 配對這條路徑獨立可行（states＋sequences 已下載）。

## P2. Panel marker × PanCGI／SV 重疊概數（G3）

PanCGI 的 loci／alleles 座標表在 615 MB 的 catalogue tar 裡，**尚未下載（待核准）**，所以目前沒有對 PanCGI 的直接重疊數。用兩個替代指標給上限／代理：

**(a) 與 UCSC CGI 重疊（PanCGI 多型 CGI 的母集合上限）**（`results/01_liftover_cgi_pilot.tsv`）

| Panel | n | 與任一 UCSC CGI 重疊 | 比例 |
|---|---|---|---|
| UXM U250 hg38 | 9,520 | 170 | 1.8% |
| UXM U25 hg38 | 900 | 27 | 3.0% |
| cfMeDIP pan‑cancer hyper | 14,202 | 8,040 | 56.6% |
| CancerLocator clusters（hg19） | 42,374 | 23,674 | 55.9% |
| MethylScan（論文敘述，未驗證座標） | 154,028 panel 區域 | — | 87.4% 在 CGI（論文） |

→ **UXM 的標記幾乎不在 CGI**，PanCGI 路徑幾乎只對 cfMeDIP／CancerLocator／MethylScan 有意義。（cfMeDIP 8,040 與 PanCGI 的「8,040 個不在 CHM13 的 CGI allele」數字相同純屬巧合，已用獨立程式重算確認。）

**(b) 與 1000G 高覆蓋 SV／≥50 bp indel 重疊——remote tabix，chr21 pilot**（`results/03_*`）

| Panel（chr21） | markers | 含任何變異 | 含 AF≥1% 變異 | 含 SV／≥50 bp indel |
|---|---|---|---|---|
| UXM U250 | 141 | 138（98%） | 91（65%） | 13（9.2%） |
| cfMeDIP pan‑cancer hyper | 209 | 198（95%） | 149（71%） | 11（5.3%） |

- 推到全基因組（粗估）：UXM 約 9,520×9% ≈ 880、cfMeDIP 約 14,202×5% ≈ 750 個 marker 與 1000G SV／大 indel 重疊；**超過 G3 的 50 個、且 ≥2 個 panel**。這是 chr21 單條外推，且「與 SV／大 indel 重疊」≠「與有 DMR 的 SV 重疊」，只能說**很可能過關**。
- 副產物：**約 65–71% 的 marker 含 AF≥1% 的變異（任何類型）**，證實區域型標記若用「含任一變異」的二元 P1 會接近飽和，支持提案改用 P1‑perCpG／限定 A／B 類。
- 速度：remote tabix 約 1–1.5 秒／marker（UXM 141 個 212 秒；cfMeDIP 209 個 128 秒）；全 panel 約 2.4 萬 markers 要 8–10 小時單線程。**正式分析建議下載 1000G 各染色體 VCF 或平行化。**（chr21 VCF 427 MB、chr1 2.39 GB。）

**G3 初判：很可能過關**，待 PanCGI loci 表與 SV 位置確認。

## P3. Wreath 能否在 CPU 上跑？（G4）

- repo 已 clone（2.2 MB）；**權重 `wreath.pth` 597 MB 未下載**。用**隨機權重**、真實架構實測 forward 時間（架構決定速度，與權重值無關）：
  - 模型參數 78.2 M；輸入 2,048 bp；本機 8 執行緒 CPU（torch 2.15 cpu）。
  - batch 1：約 104 ms／序列；batch 8：86 ms；batch 32：**72 ms／序列**。
- 估算：每個「事件 × 中心 CpG」需要 ref＋alt 兩條序列。例：5,000 事件 × 10 個中心 CpG × 2 × 0.072 s ≈ **2.0 小時**；3 萬事件 × 20 CpG × 2 ≈ 86 小時（超過 G4 的 48 小時上限）→ 實際只需子抽樣，**G4 的運算門檻可過**。
- **重要限制（文件明寫）：** 官方 `predict/` 只提供**單鹼基突變**，**不處理 insertion／deletion**；SV 要自行組 ref／alt 序列（模型本身只吃 2,048 bp，技術上可以）。Wreath 也排除 chrX／chrY。預測目標是**中心 CpG 的甲基化變化**，所以 SV 要定義「中心 CpG」。
- 其他：repo 需要 Selene（`selene-sdk`）；也可以直接 `torch.load` 後自己餵 one‑hot。
- **Melody：** repo 已 clone；10 kb 輸入的 U‑Net，**權重與 hg38 FASTA 在 Google Drive**，本次沒取；速度 TBD（預期比 Wreath 慢數倍，因輸入長 5 倍）。

**G4 初判：運算門檻可過；「事件數 ≥100（SV 衍生與 small‑variant 衍生各）」取決於 G5。**

## P4. UXM 最低 CpG 數規則

- 片段至少 **4 個 CpG**（`-l`／`--rlen`，atlas 檔名 `l4` 代表 4；程式 `deduce_l_from_name` 接受 l3–l5）。超出標記邊界的片段先裁切，只算標記內的 CpG；缺值不計入 4。
- 標記本身（U250 實測）至少 **5 個 CpG**。
- U／M 門檻：deconvolution 用 U ≤25%、M ≥75%；建 atlas 區塊時用 15%／85%（Nature 補充資料與 Methods 兩處皆有）。→ 提案要選定。
- 來源：Loyfer et al., Nature 2023（s41586‑022‑05580‑6）Methods 與 Supplementary Information；repo `UXM_deconv/src/homog_mem.py`。

## P5. TCGA 450K 當腫瘤參考與 P2 覆蓋

- **真實來源：** TCGA／GDC 450K（Illumina Infinium HumanMethylation450）。CancerLocator 論文實際使用 TCGA 450K：breast 681、colon 290、kidney 522、liver 169、lung 809 個腫瘤樣本（Kang et al., Genome Biol 2017;18:53）。GDC 引用：Grossman et al., N Engl J Med 2016（引用格式於寫入提案前要再核對）。
- **450K probe 覆蓋**（hg38 manifest，Zhou 2017；`results/02_*`；450K 共 485,547 個 probe，13.2% 有 MASK_general）：

| Panel | n | ≥1 probe | ≥3 probe | ≥3 個未被 mask 的 probe |
|---|---|---|---|---|
| UXM U250 | 9,520 | 935（9.8%） | 100（**1.1%**） | 77（0.8%） |
| UXM U25 atlas | 900 | 113（12.6%） | 15（1.7%） | 11（1.2%） |
| cfMeDIP pan‑cancer hyper | 14,202 | 10,005（70.4%） | 2,073（14.6%） | 1,889（13.3%） |
| CancerLocator clusters | 42,374 | 100%（依定義 ≥3 probe） | 100% | — |

→ **TCGA 450K 對 UXM 幾乎不能用**（推測原因：UXM 標記多在 CGI 外，450K probe 設計偏向 CGI 與基因區）。UXM 的 P2 目標參考必須用 **Loyfer atlas 目標細胞型態本身**（與提案一致）。**P2 的腫瘤參考 panel 只有 CancerLocator 現實可行**（cfMeDIP 無 β；MethylScan 為計數；cfMethDB TBD）。
- 順帶：450K manifest 的 `MASK_snp5_common`（15.4% 的 probe）可直接當 array 線的 probe‑SNP 干擾旗標。

## P6. Liftover（G1）

腳本以端點 liftover，要求兩端落在同染色體、長度比 0.5–2×（`results/01_*`）：

| Panel | 方向 | 成功 | 比例 |
|---|---|---|---|
| UXM U250 | hg38→CHM13(hs1) | 9,489／9,520 | 99.7% |
| UXM U25 | hg38→hs1 | 895／900 | 99.4% |
| cfMeDIP pan‑cancer hyper | hg38→hs1 | 14,169／14,202 | 99.8% |
| CancerLocator | hg19→hg38 | 42,362／42,374 | 99.97% |
| CancerLocator | hg19→hs1 | 42,213／42,374 | 99.6% |

- 皆 ≥90%（G1 通過）；**失敗標記是否集中在多型區域（偏差）尚未分析**——這是 Aim 1 的偏差分析項目，不是 pass/fail 問題。
- 還沒做：MethylScan（沒座標）、CHM13→hg38 方向（PanCGI 特徵）。
- 另外：UXM U250 hg19 9,538 vs hg38 9,520，差 18 個，是 UXM 作者自己 liftover 的損失（可與我們的損失比對）。

## P7. 其他順手查到的

- **Rosenski 2026**（Nat Commun 17, s41467‑026‑71693‑5）：39 種純化細胞型態、>200 樣本的 **WGBS**（與 Loyfer atlas 同一類資料）；3,046,384 個 MAF≥1% SNP 測試後得到 33,574 個 ASM 區域（166 個普遍、19,548 個組織專一去甲基化、1,173 個組織專一新甲基化）→ 「Rosenski 各型態是 array 還是 WGBS」＝**WGBS**，已解決。
- **DeBias／MethylScan 血漿資料**：EGA 受控存取（EGAD00001015686，1,061 個血漿樣本），不可公開取得。
