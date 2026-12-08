# GermlineMark (O18+O33)

Separate methylation workstream. GermlineMark asks how much germline variation directly or indirectly confounds public cfDNA and tissue-of-origin methylation markers, stratified by assay. It is independent of the closed stim-interaction study at the repository root (`scripts/`, `results/`, `figures/`, `topics*.md`, `log.md`). Do not mix files between the two.

## Layout

- `proposals/` — proposal drafts (v1–v4)
- `notes/` — status and working notes
- `scripts/` — analysis code
- `results/` — tables and other outputs
- `figures/` — plots
- `data/` — local downloads only; never committed

## Git rules

Never commit:

- `data/`
- `*.gz`
- `*.log`
- `.venv/`
- files larger than 5 MB

Large downloads, environments, and logs stay on the research box.
