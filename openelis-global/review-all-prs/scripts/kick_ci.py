"""Give a fork PR a fresh CI run: update-branch when it can merge, then approve the new head's waiting runs.

When the head moved, carry_review.py carries the PR's clean review to the new head if
only base merges landed and the PR's own patch is unchanged.

Usage: python3 -I kick_ci.py <pr number> [<pr number> ...]
"""
import json
import subprocess
import sys
import time
from pathlib import Path

REPO = "DIGI-UW/OpenELIS-Global-2"
HERE = Path(__file__).resolve().parent
PRS = str(HERE / "prs.py")
CARRY = str(HERE / "carry_review.py")


def sh(args):
    return subprocess.run(args, capture_output=True, text=True)


def head(n):
    """The PR's head and mergeable state. gh sometimes answers with nothing, or with text that
    is not JSON, under a busy queue (2026-12-21: two waves of 38 stopped on an empty reply;
    2026-12-25: a wave died on a JSONDecodeError), so retry both before failing."""
    out = ""
    for attempt in range(4):
        out = sh(["gh", "pr", "view", n, "--repo", REPO, "--json", "headRefOid,mergeable"]).stdout
        try:
            return json.loads(out)
        except ValueError:
            time.sleep(5 * (attempt + 1))
    raise SystemExit(f"#{n}: gh pr view gave no JSON four times ({out.strip()[:120]!r}); rerun kick_ci.py from #{n}")


for n in sys.argv[1:]:
    before = head(n)
    if before["mergeable"] == "CONFLICTING":
        print(f"#{n}: conflicts with develop, no CI kick")
        continue
    # A head that already holds develop never moves; waiting for it cost 5 minutes each
    # (2026-12-28: #5491 and #4530, whose conflicts had just been resolved).
    behind = sh(["gh", "api", f"repos/{REPO}/compare/develop...{before['headRefOid']}", "--jq", ".behind_by"]).stdout.strip()
    if behind == "0":
        up = subprocess.CompletedProcess([], 0, "already holds develop", "")
    else:
        up = sh(["python3", "-I", PRS, "update-branch", f"{REPO}#{n}"])
    print(f"#{n}: {(up.stdout or up.stderr).strip()[:160]}", flush=True)
    if "conflicts" in (up.stdout or "") + (up.stderr or ""):
        print(f"#{n}: conflicts with develop (GitHub had not computed it yet), no CI kick")
        continue
    moved = "merged the base branch" in (up.stdout or "") or "rebase" in (up.stdout or "")
    end = time.time() + 300
    runs, h = [], before["headRefOid"]
    while time.time() < end:
        h = head(n)["headRefOid"]
        if moved and h == before["headRefOid"]:
            time.sleep(10)
            continue
        runs = json.loads(sh(["gh", "api", f"repos/{REPO}/actions/runs?head_sha={h}"]).stdout or "{}").get("workflow_runs", [])
        if sum(1 for r in runs if r["conclusion"] == "action_required") >= 3 or any(r["name"] == "01 - Backend" and r["status"] != "completed" for r in runs):
            break
        time.sleep(15)
    ap = sh(["python3", "-I", PRS, "approve-runs", f"{REPO}#{n}"])
    print(f"#{n}: head {h[:10]}; {ap.stdout.strip().replace(chr(10), '; ')[:300]}")
    if h != before["headRefOid"]:
        cr = sh(["python3", "-I", CARRY, n])
        print((cr.stdout or cr.stderr).strip()[:300])
    runs = json.loads(sh(["gh", "api", f"repos/{REPO}/actions/runs?head_sha={h}"]).stdout or "{}").get("workflow_runs", [])
    missing = [w for w in ("01 - Backend", "02 - Frontend", "03 - E2E") if w not in {r["name"] for r in runs}]
    if missing:
        print(f"#{n}: GitHub created no {', '.join(missing)} run on {h[:10]}; kick again later "
              "(2026-11-26: four heads sat with a required checkpoint missing for a day)")
