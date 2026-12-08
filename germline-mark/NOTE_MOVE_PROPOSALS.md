# Note for git layout cleanup (2026-12-08)

On the Mac clone (`~/Documents/sc-research`), `proposals/` currently sits at the **repo root** (untracked).
Those files should be **moved into `germline-mark/proposals/`** (the copy here already contains v1–v4),
then the root-level `proposals/` removed, so GermlineMark does not mix with the old AG2/stim project.
Nothing was committed or pushed from the Mac by this sync.
