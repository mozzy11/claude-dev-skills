"""Carry a clean review across base-branch merges, so an update-branch does not unreview a PR.

Usage: python3 -I carry_review.py [--dry-run] <pr number> [<pr number> ...]

A review counts only for the head it saw (prs.current_review). kick_ci.py's
update-branch moves every head, and on 2026-12-07 that left 47 reviewed PRs
in N ("not processed") until the reviews were re-recorded by hand. For each
PR: take the latest clean review (this run's record, else the ledger's last
review), and record it again on the current head when every commit since is
a merge (no author commit outside the base branch) and the PR's own patch,
diffed from its merge-base with the base branch, is unchanged: the same
patch-id, or the same changed lines with only context moved. Anything else
prints the reason and records nothing: those PRs need a re-review.
"""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prs  # noqa: E402

REPO = "/Users/mosesmutesasira/Desktop/DEV/Projects/OpenELIS/develop/OpenELIS-Global-2"


def git(*args, inp=None):
    return subprocess.run(["git", "-C", REPO, *args], capture_output=True, text=True, input=inp).stdout


def own_diff(sha, base):
    return git("diff", git("merge-base", base, sha).strip(), sha)


def patch_id(diff):
    out = git("patch-id", "--stable", inp=diff).split()
    return out[0] if out else ""


def changed_lines(diff):
    return [line for line in diff.splitlines() if line.startswith(("+", "-"))]


def main(argv):
    dry = "--dry-run" in argv
    numbers = [a for a in argv if a.isdigit()]
    cfg = prs.load_config()
    st = prs.State(cfg)
    run = (st.open_run() if dry else st.require_run()) or {"prs": {}}
    ledger = st.ledger()
    repo = cfg["repos"][0]
    git("fetch", "-q", "upstream", "develop")
    base = "upstream/develop"
    for n in numbers:
        key = prs.key_of(repo, int(n))
        rec = run["prs"].get(key) or {}
        last = ((ledger["prs"].get(key) or {}).get("reviews") or [{}])[-1]
        if rec.get("review"):
            result, old = rec["review"], rec.get("review_sha")
        else:
            result, old = last.get("result"), last.get("sha")
        if result != "clean" or not old:
            print(f"#{n}: no clean review to carry (latest: {result})")
            continue
        git("fetch", "-q", "upstream", f"+pull/{n}/head:refs/review/pr{n}")
        head = git("rev-parse", f"refs/review/pr{n}").strip()
        if head == old:
            print(f"#{n}: head unchanged since the clean review")
            continue
        own = [c for c in git("log", "--format=%H %P", f"{old}..{head}", f"^{base}").splitlines() if len(c.split()) < 3]
        if own:
            print(f"#{n}: {len(own)} author commit(s) since the review at {old[:10]}: re-review")
            continue
        d_old, d_new = own_diff(old, base), own_diff(head, base)
        if d_old and patch_id(d_old) == patch_id(d_new):
            how = "identical (patch-id)"
        elif d_old and changed_lines(d_old) == changed_lines(d_new):
            how = "identical in its changed lines (only context moved)"
        else:
            print(f"#{n}: the PR's own patch changed since the review at {old[:10]}: re-review")
            continue
        note = f"head {head[:10]} only adds merges of the base branch since the clean review at {old[:10]}; the PR's own patch is {how}"
        if dry:
            print(f"#{n}: would carry: {note}")
            continue
        summary = (rec.get("summary") + "; " if rec.get("summary") else "") + note
        r = subprocess.run(["python3", "-I", str(prs.HERE / "prs.py"), "record", key, "--review", "clean",
                            "--sha", head, "--summary", summary], capture_output=True, text=True)
        print(f"#{n}: carried the clean review to {head[:10]} ({how}); {(r.stdout or r.stderr).strip().splitlines()[-1]}")


if __name__ == "__main__":
    main(sys.argv[1:])
