"""Keep assignments honest on the project's Todo and In Progress issues.

Usage:
  python3 assignments.py scan <run-dir>
  python3 assignments.py apply <run-dir> [--dry-run] [--only 123,456]

scan reads every open issue of the repository that sits on the project with a
status in config assignment.statuses (Todo, In Progress), writes
<run-dir>/assignments.json and prints every planned change for review:
  stale     an assignee with no activity on the issue for assignment.stale_days
            (90). Activity: being assigned, their comments, events they made,
            and their pull requests or commits that reference the issue (opened,
            last commit, merged). An assignee whose assignment event is not in
            the timeline is "unknown" and never unassigned.
  requests  the issue body and comments from people not assigned that ask to
            take the issue, found by pattern. A request is eligible when it is
            younger than stale_days and its author was not unassigned since.
  plan      unassign the stale assignees; assign the earliest eligible
            requester when no active assignee stays; move an In Progress issue
            back to Todo when none of its assignees stays active.
Review every request text before apply: in assignments.json set "assign" to
null (not a request) or to another requester's login, and "keep": true to skip
an unassignment. apply remembers every eligible request it did not assign
(<state_home>/assignments-declined.json, with the "decision" text when set),
and later scans mark it declined instead of proposing it again.

apply re-reads each issue's assignees and acts only when they still match the
scan. Unassigning posts one comment (naming the new assignee when there is
one); a plain assignment posts none. Each action is appended to
<state_home>/assignments-log.jsonl.
"""
import datetime
import json
import os
import re
import sys

from apply import CFG, P, REPO, Project, gql, now, run

A = CFG["assignment"]
STATUSES = {s.replace(" ", "").lower(): s for s in A["statuses"]}
LOG = os.path.join(CFG["state_home"], "assignments-log.jsonl")
DECLINED = os.path.join(CFG["state_home"], "assignments-declined.json")
OWNER, NAME = REPO.split("/")
ACTOR = "... on Actor{login}"
PR = "number state createdAt mergedAt url author{login} commits(last:1){nodes{commit{committedDate}}}"
TL = """pageInfo{hasNextPage endCursor} nodes{__typename
 ... on AssignedEvent{createdAt actor{login} assignee{%(a)s}}
 ... on UnassignedEvent{createdAt actor{login} assignee{%(a)s}}
 ... on IssueComment{createdAt url body author{__typename login}}
 ... on CrossReferencedEvent{createdAt actor{login} source{__typename ... on PullRequest{%(pr)s} ... on Issue{number author{login}}}}
 ... on ConnectedEvent{createdAt actor{login} subject{__typename ... on PullRequest{%(pr)s}}}
 ... on ReferencedEvent{createdAt actor{login} commit{committedDate author{user{login}}}}}""" % {"a": ACTOR, "pr": PR}
TYPES = "itemTypes:[ASSIGNED_EVENT,UNASSIGNED_EVENT,ISSUE_COMMENT,CROSS_REFERENCED_EVENT,CONNECTED_EVENT,REFERENCED_EVENT]"
ISSUE = "number title state createdAt url body author{login} assignees(first:20){nodes{login}} timelineItems(first:100,%s){%s}" % (TYPES, TL)

ASK = [re.compile(p, re.I) for p in (
    r"\bassign\b[^.?!\n]{0,40}\b(me|myself)\b",
    r"\bassigned\s+to\s+me\b",
    r"\b(can|could|may|might|shall)\s+i\b[^.?!\n]{0,30}\b(work|take|pick|handle|try|attempt|tackle|solve|fix|contribute|grab)\b",
    r"\bi(?:'d|\s+would|\s+want|\s+wish|\s+am\s+willing|'m\s+willing|\s+am\s+interested|'m\s+interested)\b[^.?!\n]{0,30}"
    r"\b(work|take|pick|handle|try|attempt|tackle|solve|fix|contribute)\b",
    r"\b(let\s+me|i\s+will|i'll|i\s+can|i\s+am\s+going\s+to|i'm\s+going\s+to)\s+(work|take|pick|handle|try|attempt|tackle|solve|fix)\b",
    r"\binterested\s+in\s+(working|taking|picking|contributing|fixing|solving)\b",
    r"\bi(?:'m|\s+am)\s+(working|taking|picking)\s+(on\s+)?(this|it)\b",
)]


def ts(s):
    return datetime.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)


def login(x):
    return (x or {}).get("login")


def asks(text):
    lines = [ln for ln in (text or "").splitlines() if not ln.lstrip().startswith(">")]
    body = "\n".join(lines)
    return any(p.search(body) for p in ASK)


def project_issues():
    q = """query($o:String!,$n:Int!,$c:String){organization(login:$o){projectV2(number:$n){items(first:100,after:$c){
      pageInfo{hasNextPage endCursor} nodes{id fieldValueByName(name:"%s"){... on ProjectV2ItemFieldSingleSelectValue{name}}
      content{__typename ... on Issue{number state repository{nameWithOwner}}}}}}}}""" % P["status_field"]
    out, cur = {}, None
    while True:
        v = {"o": P["owner"], "n": P["number"]}
        if cur:
            v["c"] = cur
        d = gql(q, **v)["organization"]["projectV2"]["items"]
        for i in d["nodes"]:
            c = i["content"] or {}
            status = (i.get("fieldValueByName") or {}).get("name") or ""
            if (c.get("__typename") == "Issue" and c["state"] == "OPEN"
                    and c["repository"]["nameWithOwner"] == REPO and status.replace(" ", "").lower() in STATUSES):
                out[c["number"]] = {"item_id": i["id"], "status": status}
        if not d["pageInfo"]["hasNextPage"]:
            return out
        cur = d["pageInfo"]["endCursor"]


def fetch(numbers):
    got = {}
    for k in range(0, len(numbers), 15):
        part = numbers[k:k + 15]
        body = " ".join("i%d:issue(number:%d){%s}" % (n, n, ISSUE) for n in part)
        d = gql("query($o:String!,$r:String!){repository(owner:$o,name:$r){%s}}" % body, o=OWNER, r=NAME)["repository"]
        for n in part:
            i = d["i%d" % n]
            nodes, page = i["timelineItems"]["nodes"], i["timelineItems"]["pageInfo"]
            while page["hasNextPage"]:
                more = gql("""query($o:String!,$r:String!,$n:Int!,$c:String!){repository(owner:$o,name:$r){issue(number:$n){
                    timelineItems(first:100,after:$c,%s){%s}}}}""" % (TYPES, TL),
                           o=OWNER, r=NAME, n=n, c=page["endCursor"])["repository"]["issue"]["timelineItems"]
                nodes, page = nodes + more["nodes"], more["pageInfo"]
            i["timeline"] = nodes
            got[n] = i
    return got


def pr_times(pr):
    t = [pr.get("createdAt"), pr.get("mergedAt")]
    t += [c["commit"]["committedDate"] for c in (pr.get("commits") or {}).get("nodes", [])]
    return [x for x in t if x]


def activity(issue, who):
    """(last activity time, what it was, assignment found) for one login on one issue."""
    seen, assigned = [], False
    if login(issue["author"]) == who:
        seen.append((issue["createdAt"], "opened the issue"))
    for e in issue["timeline"]:
        t = e["__typename"]
        if t == "AssignedEvent" and login(e.get("assignee")) == who:
            assigned = True
            seen.append((e["createdAt"], "assigned"))
        if login(e.get("actor")) == who:
            seen.append((e["createdAt"], t))
        if t == "IssueComment" and login(e.get("author")) == who:
            seen.append((e["createdAt"], "comment " + e["url"]))
        pr = e.get("source") if t == "CrossReferencedEvent" else e.get("subject") if t == "ConnectedEvent" else None
        if pr and pr.get("__typename") == "PullRequest" and login(pr.get("author")) == who:
            seen += [(x, "PR #%d (%s)" % (pr["number"], pr["state"])) for x in pr_times(pr)]
        if t == "ReferencedEvent" and login(((e.get("commit") or {}).get("author") or {}).get("user")) == who:
            seen.append((e["commit"]["committedDate"], "commit"))
    if not seen:
        return None, None, assigned
    last = max(seen)
    return last[0], last[1], assigned


def declined():
    return json.load(open(DECLINED)) if os.path.exists(DECLINED) else {}


def record_declines(e):
    """Remember every eligible request the review did not assign, so later scans do not propose it again."""
    d = declined()
    for r in e["requests"]:
        if r["eligible"] and r["login"] != e.get("assign") and r["url"] not in d:
            d[r["url"]] = {"number": e["number"], "login": r["login"], "at": now(),
                           "reason": e.get("decision") or "not assigned on review"}
    json.dump(d, open(DECLINED, "w"), indent=1, sort_keys=True)


def requests(issue, assignees, cutoff):
    no = declined()
    found = []
    if asks(issue["body"]) and login(issue["author"]):
        found.append({"login": login(issue["author"]), "at": issue["createdAt"], "url": issue["url"],
                      "text": issue["body"]})
    for e in issue["timeline"]:
        if e["__typename"] == "IssueComment" and asks(e["body"]) and (e.get("author") or {}).get("__typename") == "User":
            found.append({"login": e["author"]["login"], "at": e["createdAt"], "url": e["url"], "text": e["body"]})
    unassigned = {}
    for e in issue["timeline"]:
        if e["__typename"] == "UnassignedEvent" and login(e.get("assignee")):
            unassigned[login(e["assignee"])] = max(unassigned.get(login(e["assignee"]), ""), e["createdAt"])
    for r in found:
        why = []
        if r["login"].endswith("[bot]"):
            why.append("bot")
        if r["login"] in assignees:
            why.append("already assigned")
        if ts(r["at"]) < cutoff:
            why.append("older than %d days" % A["stale_days"])
        if unassigned.get(r["login"], "") > r["at"]:
            why.append("unassigned since")
        if r["url"] in no:
            why.append("declined %s: %s" % (no[r["url"]]["at"][:10], no[r["url"]]["reason"]))
        r["eligible"], r["why"] = not why, ", ".join(why)
        r["text"] = re.sub(r"\s+", " ", r["text"]).strip()[:400]
        if r["eligible"]:
            r["replies"] = [{"login": login(e["author"]), "at": e["createdAt"],
                             "text": re.sub(r"\s+", " ", e["body"]).strip()[:250]}
                            for e in issue["timeline"] if e["__typename"] == "IssueComment"
                            and e["createdAt"] > r["at"] and login(e["author"]) != r["login"]]
    return found


def open_prs(issue):
    seen = {}
    for e in issue["timeline"]:
        pr = e.get("source") if e["__typename"] == "CrossReferencedEvent" else \
            e.get("subject") if e["__typename"] == "ConnectedEvent" else None
        if pr and pr.get("__typename") == "PullRequest" and pr["state"] == "OPEN":
            seen[pr["number"]] = login(pr.get("author"))
    return [{"number": k, "author": v} for k, v in sorted(seen.items())]


def scan(d):
    os.makedirs(d, exist_ok=True)
    cutoff = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=A["stale_days"])
    items = project_issues()
    issues = fetch(sorted(items))
    out = []
    for n in sorted(issues):
        i, it = issues[n], items[n]
        assignees = [x["login"] for x in i["assignees"]["nodes"]]
        stale, active, unknown = [], [], []
        for who in assignees:
            last, what, assigned = activity(i, who)
            rec = {"login": who, "last_activity": last, "basis": what}
            if not assigned:
                unknown.append(rec)
            elif ts(last) < cutoff:
                stale.append(rec)
            else:
                active.append(rec)
        reqs = requests(i, assignees, cutoff)
        stays = active or unknown
        pick = None if stays else next((r["login"] for r in sorted(reqs, key=lambda r: r["at"]) if r["eligible"]), None)
        if not (stale or unknown or reqs):
            continue
        out.append({"number": n, "title": i["title"], "status": it["status"], "item_id": it["item_id"],
                    "assignees": assignees, "open_prs": open_prs(i), "stale": stale, "active": active, "unknown": unknown, "requests": reqs,
                    "unassign": [s["login"] for s in stale], "keep": False, "assign": pick,
                    "move_to_todo": bool(stale) and not stays and it["status"].replace(" ", "").lower() != "todo"})
    res = {"scanned_at": now(), "cutoff": cutoff.strftime("%Y-%m-%dT%H:%M:%SZ"), "checked": len(issues), "issues": out}
    json.dump(res, open(os.path.join(d, "assignments.json"), "w"), indent=1)
    show(res)


def show(res):
    print("checked %d issues (cutoff %s)" % (res["checked"], res["cutoff"]))
    for e in res["issues"]:
        print("\n#%d [%s] %s | assigned: %s" % (e["number"], e["status"], e["title"][:70], ", ".join(e["assignees"]) or "nobody"))
        for s in e["stale"]:
            print("  STALE %s last %s (%s)" % (s["login"], s["last_activity"], s["basis"]))
        for s in e["active"]:
            print("  active %s last %s (%s)" % (s["login"], s["last_activity"], s["basis"]))
        for s in e["unknown"]:
            print("  UNKNOWN %s: no assignment event found" % s["login"])
        for p in e["open_prs"]:
            print("  open PR #%d by %s" % (p["number"], p["author"]))
        for r in e["requests"]:
            print("  request %s %s %s%s\n    %s" % (r["login"], r["at"], "eligible" if r["eligible"] else "not eligible: ",
                                                  r["why"], r["text"][:300]))
            for x in r.get("replies", []):
                print("      later %s %s: %s" % (x["login"], x["at"][:10], x["text"]))
        for p in e["open_prs"]:
            if e["assign"] and p["author"] != e["assign"]:
                print("  CHECK open PR #%d by %s, not the proposed assignee" % (p["number"], p["author"]))
        print("  PLAN unassign=%s assign=%s move_to_todo=%s%s" % (e["unassign"], e["assign"], e["move_to_todo"],
                                                                " KEEP" if e["keep"] else ""))


def gh_json(args):
    r = run(args)
    return (json.loads(r.stdout) if r.returncode == 0 and r.stdout.strip() else None), r.stderr.strip()


def comment_text(gone, new, moved, me):
    who = " ".join("@" + x for x in gone if x != me)
    text = (who + ", unassigning you" if who else "Unassigning this") + \
        " since there has been no activity here for three months"
    if new:
        return text + ". @%s asked to work on it, so it is assigned to them now." % new
    return text + (", and moving it back to Todo" if moved else "") + \
        ". Anyone who would like to work on it, please feel free to assign it to yourself, " \
        "or comment here and we will assign it to you."


def apply(d, dry, only):
    path = os.path.join(d, "assignments.json")
    res = json.load(open(path))
    me = run(["gh", "api", "user", "--jq", ".login"]).stdout.strip()
    proj = None if dry else Project()
    todo_opt = None
    if proj:
        f = gql("""query($o:String!,$n:Int!){organization(login:$o){projectV2(number:$n){
            field(name:"%s"){... on ProjectV2SingleSelectField{options{id name}}}}}}""" % P["status_field"],
                o=P["owner"], n=P["number"])["organization"]["projectV2"]["field"]["options"]
        todo_opt = next(o["id"] for o in f if o["name"].replace(" ", "").lower() == "todo")
    for e in res["issues"]:
        n = e["number"]
        gone = [] if e.get("keep") else e["unassign"]
        new = e.get("assign")
        if (only and n not in only) or e.get("applied"):
            continue
        if not (gone or new):
            if not dry:
                record_declines(e)
            continue
        moved = e["move_to_todo"] and not e.get("keep")
        if dry:
            print("#%d unassign %s, assign %s, to Todo %s" % (n, gone, new, moved))
            if gone:
                print("   comment: " + comment_text(gone, new, moved, me))
            continue
        cur, err = gh_json(["gh", "api", f"repos/{REPO}/issues/{n}"])
        if not cur or cur["state"] != "open" or sorted(a["login"] for a in cur["assignees"]) != sorted(e["assignees"]):
            print("#%d skipped: changed since the scan %s" % (n, err))
            continue
        done = []
        if gone:
            r, err = gh_json(["gh", "api", "-X", "DELETE", f"repos/{REPO}/issues/{n}/assignees"]
                             + sum([["-f", "assignees[]=" + x] for x in gone], []))
            left = [a["login"] for a in (r or {}).get("assignees", [])]
            if r is None or any(x in left for x in gone):
                print("#%d unassign failed: %s" % (n, err))
                continue
            done.append("unassigned " + ",".join(gone))
        if new:
            r, err = gh_json(["gh", "api", "-X", "POST", f"repos/{REPO}/issues/{n}/assignees", "-f", "assignees[]=" + new])
            if r is None or new not in [a["login"] for a in r.get("assignees", [])]:
                done.append("GitHub refused assigning %s %s" % (new, err))
                new = None
            else:
                done.append("assigned " + new)
        if moved:
            gql("""mutation($p:ID!,$i:ID!,$f:ID!,$o:String!){updateProjectV2ItemFieldValue(input:{projectId:$p,
                itemId:$i,fieldId:$f,value:{singleSelectOptionId:$o}}){projectV2Item{id}}}""",
                p=proj.id, i=e["item_id"], f=proj.field, o=todo_opt)
            done.append("moved to Todo")
        if gone:
            c = run(["gh", "issue", "comment", str(n), "-R", REPO, "--body", comment_text(gone, new, moved, me)])
            done.append("commented" if c.returncode == 0 else "comment failed: " + c.stderr.strip())
        e["applied"] = now()
        e["assign"] = new
        record_declines(e)
        json.dump(res, open(path, "w"), indent=1)
        with open(LOG, "a") as f:
            f.write(json.dumps({"number": n, "unassigned": gone, "assigned": new, "moved": moved,
                                "at": e["applied"], "run": os.path.basename(d.rstrip("/"))}) + "\n")
        print("#%d %s" % (n, ", ".join(done)), flush=True)


def main():
    argv = sys.argv[1:]
    if len(argv) < 2 or argv[0] not in ("scan", "apply"):
        sys.exit(__doc__)
    if argv[0] == "scan":
        return scan(argv[1])
    only = {int(x) for x in argv[argv.index("--only") + 1].split(",")} if "--only" in argv else None
    apply(argv[1], "--dry-run" in argv, only)


if __name__ == "__main__":
    main()
