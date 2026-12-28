"""List every Todo item on the project and say how each was decided.

Usage: python3 todo_audit.py
Each line: number, state, kind and verdict from the ledger (or NOT VALIDATED),
and a FLAG when the item should not be on Todo (a feature, held, closed, unsure,
not in the ledger, or not an issue of the repository).
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "shared"))
import paths  # noqa: E402

CFG = paths.load_config(os.path.join(HERE, "..", "config.json"))
P = CFG["project"]
LEDGER = json.load(open(os.path.join(CFG["state_home"], "ledger.json")))
OK = {"bug", "improvement", "chore", "test", "docs"}

Q = """query($o:String!,$n:Int!,$c:String){organization(login:$o){projectV2(number:$n){items(first:100,after:$c){
pageInfo{hasNextPage endCursor} nodes{fieldValueByName(name:"%s"){... on ProjectV2ItemFieldSingleSelectValue{name}}
content{__typename ... on Issue{number state title repository{nameWithOwner}} ... on PullRequest{number state title}}}}}}}""" % P["status_field"]

items, cur = [], None
while True:
    args = ["gh", "api", "graphql", "-f", "query=" + Q, "-f", "o=" + P["owner"], "-F", f"n={P['number']}"]
    if cur:
        args += ["-f", "c=" + cur]
    d = json.loads(subprocess.check_output(args))["data"]["organization"]["projectV2"]["items"]
    items += d["nodes"]
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]

key = P["status"].replace(" ", "").lower()
todo = [i for i in items if ((i.get("fieldValueByName") or {}).get("name") or "").replace(" ", "").lower() == key]
flags = 0
for i in todo:
    c = i["content"] or {}
    if c.get("__typename") != "Issue" or c.get("repository", {}).get("nameWithOwner") != CFG["repo"]:
        print(f"FLAG {c.get('__typename')} #{c.get('number')} {c.get('title', '')[:70]}")
        flags += 1
        continue
    e = LEDGER.get(str(c["number"]))
    bad = c["state"] != "OPEN" or not e or e.get("action") != "project" or e.get("kind") not in OK
    flags += bad
    desc = f"{e.get('verdict')} {e.get('kind')} {e.get('action')}" if e else "NOT VALIDATED"
    print(f"{'FLAG ' if bad else ''}#{c['number']} {c['state']} {desc} | {c['title'][:70]}")
print(f"{len(items)} items on the project, {len(todo)} Todo, {flags} flagged")
