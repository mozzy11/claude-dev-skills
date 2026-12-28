"""Build the validate-issues worklist and batch files for one run.

Usage: python3 worklist.py [--run <run-id>] [--all]

Fetches every open issue, keeps the ones that are on no project (or, without
the read:project scope, the ones the ledger has not placed), drops the ones a
past run decided and nobody touched since, marks core authors and core
approval signals, and writes core batches (K1..) before contributor batches
(C1..) into <state_home>/<run-id>/. --all ignores the ledger.
"""
import datetime
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "shared"))
import paths  # noqa: E402

CFG = paths.load_config(os.path.join(HERE, "..", "config.json"))
OWNER, NAME = CFG["repo"].split("/")

FIELDS = """number id url title body createdAt updatedAt lastEditedAt author{login} authorAssociation
labels(first:15){nodes{name}} assignees(first:5){nodes{login}}
comments(last:10){totalCount nodes{author{login} authorAssociation createdAt body url}}
timelineItems(last:60,itemTypes:[CROSS_REFERENCED_EVENT,ASSIGNED_EVENT,LABELED_EVENT]){nodes{__typename
 ... on CrossReferencedEvent{source{__typename ... on PullRequest{number state mergedAt title author{login}} ... on Issue{number state title}}}
 ... on AssignedEvent{actor{login} assignee{... on User{login}}}
 ... on LabeledEvent{actor{login} label{name}}}}"""
PROJ = "projectItems(first:10){totalCount nodes{project{number title}}}"


def gh(args, check=True):
    r = subprocess.run(["gh"] + args, capture_output=True, text=True)
    if check and r.returncode:
        raise SystemExit(r.stderr.strip())
    return r


def fetch(with_projects):
    q = ("query($c:String){repository(owner:\"%s\",name:\"%s\"){issues(states:OPEN,first:40,after:$c,"
         "orderBy:{field:CREATED_AT,direction:ASC}){pageInfo{hasNextPage endCursor} nodes{%s %s}}}}"
         % (OWNER, NAME, FIELDS, PROJ if with_projects else ""))
    out, cur = [], None
    while True:
        args = ["api", "graphql", "-f", "query=" + q] + (["-f", "c=" + cur] if cur else [])
        r = gh(args, check=False)
        if r.returncode:
            if with_projects and "read:project" in (r.stderr + r.stdout):
                return None
            raise SystemExit(r.stderr.strip() or r.stdout.strip())
        page = json.loads(r.stdout)["data"]["repository"]["issues"]
        out += page["nodes"]
        if not page["pageInfo"]["hasNextPage"]:
            return out
        cur = page["pageInfo"]["endCursor"]


def org_members():
    r = gh(["api", "--paginate", f"orgs/{CFG['project']['owner']}/members", "--jq", ".[].login"])
    return set(r.stdout.split())


def slim(i, core):
    login = (i["author"] or {}).get("login") or "ghost"
    is_core = login in core or i["authorAssociation"] in CFG["core_associations"]
    refs, signals = [], []
    for e in i["timelineItems"]["nodes"]:
        t = e["__typename"]
        if t == "CrossReferencedEvent":
            s = e.get("source") or {}
            if s.get("__typename") == "PullRequest":
                refs.append({"pr": s["number"], "state": s["state"], "merged": bool(s.get("mergedAt")),
                             "title": s["title"], "author": (s.get("author") or {}).get("login")})
            elif s.get("__typename") == "Issue":
                refs.append({"issue": s["number"], "state": s["state"], "title": s["title"]})
        elif t == "AssignedEvent" and (e.get("actor") or {}).get("login") in core:
            signals.append(f"assigned by {e['actor']['login']} to {(e.get('assignee') or {}).get('login')}")
        elif t == "LabeledEvent" and (e.get("actor") or {}).get("login") in core \
                and (e.get("label") or {}).get("name") in CFG["approval_labels"]:
            signals.append(f"labelled {e['label']['name']} by {e['actor']['login']}")
    core_comments = [c for c in i["comments"]["nodes"] if (c["author"] or {}).get("login") in core]
    return {
        "number": i["number"], "id": i["id"], "url": i["url"], "title": i["title"],
        "author": login, "core_author": is_core, "created": i["createdAt"][:10],
        "updated": i["updatedAt"], "last_activity": max([i.get("lastEditedAt") or i["createdAt"]]
                                                       + [c["createdAt"] for c in i["comments"]["nodes"]]),
        "labels": [l["name"] for l in i["labels"]["nodes"]],
        "assignees": [a["login"] for a in i["assignees"]["nodes"]],
        "projects": [p["project"]["title"] for p in (i.get("projectItems") or {}).get("nodes", [])],
        "core_signals": signals + [f"comment by {c['author']['login']}: {c['url']}" for c in core_comments],
        "body": (i["body"] or "")[:4000], "comment_count": i["comments"]["totalCount"],
        "last_comments": [{"by": (c["author"] or {}).get("login"), "at": c["createdAt"][:10], "body": c["body"][:700]}
                          for c in i["comments"]["nodes"][-8:]],
        "cross_refs": refs,
    }


def main():
    argv = sys.argv[1:]
    run = argv[argv.index("--run") + 1] if "--run" in argv else datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    use_ledger = "--all" not in argv
    home = CFG["state_home"]
    d = os.path.join(home, run)
    os.makedirs(d, exist_ok=True)
    ledger_path = os.path.join(home, "ledger.json")
    ledger = json.load(open(ledger_path)) if os.path.exists(ledger_path) else {}
    core = set(CFG["core_team"]) | org_members()
    raw = fetch(True)
    scoped = raw is not None
    if raw is None:
        print("WARNING: no read:project scope; project membership unknown, the ledger decides. "
              "Fix: gh auth refresh -h github.com -s project")
        raw = fetch(False)
    issues = [slim(i, core) for i in raw]
    keep, skipped = [], {"on a project": 0, "decided before": 0}
    for i in issues:
        if scoped and i["projects"]:
            skipped["on a project"] += 1
            continue
        past = ledger.get(str(i["number"]))
        if use_ledger and past and (past.get("action") == "project" or i["last_activity"] <= past["at"]):
            skipped["decided before"] += 1
            continue
        keep.append(i)
    json.dump(keep, open(os.path.join(d, "issues.json"), "w"), indent=1)
    json.dump(sorted(core), open(os.path.join(d, "core.json"), "w"))
    n = CFG["batch_size"]
    batches = []
    for prefix, group in (("K", [i for i in keep if i["core_author"]]), ("C", [i for i in keep if not i["core_author"]])):
        k = max(1, -(-len(group) // n)) if group else 0
        for j in range(k):
            part = group[j * len(group) // k:(j + 1) * len(group) // k]
            name = f"{prefix}{j + 1}"
            json.dump(part, open(os.path.join(d, f"batch-{name}.json"), "w"), indent=1)
            batches.append(f"{name}: {len(part)} (#{part[0]['number']}..#{part[-1]['number']})")
    print(f"run {run}: {len(issues)} open, {len(keep)} to validate "
          f"({sum(i['core_author'] for i in keep)} core), skipped {skipped}")
    print("dir:", d)
    for b in batches:
        print("  " + b)


if __name__ == "__main__":
    main()
