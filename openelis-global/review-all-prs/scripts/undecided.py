"""List the open run's PRs that still need `prs.py decide`, grouped by plan step.

A PR with no decide after its last record lands in N of the report (2026-12-24: 72 gate
PRs; 2026-12-25: 173 PRs, 112 of them gate, found only at section 7 after a compaction).
Excluded PRs need none (the report puts them in F). Run it after the per-PR loop and
again before `report`. With --decide it runs `prs.py decide` on each and prints
"<n> <bucket> <actions> <why>" per PR; run that with run_in_background, since about
130 decides take 15 to 20 minutes.

Usage: python3 -I undecided.py [--decide]
"""
import json
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "shared"))
import paths  # noqa: E402

HERE = Path(__file__).resolve().parent
HOME = Path(paths.load_config(HERE.parent / "config.json")["state_home"])
PRS = str(HERE / "prs.py")
NEEDS_DECIDE = ("review ", "fix pushed", "issue I", "update-branch", "category", "delta")


def open_run():
    for run_json in sorted(HOME.glob("runs/*/run.json"), reverse=True):
        run = json.loads(run_json.read_text())
        if run.get("status") == "open":
            return run
    raise SystemExit("no open run")


def undecided(run, ledger):
    out = defaultdict(list)
    for key, rec in run["prs"].items():
        step = (rec.get("plan") or {}).get("step") or "?"
        if step == "exclude" or rec.get("merge_sha") or (rec.get("bucket") or "")[:1] in ("A", "E"):
            continue
        decided = rec.get("decided_at")
        later = [h for h in (ledger.get(key) or {}).get("history", [])
                 if h.get("run") == run["id"] and h.get("event", "").startswith(NEEDS_DECIDE)
                 and (not decided or h.get("at", "") > decided)]
        if not decided or later:
            out[step].append(key.split("#")[1])
    return out


def main():
    run = open_run()
    ledger = json.loads((HOME / "ledger.json").read_text())
    ledger = ledger.get("prs", ledger)
    groups = undecided(run, ledger)
    total = sum(len(v) for v in groups.values())
    print(f"run {run['id']}: {total} PR(s) need a decide")
    for step, numbers in sorted(groups.items()):
        print(f"  {step} ({len(numbers)}): {' '.join(numbers)}")
    if groups.get("gate"):
        print("  gate PRs first: gate_activity.py " + " ".join(groups["gate"]))
    if "--decide" not in sys.argv[1:]:
        return
    for step, numbers in sorted(groups.items()):
        for n in numbers:
            res = subprocess.run(["python3", "-I", PRS, "decide", f"DIGI-UW/OpenELIS-Global-2#{n}"],
                                 capture_output=True, text=True)
            try:
                d = json.loads(res.stdout)
                print(n, d["bucket"][:1], d["actions"], d["why"][:160], flush=True)
            except ValueError:
                print(n, "ERR", (res.stdout + res.stderr).strip()[-200:], flush=True)


if __name__ == "__main__":
    main()
