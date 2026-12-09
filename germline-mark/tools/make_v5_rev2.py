# Second revision of v5 (2026-12-08, before freeze): line-anchored in-place edits (each anchor asserted).
# Run once from germline-mark/:  python3 tools/make_v5_rev2.py   (idempotence guard: refuses if already applied)
import re
P = "proposals/2026-12-08_methylation_germline_confounding_proposal_v5.md"
txt = open(P, encoding="utf-8").read()
assert "第二次修訂" not in txt, "rev2 already applied"
L = txt.split("\n")
R = {}   # 1-based line -> list of replacement lines
def rep(n, prefix, new):
    assert L[n-1].startswith(prefix), (n, L[n-1][:50])
    R[n] = new if isinstance(new, list) else new.split("\n")
def sub(n, old, new):          # in-line substring replacement on a (possibly already replaced) line
    cur = R.get(n, [L[n-1]])
    assert len(cur) == 1 and old in cur[0], (n, old)
    R[n] = [cur[0].replace(old, new)]

# ---- header / freeze line
sub(3, "v5 草稿，2026-12-08", "v5 凍結版，2026-12-08")
rep(8, "（中文：", L[7] + """

> **版本狀態（凍結宣告）：** 本版（v5，含 2026-12-08 第二次修訂）凍結為 git tag **`prereg-2026-12-15`**。凍結範圍＝終點定義（P1／P2 與各測定線版本）、頻率規則（A12）、UXM 片段分類（A13）、背景配對因子與 gate 結構。**之後的任何變更一律先記入 `deviations.md`，再重跑受影響的分析。** 12/15 go/no-go 只允許寫入 gate 數值（記為 deviations.md 的 gate 列），不得改終點定義或門檻。（待確認：tag 尚未建立，須在提交本版後由負責人建立；建立前此段為宣告。）""")

# ---- changelog
rep(10, "# Changes from v4", "# Changes from v4（v4 → v5，2026-12-08；含同日第二次修訂，見第 9 項）")
rep(19, "   - MethylScan＝", """   - MethylScan＝MSRE（HpaII CCGG、HhaI GCGC）＋EM-seq（cfDNA）＋hybrid capture〔PNAS 2025，Results「The MethylScan Method」；Methods「MethylScan Panel Design」「MethylScan Library Construction of Plasma and Tissue Samples」〕。MSRE 位點 SNP 為**捕獲層類別 R**，與 bisulfite A／B／C／D 分開、不互斥（見第 9 項 a 與附錄 A1b）。座標（Dataset S3，15,155 個 hg19 區域；起訖為 1-based 閉區間，每個 120 bp）已取得。""")
rep(20, "   - UXM：", """   - UXM：片段 ≥ 4 CpG；U／M 門檻採**文件預設**（U ≤ 25% 甲基化 CpG、M ≥ 75%；見第 9 項 b 與附錄 A13）。v5 初稿曾寫「15%／85%（建 atlas 時用）為敏感度」——**該說法有誤**：15／85 是 Loyfer 2023 為「未甲基化區域目錄」所用的門檻，不是反卷積門檻，已移除。""")
rep(21, "   - CancerLocator", """   - CancerLocator **歸入 bisulfite 線**（以應用測定＝血漿 cfDNA WGBS 歸線）；推導測定＝TCGA 450K array 只作註記與敏感度，不在主要結果重複計算（見第 9 項 c 與附錄 A14）。""")
rep(23, "8. **其他：**", "8. **其他：** 移除 pandoc `{=openxml}` 分頁區塊（GitHub 上顯示為原始文字）；參考文獻 10（AlphaGenome 2）、27（1000G 30×）、28（TCGA）已核對並補齊；新增 `deviations.md` 規則：可行性週的 pilot 命中率只能用來調 gate，不能改終點門檻；本版凍結為 git tag `prereg-2026-12-15`，之後的變更記入 `deviations.md`。")
rep(25, "（v3 → v4", """9. **第二次修訂（2026-12-08，凍結前；每項來源見附錄與 `notes/04_v5_revision_sources.md`）：**
   - **(a) MethylScan 的 MSRE 位點＝捕獲層類別 R。** 產生或破壞 HpaII／HhaI 辨識位點的變異造成片段**流失或多留**（缺失資料），**不是 β 位移**；指標＝「失去或獲得該片段的個體比例」；**P2 不適用**。讀出端（cfDNA 為 EM-seq；組織 gDNA 為 bisulfite）也成立，故 marker 內 CpG 仍照常分 A／B（C 探索性）。來源：PNAS 2025 Methods「MethylScan Panel Design」「MethylScan Library Construction…」「Profile Generation for the MethylScan Data」。直接引文見 `notes/04`。
   - **(b) UXM 門檻＝文件預設，不依效應量挑選。** k＝4 CpG／片段；U＝甲基化 CpG 比例 < 0.251（即 ≤ 25%）、M ＝ ≥ 0.75；來源：Loyfer 2023 Methods「UXM fragment-level deconvolution algorithm」，UXM_deconv commit `4a8740c`（`src/homog_mem.py`），wgbs_tools commit `6f24bed`（`src/python/homog.py`）。敏感度＝k ± 1（k＝3、5，門檻依 wgbstools 預設公式重算）。選擇已在任何主分析輸出之前寫下。
   - **(c) CancerLocator 依應用測定（血漿 WGBS）歸 bisulfite 線**；450K 推導側只作註記／敏感度。
   - **(d) 六項前次審查已逐項核對，v5 內一致：** ① 依極性的不利方向 P2（兩種情境）→ 附錄 A3、Fig 3；② 背景 (a) 的突變率配對 → 附錄背景段；③ gnomAD grpmax 群組排除＋AC ≥ 20＋PASS，1000G 僅 2,504 位無親緣 → A12；④ G1a／G1b → Gate 表；⑤ cfMethDB 依測定法拆分／不進主分析 → Panel 前置表；⑥ G0 期限 12/12 → Gate 表。本次另把殘留的「MAF > 1%」舊寫法（A1、A2、A4、A5 數處）改為「常見（A12）」。
   - **(e) 來源與待確認。** 新增主張附來源（論文＋章節，或 repo＋檔案／commit）；未確認者標「待確認」。
   - **(f) 凍結。** 本版凍結為 git tag `prereg-2026-12-15`；之後變更記入 `deviations.md`（已更新該檔的規則與初始列）。

（v3 → v4""")

# ---- background bullet (line 75)
rep(75, "- **可行性週 Day 1 已查實平台：**", """- **可行性週 Day 1 已查實平台：** MethylScan＝MSRE（HpaII／HhaI）＋EM-seq＋capture：讀出端與 bisulfite 同為 C→T 轉換讀法〔PNAS 2025 Methods「MethylScan Library Construction…」：cfDNA 用 NEBNext EM-seq；EM-seq 原理：Vaisvila 2021, Genome Res 31:1280，ref 33〕→ bisulfite 類（A／B 適用），**另加捕獲層類別 R**（附錄 A1b，酶切位點的得失不是 β 位移）；CancerLocator＝推導側 array（TCGA 450K）＋應用側 cfDNA WGBS〔Kang 2017, Genome Biol, Methods「Data collection」「Building features (CpG clusters)」〕→ **以應用測定歸 bisulfite 線**，array 側只作註記與敏感度（附錄 A14）；cfMethDB 為多測定法策展集合，不列為 panel（見 Panel 前置表）。""")

# ---- panel table rows
sub(91, "片段 ≥ 4 CpG |", "片段 ≥ 4 CpG；U ≤ 25%／M ≥ 75%（文件預設，A13） |")
rep(93, "| MethylScan", "| MethylScan（PNAS Dataset S3） | MSRE（HpaII／HhaI）＋EM-seq（cfDNA）＋capture；分子計數〔PNAS Methods〕 | hyper | 15,155 個 120-bp 區域；panel 設計要求 ≥ 4 CpG 且中間 80 bp（位置 21–100）內有 ≥ 1 個選定酶切位點 | hg19 | bisulfite 線：P1-perCpG（A／B）；**捕獲層：類別 R（失去／獲得片段的個體比例，A1b）** | 否（計數型；R 無 P2） |")
rep(94, "| CancerLocator", "| CancerLocator | **bisulfite 線（應用測定：血漿 cfDNA WGBS）**；推導測定＝TCGA 450K array（註記／敏感度，A14）〔Kang 2017〕 | mixed | 42,374 clusters（各含 ≥ 3 個 450K probe，±100 bp flank）；median 439 bp | hg19 | P1-perCpG（bisulfite A／B，主要結果只算一次）；array 版為敏感度 | 可：TCGA 450K（限 probe 覆蓋子集，本來即 100%） |")

# ---- stale statements
rep(144, "| CancerLocator（Panel", "| CancerLocator（Panel，bisulfite 線；應用測定＝血漿 WGBS，推導＝450K） | CpG clusters（hg19） | github.com/jasminezhoulab/CancerLocator | 小 |")
rep(166, "- CancerLocator、MethylScan、cfMethDB", "- ~~CancerLocator、MethylScan 的測定平台~~（12/8 已查實，見 Panel 前置表）；cfMethDB 各 DMC 紀錄的測定法與極性仍待確認（G0 期限 12/12；逾期不進主分析）。")
rep(170, "- UXM 對 fragment", "- ~~UXM 對 fragment 的最低 CpG 數規則~~（12/8 已確認：k＝4，由 atlas 檔名 `l4` 推得；見 A13）。**待確認：** MethylScan 流程中「沒有 MSRE 辨識位點的 read」如何計入 hypermethylated read（PNAS SI Appendix 未取得）。")
rep(216, "- **測定法混用：**", "- **測定法混用：** 三條線分開定義與報告；CancerLocator 依應用測定歸 bisulfite 線、不重複計數；MethylScan 的 MSRE 位點為獨立的捕獲層類別。平台已於 12/8 查實；G0 期限 12/12 仍適用於其餘未決項。")

# ---- Fig 3 caption
sub(193, "門檻版本（25/75 主、15/85 敏感度）", "門檻版本（文件預設 k＝4、U ≤ 25%／M ≥ 75% 為主；k＝3、5 為敏感度，A13）")

# ---- tag sentence
rep(244, "- **12/15：**", "- **12/15：** 依下表做 go/no-go，並把定案的 gate 數值寫入 `deviations.md`（gate 列）。**終點定義與門檻已隨本版凍結（git tag `prereg-2026-12-15`），12/15 不得更改。** 可行性週 pilot 命中率**只用來調 gate，不改終點門檻**；之後的任何改動記在 `deviations.md`。")

# ---- references
sub(279, "doi.org/10.1073/pnas.2518347123", "doi.org/10.1073/pnas.2518347123 ；PMC13080018（Results「The MethylScan Method」；Methods「MethylScan Panel Design」「MethylScan Library Construction of Plasma and Tissue Samples」「Profile Generation for the MethylScan Data」「Marker Selection and Predictive Model for Cancer Detection」）；Dataset S3＝pnas.2518347123.sd03.xlsx")
rep(295, "30. Zhou W", L[294] + """
31. UXM_deconv（Loyfer N, Kaplan T）：github.com/nloyfer/UXM_deconv，commit `4a8740ccb4e8316c8f8bd9e68a129439def1b1fd`（2026-11-19；`src/uxm.py` VERSION＝'0.1.0'；無 release tag）。檔案：`src/homog_mem.py`（`DEF_ATLAS`＝`supplemental/Atlas.U25.l4.hg19.tsv`、`deduce_l_from_name`、`wgbstools homog -f --rlen {rlen}`）、`src/deconv.py`。
32. wgbs_tools（Loyfer N, Kaplan T）：github.com/nloyfer/wgbs_tools，commit `6f24bed05ea3d5f0a2121a50e1abee2bf35edf9d`（2026-04-19；pyproject version 0.3.0）。檔案：`src/python/homog.py`（預設門檻公式）、`src/homog/homog.cpp`（`update_m2`：分箱 `[lo, hi)`）。
33. Vaisvila R, et al. Enzymatic methyl sequencing detects DNA methylation at single-base resolution from picograms of DNA. *Genome Res* 31, 1280–1289 (2021). doi.org/10.1101/gr.266551.120 ；PMC8256858（Abstract：TET2／T4-BGT 保護 5mC／5hmC，APOBEC3A 將未修飾 C 轉為 U）。
34. gnomAD help：Group maximum allele frequency（grpmax）。gnomad.broadinstitute.org/help/grpmax（v4 genomes 的 grpmax 排除 ami、asj、fin、rmi，且因群組太小不含 mid）；v4.1.1 Hail Table 註解：gnomad.broadinstitute.org/help/v4-hts。
35. Kang S, et al.（同 ref 16）Methods「Data collection」「Building features (CpG clusters)」：TCGA 450K 腫瘤與 87 個血漿 WGBS 樣本；42,374 個 CpG cluster。程式／清單：github.com/jasminezhoulab/CancerLocator。""")

# ---- leftover "MAF > 1%" wording
sub(312, "「帶有 MAF > 1% A 或 B 的 CpG 數／marker 內總 CpG 數」", "「帶有常見（A12 規則）A 或 B 的 CpG 數／marker 內總 CpG 數」")
sub(333, "受 MAF > 1% 破壞／新增 CpG 變異影響", "受常見（A12 規則）破壞／新增 CpG 變異影響")
sub(351, "（gnomAD MAF > 1% 位點中也在 1000G 出現者的比例）", "（gnomAD 常見位點〔A12 規則〕中也在 1000G 出現者的比例）")
sub(385, "同樣報告 MAF > 1% 與 > 5%。", "同樣依 A12 規則（AF > 1%）與敏感度（AF > 5%）報告。")

# ---- A1b (lines 316-320 + blank) rewrite
for n in range(316, 321): R[n] = []
rep(316, "## A1b.", """## A1b. MethylScan：捕獲層類別 R（MSRE 辨識位點；v5 修訂）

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
  - **R-loss rate＝至少一條單倍型「失去窗口內全部辨識位點」的個體比例**（窗口＝位置 21–100；辨識位點以參考序列 CCGG／GCGC 定義，起點在窗口內者；選定位點清單未公開，以窗口內全部位點代理，敏感度改用整個 120 bp）。主要指標。
  - R-partial rate（失去部分但仍有 ≥ 1 個位點）：探索性。
  - **R-gain rate＝至少一條單倍型在 120 bp 內新增辨識位點的個體比例**：探索性。
  - 另報 marker 層級二元旗標（含任一 A12 常見的 R 變異），與背景 (a) 比較（配對辨識位點數、CpG 數、CGI 狀態、突變率因子）。
- **P2 不適用於 R。** R 不假設方向（偽陽性或漏檢）；方向性待上述「計入規則」確認後才討論。
- **與 A／B 的關係：** R 是旗標，不佔用 A／B／C／D 的優先序。同一變異可同時是 R 與 A（例如 CCGG 的 CpG C>T）；marker 內的 CpG 一律照 A／B 分類，MethylScan 的 P1-perCpG 另報「A／B」與「A／B 或 R」兩版。
- 座標：Dataset S3 為 1-based 閉區間（end − start＝119 → 120 bp），liftover 到 hg38 前先轉 BED（0-based 半開）。""")
R[316].append("")

# ---- A2 UXM threshold line 353
rep(353, "- 套用 UXM 的 fragment 規則", "- 套用 UXM 的 fragment 規則（**預先宣告，見 A13**）：片段 ≥ 4 個 CpG（裁切到 marker 內再計數）；因 CpG 破壞而不合格的 fragment 不計入。U／M 門檻採 UXM／wgbstools **文件預設**（U ＜ 0.251 即 ≤ 25% 甲基化、M ≥ 75%）；敏感度＝k ± 1。")

# ---- appendix additions at the end
txt = "\n".join(x for i, l in enumerate(L, 1) for x in R.get(i, [l]))
txt = txt.rstrip("\n") + """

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

- **歸線依據＝應用測定（cfDNA 的量測方式）：** CancerLocator 的測試資料是血漿 cfDNA 的 WGBS（Chan 2015、Sun 2015 公開資料與作者自產 9 個樣本，87 個血漿樣本），特徵＝cluster 平均甲基化。〔Kang 2017, Genome Biol, Methods「Data collection」「Cell-free DNA isolation and whole-genome bisulfite sequencing」。〕→ **歸 bisulfite 線**，主要結果（P1-perCpG：A／B）只計一次。
- **推導測定＝TCGA 450K array：** cluster 邊界由 450K probe 定義（各 probe 上下游 100 bp flank 重疊者合併；每 cluster ≥ 3 個 probe；共 42,374 個）。〔同上，「Building features (CpG clusters)」。〕這只作註記與**敏感度分析**：把 array 線指標（Chen 2013 多型 CpG、probe 結合位點 SNP）限於 cluster 內的 probe CpG 另行報告，**不併入主要結果、不與 bisulfite 版相加或重複計數**。
- P2：腫瘤參考＝TCGA 450K（限 probe 覆蓋子集；cluster 本來即由 probe 定義，覆蓋率 100%）；P2 本身是 bisulfite 型，不屬於推導側的 array 指標。
- **待確認：** cluster 平均 β 在 WGBS 側是否涵蓋 cluster 內全部 CpG，或只用 probe 位置的 CpG（論文寫「all CpG sites located within this region have the same average methylation level」，可讀為全部 CpG）；影響 P1-perCpG 的分母。
"""
open(P, "w", encoding="utf-8").write(txt + "\n")
print("ok", len(txt))
