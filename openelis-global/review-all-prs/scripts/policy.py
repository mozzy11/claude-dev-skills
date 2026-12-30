"""Decision rules for review-all-prs.

Pure functions over plain dicts: no network and no files. prs.py feeds them
GitHub facts and the ledger, and tests/test_policy.py pins every rule.

Categories:  low-risk | regular | major
Buckets:     A merged, B approved awaiting manual merge, C awaiting changes,
             D fixed and waiting for CI (next run), E closed, F excluded,
             G blocked, N not processed in this run
"""

from __future__ import annotations

import fnmatch
import re
from datetime import datetime

BUCKETS = {
    "A": "Successfully merged",
    "B": "Big PRs awaiting your approval (no valid issue: none the core team created or approved, none you validated; reviewed and nits fixed, not approved)",
    "C": "Awaiting further changes",
    "D": "Fixed and waiting for CI (re-evaluated on the next run)",
    "E": "Closed as outdated or superseded",
    "F": "Excluded",
    "G": "Not merged because of blockers",
    "N": "Not processed in this run",
}

CATEGORY_RANK = {"low-risk": 0, "regular": 1, "major": 2}
OK_CONCLUSIONS = {"SUCCESS", "NEUTRAL", "SKIPPED"}
NO_VALID_ISSUE = ("no valid issue (a Jira key, a GitHub issue the core team opened or approved, or a contributor's "
                  "issue you validated): reviewed and nits fixed, never approved or merged; left for your approval")
VALIDATABLE_KINDS = ("bug", "improvement")


def needs_issue(category: str | None, cfg: dict, author: dict | None = None) -> bool:
    """Big (major) PRs are approved and merged only on a valid issue (config
    issue_check.categories); small PRs, low-risk maintenance and every bot
    PR are exempt (user, 2026-12-02 for big PRs; 2026-12-16: "we exclude bot
    updates from the issue requirement, the only condition for bot updates
    is the PR passes all validation checks ie ci"; 2026-12-17: "remember
    small PRs can be merged even without a valid issue")."""
    return category in cfg["issue_check"]["categories"] and not is_bot(author, cfg)


def issue_validation_refusal(issue: dict | None, kind: str, ledger_issue: dict | None = None) -> str | None:
    """Why you may not mark a contributor's GitHub issue valid yourself, or None.

    User, 2026-12-17: "A valid issue is one created or approved by a core
    team member." A contributor's issue you validate yourself when it reports
    a bug you reproduce on develop, or asks for a needed improvement (an API
    improvement, styling, layout); never when it asks for a new feature, in
    the UI above all. kind is bug, improvement or feature. issue is
    prs.github_issue_status output: ok, why, state, state_reason.
    """
    if not issue:
        return "not an issue of this repository (a pull request, or not found)"
    if (ledger_issue or {}).get("verdict") == "invalid":
        return f"you closed it as not reproducible on {(ledger_issue.get('at') or '')[:10]}"
    if issue.get("ok"):
        return f"already valid: {issue.get('why')}"
    if issue.get("state") != "open":
        return (f"the issue is closed ({issue.get('state_reason') or 'no reason given'}): "
                "check whether the PR is superseded (SKILL.md §4)")
    if kind == "feature":
        return "a new feature needs a core team member's approval: leave the PR for the user (B)"
    if kind not in VALIDATABLE_KINDS:
        return f"unknown kind {kind!r}: bug, improvement or feature"
    return None


def invalid_close_refusal(pr: dict, verdict: dict, issue: dict | None, ledger_issue: dict | None,
                          cfg: dict) -> str | None:
    """Why a PR and its contributor issue may not be closed as not reproducible, or None.

    User, 2026-12-17: "if you find an invalid issue ie one not created by
    core team and issue not reproducible, close both the PR and issue with a
    comment". verdict is the PR's issue verdict (a Jira key or any valid
    linked issue refuses); issue is the target issue's status. An issue an
    earlier close-invalid closed may close another PR that names it.
    """
    if pr.get("state") != "OPEN":
        return f"PR is {str(pr.get('state')).lower()}"
    excluded = exclusion_reason(pr.get("author") or {}, cfg)
    if excluded:
        return f"excluded: {excluded}"
    if is_bot(pr.get("author"), cfg):
        return "bot PR: the dependency bot rules apply"
    if verdict.get("verdict") == "ok":
        return f"the PR has a valid issue: {verdict.get('why')}"
    if not issue:
        return "not an issue of this repository (a pull request, or not found)"
    if issue.get("ok"):
        return f"the issue is valid: {issue.get('why')}"
    if issue.get("state") != "open" and (ledger_issue or {}).get("verdict") != "invalid":
        return (f"the issue is already closed ({issue.get('state_reason') or 'no reason given'}) and not by "
                "close-invalid: check whether the PR is superseded (SKILL.md §4)")
    return None


# ---------------------------------------------------------------- basics

def norm_login(login: str | None) -> str:
    s = (login or "").strip().lower()
    if s.startswith("app/"):
        s = s[4:]
    if s.endswith("[bot]"):
        s = s[:-5]
    return s


def is_bot(author: dict | None, cfg: dict) -> bool:
    author = author or {}
    if author.get("__typename") == "Bot":
        return True
    login = norm_login(author.get("login"))
    bots = cfg["bots"]["dependency"] + cfg["bots"]["automation"]
    return (author.get("login") or "").lower().endswith("[bot]") or login in {norm_login(b) for b in bots}


def parse_time(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def match_any(path: str, globs: list[str]) -> bool:
    for g in globs:
        if fnmatch.fnmatchcase(path, g):
            return True
        if g.startswith("**/") and fnmatch.fnmatchcase(path, g[3:]):
            return True
    return False


IMAGE_EMBED = re.compile(r"!\[[^\]]*\]\(\s*https://[^\s)]+[^)]*\)|<img\s[^>]*\bsrc=[\"']https://", re.I)


def ui_paths(paths: list[str], cfg: dict) -> list[str]:
    """Changed files that render something a user sees (config screenshots.ui_globs, minus
    screenshots.ui_exclude_globs: tests, mocks, type declarations)."""
    sc = cfg.get("screenshots") or {}
    return [p for p in paths
            if match_any(p, sc.get("ui_globs", [])) and not match_any(p, sc.get("ui_exclude_globs", []))]


def has_screenshots(body: str) -> bool:
    return bool(IMAGE_EMBED.search(body or ""))


def screenshot_refusal(paths: list[str], issue_ok: bool, author: dict | None, body: str, cfg: dict,
                       waiver: str | None = None) -> str | None:
    """Why an approval may not go out yet for want of screenshots, or None.

    User, 2026-12-24: "attach screen shots where there are ui changes or new
    screen shots for a valid PR with valid issue". The approval of a PR on a
    valid issue whose diff changes the UI embeds screenshots from the live
    walk (scripts/pr_screens.py hosts them). A waiver names why the UI files
    change nothing visible. Bots and PRs without a valid issue are exempt.
    """
    if (waiver or "").strip() or not issue_ok or is_bot(author, cfg):
        return None
    ui = ui_paths(paths, cfg)
    if not ui or has_screenshots(body):
        return None
    shown = ", ".join(ui[:4]) + (f" and {len(ui) - 4} more" if len(ui) > 4 else "")
    return (f"the PR has a valid issue and changes the UI ({shown}), but the body embeds no screenshot; "
            "attach the walk's screenshots with scripts/pr_screens.py (SKILL.md §2a step 3), or pass "
            "--no-screens \"<why nothing visible changed>\"")


def exclusion_reason(author: dict, cfg: dict) -> str | None:
    """Excluded authors are matched on the PR author (the opener), by login or display name."""
    login = norm_login(author.get("login"))
    name = (author.get("name") or "").strip().casefold()
    if login and login == norm_login(cfg["self_login"]):
        return "your own PR (resolve-issue owns it)"
    for member in cfg["excluded_authors"]:
        names = {n.strip().casefold() for n in member.get("names", [])}
        if login == norm_login(member["login"]) or (name and name in names):
            return f"core team ({member['login']})"
    return None


# ---------------------------------------------------- dependency updates

_DETAILS = re.compile(r"<details>.*?</details>", re.S | re.I)
_UPDATES_LINE = re.compile(
    r"^Updates (?:the requirements on )?`([^`]+)`(?: from `?([^\s`]+?)`?)? to `?([^\s`]+?)`?\.?\s*$", re.M
)
_TABLE_ROW = re.compile(
    r"^\|\s*(?:\[([^\]]+)\]\([^)]*\)|`?([^|`]+?)`?)\s*\|\s*`?([^|`]+?)`?\s*\|\s*`?([^|`]+?)`?\s*\|\s*$", re.M
)
_TITLE_SINGLE = re.compile(r"(?i)\bbump (?!the\b)(\S+) from (\S+) to (\S+)")
_TITLE_COUNT = re.compile(r"(?i)with (\d+) updates?")
_VERSION = re.compile(r"^[vV]?(\d+(?:\.\d+)*)(.*)$")


def parse_updates(title: str, body: str) -> tuple[list[dict], int | None]:
    """Read (package, from, to) triples from a Dependabot or Renovate PR.

    Returns the updates and the count the PR announces (None when it does not
    say). Release notes inside <details> are ignored: they quote other bumps.
    """
    text = _DETAILS.sub("", body or "")
    found: dict[tuple, dict] = {}

    def add(pkg, frm, to):
        pkg = (pkg or "").strip()
        if not pkg:
            return
        to = (to or "").strip().rstrip(".")
        frm = (frm or "").strip() or None
        found.setdefault((pkg, frm, to), {"package": pkg, "from": frm, "to": to})

    for m in _UPDATES_LINE.finditer(text):
        add(m.group(1), m.group(2), m.group(3))
    for m in _TABLE_ROW.finditer(text):
        pkg = (m.group(1) or m.group(2) or "").strip()
        frm, to = m.group(3).strip(), m.group(4).strip()
        if pkg.lower() == "package" or set(frm) <= set("-: "):
            continue
        add(pkg, frm, to)
    single = _TITLE_SINGLE.search(title or "")
    if single:
        add(single.group(1), single.group(2), single.group(3))
    count = _TITLE_COUNT.search(title or "")
    expected = int(count.group(1)) if count else (1 if single else None)
    return list(found.values()), expected


def bump_kind(frm: str | None, to: str | None) -> str:
    """patch | minor | major | none | downgrade | unknown.

    A changed suffix (base image flavour, JDK in a tag, pre-release) is
    unknown, and a 0.x minor counts as major, because both can break.
    """
    if not frm or not to:
        return "unknown"
    a, b = _VERSION.match(frm.strip()), _VERSION.match(to.strip())
    if not a or not b or a.group(2) != b.group(2):
        return "unknown"
    x = [int(p) for p in a.group(1).split(".")]
    y = [int(p) for p in b.group(1).split(".")]
    width = max(len(x), len(y))
    x += [0] * (width - len(x))
    y += [0] * (width - len(y))
    if x == y:
        return "none"
    if y < x:
        return "downgrade"
    if x[0] != y[0]:
        return "major"
    if x[0] == 0:
        return "major" if width > 1 and x[1] != y[1] else "patch"
    if x[1] != y[1]:
        return "minor"
    return "patch"


def is_patch_only(package: str, cfg: dict) -> bool:
    """Core frameworks and runtimes take patch bumps only; patterns are regexes on the package name."""
    p = package.lower()
    return any(re.search(rx, p) for rx in cfg["low_risk"]["patch_only_packages"])


# -------------------------------------------------------- classification

def classify(pr: dict, cfg: dict, recorded_updates: list[dict] | None = None) -> dict:
    """Suggest low-risk, regular or major, with the reasons.

    Low-risk is mechanical: every rule must pass. When any fails, the PR is
    major if it shows a major signal, otherwise regular. A translation bot's
    PR that changes only locale files, never the English source strings, is
    low-risk whatever its size (user, 2026-12-07, on the Transifex PR #5354:
    "always approve transifex PRs and merge where possible").
    """
    lr = cfg["low_risk"]
    files = [f["path"] for f in pr.get("files", [])]
    lines = (pr.get("additions") or 0) + (pr.get("deletions") or 0)
    nfiles = pr.get("changedFiles") or len(files)
    title = pr.get("title") or ""
    dep_bot = norm_login(pr["author"].get("login")) in {norm_login(b) for b in cfg["bots"]["dependency"]}
    translation_bot = norm_login(pr["author"].get("login")) in {norm_login(b) for b in lr.get("translation_bots", [])}
    blockers: list[str] = []
    updates: list[dict] = []
    expected = None
    kind = None

    if nfiles > len(files):
        blockers.append(f"only {len(files)} of {nfiles} changed files could be listed")
    locale = [p for p in files if translation_bot and match_any(p, lr.get("translation_globs", []))]
    never = [p for p in files if match_any(p, lr["never_globs"]) and p not in locale]
    if never:
        more = f" and {len(never) - 1} more" if len(never) > 1 else ""
        blockers.append(f"touches {never[0]}{more}")
    manifest_only = bool(files) and all(match_any(p, lr["dependency_globs"]) for p in files)

    if dep_bot or recorded_updates:
        kind = "dependency"
        if recorded_updates and not dep_bot:
            updates = [dict(u) for u in recorded_updates]
            expected = len({u["package"] for u in updates})
        else:
            updates, expected = parse_updates(title, pr.get("body") or "")
        names = {u["package"] for u in updates}
        if not manifest_only:
            blockers.append("changes files other than manifests, lockfiles, workflow pins or image tags")
        if not updates:
            blockers.append("could not read the version changes from the PR")
        elif expected and len(names) < expected:
            blockers.append(f"read {len(names)} of the {expected} announced updates")
        n = max(expected or 0, len(names))
        if n > lr["max_grouped_updates"]:
            blockers.append(f"{n} updates in one PR (low-risk limit {lr['max_grouped_updates']})")
        for u in updates:
            u["bump"] = bump_kind(u["from"], u["to"])
            if u["bump"] in ("major", "unknown", "downgrade"):
                blockers.append(f"{u['package']} {u['from']} -> {u['to']} is a {u['bump']} change")
            elif u["bump"] == "minor" and is_patch_only(u["package"], cfg):
                blockers.append(f"{u['package']} {u['from']} -> {u['to']} is a minor bump of a core framework or runtime")
    elif translation_bot:
        kind = "translation"
        if not files or len(locale) < len(files):
            blockers.append("changes files other than translation files")
        source = [p for p in files if p in lr.get("translation_source_files", [])]
        if source:
            blockers.append(f"changes the source strings ({source[0]})")
    else:
        docs = bool(files) and all(match_any(p, lr["docs_globs"]) for p in files)
        config = bool(files) and all(match_any(p, lr["docs_globs"] + lr["simple_config_globs"]) for p in files)
        if docs:
            kind = "docs"
            if pr.get("repo") in lr["docs_not_maintenance_repos"] or re.search(
                lr["docs_not_maintenance_title_regex"], title
            ):
                blockers.append("documentation with design or specification content, not maintenance")
            if lines > lr["docs_max_changed_lines"]:
                blockers.append(f"{lines} changed lines of documentation (limit {lr['docs_max_changed_lines']})")
        elif config:
            kind = "config"
            if lines > lr["config_max_changed_lines"]:
                blockers.append(f"{lines} changed lines of configuration (limit {lr['config_max_changed_lines']})")
        else:
            blockers.append("not a dependency, documentation or simple configuration change")
        if nfiles > lr["max_changed_files"]:
            blockers.append(f"{nfiles} files (limit {lr['max_changed_files']})")

    signals = major_signals(pr, cfg, files, lines, nfiles, title, kind, updates, expected)
    if not blockers:
        category = "low-risk"
    elif signals:
        category = "major"
    else:
        category = "regular"
    return {
        "category": category,
        "kind": kind or ("feature" if re.search(cfg["major"]["feature_title_regex"], title) else "change"),
        "low_risk_blockers": blockers,
        "major_signals": signals,
        "updates": updates,
        "lines": lines,
        "files": nfiles,
    }


def major_signals(pr, cfg, files, lines, nfiles, title, kind, updates, expected) -> list[str]:
    mj = cfg["major"]
    s: list[str] = []
    if kind == "dependency":
        for u in updates:
            if u.get("bump") in ("major", "unknown") and is_patch_only(u["package"], cfg):
                s.append(f"{u['bump']} upgrade of {u['package']} ({u['from']} -> {u['to']})")
        n = max(expected or 0, len({u["package"] for u in updates}))
        if n >= mj["large_dependency_group"]:
            s.append(f"{n} dependency updates in one PR")
        return s
    if lines >= mj["min_changed_lines"]:
        s.append(f"{lines} changed lines")
    if nfiles >= mj["min_changed_files"]:
        s.append(f"{nfiles} changed files")
    schema = [p for p in files if match_any(p, mj["schema_globs"])]
    if schema:
        s.append(f"schema change ({schema[0]})")
    sensitive = [p for p in files if match_any(p, mj["sensitive_globs"])]
    if sensitive:
        s.append(f"security or deployment surface ({sensitive[0]})")
    if re.search(mj["architecture_title_regex"], title):
        s.append("title names an architectural change")
    if re.search(mj["feature_title_regex"], title) and lines >= mj["feature_min_changed_lines"]:
        s.append(f"feature of {lines} lines")
    frontend = any(p.startswith("frontend/") for p in files)
    backend = any(p.startswith("src/main/") for p in files)
    if frontend and backend and lines >= mj["cross_stack_min_changed_lines"]:
        s.append("cross-stack change (frontend and backend)")
    return s


def apply_override(computed: str, override: str | None, why: str | None) -> tuple[str, str | None]:
    """A recorded category may raise the computed one freely. It may lower
    major to regular only with a reason, and nothing becomes low-risk by hand."""
    if not override or override == computed:
        return computed, None
    if override == "low-risk":
        return computed, "refused: low-risk is decided by the rules, not by hand"
    if CATEGORY_RANK[override] > CATEGORY_RANK[computed]:
        return override, None
    if computed == "major" and override == "regular" and why:
        return "regular", None
    return computed, f"refused: lowering {computed} to {override} needs a reason (only major -> regular)"


# ------------------------------------------------------------- approvals

def _base_merge_regex(base: str) -> re.Pattern:
    b = re.escape(base)
    return re.compile(rf"^Merge (?:remote-tracking )?branch '(?:[\w.-]+/)?{b}'", re.I)


def commit_delta(pr: dict, approved_sha: str, own_fix_shas: set[str]) -> str:
    """What landed after an approval: none | base-merges | own-fixes | author-changes | rewritten."""
    if approved_sha == pr["headRefOid"]:
        return "none"
    commits = pr.get("commits") or []
    oids = [c["oid"] for c in commits]
    if approved_sha not in oids:
        return "rewritten"
    base_merge = _base_merge_regex(pr.get("baseRefName") or "develop")
    kinds = set()
    for c in commits[oids.index(approved_sha) + 1:]:
        if c["oid"] in own_fix_shas:
            kinds.add("own")
        elif (c.get("parents") or 1) > 1 and base_merge.search(c.get("headline") or ""):
            kinds.add("base")
        else:
            kinds.add("author")
    if "author" in kinds:
        return "author-changes"
    if "own" in kinds:
        return "own-fixes"
    return "base-merges"


def approval_analysis(
    pr: dict,
    cfg: dict,
    run_started: datetime,
    own_fix_shas: set[str] | None = None,
    delta_assessment: str | None = None,
) -> dict:
    """Does a previous approval let this regular PR merge?

    It counts when the reviewer's latest decisive review is APPROVED, the
    reviewer is a person with write access who is not the author, it was
    submitted before this run started, and what landed after it is nothing,
    base merges, our own recorded fixes, or author changes reviewed as minor.
    """
    own_fix_shas = own_fix_shas or set()
    author = norm_login(pr["author"].get("login"))
    me = norm_login(cfg["self_login"])
    latest: dict[str, dict] = {}
    for r in sorted(pr.get("reviews") or [], key=lambda r: r.get("submittedAt") or ""):
        who = norm_login((r.get("author") or {}).get("login"))
        if not who or who == author:
            continue
        if r.get("state") not in ("APPROVED", "CHANGES_REQUESTED", "DISMISSED"):
            continue
        prev = latest.get(who)
        in_run = bool(r.get("submittedAt")) and parse_time(r["submittedAt"]) >= run_started
        if (r["state"] == "APPROVED" and in_run and prev and prev["state"] == "APPROVED"
                and prev.get("submittedAt") and parse_time(prev["submittedAt"]) < run_started):
            continue
        latest[who] = r
    perms = pr.get("reviewer_permissions") or {}
    allowed = set(cfg["authorized_reviewer_permissions"])
    qualifying = [
        r
        for who, r in latest.items()
        if r["state"] == "APPROVED"
        and not is_bot(r.get("author"), cfg)
        and perms.get(who) in allowed
        and r.get("submittedAt")
        and parse_time(r["submittedAt"]) < run_started
    ]
    result = {
        "approved_by": sorted(norm_login(r["author"]["login"]) for r in qualifying),
        "changes_requested_by": sorted(w for w, r in latest.items() if r["state"] == "CHANGES_REQUESTED" and w != me),
        "own_changes_requested": latest.get(me, {}).get("state") == "CHANGES_REQUESTED",
        "approved_sha": None,
        "delta": "no-approval",
        "counts": False,
    }
    if not qualifying:
        return result
    newest = max(qualifying, key=lambda r: r["submittedAt"])
    sha = (newest.get("commit") or {}).get("oid") or ""
    delta = commit_delta(pr, sha, own_fix_shas)
    result["approved_sha"] = sha
    result["delta"] = delta
    result["counts"] = delta in ("none", "base-merges", "own-fixes") or (
        delta in ("author-changes", "rewritten") and delta_assessment == "minor"
    )
    return result


def open_issues(entry: dict) -> list[str]:
    """Ledger issues still open on a PR; an approval would contradict them (2026-12-28, #5603)."""
    return [f"{i.get('id')}: {i.get('text', '')[:120]}" for i in (entry or {}).get("issues", [])
            if i.get("status") == "open"]


def standing_approval(reviews: list[dict] | None, me: str) -> dict | None:
    """The approval by `me` that still stands: the latest decisive review, when it approves.

    Comments and thread replies after it do not count, and neither does a new review request.
    GitHub's latestReviews field drops the approval in both cases (#5617 and #5590, 2026-12-29).
    """
    mine = [r for r in sorted(reviews or [], key=lambda r: r.get("submittedAt") or "")
            if norm_login((r.get("author") or {}).get("login")) == norm_login(me)
            and r.get("state") in ("APPROVED", "CHANGES_REQUESTED", "DISMISSED")]
    return mine[-1] if mine and mine[-1]["state"] == "APPROVED" else None


def standing_change_requests(pr: dict) -> list[str]:
    """Reviewers, ours included, whose latest decisive review requests changes.

    An approval is never posted over one (user, 2026-12-14: "dont approve a PR
    when theres still a requested change"). A change request whose every item
    is addressed and verified is dismissed first, with a comment naming the
    commits (prs.py dismiss); one that is not stays and the PR is not approved.
    """
    author = norm_login(pr["author"].get("login"))
    latest: dict[str, str] = {}
    for r in sorted(pr.get("reviews") or [], key=lambda r: r.get("submittedAt") or ""):
        who = norm_login((r.get("author") or {}).get("login"))
        if not who or who == author or r.get("state") not in ("APPROVED", "CHANGES_REQUESTED", "DISMISSED"):
            continue
        latest[who] = r["state"]
    return sorted(w for w, s in latest.items() if s == "CHANGES_REQUESTED")


def self_approved_head(pr: dict, cfg: dict) -> bool:
    me = norm_login(cfg["self_login"])
    return any(
        norm_login((r.get("author") or {}).get("login")) == me
        and r.get("state") == "APPROVED"
        and (r.get("commit") or {}).get("oid") == pr["headRefOid"]
        for r in pr.get("reviews") or []
    )


def waiting_on_author(pr: dict, cfg: dict) -> str | None:
    """A person's latest decisive review asks for changes and nothing was pushed since."""
    author = norm_login(pr["author"].get("login"))
    latest: dict[str, dict] = {}
    for r in sorted(pr.get("reviews") or [], key=lambda r: r.get("submittedAt") or ""):
        who = norm_login((r.get("author") or {}).get("login"))
        if who and who != author and r.get("state") in ("APPROVED", "CHANGES_REQUESTED", "DISMISSED"):
            latest[who] = r
    requests = [r for r in latest.values() if r["state"] == "CHANGES_REQUESTED"]
    if not requests:
        return None
    newest = max(requests, key=lambda r: r["submittedAt"])
    pushed_after = [c for c in pr.get("commits") or [] if (c.get("date") or "") > newest["submittedAt"]]
    if pushed_after:
        return None
    who = norm_login(newest["author"]["login"])
    return f"{who} requested changes on {newest['submittedAt'][:10]}; nothing pushed since"


# -------------------------------------------------------------------- CI

def ci_state(contexts: list[dict], required_names: list[str] | set[str], now: datetime | None = None) -> dict:
    """contexts: normalised [{name, status, conclusion, required, at}].

    green | pending | failing | none. Every check that reported on the head
    must pass, required or not (user, 2026-11-23: "all PRs must pass
    validation CI checks"), and a required check that has not reported yet
    counts as pending. SUCCESS, NEUTRAL and SKIPPED pass.
    """
    by: dict[str, list[dict]] = {}
    for c in contexts:
        by.setdefault(c["name"], []).append(c)

    def one(name: str) -> str:
        runs = by.get(name, [])
        if not runs:
            return "missing"
        if any(r["status"] != "COMPLETED" for r in runs):
            return "pending"
        newest = max(runs, key=lambda r: r.get("at") or "")
        return "ok" if newest.get("conclusion") in OK_CONCLUSIONS else "failing"

    required = set(required_names) | {c["name"] for c in contexts if c.get("required")}
    detail = {n: one(n) for n in sorted(required)}
    others = {n: one(n) for n in sorted(by) if n not in required}
    considered = {**detail, **others}
    if not considered:
        state = "none"
    elif any(v == "failing" for v in considered.values()):
        state = "failing"
    elif any(v in ("pending", "missing") for v in considered.values()):
        state = "pending"
    else:
        state = "green"
    age_days = None
    if state == "green" and now is not None:
        stamps = [r.get("at") for n in considered for r in by.get(n, []) if r.get("at")]
        if stamps:
            age_days = (now - parse_time(max(stamps))).days
    return {
        "state": state,
        "required": detail,
        "other_failing": sorted(n for n, v in others.items() if v == "failing"),
        "other_pending": sorted(n for n, v in others.items() if v == "pending"),
        "age_days": age_days,
    }


TITLE_ISSUE_RE = re.compile(r"\(#(\d+)\)")
CLOSING_ISSUE_RE = re.compile(r"\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\b\s*:?\s*#(\d+)", re.I)


PARTIAL_ISSUE_RE = re.compile(r"\b(?:part of|refs?|related(?: to)?|towards|for|see)\b\s*:?\s*#(\d+)", re.I)


def partial_issue_numbers(title: str, body: str, closing_numbers: list[int] | None = None) -> list[int]:
    """Title references the body calls partial ("Part of #N", "Refs #N", "bindings for #N")
    and never closes. #4737 to #4739 carried "(#3459)" in their titles, yet develop
    still had 725 ESLint errors of that cleanup after all three merged."""
    closing = set(closing_numbers or []) | {int(n) for n in CLOSING_ISSUE_RE.findall(body or "")}
    partial = {int(n) for n in PARTIAL_ISSUE_RE.findall(body or "")}
    return sorted(n for n in {int(n) for n in TITLE_ISSUE_RE.findall(title or "")} if n in partial and n not in closing)


def linked_issue_numbers(title: str, body: str, closing_numbers: list[int] | None = None) -> list[int]:
    """The issues a PR says it fixes: GitHub's closing references, a "(#N)" in
    the title ("fix(x): ... (#5190)", "refactor(#5143): ..."), and a Fixes,
    Closes or Resolves #N in the body. A bare mention ("combine PRs #2, #3"),
    a title reference the body calls partial (partial_issue_numbers) and
    another repository's issue do not count (user, 2026-12-07: close the
    issue of a merged PR when GitHub did not)."""
    found = set(closing_numbers or [])
    found |= {int(n) for n in TITLE_ISSUE_RE.findall(title or "")}
    found |= {int(n) for n in CLOSING_ISSUE_RE.findall(body or "")}
    return sorted(found - set(partial_issue_numbers(title, body, closing_numbers)))


OVERLAP_IGNORED_PREFIXES = ("frontend/src/languages/", "src/main/resources/languages/")
OVERLAP_IGNORED_NAMES = ("package-lock.json",)


def change_area(path: str) -> str | None:
    """The code area a changed file belongs to: its Java package under
    org.openelisglobal (main and test code alike), its frontend component
    folder, else its folder. None for translation files and lockfiles, whose
    churn says nothing about a PR's behaviour."""
    if path.startswith(OVERLAP_IGNORED_PREFIXES) or path.rsplit("/", 1)[-1] in OVERLAP_IGNORED_NAMES:
        return None
    p = path.split("/")
    if p[:2] in (["src", "main"], ["src", "test"]) and p[2:5] == ["java", "org", "openelisglobal"] and len(p) > 6:
        return "java:" + p[5]
    if p[:3] == ["frontend", "src", "components"] and len(p) > 4:
        return "frontend:" + p[3]
    return "/".join(p[:-1]) or path


def develop_overlap(pr_paths: list[str], develop_paths: list[str]) -> list[str]:
    """Areas the PR touches that develop also changed after the PR's tested head.

    A green run proves the PR against develop as it was when the run was
    triggered. #5235 and #5290 merged on 2026-12-07 with 5-day-old green runs
    while develop had changed the same packages (notifications on 12-04, the
    compliance error handler of #5423 that morning), and develop went red on
    two tests that both runs had passed.
    """
    mine = {a for a in map(change_area, pr_paths) if a}
    return sorted(mine & {a for a in map(change_area, develop_paths) if a})


# ------------------------------------------------------------ merge gate

def merge_gate(live: dict, ctx: dict, cfg: dict) -> list[dict]:
    """Every condition for a merge, from fresh GitHub data. Empty list = merge allowed.

    live: state, isDraft, baseRefName, defaultBranch, headRefOid, mergeable,
          mergeStateStatus, reviewDecision, unresolved_threads, ci (ci_state)
    ctx:  excluded, ledger_merged, category, review, reviewed_sha, approval
          (approval_analysis), self_approved_head, fixed_this_run, open_issues,
          rules {required_approvals, thread_resolution}, threads_nonblocking,
          issue_ok (a big PR merges only on a valid issue, needs_issue)
    A regular PR, or a big PR on a valid issue, merges on your own approval of
    the current head, from this run or earlier; someone else's approval
    never stands in for it (user, 2026-12-16: "for PRs where no change
    request, nitpicks worked on, please merge if they have valid issues";
    "even for Big PRs with a valid issue ... approved by me (claude), please
    merge. dont trust someone else's approval").
    Each blocker is {code, text}; code is one of policy, review, ci, admin,
    protection. Only protection blockers (required approvals, code owners,
    a BLOCKED or BEHIND merge state) can be bypassed, and only for low-risk
    maintenance (split_bypass).
    """
    b: list[dict] = []

    def add(code, text):
        b.append({"code": code, "text": text})

    if ctx.get("excluded"):
        add("policy", f"excluded: {ctx['excluded']}")
    if ctx.get("ledger_merged"):
        add("policy", "the ledger already records a merge of this PR")
    if live.get("state") != "OPEN":
        add("admin", f"PR is {str(live.get('state')).lower()}")
    if live.get("isDraft"):
        add("admin", "draft")
    if live.get("baseRefName") != live.get("defaultBranch"):
        add("admin", f"targets {live.get('baseRefName')}, not {live.get('defaultBranch')}")

    if not ctx.get("reviewed_sha"):
        add("review", "no review of the current head is recorded")
    elif ctx["reviewed_sha"] != live.get("headRefOid"):
        add("review", "the head moved after the review: review the new commits first")
    if ctx.get("review") != "clean":
        add("review", f"the review result is '{ctx.get('review')}', not clean")
    if ctx.get("open_issues"):
        add("review", f"{ctx['open_issues']} recorded issue(s) still open")

    if live.get("mergeable") == "CONFLICTING":
        add("admin", "merge conflicts")
    elif live.get("mergeable") != "MERGEABLE":
        add("admin", "GitHub has not computed mergeability yet; check again")
    mss = live.get("mergeStateStatus")
    if mss in ("BLOCKED", "BEHIND"):
        add("protection", f"GitHub merge state is {mss}")
    elif mss in ("DIRTY", "DRAFT", "UNKNOWN"):
        add("admin", f"GitHub merge state is {mss}")

    ci = live.get("ci") or {"state": "none"}
    if ci["state"] != "green":
        bad = [f"{k}: {v}" for k, v in (ci.get("required") or {}).items() if v != "ok"]
        bad += [f"{k}: failing" for k in ci.get("other_failing") or []]
        bad += [f"{k}: pending" for k in ci.get("other_pending") or []]
        add("ci", f"checks {ci['state']}" + (f" ({', '.join(bad)})" if bad else ""))
    elif ci.get("age_days") is not None and ci["age_days"] > cfg["ci_max_age_days"]:
        add("ci", f"CI last ran {ci['age_days']} days ago: update the branch and let it run again")
    elif ctx.get("develop_overlap"):
        add("ci", "CI predates develop changes to " + ", ".join(ctx["develop_overlap"][:5])
            + ": update the branch and let CI run again")

    rules = ctx.get("rules") or {}
    approval = ctx.get("approval") or {}
    if rules.get("required_approvals") and live.get("reviewDecision") != "APPROVED":
        add("protection", f"required approval missing (review decision {live.get('reviewDecision')})")
    if approval.get("changes_requested_by"):
        add("admin", "changes requested by " + ", ".join(approval["changes_requested_by"]))
    if approval.get("own_changes_requested"):
        add("review", "your own earlier request for changes still stands")
    threads = live.get("unresolved_threads") or 0
    if threads and (rules.get("thread_resolution") or not ctx.get("threads_nonblocking")):
        add("admin", f"{threads} unresolved review thread(s)")

    category = ctx.get("category")
    if needs_issue(category, cfg, live.get("author")) and not ctx.get("issue_ok"):
        add("policy", NO_VALID_ISSUE)
    elif category in ("regular", "major") and not ctx.get("self_approved_head"):
        add("policy", "no approval of the current head")
    elif category == "low-risk" and ctx.get("fixed_this_run"):
        add("policy", "fixed in this run: the merge waits for the next run")
    elif category not in CATEGORY_RANK:
        add("policy", f"unknown category {category!r}")
    return b


def approved_merge_blockers(live: dict, ci: dict, cfg: dict, overlap: list[str] | None = None) -> list[str]:
    """Why an open PR may not merge on the user's "merge all the approved PRs".

    User, 2026-11-26: "merge all the PRs approved, don't rebase, just ensure
    all are merged as long as their CI is green, merge each one at a time
    without rebasing the next". Your own latest decisive review must be an
    approval of the current head; every check green and fresh; no other
    standing change request; no unresolved thread; GitHub reports the PR
    CLEAN. No bypass of any kind: an empty list means a plain squash merge.
    """
    out: list[str] = []
    excluded = exclusion_reason(live["author"], cfg)
    if excluded:
        out.append(f"excluded: {excluded}")
    if live.get("state") != "OPEN":
        out.append(f"PR is {str(live.get('state')).lower()}")
    if live.get("isDraft"):
        out.append("draft")
    if live.get("baseRefName") != live.get("defaultBranch"):
        out.append(f"targets {live.get('baseRefName')}, not {live.get('defaultBranch')}")
    me = norm_login(cfg["self_login"])
    author = norm_login(live["author"].get("login"))
    latest: dict[str, dict] = {}
    for r in sorted(live.get("reviews") or [], key=lambda r: r.get("submittedAt") or ""):
        who = norm_login((r.get("author") or {}).get("login"))
        if who and who != author and r.get("state") in ("APPROVED", "CHANGES_REQUESTED", "DISMISSED"):
            latest[who] = r
    mine = latest.get(me)
    if not mine or mine["state"] != "APPROVED":
        out.append("no standing approval of yours")
    elif (mine.get("commit") or {}).get("oid") != live.get("headRefOid"):
        out.append("head moved after your approval: review the new commits first")
    others = sorted(w for w, r in latest.items() if r["state"] == "CHANGES_REQUESTED" and w != me)
    if others:
        out.append("changes requested by " + ", ".join(others))
    if live.get("unresolved_threads"):
        out.append(f"{live['unresolved_threads']} unresolved review thread(s)")
    if live.get("mergeable") != "MERGEABLE":
        out.append(f"mergeable is {live.get('mergeable')}")
    if live.get("mergeStateStatus") not in ("CLEAN", "HAS_HOOKS"):
        out.append(f"GitHub merge state is {live.get('mergeStateStatus')}")
    if ci["state"] != "green":
        bad = [f"{k}: {v}" for k, v in (ci.get("required") or {}).items() if v != "ok"]
        bad += [f"{k}: failing" for k in ci.get("other_failing") or []]
        bad += [f"{k}: pending" for k in ci.get("other_pending") or []]
        out.append(f"checks {ci['state']}" + (f" ({', '.join(bad)})" if bad else ""))
    elif ci.get("age_days") is not None and ci["age_days"] > cfg["ci_max_age_days"]:
        out.append(f"CI last ran {ci['age_days']} days ago")
    elif overlap:
        out.append("CI predates develop changes to " + ", ".join(overlap[:5]))
    return out


# ------------------------------------------------------- approved PR monitor

# Jobs that only repeat what other jobs did: with their shards cancelled, #5629's "Backend shard report"
# failed on "produced no test reports" (2026-12-28).
CHECKPOINT_RE = re.compile(r"checkpoint|shard report|\bgate\b", re.I)


def red_kind(contexts: list[dict]) -> str | None:
    """None (nothing red) | cancelled (only cancelled jobs and the checkpoints they pulled down) | failed."""
    newest: dict[str, dict] = {}
    for c in contexts:
        if c["status"] == "COMPLETED" and (c.get("at") or "") >= (newest.get(c["name"], {}).get("at") or ""):
            newest[c["name"]] = c
    bad = [c for c in newest.values() if c.get("conclusion") not in OK_CONCLUSIONS]
    if not bad:
        return None
    failed = [c for c in bad if c.get("conclusion") == "FAILURE"]
    if all(CHECKPOINT_RE.search(c["name"]) for c in failed) and len(failed) < len(bad):
        return "cancelled"
    return "failed"


def monitor_step(live: dict, ci: dict, cfg: dict, failure: str | None = None, now: datetime | None = None) -> tuple[str, str]:
    """What the approved-PR monitor does next with one PR: (step, why).

    skip     not ours to touch, or no standing approval of ours
    person   the session has to read something: conflict, change request, thread, new commits, real failure
    carry    only base merges landed since the approval: carry the review, approve the new head
    inspect  a check failed and nobody has read why yet (failure is None)
    running  checks are queued or running
    start    CI has to run again: cancelled, infrastructure, or never reported
    merge    everything is green: hand it to merge-approved, which applies the full gate
    """
    if exclusion_reason(live["author"], cfg):
        return "skip", "excluded author"
    if live.get("state") != "OPEN" or live.get("isDraft"):
        return "skip", "not open" if live.get("state") != "OPEN" else "draft"
    approval = standing_approval(live.get("reviews"), cfg["self_login"])
    if not approval:
        return "skip", "no standing approval of yours"
    standing = standing_change_requests(live)
    if standing:
        return "person", "changes requested by " + ", ".join(standing)
    if live.get("mergeable") == "CONFLICTING":
        return "person", "conflicts with develop"
    if live.get("unresolved_threads"):
        return "person", f"{live['unresolved_threads']} unresolved review thread(s)"
    delta = commit_delta(live, (approval.get("commit") or {}).get("oid") or "", set())
    if delta == "base-merges":
        return "carry", "only merges of develop since the approval"
    if delta != "none":
        return "person", f"new commits since the approval ({delta}): review them"
    going = any(c["status"] != "COMPLETED" for c in live["contexts"])
    red = red_kind(live["contexts"])
    if red == "failed":
        if failure is None:
            return "inspect", "a check failed"
        if failure == "code":
            return "person", "a check failed on this change"
    if going:
        return "running", "checks queued or running"
    if red:
        return "start", "cancelled" if red == "cancelled" else "infrastructure failure"
    if ci["state"] == "green":
        return "merge", "every check is green"
    stamps = [c["at"] for c in live["contexts"] if c.get("at")]
    quiet = cfg["monitor"]["missing_check_hours"]
    if stamps and now and (now - parse_time(max(stamps))).total_seconds() < quiet * 3600:
        return "running", "a required check has not reported yet"
    return "start", "a required check never ran"


def in_backlog(number: int, cfg: dict) -> bool:
    """True for a PR of the temporary backlog list, monitor.backlog.prs.

    User, 2026-12-30: "dont create the no rebase as a rule, its just a temporary fix to clear the current
    backlog". Every other PR keeps the freshness rule.
    """
    return number in ((cfg["monitor"].get("backlog") or {}).get("prs") or ())


def updated_once(number: int, base_date: str | None, cfg: dict) -> bool:
    """True when a backlog PR holds develop as of backlog.updated_since: it had its one update.

    User, 2026-12-29: "rebase all the approved PRs ... once, and once their ci pass, just merge all of
    them without rebasing each of them after a merge". An unknown date is False, so the freshness rule stays.
    """
    if not in_backlog(number, cfg) or not base_date:
        return False
    return parse_time(base_date) >= parse_time(cfg["monitor"]["backlog"]["updated_since"])


def max_running(numbers, cfg: dict) -> int:
    """How many approved PRs may be in flight: the backlog's number while one of its PRs is open."""
    m = cfg["monitor"]
    return m["backlog"]["max_running"] if any(in_backlog(n, cfg) for n in numbers) else m["max_running"]


def merge_skip_step(reason: str) -> str:
    """What a merge-approved SKIP means for the monitor: start | running | person."""
    if any(t in reason for t in ("draft", "changes requested", "unresolved", "CONFLICTING", "no valid issue",
                                 "open issue", "excluded", "head moved", "no standing approval", "checks failing")):
        return "person"
    if any(t in reason for t in ("CI predates", "CI last ran", "is BEHIND")):
        return "start"
    if any(t in reason for t in ("is UNKNOWN", "checks pending")):
        return "running"
    return "person"


def split_bypass(blockers: list[dict], category: str, cfg: dict) -> tuple[list[dict], list[dict]]:
    """(hard, bypassed). Low-risk maintenance may merge past branch-protection
    rules when low_risk.bypass_protection is on (user decision, 2026-11-23).
    CI, conflicts, change requests, open threads and every policy and review
    blocker stay hard for every category."""
    if category == "low-risk" and cfg["low_risk"].get("bypass_protection"):
        return [x for x in blockers if x["code"] != "protection"], [x for x in blockers if x["code"] == "protection"]
    return list(blockers), []


# --------------------------------------------------------------- decide

def decide(f: dict) -> dict:
    """Map one PR's facts to a report bucket and the actions to take now.

    f: excluded, closed, merged, draft, category, review (clean | fixed |
       changes | waiting-on-author | not-reviewed), ci (green | pending |
       failing | none), approval_counts, fixed_this_run, prior_fixes,
       open_issues, self_approved_head, admin_blockers [text], issue_needed
       (needs_issue), issue_ok (it links a Jira key, a GitHub issue the core
       team opened or approved, or a contributor's issue you validated)
    actions: approve, request-changes, merge, wait-ci (in order)
    A big PR without a valid issue is reviewed and its nits fixed, but never
    approved or merged: it goes to B and the user approves it (user,
    2026-12-02). Nothing is ever posted on the PR about its issue. A small
    PR needs no issue (user, 2026-12-17). With a clean review and green
    checks it is approved and merged in the same run.
    """

    def out(bucket, actions, why, **extra):
        return {"bucket": bucket, "actions": actions, "why": why, **extra}

    if f.get("excluded"):
        return out("F", [], f"excluded: {f['excluded']}")
    if f.get("merged"):
        return out("A", [], "merged")
    if f.get("closed"):
        return out("E", [], "closed")
    if f.get("draft"):
        return out("G", [], "draft: the author has not marked it ready")
    review = f.get("review") or "not-reviewed"
    category = f.get("category")
    if review == "not-reviewed":
        return out("N", [], "not reviewed in this run; the next run continues from the ledger")
    if review == "waiting-on-author":
        return out("C", [], "waiting on the author: the requested changes have not been pushed")
    if review == "changes":
        return out("C", ["request-changes"], "the review found issues the author must address")

    ci = f.get("ci") or "none"
    admin = f.get("admin_blockers") or []
    approve = [] if f.get("self_approved_head") else ["approve"]

    if f.get("open_issues") and review == "clean":
        return out("C", [], f"{f['open_issues']} recorded issue(s) are still open; the review cannot be clean")

    if category == "low-risk":
        if f.get("fixed_this_run") or review == "fixed":
            return out("D", [], "fixes pushed in this run; CI re-runs and the merge is decided on the next run")
        if ci == "failing":
            return out("G", [], "required checks failing")
        if ci in ("pending", "none"):
            why = "required checks still running" if ci == "pending" else "no CI ran on the head, so it cannot be verified"
            return out("G", ["wait-ci"] if ci == "pending" else [], why)
        if admin:
            return out("G", approve, "; ".join(admin))
        kind = "after-fix" if f.get("prior_fixes") else "first-run"
        why = f"low-risk maintenance, {kind} merge"
        if f.get("bypass"):
            why += "; bypassing branch protection: " + "; ".join(f["bypass"])
        return out("A", approve + ["merge"], why, merge_kind=kind, bypass=list(f.get("bypass") or []))

    if category in ("regular", "major") and f.get("issue_needed", category == "major") and not f.get("issue_ok"):
        return out("B", [], NO_VALID_ISSUE)

    if category in ("regular", "major"):
        kind = "approved-regular" if category == "regular" else "approved-major"
        if review == "fixed":
            return out("G", ["wait-ci"], "minor fixes pushed in this run: once CI is green on them, review the fix commits, approve and merge")
        if ci == "failing":
            return out("G", [], "required checks failing")
        if ci in ("pending", "none"):
            return out("G", approve + ["wait-ci"] if ci == "pending" else approve,
                       "checks still running: approved, the merge waits for green" if ci == "pending" else "no CI ran on the head")
        if admin:
            return out("G", approve, "; ".join(admin))
        why = "valid issue, review clean, no change request, checks green, your approval of the head"
        return out("A", approve + ["merge"], why, merge_kind=kind)

    return out("G", [], f"unknown category {category!r}")
