# sc-research

Single-cell clinical research project. Goal: publish a high-quality paper by end of 2026, with limited compute and token budget. Work smart, not broad.

## Goal

Identify a topic that is (1) doable with public data and free/low-cost compute, (2) scientifically important, and (3) not already well covered. Prefer analyses that can be shown with plots or simple tables. Do not train large foundation models from scratch.

## Phases

1. **Literature (first days / then weekly):** Read tightly related papers and write a short Traditional Chinese daily note. After a topic is chosen, literature review drops to about once a week.
2. **Topic lock:** Pick one gap from `topics.md` after enough reading. Scope it to public data + API or lightweight models.
3. **Analysis:** Reproducible scripts, figures, and tables. Daily progress updates while analysis is running.
4. **Write-up:** Methods, results, and a manuscript draft aimed at a computational or clinical-genomics venue.

## Code and data location — DECIDED 2026-11-12

Analysis runs on the box in `/workspace/sc-research/`. Code is pushed to https://github.com/JWYEH/sc-research (first push approved 2026-11-13). Topic: independent evaluation of AlphaGenome 2 on IBDverse sc-eQTL (primary), Natri_2024 lung (replication). A clone also lives on the user's Mac at `~/Documents/sc-research`.

Large downloads (IBDverse SuSiE files, etc.), `.venv/`, and compressed result tables stay local and are gitignored. The AlphaGenome API key is read from the `ALPHAGENOME_API_KEY` environment variable and is never committed.

## Files

- `README.md` — goal, phases, pending decisions
- `log.md` — dated work log
- `topics.md` — preliminary research-gap candidates (not locked)
- `scripts/` — analysis (01 fine-map summary, 02 AG2 smoke test, 03 AG2 conditions, 04 cell-type mapping, 05 eval set v1, 06 matched negatives -> eval set v2, 07 AG2 pilot, 08 pilot bootstrap CIs); run with `.venv/bin/python`
- `results/`, `figures/` — outputs; AG outputs are non-commercial and must not be used to train other ML models

## Ground rules

- Never invent papers, numbers, or citations. Use real links only.
- Daily reports in Traditional Chinese; keep them short.
- Prefer public datasets and existing APIs (e.g. AlphaGenome, non-commercial research use) over new large-scale training.
- AlphaGenome / AlphaGenome 2 are research-use only and are not validated for clinical or diagnostic use.
