"""Apply reviewed verdicts: close, add to the project as To Do, label, comment.

Usage:
  python3 apply.py <run-dir> [--dry-run] [--only K1,C2] [--hold 123,456]
  python3 apply.py --project-pending [--dry-run]

<run-dir> holds issues.json and verdicts-<batch>.json files. --hold keeps the
named issues out of this pass (still undecided after your review). Without the
project scope, issues to add are recorded as project-pending in the ledger;
--project-pending adds every pending one once the scope is there.

Per verdict:
  FIXED -> close completed; OBSOLETE, INVALID -> close not_planned;
  DUPLICATE -> close duplicate; each with its close_comment.
  VALID -> a contributor's new feature without core approval stays open, off
  the project, untouched. Anything else goes on the project with the To Do
  status (an existing status is kept), gets the simple label when simple and
  nobody is on it (no assignee, no open PR), and its valid_comment if any.
  UNSURE -> nothing; reported.
"""
import datetime
import glob
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "..", "config.json")))
REPO = CFG["repo"]
P = CFG["project"]
LEDGER = os.path.join(CFG["state_home"], "ledger.json")
CLOSE = {"FIXED": "completed", "OBSOLETE": "not_planned", "INVALID": "not_planned", "DUPLICATE": "duplicate"}


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def run(args):
    return subprocess.run(args, capture_output=True, text=True)


def gql(query, **v):
    args = ["gh", "api", "graphql", "-f", "query=" + query]
    for k, x in v.items():
        args += ["-F" if isinstance(x, int) else "-f", f"{k}={x}"]
    r = run(args)
    if r.returncode:
        raise RuntimeError(r.stderr.strip() or r.stdout.strip())
    d = json.loads(r.stdout)
    if d.get("errors"):
        raise RuntimeError(json.dumps(d["errors"]))
    return d["data"]


class Project:
    def __init__(self):
        d = gql("""query($o:String!,$n:Int!){organization(login:$o){projectV2(number:$n){id title
            field(name:"%s"){... on ProjectV2SingleSelectField{id options{id name}}}}}}""" % P["status_field"],
                o=P["owner"], n=P["number"])["organization"]["projectV2"]
        opt = [o for o in d["field"]["options"] if o["name"].strip().lower() == P["status"].lower()]
        if not opt:
            raise RuntimeError("no %s option: %s" % (P["status"], [o["name"] for o in d["field"]["options"]]))
        self.id, self.field, self.todo = d["id"], d["field"]["id"], opt[0]["id"]

    def add(self, number):
        owner, name = REPO.split("/")
        i = gql("""query($o:String!,$r:String!,$n:Int!){repository(owner:$o,name:$r){issue(number:$n){id state
            projectItems(first:20){nodes{id project{number owner{... on Organization{login}}}
            fieldValueByName(name:"%s"){... on ProjectV2ItemFieldSingleSelectValue{name}}}}}}}""" % P["status_field"],
                o=owner, r=name, n=number)["repository"]["issue"]
        if i["state"] != "OPEN":
            return "skipped: " + i["state"]
        item = [x for x in i["projectItems"]["nodes"]
                if x["project"]["number"] == P["number"] and (x["project"]["owner"] or {}).get("login") == P["owner"]]
        if item and (item[0].get("fieldValueByName") or {}).get("name"):
            return "kept status " + item[0]["fieldValueByName"]["name"]
        item_id = item[0]["id"] if item else gql(
            "mutation($p:ID!,$c:ID!){addProjectV2ItemById(input:{projectId:$p,contentId:$c}){item{id}}}",
            p=self.id, c=i["id"])["addProjectV2ItemById"]["item"]["id"]
        gql("""mutation($p:ID!,$i:ID!,$f:ID!,$o:String!){updateProjectV2ItemFieldValue(input:{projectId:$p,
            itemId:$i,fieldId:$f,value:{singleSelectOptionId:$o}}){projectV2Item{id}}}""",
            p=self.id, i=item_id, f=self.field, o=self.todo)
        return P["status"] + (" (added)" if not item else "")


def project_or_none():
    try:
        return Project()
    except RuntimeError as e:
        if "read:project" in str(e) or ("project" in str(e).lower() and "scope" in str(e).lower()):
            print("PROJECT BLOCKED: token lacks the project scope. Run: gh auth refresh -h github.com -s project")
            return None
        raise


def state(n):
    return run(["gh", "issue", "view", str(n), "-R", REPO, "--json", "state", "--jq", ".state"]).stdout.strip()


def close(n, reason, comment):
    c = run(["gh", "issue", "comment", str(n), "-R", REPO, "--body", comment])
    if c.returncode:
        return "comment failed: " + c.stderr.strip()
    r = run(["gh", "api", "-X", "PATCH", f"repos/{REPO}/issues/{n}", "-f", "state=closed",
             "-f", f"state_reason={reason}", "--jq", ".state_reason"])
    if r.returncode and reason == "duplicate":
        r = run(["gh", "api", "-X", "PATCH", f"repos/{REPO}/issues/{n}", "-f", "state=closed",
                 "-f", "state_reason=not_planned", "--jq", ".state_reason"])
    return ("closed " + r.stdout.strip()) if r.returncode == 0 else "close failed: " + r.stderr.strip()


def plan(v, issue):
    verdict = v["verdict"]
    if verdict in CLOSE:
        return "close", CLOSE[verdict]
    if verdict != "VALID":
        return "unsure", None
    if not issue["core_author"] and v.get("kind") == "feature" and not v.get("core_approved"):
        return "feature-noncore", None
    busy = issue["assignees"] or any(r.get("pr") and r["state"] == "OPEN" for r in issue["cross_refs"])
    label = bool(v.get("simple")) and not busy and CFG["simple_label"] not in issue["labels"]
    return "project", label


def main():
    argv = sys.argv[1:]
    dry = "--dry-run" in argv
    ledger = json.load(open(LEDGER)) if os.path.exists(LEDGER) else {}

    def save():
        if not dry:
            os.makedirs(os.path.dirname(LEDGER), exist_ok=True)
            json.dump(ledger, open(LEDGER, "w"), indent=1, sort_keys=True)

    if "--project-pending" in argv:
        pend = sorted(int(k) for k, e in ledger.items() if e["action"] == "project-pending")
        proj = project_or_none()
        if proj is None:
            return
        for n in pend:
            res = "would add" if dry else proj.add(n)
            print(f"#{n} {res}")
            if not dry:
                ledger[str(n)].update(action="project", at=now())
                save()
        print(f"{len(pend)} pending issues processed")
        return

    d = argv[0]
    only = set(argv[argv.index("--only") + 1].split(",")) if "--only" in argv else None
    hold = {int(x) for x in argv[argv.index("--hold") + 1].split(",") if x} if "--hold" in argv else set()
    issues = {i["number"]: i for i in json.load(open(os.path.join(d, "issues.json")))}
    proj = project_or_none()
    tally = {}
    for f in sorted(glob.glob(os.path.join(d, "verdicts-*.json"))):
        batch = os.path.basename(f)[9:-5]
        if only and batch not in only:
            continue
        for v in json.load(open(f)):
            n = v["number"]
            if n in hold or n not in issues:
                continue
            if "—" in (v.get("close_comment") or "") + (v.get("valid_comment") or ""):
                print(f"#{n} refused: em dash in a comment")
                continue
            action, extra = plan(v, issues[n])
            entry = {"verdict": v["verdict"], "kind": v.get("kind"), "run": os.path.basename(d.rstrip("/"))}
            if dry:
                print(f"#{n} [{batch}] {v['verdict']} -> {action}{' ' + str(extra) if extra else ''}")
                tally[action] = tally.get(action, 0) + 1
                continue
            if state(n) != "OPEN":
                print(f"#{n} skipped: not open")
                continue
            if action == "close":
                res = close(n, extra, v["close_comment"])
                entry["action"] = "closed-" + extra
            elif action == "project":
                res = []
                if proj:
                    res.append(proj.add(n))
                    entry["action"] = "project"
                else:
                    res.append("project pending")
                    entry["action"] = "project-pending"
                if extra:
                    r = run(["gh", "issue", "edit", str(n), "-R", REPO, "--add-label", CFG["simple_label"]])
                    res.append("labelled" if r.returncode == 0 else "label failed: " + r.stderr.strip())
                if v.get("valid_comment"):
                    r = run(["gh", "issue", "comment", str(n), "-R", REPO, "--body", v["valid_comment"].strip()])
                    res.append("commented" if r.returncode == 0 else "comment failed: " + r.stderr.strip())
                res = ", ".join(res)
            else:
                res, entry["action"] = action, action
            entry["at"] = now()
            ledger[str(n)] = entry
            save()
            tally[entry["action"]] = tally.get(entry["action"], 0) + 1
            print(f"#{n} [{batch}] {v['verdict']}: {res}")
    print("summary:", tally)


if __name__ == "__main__":
    main()
