#!/bin/sh
# Remove fix clones whose HEAD is already contained in the PR's head on GitHub.
# Usage: prune-clones.sh <pr>...
set -u
HERE=$(cd "$(dirname "$0")" && pwd -P)
W=$(python3 -I "$HERE/../../../shared/paths.py" work) || exit 1
D=$W/review-all-prs/checkouts
for n in "$@"; do
  C="$D/OpenELIS-Global-2-$n"
  [ -d "$C" ] || { echo "#$n: no clone"; continue; }
  L=$(git -C "$C" rev-parse HEAD 2>/dev/null) || { echo "#$n: no HEAD, kept"; continue; }
  if [ -n "$(git -C "$C" status --porcelain --untracked-files=no 2>/dev/null)" ]; then
    echo "#$n: uncommitted changes, kept"; continue
  fi
  H=$(gh pr view "$n" --repo DIGI-UW/OpenELIS-Global-2 --json headRefOid --jq .headRefOid)
  S=$(gh api "repos/DIGI-UW/OpenELIS-Global-2/compare/$L...$H" --jq .status 2>/dev/null)
  case "$S" in
    ahead|identical) rm -rf "$C" && echo "#$n: $S, removed ($L in $H)";;
    *) echo "#$n: compare $L...$H = ${S:-error}, kept";;
  esac
done
