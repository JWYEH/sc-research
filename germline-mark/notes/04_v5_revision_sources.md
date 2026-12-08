# 04 — v5 第二次修訂的來源與引文（2026-12-08）

修訂檔：`proposals/2026-12-08_methylation_germline_confounding_proposal_v5.md`（原地改；修訂前備份在 `data/misc/v5src/v5_before_rev2.md`，不進 git）。
套用腳本：`tools/make_v5_rev2.py`（行錨定，有 assert，只能套一次）。docx 以 `pandoc … -o …docx` 重生，再跑 `/workspace/sc-research/tools/fix_docx_widths.py`。

## (a) MethylScan：酶、位點、讀出端（PNAS 2025，doi 10.1073/pnas.2518347123；PMC13080018）

來源頁：`https://pmc.ncbi.nlm.nih.gov/articles/PMC13080018/`（全文已存 `data/misc/v5src/pmc_methylscan.txt`，不進 git）。補充檔 Dataset S3＝`pnas.2518347123.sd03.xlsx`（本機 `data/methylscan/`）。

| 要點 | 章節 | 原文（節錄） |
|---|---|---|
| 酶與位點 | Results「The MethylScan Method」 | "we search for 120-bp regions that satisfy the following criteria: 1) contains at least one recognition site for the MSREs HpaII (CCGG) or HhaI (GCGC), 2) contains at least 4 CpG sites, 3) shows consistent hypomethylation at CpG sites within background cfDNA" |
| 機制：切開後無法擴增 | 同上（Fig. 2B 說明段） | "the input cfDNA or sheared genomic DNA (gDNA) is ligated to the standard barcoded adapter, followed by digestion with the MSREs HpaI and HhaI. Next, the cfDNA will be converted using the enzymatic EM-seq conversion module … Note that only undigested cfDNA fragments still have adapters on both ends and can be amplified." （**原文把 HpaII 寫成 "HpaI"**，同篇其他處皆 HpaII，視為筆誤） |
| 選位點與位置規則 | Methods「MethylScan Panel Design」 | "we selected 568,995 cutting sites (CCGG or GCGC) that are consistently hypomethylated (β-value < 0.2) in ≥90% of 48 WGBS WBC gDNA samples or ≥90% of 30 WGBS cfDNA samples. … 1) contains at least 4 CpG sites, 2) contains at least 1 selected cutting site in the middle 80 bp regions (position 21 to 100), and 3) 24mer methylome mappability score >0.8." |
| 讀出端＝轉換法（兩者都適用） | Methods「MethylScan Library Construction of Plasma and Tissue Samples」 | "Before the first PCR amplification, the gDNA samples were subjected to bisulfite conversion by QIAGEN Epitect kit, and cfDNA samples were subjected to enzymatic conversion by NEBNext enzymatic methyl-seq kit." |
| 組織不做 MSRE | Results（tissue 段） | "Because there is no heavy background from blood cells in the tissue, we omitted the MSRE digestion step." |
| read 計數規則 | Methods「Profile Generation for the MethylScan Data」 | "we extracted each hypermethylated read in each target region that satisfies the following criteria: 1) it overlaps with at least 30% of the 120 bp target regions, 2) its MSRE cutting sites are hypermethylated, and 3) its α value ≥0.8." |
| 15,155 的來源 | Methods「Marker Selection and Predictive Model for Cancer Detection」 | "we combined the top N = 5,000 differential target regions of each cancer type as the final marker set … resulting in 15,155 markers" |
| 完整 panel | Results「The MethylScan Method」 | "The final panel contains 154,028 regions of 120-bp, covering 1,600,725 CpG sites." |

**結論（寫進 v5 A1b）：** 酶＝HpaII（CCGG）、HhaI（GCGC）；cfDNA 讀出端為 EM-seq（組織 gDNA 為 bisulfite），所以 marker 內 CpG 仍分 A／B；MSRE 位點的得失是獨立的捕獲層類別 R（指標＝失去／獲得片段的個體比例，無 P2）。EM-seq 的讀法（未修飾 C→U→T；5mC/5hmC 受保護讀成 C）引 Vaisvila 2021（Genome Res 31:1280；PMC8256858）。

**Dataset S3 座標慣例（順手解決 Day 1 的疑問）：** 15,155 列，每列 end − start ＝ 119（全部），所以是 **1-based 閉區間，長度 120 bp**（不是 119 bp）。轉 BED：`start-1, end`。

**待確認：**
1. 沒有任何 MSRE 辨識位點的 read 如何被計入「hypermethylated read」——主文只寫 "its MSRE cutting sites are hypermethylated"；SI Appendix（`pnas.2518347123.sapp.pdf`）未取得，PMC/bioRxiv 類頁面對本機請求回 bot 檢查。因此 v5 不對 R 的方向（偽陽性／漏檢）下結論。
2. 「選定的 568,995 個切位點」清單是否公開（我只看到 Dataset S3 的 15,155 區域）。v5 以「窗口 21–100 內全部 CCGG／GCGC」代理，並以整個 120 bp 當敏感度。
3. 辨識位點的「窗口內」定義（位點起點或整個 4-mer 在窗口內）。v5 寫「起點在窗口內」，需在程式實作時固定。

## (b) UXM 預設門檻與版本

| 項目 | 值 | 來源 |
|---|---|---|
| 每片段最少 CpG（k） | **4** | UXM_deconv `src/homog_mem.py` 第 19 行 `DEF_ATLAS = …/supplemental/Atlas.U25.l4.hg19.tsv`；`deduce_l_from_name`（第 256 行起）由檔名的 `l4` 推得 rlen＝4（help：「minimal CpGs per read required to consider the read. By default this value is deduced from the atlas name」）。論文 Methods「UXM fragment-level deconvolution algorithm」："Here we used k = 4 and thresholds of less than or equal to 25% methylated CpGs for U reads, and more than or equal to 75% methylated CpGs for M reads." |
| UXM 如何呼叫 wgbstools | `wgbstools homog -f --rlen {rlen} -b … --prefix …`（**不傳 `--thresholds`**） | `src/homog_mem.py` 第 163 行 |
| 門檻公式 | `th1 = round(1-(l-1)/l,3)+0.001`、`th2 = round((l-1)/l,3)`，分箱 `0, th1, th2, 1` | wgbs_tools `src/python/homog.py` 第 102–104 行 |
| 分箱語意 | `meth = nrC/(nrC+nrT)`；`meth >= range[i] && meth < range[i+1]`；`nrC+nrT < min_cpgs` 者捨棄 | wgbs_tools `src/homog/homog.cpp` 第 165–175 行（`update_m2`） |
| **k＝4 的實際值** | th1＝0.251、th2＝0.75 → **U：m ＜ 0.251（即 ≤ 25%）、M：m ≥ 0.75、X：其間** | 由上列公式算得（python 驗算：k=3→0.334／0.667；k=4→0.251／0.75；k=5→0.201／0.8） |
| 未用 `--inclusive` | 片段先裁切到 marker 內再計 CpG | `homog.py` 第 61–69 行（`ctool_wrap` 只在 `inclusive` 時加旗標） |
| **版本** | **UXM_deconv：`4a8740ccb4e8316c8f8bd9e68a129439def1b1fd`**（main HEAD，2026-11-19，"plot: use matplotlib.colormaps…"；`src/uxm.py` VERSION＝'0.1.0'；repo 無 release tag）。**wgbs_tools：`6f24bed05ea3d5f0a2121a50e1abee2bf35edf9d`**（main HEAD，2026-04-19；pyproject version 0.3.0）。以 `git ls-remote` 與淺 clone 取得（clone 在 `data/misc/v5src/`，不進 git）。 | |
| 本機 `data/uxm/` 是否同版 | `Atlas.U25.l4.hg38.tsv`、`Markers.U250.hg38.tsv` 與該 commit 的檔案 `cmp` 完全相同 | 本次驗證 |

**±1 敏感度（v5 A13 的精確定義）：** k ∈ {3, 5}；門檻用同一個 wgbstools 公式重算（k=3：U<0.334／M≥0.667；k=5：U<0.201／M≥0.8），即每種 k 都是「至多 1 個不一致 CpG」的規則；不另挑數值。主結論只依 k=4。

**更正：** v5 初稿把「15%／85%」寫成建 atlas 的門檻並列為敏感度——錯。Loyfer 2023 Methods「A catalogue of unmethylated loci and putative enhancers for each cell type」：fragments with ≥4 CpGs classified "U (fragment-level methylation 15% or less), M (at least 85%)… using 'wgbstools homog --threshold .15,.85'"，那是「未甲基化區域目錄」用的。已從 v5 移除。

**預先宣告時序：** `scripts/10_slice_chr22_uxm.py` 只算 P1（沒有 U/M 分類，已 grep 確認無門檻／rlen 參數），所以選擇不受任何輸出影響。

**待確認：** 論文 Supplementary Table 4 對 1,232／1,246 個 marker 與 repo 900／9,520 的落差。

## (c) CancerLocator（Kang 2017, Genome Biol；PMC5364586）

- 測試資料＝血漿 cfDNA WGBS：Methods「Data collection」"The public methylation data of plasma cfDNA samples are from Chan et al. [19] and Sun et al. [21]. The two datasets include the WGBS data of plasma samples … We used only the normal, HBV, and breast/liver/lung cancer patients in our study, for a total of 87 plasma samples."；另「Cell-free DNA isolation and whole-genome bisulfite sequencing」（9 個自產樣本，Zymo EZ-DNA-Methylation-GOLD）。
- 推導側＝TCGA 450K：同節 "The majority of tumor methylation profiles in TCGA were assayed using the Infinium HumanMethylation450 microarray."；「Building features (CpG clusters)」："we define the region 100 bp up- and downstream as its flanking region … only those CpG clusters containing at least three CpGs covered by microarray probes are used … This procedure yielded 42,374 CpG clusters".
- 歸線：應用測定＝WGBS → bisulfite 線；450K 側只作註記／敏感度（v5 A14）。
- **待確認：** cluster 平均 β 在 WGBS 側用 cluster 內全部 CpG 或只用 probe CpG（論文假設 flank 內所有 CpG 同一平均甲基化，可讀為全部）。

## (d) 六項舊審查項目的核對（v5 內位置）

| 項目 | 在 v5 的位置 | 一致性 |
|---|---|---|
| 依極性的不利方向 P2，兩種情境都報告 | Changes §1；Aim 1 P2 bullet；Fig 3；A5「兩種情境」 | 一致 |
| 背景 (a) 突變率配對（血液 β、精子 β、trinucleotide、gnomAD 預期變異率） | Changes §2；A8「(a) 的突變率因子」；風險段 | 一致 |
| gnomAD grpmax 排除（ami、asj、fin、mid、remaining）＋AC ≥ 20＋PASS；1000G 僅 2,504 無親緣 | Changes §3；A12；ref 29、34 | 一致；**本次修正殘留的舊寫法**「MAF > 1%」於 A1（P1-perCpG）、A3（富集法版）、A5（聯合過濾）、A7（MAF 篩選）各一處。gnomAD 官方說明：genomes 的 grpmax 排除 ami、asj、fin、rmi，並因群組太小不含 mid（`gnomad.broadinstitute.org/help/grpmax`）。 |
| G1a／G1b 拆分 | Changes §5；Gate 表；A6 | 一致（G1b 不降級 Layer 1） |
| cfMethDB 依測定法拆分／不進主分析 | Changes §6；Panel 前置表；資料表 | 一致；cfMethDB 紀錄層級的測定法仍待確認 |
| G0 期限 12/12 | Changes §6；Gate 表 G0 | 一致 |

## (e) 仍待確認（彙整）
1. MethylScan：無辨識位點 read 的計入規則；選定切位點清單是否公開；窗口定義細節（SI Appendix 未取得）。
2. UXM：Supplementary Table 4 的 marker 數落差（1,232／1,246 vs 900／9,520）。
3. CancerLocator：cluster 平均 β 的 CpG 範圍。
4. cfMethDB：各 DMC 紀錄的測定法與極性。
5. git tag `prereg-2026-12-15`：尚未建立（我沒有 commit／push）。
6. HPRC2 逐 SV–DMR 表：見 `03_hprc2_table_search.md`。
