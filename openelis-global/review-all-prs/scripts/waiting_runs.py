"""Find open PRs the run has not reached and PR heads with runs awaiting approval.

    python3 -I waiting_runs.py [--repo owner/name]

Two lists, read against the newest run in the state directory:

NEW      open PRs that are not in the run: opened (or reopened) after its
         inventory. Excluded authors are marked; every other one gets a review
         in this run like the rest (user, 2026-11-25: "please review all PRs,
         except from the core team").
WAITING  open PRs whose current head has workflow runs in action_required,
         with the age of the oldest. Under a day: `prs.py approve-runs <n>`.
         Older: `kick_ci.py <n>` (update-branch, approve, carry the review),
         because day-old runs build a stale merge ref.

2026-12-16, run 20261216-054147: #5540 and #5542 were opened mid-run and only
an ad hoc check found them; #5474, #5468 and #5391 had sat a day with their
runs waiting for approval.
"""
import argparse
import datetime
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def gh(args):
    return subprocess.run(["gh"] + args, check=True, capture_output=True, text=True).stdout


def load_config():
    sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "shared"))
    import paths
    return paths.load_config(os.path.join(HERE, "..", "config.json"))


def newest_run(state_home):
    runs = os.path.join(state_home, "runs")
    dirs = sorted(d for d in os.listdir(runs) if os.path.exists(os.path.join(runs, d, "run.json")))
    if not dirs:
        return None
    with open(os.path.join(runs, dirs[-1], "run.json")) as fh:
        return json.load(fh)


def excluded_logins(cfg):
    logins = {e["login"].lower() for e in cfg.get("excluded_authors", [])}
    logins.add(cfg.get("self_login", "").lower())
    return logins


def waiting_runs(repo):
    out = gh(["api", "--paginate", f"repos/{repo}/actions/runs?status=action_required&per_page=100",
              "--jq", ".workflow_runs[]|[.head_sha,.name,.created_at]|@tsv"])
    by_sha = {}
    for line in out.splitlines():
        sha, name, created = line.split("\t")
        by_sha.setdefault(sha, []).append((name, created))
    return by_sha


def age_hours(stamp, now):
    then = datetime.datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    return (now - then).total_seconds() / 3600


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repo")
    args = parser.parse_args()
    cfg = load_config()
    repo = args.repo or cfg["repos"][0]
    run = newest_run(cfg["state_home"])
    in_run = {k.rsplit("#", 1)[1] for k in (run or {}).get("prs", {}) if k.startswith(repo + "#")}
    skip = excluded_logins(cfg)
    prs = json.loads(gh(["pr", "list", "--repo", repo, "--state", "open", "--limit", "500",
                         "--json", "number,headRefOid,author,title,createdAt,isDraft"]))
    print(f"run {(run or {}).get('id', '-')}: {len(in_run)} PRs; {len(prs)} open")
    for pr in prs:
        if str(pr["number"]) in in_run:
            continue
        who = pr["author"]["login"]
        mark = "excluded" if who.lower() in skip else ("draft" if pr["isDraft"] else "review")
        print(f"NEW\t#{pr['number']}\t{mark}\t{who}\t{pr['createdAt']}\t{pr['title'][:70]}")
    now = datetime.datetime.now(datetime.timezone.utc)
    by_sha = waiting_runs(repo)
    for pr in prs:
        runs = by_sha.get(pr["headRefOid"])
        if not runs:
            continue
        who = pr["author"]["login"]
        if who.lower() in skip:
            continue
        hours = max(age_hours(c, now) for _, c in runs)
        step = "kick_ci.py" if hours >= 24 else "prs.py approve-runs"
        names = ",".join(sorted({n for n, _ in runs}))
        where = "in-run" if str(pr["number"]) in in_run else "new"
        print(f"WAITING\t#{pr['number']}\t{where}\t{who}\t{hours:.0f}h\t{step}\t{names}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
