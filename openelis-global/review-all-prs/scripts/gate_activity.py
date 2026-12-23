"""For each PR number given, print comments and reviews by others posted after
mozzy11's latest review or comment (the gate step's "anything new?" check)."""
import json
import subprocess
import sys

REPO = "DIGI-UW/OpenELIS-Global-2"
BOTS = {"github-actions", "github-actions[bot]", "copilot-pull-request-reviewer", "copilot-pull-request-reviewer[bot]",
        "codecov", "codecov[bot]", "sonarcloud[bot]", "coderabbitai[bot]", "dependabot[bot]"}


def api(path):
    out = subprocess.run(["gh", "api", "--paginate", path], capture_output=True, text=True)
    if out.returncode != 0:
        return []
    text = out.stdout.strip().replace("][", ",")
    return json.loads(text) if text else []


for n in sys.argv[1:]:
    reviews = api(f"repos/{REPO}/pulls/{n}/reviews")
    comments = api(f"repos/{REPO}/issues/{n}/comments")
    inline = api(f"repos/{REPO}/pulls/{n}/comments")
    mine = [r.get("submitted_at") or "" for r in reviews if r["user"]["login"] == "mozzy11"]
    mine += [c["created_at"] for c in comments if c["user"]["login"] == "mozzy11"]
    last = max(mine) if mine else ""
    new = []
    for r in reviews:
        who = r["user"]["login"]
        if who != "mozzy11" and who not in BOTS and (r.get("submitted_at") or "") > last:
            new.append(f"review {who} {r['state']} {r.get('submitted_at', '')[:16]}: {(r.get('body') or '')[:100]!r}")
    for c in comments + inline:
        who = c["user"]["login"]
        if who != "mozzy11" and who not in BOTS and c["created_at"] > last:
            new.append(f"comment {who} {c['created_at'][:16]}: {(c.get('body') or '')[:100]!r}")
    print(f"#{n} last-mine {last[:16]} new {len(new)}")
    for line in new:
        print("   " + line.replace("\n", " "))
