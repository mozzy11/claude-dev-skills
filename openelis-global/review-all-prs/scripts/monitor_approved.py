"""Follow every PR you approved until it is merged.

    monitor_approved.py status             where each approved PR stands; changes nothing on GitHub
    monitor_approved.py watch [--once]     work the list every 20 minutes for one shift (110 minutes)

User, 2026-12-28: "continuously monitor a list of all approved PRs without more changes to ensure they
all merge". That day 153 approved PRs were open: 51 were red, most from runs cancelled a week before,
and nothing had looked at them since. About 100 more had been refreshed at once, and the queue then
needed a day (#5886). So each pass (policy.monitor_step decides, the numbers are config.json "monitor"):

  merge    a green PR goes through `prs.py merge-approved`, before anything new is started
  carry    a head moved only by merges of develop keeps its review and gets the approval again
  start    cancelled, infrastructure-red or stale CI runs again. Temporary: a PR in config.json
           "backlog" is updated onto develop once, then merges on green although develop moved since
  person   everything else is printed once per head as ATTENTION, and the watch ends so the session acts

The last line says what to do: ATTENTION (act, then watch again), SHIFT OVER (watch again), ALL MERGED.
One monitor at a time. It never uses --admin and never touches an excluded author's PR.
"""
import argparse
import fcntl
import json
import re
import subprocess
import sys
import tempfile
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import policy  # noqa: E402
import prs  # noqa: E402
import red_checks  # noqa: E402

BODY = ("My approval still stands. The commits since then only merge develop into this branch, and your change is the "
        "same as the one I reviewed at {sha}. It merges once the checks are green.\n")


ONCE = "its one update onto develop"


def tool(name, *args):
    p = subprocess.run([sys.executable, "-I", str(HERE / name), *args], capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr).strip()


def failure_of(live):
    """code | infra, with the lines that show it. Checkpoints and cancelled jobs only repeat another failure."""
    newest = {}
    for c in live["contexts"]:
        if c["status"] == "COMPLETED" and (c.get("at") or "") >= (newest.get(c["name"], {}).get("at") or ""):
            newest[c["name"]] = c
    failed = {n for n, c in newest.items() if c.get("conclusion") == "FAILURE"}
    own = {n for n in failed if not policy.CHECKPOINT_RE.search(n)} or failed
    kinds, lines, keep = [], [], False
    for line in red_checks.classify_pr(live["number"]):
        cells = line.split("\t")
        if cells[0]:
            keep = cells[1] in own
            if keep:
                kinds.append("infra" if "INFRA" in cells[2:3] else "code")
                lines.append(f"{cells[1]}: {' '.join(cells[2:])}")
        elif keep:
            lines.append("  " + line.strip())
    return ("infra" if kinds and all(k == "infra" for k in kinds) else "code"), lines[:8]


def red_run_ids(number):
    checks = json.loads(red_checks.sh(["gh", "pr", "checks", str(number), "--repo", red_checks.REPO,
                                       "--json", "state,link"]) or "[]")
    ids = {m.group(1) for c in checks if c.get("state") in ("FAILURE", "ERROR", "CANCELLED", "TIMED_OUT")
           for m in [re.search(r"/actions/runs/(\d+)", c.get("link") or "")] if m}
    return sorted(ids)


class Monitor:
    def __init__(self):
        self.cfg = prs.load_config()
        self.m = self.cfg["monitor"]
        self.repo = self.cfg["repos"][0]
        self.st = prs.State(self.cfg)
        self.path = self.st.home / "monitor.json"
        self.mem = json.loads(self.path.read_text()) if self.path.exists() else {}
        self.rules = prs.branch_rules(self.repo, "develop")

    def save(self):
        prs.write_json(self.path, self.mem)

    def note(self, n):
        return self.mem.setdefault(str(n), {})

    def fetch(self, n):
        for attempt in range(3):
            try:
                return prs.fetch_live(self.repo, n)
            except (prs.GhError, ValueError, TypeError, KeyError):
                time.sleep(3 * (attempt + 1))
        return None

    def step_of(self, live):
        ci = policy.ci_state(live["contexts"], self.rules["required_checks"], prs.now_utc())
        note = self.note(live["number"])
        seen = note.get("failure") or {}
        stamp = max((c["at"] for c in live["contexts"] if c.get("at") and c.get("conclusion") == "FAILURE"), default="")
        known = seen.get("kind") if seen.get("head") == live["headRefOid"] and seen.get("at") == stamp else None
        step, why = policy.monitor_step(live, ci, self.cfg, known, prs.now_utc())
        if step == "inspect":
            kind, lines = failure_of(live)
            note["failure"] = {"head": live["headRefOid"], "at": stamp, "kind": kind, "lines": lines}
            step, why = policy.monitor_step(live, ci, self.cfg, kind, prs.now_utc())
        if step in ("merge", "carry", "start", "running"):
            if note.get("base_of") != live["headRefOid"] or not note.get("base"):
                note.update(base_of=live["headRefOid"], base=prs.base_date(live))
            if policy.in_backlog(live["number"], self.cfg) and note["base"] and not policy.updated_once(
                    live["number"], note["base"], self.cfg):
                return "start", ONCE
        return step, why

    def survey(self):
        """[(live, step, why)] for every open PR you approved, and how many could not be read."""
        numbers = prs._my_approved_open_prs(self.repo, self.cfg["self_login"])
        with ThreadPoolExecutor(8) as pool:
            lives = list(pool.map(self.fetch, numbers))
            read = [x for x in lives if x]
            rows = [(live, *got) for live, got in zip(read, pool.map(self.step_of, read)) if got[0] != "skip"]
        self.save()
        return rows, len(lives) - len(read)

    def attention(self, live, why):
        """True the first time this head shows this reason."""
        note = self.note(live["number"])
        now = {"head": live["headRefOid"], "why": why}
        if note.get("told") == now:
            return False
        note["told"] = now
        print(f"ATTENTION #{live['number']} {live['url']} {why}", flush=True)
        if (note.get("failure") or {}).get("head") == live["headRefOid"] and "failed" in why:
            print("\n".join("    " + x for x in note["failure"]["lines"]), flush=True)
        return True

    def approve_again(self, number):
        """Approve a head that only gained merges of develop; the reason when it cannot."""
        _, out = tool("carry_review.py", str(number))
        live = self.fetch(number)
        if not live:
            return "could not be read"
        run = self.st.open_run() or {"prs": {}}
        entry = self.st.ledger()["prs"].get(live["key"]) or {}
        review, sha, _ = prs.current_review(run["prs"].get(live["key"]) or {}, entry, live)
        if review != "clean" or sha != live["headRefOid"]:
            return "the review does not carry to the new head: " + out.splitlines()[-1][:200] if out else "no review to carry"
        ci = policy.ci_state(live["contexts"], self.rules["required_checks"], prs.now_utc())
        if policy.monitor_step(live, ci, self.cfg, "infra", prs.now_utc())[0] != "carry":
            return None
        old = [r for r in live["reviews"] if (r.get("author") or {}).get("login") == self.cfg["self_login"]
               and r["state"] == "APPROVED"][-1]["commit"]["oid"]
        with tempfile.NamedTemporaryFile("w", suffix=".md") as fh:
            fh.write(BODY.format(sha=old[:10]))
            fh.flush()
            code, out = tool("prs.py", "review", live["key"], "--event", "approve", "--body-file", fh.name, "--sha",
                             live["headRefOid"], "--no-screens", "approval carried over merges of develop")
        print(f"#{number}: {out[-200:]}", flush=True)
        return None if code == 0 else out[-200:]

    def start(self, live, why):
        """Run the CI again. Returns a reason when a person is needed, else None."""
        n, note = live["number"], self.note(live["number"])
        if why != ONCE and note.get("starts", 0) >= self.m["max_starts"]:
            return f"CI was started {note['starts']} times and it is still not merged ({why})"
        note["starts"] = note.get("starts", 0) + 1
        self.save()
        stamps = [c["at"] for c in live["contexts"] if c.get("at")]
        young = stamps and (prs.now_utc() - policy.parse_time(max(stamps))).total_seconds() < self.m["rerun_within_hours"] * 3600
        if young and why in ("cancelled", "infrastructure failure"):
            return self.rerun(n, why)
        code, out = tool("kick_ci.py", str(n))
        print(f"#{n}: started again ({why}): " + " | ".join(out.splitlines())[-300:], flush=True)
        if "conflicts with develop" in out:
            return "conflicts with develop"
        after = self.fetch(n)
        if after and after["headRefOid"] != live["headRefOid"]:
            return self.approve_again(n)
        if after and not any(c["status"] != "COMPLETED" for c in after["contexts"]):
            return self.rerun(n, why)
        return None

    def rerun(self, n, why):
        ids = red_run_ids(n)
        for run_id in ids:
            r = subprocess.run(["gh", "run", "rerun", run_id, "--failed", "--repo", self.repo], capture_output=True, text=True)
            print(f"#{n}: rerun {run_id} ({why}) exit {r.returncode} {r.stderr.strip()[:120]}", flush=True)
        return None if ids else f"no run to start again ({why})"

    def one_pass(self):
        """Returns (new attention items, PRs still moving)."""
        rows, unread = self.survey()
        new, todo, running = 0, [], 0
        counts = Counter(step for _, step, _ in rows)
        for live, step, why in rows:
            if step == "merge":
                _, out = tool("prs.py", "merge-approved", live["key"])
                line = next((x for x in out.splitlines() if x.startswith(f"{live['number']} ")), out[-200:])
                print("#" + line, flush=True)
                if " MERGED " in line:
                    counts["merged"] += 1
                    self.mem.pop(str(live["number"]), None)
                    continue
                step, why = policy.merge_skip_step(line), line.split(" ", 1)[-1][:300]
            elif step == "carry":
                bad = self.approve_again(live["number"])
                step, why = ("person", bad) if bad else ("running", "approved again")
            if step == "person":
                new += self.attention(live, why)
            elif step == "start":
                todo.append((live, why))
            else:
                running += 1
        started = 0
        limit = policy.max_running([live["number"] for live, _, _ in rows], self.cfg)
        for live, why in todo:
            if running + started >= limit:
                break
            bad = self.start(live, why)
            if bad:
                new += self.attention(live, bad)
            else:
                started += 1
        self.save()
        waiting = len(todo) - started
        print(f"{prs.iso(prs.now_utc())} approved {len(rows)}: merged {counts['merged']}, running {running}, "
              f"started {started}, waiting for a slot {max(waiting, 0)}, need a person {counts['person']}"
              + (f", unread {unread}" if unread else ""), flush=True)
        return new, running + len(todo) + unread


def main(argv):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cmd", choices=("status", "watch"))
    p.add_argument("--once", action="store_true")
    a = p.parse_args(argv)
    mon = Monitor()
    if a.cmd == "status":
        rows, unread = mon.survey()
        for live, step, why in sorted(rows, key=lambda r: (r[1], r[0]["number"])):
            print(f"{step:8} #{live['number']} {why}")
            if step == "person" and "failed" in why:
                print("\n".join("           " + x for x in mon.note(live["number"])["failure"]["lines"]))
        print(", ".join(f"{k} {v}" for k, v in sorted(Counter(r[1] for r in rows).items())) + f"; unread {unread}")
        return 0
    lock = open(mon.st.home / ".monitor.lock", "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print("another monitor is already running; this one stops")
        return 3
    end = time.time() + mon.m["shift_minutes"] * 60
    while True:
        print(tool("prs.py", "run-start")[1].splitlines()[0], flush=True)
        try:
            new, moving = mon.one_pass()
        except prs.GhError as err:
            print(f"{prs.iso(prs.now_utc())} GitHub did not answer, trying again next pass: {err}", flush=True)
            new, moving = 0, 1
        if new:
            print(f"ATTENTION: {new} PR(s) need you; act on them, then start the watch again")
            return 0
        if not moving:
            print("ALL MERGED, or waiting for a person: nothing left to watch")
            return 0
        if a.once or time.time() + mon.m["every_minutes"] * 60 > end:
            print("SHIFT OVER: start the watch again")
            return 0
        time.sleep(mon.m["every_minutes"] * 60)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
