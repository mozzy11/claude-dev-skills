"""Tell infrastructure failures from code failures, and rerun the infrastructure ones.

    red_checks.py classify <pr number>...
        For every failing check on each PR, print the check, the run id, INFRA or
        CODE? and the log lines that explain it. INFRA covers artifact downloads
        (Maven Central), network errors and a lost runner (read from the job's
        annotations, since its log stops mid-step). A log with failed tests is
        always CODE?, with the failing tests listed.

    red_checks.py rerun-when-done [--minutes 120] <run id>...
        GitHub refuses `gh run rerun --failed` while any job of a run is still
        going. Poll each run every 60 s until the deadline and rerun its failed
        jobs once, as soon as it completes with a failure. Start it with Bash
        run_in_background; it prints one line per run.
"""
import argparse
import json
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

REPO = "DIGI-UW/OpenELIS-Global-2"
INFRA = re.compile(
    r"Could not transfer artifact|Could not resolve dependencies|Failed to retrieve plugin descriptor|"
    r"Connection reset|timed out|503 Service|502 Bad Gateway|ETIMEDOUT|ECONNRESET|"
    r"runner has received a shutdown|lost communication|No space left on device|rate limit|"
    r"Unable to download|TLS handshake|other side closed|failed to set up container networking|"
    r"programming external connectivity|port is already allocated|image publish failed: cancelled",
    re.I,
)
SIGNAL = re.compile(r"\[ERROR\]|##\[error\]|FAIL|Tests run:.*Failures: [1-9]|AssertionError|expected", re.I)
# A test that failed outranks every INFRA phrase: a 3800-test log always holds a
# "timed out" or a download warning somewhere (2026-12-15: #5516's Backend shard 1
# failed DBOrderPersisterMergedPatientTest and was called INFRA).
# Playwright ends with "  2 failed" and numbers each failure "  1) [core-app] › path.spec.ts"
# (2026-12-28: #5652's own two failing specs were called INFRA).
TEST_FAIL = re.compile(r"There are test failures|<<< (?:FAILURE|ERROR)!|Tests:\s+\d+ failed|Z\s+\d+ failed\s*$", re.M)
TEST_LINE = re.compile(r"\[ERROR\]\s{2,}\S+\.\S+:\d+|<<< (?:FAILURE|ERROR)!|Tests:\s+\d+ failed|Z\s+\d+\) \[[^\]]+\] › ")


def sh(args):
    return subprocess.run(args, text=True, capture_output=True).stdout


def failed_job_of_run(link):
    """A commit status (the E2E checkpoint) links the whole run: take its first failed job.

    2026-12-20: 30 PRs showed `03 Checkpoint - E2E / build-*-2` red as "no job link"; the
    run's E2E Gate had failed because the shared fork-image build was cancelled.
    """
    m = re.search(r"/actions/runs/(\d+)", link)
    if not m:
        return None, None
    run_id = m.group(1)
    try:
        jobs = json.loads(sh(["gh", "run", "view", run_id, "--repo", REPO, "--json", "jobs"]) or "{}").get("jobs", [])
    except json.JSONDecodeError:
        return run_id, None
    for job in jobs:
        if job.get("conclusion") == "failure":
            return run_id, str(job.get("databaseId"))
    return run_id, None


def classify_pr(pr):
    out = []
    checks = json.loads(sh(["gh", "pr", "checks", str(pr), "--repo", REPO, "--json", "name,state,link"]) or "[]")
    for c in checks:
        if c.get("state") not in ("FAILURE", "ERROR", "CANCELLED", "TIMED_OUT"):
            continue
        link = c.get("link") or ""
        m = re.search(r"/runs/(\d+)/job/(\d+)", link)
        if m:
            run_id, job_id = m.groups()
        else:
            run_id, job_id = failed_job_of_run(link)
            if not job_id:
                out.append(f"{pr}\t{c['name']}\t{c['state']}\tno failed job found {link}")
                continue
        log = sh(["gh", "api", f"repos/{REPO}/actions/jobs/{job_id}/logs"])
        notes = sh(["gh", "api", f"repos/{REPO}/check-runs/{job_id}/annotations",
                    "--jq", ".[]|.message"]).strip()
        if TEST_FAIL.search(log):
            kind = "CODE?"
            lines = [l[29:].strip()[:200] for l in log.splitlines() if TEST_LINE.search(l)][:6]
        else:
            kind = "INFRA" if INFRA.search(log) or INFRA.search(notes) else "CODE?"
            lines = [l[29:].strip()[:200] for l in log.splitlines() if SIGNAL.search(l)][:4]
        out.append(f"{pr}\t{c['name']}\t{kind}\trun {run_id}")
        for l in lines + ([notes[:200]] if notes else []):
            out.append(f"\t\t{l}")
    return out


def classify(prs):
    """Four PRs at a time: one by one, 19 PRs outlasted a 280 s limit (2026-12-28)."""
    with ThreadPoolExecutor(4) as pool:
        for lines in pool.map(classify_pr, prs):
            if lines:
                print("\n".join(lines), flush=True)


def run_status(run_id):
    out = sh(["gh", "run", "view", run_id, "--repo", REPO, "--json", "status,conclusion"])
    try:
        d = json.loads(out)
        return d.get("status"), d.get("conclusion")
    except json.JSONDecodeError:
        return None, None


def rerun_when_done(minutes, run_ids):
    pending = list(run_ids)
    deadline = time.time() + minutes * 60
    while pending and time.time() < deadline:
        for run_id in list(pending):
            st, concl = run_status(run_id)
            if st != "completed":
                continue
            pending.remove(run_id)
            if concl in ("success", "skipped", "neutral"):
                print(f"{run_id} completed {concl}; no rerun needed", flush=True)
                continue
            r = subprocess.run(["gh", "run", "rerun", run_id, "--failed", "--repo", REPO],
                               text=True, capture_output=True)
            print(f"{run_id} completed {concl}; rerun --failed exit {r.returncode} {r.stderr.strip()[:120]}",
                  flush=True)
        if pending:
            time.sleep(60)
    for run_id in pending:
        print(f"{run_id} still running at the deadline; not rerun", flush=True)


def main(argv):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("classify")
    c.add_argument("prs", nargs="+", type=int)
    r = sub.add_parser("rerun-when-done")
    r.add_argument("--minutes", type=int, default=120)
    r.add_argument("runs", nargs="+")
    a = p.parse_args(argv)
    if a.cmd == "classify":
        classify(a.prs)
    else:
        bad = [x for x in a.runs if not x.isdigit() or len(x) < 9]
        if bad:
            p.error(f"not run ids: {' '.join(bad)}")
        rerun_when_done(a.minutes, a.runs)


if __name__ == "__main__":
    main(sys.argv[1:])
