# GermlineMark

Germline-variant audit of public cfDNA / tissue-of-origin methylation markers (O18 + O33).
Separate workstream from the closed AG2 stim-interaction study: never mix with repo-root
`scripts/`, `data/`, `results/`, `figures/`.

## Layout
- `proposals/` — proposal v1–v5 (current: `2026-12-08_..._v5.md/.docx`)
- `notes/` — `STATUS.md` (feasibility checklist), `feasibility_log.md` (dated), panel/download/probe notes
- `resources/panel_table.tsv` — panel × assay × polarity × size × build × P2 table (TBD allowed)
- `resources/beds/` — small derived panel BEDs (0-based half-open) + `SHA256SUMS`
- `scripts/` — analysis code for this project only (`10_slice_chr22_uxm.py` = vertical slice)
- `results/`, `figures/` — small tables / plots
- `data/` — local downloads, **gitignored**; only `data/MANIFEST.tsv` is committed (`python3 tools/make_manifest.py` regenerates it)
- `env/germline_env.yml` (+ `germline_env.lock.yml`) — pinned analysis env, separate from `sc_env`
- `deviations.md` — changes after the design freeze

## Environment
```bash
micromamba create -y -f env/germline_env.yml        # or: conda env create -f env/germline_env.yml
micromamba activate germline_env                    # bedtools, htslib/tabix, bcftools, liftOver, pysam, pyranges
# torch CPU only when Aim 3 starts:  pip install torch --index-url https://download.pytorch.org/whl/cpu
```
On the box the env lives at `/home/box/micromamba/envs/germline_env`. The older `.venv/` (torch CPU, pysam, pyliftover, openpyxl, matplotlib) still runs the Day‑1 scripts.

## Git rules
- Never commit `data/` (except `data/MANIFEST.tsv`), `*.gz`, `*.vcf*`, `*.bgz`, `*.tbi`, `*.zip`, `*.log`, `.venv/`, or any file > 5 MB.
- Enforced by a pre-commit hook. Install once per clone (from the repo root, which contains `germline-mark/`):
  ```bash
  ln -sf ../../germline-mark/tools/pre-commit-size-check.sh .git/hooks/pre-commit
  ```
  (If another pre-commit hook already exists, call this script from it instead.)
- Push only after the user's yes for that push (standing yes for this workstream sync as of 2026-12-08). Merging a PR needs an explicit yes. No force push.
- Pre-registration: after the 12/15 go/no-go, tag the frozen design (e.g. `prereg-2026-12-15`); later changes go to `deviations.md`.
