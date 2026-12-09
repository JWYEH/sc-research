#!/usr/bin/env bash
# GermlineMark pre-commit hook: reject staged files >5 MB and forbidden patterns.
# Install (from repo root):  ln -sf ../../germline-mark/tools/pre-commit-size-check.sh .git/hooks/pre-commit
set -euo pipefail
MAX=$((5 * 1024 * 1024))
fail=0
while IFS= read -r -d '' f; do
  [ -f "$f" ] || continue
  sz=$(git cat-file -s ":$f" 2>/dev/null || stat -c %s "$f")
  if [ "$sz" -gt "$MAX" ]; then echo "REJECT (>5 MB, $sz bytes): $f"; fail=1; fi
  case "$f" in
    */.venv/*|.venv/*|*.vcf|*.vcf.gz|*.bgz|*.tbi|*.zip|*.log)
      echo "REJECT (forbidden pattern): $f"; fail=1 ;;
    germline-mark/data/*|data/*)
      case "$f" in */data/MANIFEST.tsv|data/MANIFEST.tsv) ;; *) echo "REJECT (data/ is local-only): $f"; fail=1 ;; esac ;;
  esac
  if [[ "$f" == *.gz ]]; then echo "REJECT (*.gz): $f"; fail=1; fi
  if git show ":$f" 2>/dev/null | grep -qE 'ALPHAGENOME_API_KEY *= *[A-Za-z0-9_-]{12,}'; then echo "REJECT (looks like an API key): $f"; fail=1; fi
done < <(git diff --cached --name-only --diff-filter=ACM -z)
if [ "$fail" -ne 0 ]; then echo "pre-commit: blocked. Unstage the files above (git restore --staged <file>)."; exit 1; fi
