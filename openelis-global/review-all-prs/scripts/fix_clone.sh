#!/bin/sh
# fix_clone.sh <pr number> : the section 5c clone for pushing fixes to a PR branch, every step included
# (shared objects, cleanup registration, fork and upstream remotes, a tracking branch for the
# pre-push gate's @{u} diff, and the frontend node_modules link the gate's prettier needs).
# Re-running it on an existing clone keeps local commits: it only fetches and links what is missing.
set -eu
N=$1
HERE=$(cd "$(dirname "$0")" && pwd -P)
R=$(python3 -I "$HERE/../../../shared/paths.py" app) || exit 1
W=$(python3 -I "$HERE/../../../shared/paths.py" work) || exit 1
D=$W/review-all-prs/checkouts/OpenELIS-Global-2-$N
INFO=$(gh pr view "$N" --repo DIGI-UW/OpenELIS-Global-2 --json headRepository,headRepositoryOwner,headRefName --jq '.headRepositoryOwner.login + "/" + .headRepository.name + " " + .headRefName')
HREPO=${INFO% *}
BR=${INFO#* }
[ -d "$D" ] || git clone -q --shared --no-checkout "$R" "$D"
[ ! -x "$W/bin/session-track.sh" ] || "$W/bin/session-track.sh" dir "$D" >/dev/null
git -C "$D" remote get-url fork >/dev/null 2>&1 || git -C "$D" remote add fork "https://github.com/$HREPO.git"
git -C "$D" remote get-url upstream >/dev/null 2>&1 || git -C "$D" remote add upstream https://github.com/DIGI-UW/OpenELIS-Global-2.git
git -C "$D" fetch -q fork "$BR"
git -C "$D" fetch -q upstream develop
# origin is the shared checkout, which keeps no current develop branch; repo tests and checks that
# diff against origin/develop (check-liquibase-changelogs.py) read today's develop through this ref.
git -C "$D" update-ref refs/remotes/origin/develop refs/remotes/upstream/develop
if git -C "$D" rev-parse --verify -q "refs/heads/$BR" >/dev/null; then
  git -C "$D" checkout -q "$BR"
else
  git -C "$D" checkout -q -b "$BR" --track "fork/$BR"
fi
[ -e "$D/frontend/node_modules" ] || ln -s "$R/frontend/node_modules" "$D/frontend/node_modules"
echo "$D: $BR tracking fork/$BR at $(git -C "$D" rev-parse --short HEAD); node_modules linked"
