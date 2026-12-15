"""List every standing change request on open PRs outside the core team.

    python3 -I standing_crs.py [--repo owner/name]

One line per reviewer whose latest decisive review on a PR requests changes:
the PR, its author, the reviewer, when and on which commit, how many commits
the author pushed after it (base merges counted apart), and the open review
threads. A request with author commits after it is a candidate to clear:
verify every item it asked for (a test that fails without the change, or a
live probe), reply on and resolve its threads, then `prs.py dismiss` it before
any approval (user, 2026-12-14: "dont approve a PR when theres still a
requested change"; 2026-12-15: "before you approve, cancel all fully addressed
and tested Change Requests"). A request with nothing pushed after it is still
waiting on the author.
"""
import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
QUERY = """query($owner:String!,$name:String!,$cursor:String){repository(owner:$owner,name:$name){
pullRequests(states:OPEN,first:50,after:$cursor){pageInfo{hasNextPage endCursor}
nodes{number title isDraft author{login}
 reviews(last:100){nodes{author{login} state submittedAt commit{oid}}}
 commits(last:100){nodes{commit{committedDate messageHeadline parents{totalCount}}}}
 reviewThreads(first:100){nodes{isResolved}}}}}}"""


def load_config():
    with open(os.path.join(os.path.dirname(HERE), "config.json")) as f:
        return json.load(f)


def open_prs(repo):
    owner, name = repo.split("/")
    cursor, out = None, []
    while True:
        args = ["gh", "api", "graphql", "-f", "query=" + QUERY, "-f", f"owner={owner}", "-f", f"name={name}"]
        if cursor:
            args += ["-f", f"cursor={cursor}"]
        data = json.loads(subprocess.run(args, capture_output=True, text=True, check=True).stdout)
        page = data["data"]["repository"]["pullRequests"]
        out += page["nodes"]
        if not page["pageInfo"]["hasNextPage"]:
            return out
        cursor = page["pageInfo"]["endCursor"]


def skipped_authors(cfg):
    names = {e["login"].lower() for e in cfg["excluded_authors"]} | {cfg["self_login"].lower()}
    for group in cfg.get("bots", {}).values():
        names |= {b.lower() for b in group}
    return names


def standing(pr):
    author = ((pr.get("author") or {}).get("login") or "").lower()
    latest = {}
    for r in sorted(pr["reviews"]["nodes"], key=lambda r: r.get("submittedAt") or ""):
        who = ((r.get("author") or {}).get("login") or "")
        if not who or who.lower() == author or r["state"] not in ("APPROVED", "CHANGES_REQUESTED", "DISMISSED"):
            continue
        latest[who] = r
    return [(who, r) for who, r in sorted(latest.items()) if r["state"] == "CHANGES_REQUESTED"]


def main(argv):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--repo")
    a = p.parse_args(argv)
    cfg = load_config()
    repo = a.repo or cfg["repos"][0]
    skip = skipped_authors(cfg)
    rows = []
    for pr in open_prs(repo):
        author = (pr.get("author") or {}).get("login") or ""
        if author.lower().removesuffix("[bot]") in skip:
            continue
        threads = sum(1 for t in pr["reviewThreads"]["nodes"] if not t["isResolved"])
        mine = [r for r in pr["reviews"]["nodes"]
                if ((r.get("author") or {}).get("login") or "").lower() == cfg["self_login"].lower()
                and r["state"] in ("APPROVED", "CHANGES_REQUESTED")]
        last_commit = max((c["commit"]["committedDate"] for c in pr["commits"]["nodes"]
                           if c["commit"]["parents"]["totalCount"] == 1), default="")
        for who, r in standing(pr):
            after = [c["commit"] for c in pr["commits"]["nodes"] if c["commit"]["committedDate"] > r["submittedAt"]]
            merges = sum(1 for c in after if c["parents"]["totalCount"] > 1)
            own = len(after) - merges
            rechecked = [m["submittedAt"][:10] for m in mine
                         if m["submittedAt"] > r["submittedAt"] and m["submittedAt"] > last_commit]
            to_verify = False
            if not own:
                verdict = "waiting on the author"
            elif rechecked and who.lower() != cfg["self_login"].lower():
                verdict = f"re-checked by {cfg['self_login']} {rechecked[-1]} after the last push: read that review"
            else:
                verdict = "VERIFY: author pushed after it"
                to_verify = True
            rows.append((0 if to_verify else 1, pr["number"],
                         f"#{pr['number']}\t{author}\tCR by {who} {r['submittedAt'][:10]} on "
                         f"{((r.get('commit') or {}).get('oid') or '')[:9]}\t{own} commit(s) after (+{merges} merges)\t"
                         f"{threads} open thread(s)\t{verdict}\t{pr['title'][:60]}"))
    for _, _, line in sorted(rows):
        print(line)
    print(f"{len(rows)} standing change request(s); {sum(1 for r in rows if r[0] == 0)} to verify")


if __name__ == "__main__":
    main(sys.argv[1:])
