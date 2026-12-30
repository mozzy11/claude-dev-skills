"""Scenario tests for review-all-prs.

Run: python3 -I -m unittest discover -s openelis-global/review-all-prs/tests -v
(from the skills repository root), or python3 -I tests/test_policy.py.
"""

import copy
import json
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import policy  # noqa: E402
import prs  # noqa: E402

CFG = json.loads((ROOT / "config.json").read_text())
RUN_START = datetime(2026, 11, 23, 12, 0, tzinfo=timezone.utc)
NOW = datetime(2026, 11, 23, 13, 0, tzinfo=timezone.utc)
BEFORE = "2026-11-20T10:00:00Z"
DURING = "2026-11-23T12:30:00Z"
GREEN = [
    {"name": n, "status": "COMPLETED", "conclusion": "SUCCESS", "required": True, "at": "2026-11-23T11:00:00Z"}
    for n in ("01 Checkpoint - Backend", "02 Checkpoint - Frontend", "03 Checkpoint - E2E", "Validation / Submodule pins")
]
RULES = {
    "required_checks": [c["name"] for c in GREEN],
    "required_approvals": 1,
    "thread_resolution": True,
}


def make_pr(**kw):
    pr = {
        "key": "DIGI-UW/OpenELIS-Global-2#100",
        "repo": "DIGI-UW/OpenELIS-Global-2",
        "number": 100,
        "title": "fix(results): keep the unit when a result is edited",
        "body": "",
        "state": "OPEN",
        "isDraft": False,
        "createdAt": "2026-11-01T09:00:00Z",
        "author": {"__typename": "User", "login": "contributor1", "name": "A Contributor"},
        "baseRefName": "develop",
        "defaultBranch": "develop",
        "headRefOid": "sha2",
        "additions": 40,
        "deletions": 10,
        "changedFiles": 3,
        "files": [
            {"path": "src/main/java/org/openelisglobal/result/ResultServiceImpl.java"},
            {"path": "src/test/java/org/openelisglobal/result/ResultServiceImplTest.java"},
            {"path": "frontend/src/components/resultPage/ResultRow.js"},
        ],
        "reviews": [],
        "reviewer_permissions": {},
        "commits": [
            {"oid": "sha1", "headline": "fix unit", "parents": 1, "date": "2026-11-02T09:00:00Z"},
            {"oid": "sha2", "headline": "address review", "parents": 1, "date": "2026-11-10T09:00:00Z"},
        ],
        "contexts": copy.deepcopy(GREEN),
        "mergeable": "MERGEABLE",
        "mergeStateStatus": "CLEAN",
        "reviewDecision": "REVIEW_REQUIRED",
        "unresolved_threads": 0,
    }
    pr.update(kw)
    return pr


def review(login, state, sha, at=BEFORE):
    return {"author": {"__typename": "User", "login": login}, "state": state, "submittedAt": at, "commit": {"oid": sha}}


def evaluate(pr, *, review_result="clean", reviewed_sha=None, fixes=(), run_id="run2", open_issues=0,
             delta=None, override=None, why=None, rules=RULES, cfg=CFG, issue_ok=True, develop_overlap=()):
    """Mirror prs.facts_for with plain data: returns (decision, hard gate blockers, category)."""
    cls = policy.classify(pr, CFG)
    category, _ = policy.apply_override(cls["category"], override, why)
    own = {f["sha"] for f in fixes}
    approval = policy.approval_analysis(pr, CFG, RUN_START, own, delta)
    ci = policy.ci_state(pr["contexts"], rules["required_checks"], NOW)
    fixed_this_run = any(f["run"] == run_id for f in fixes)
    prior = any(f["run"] != run_id for f in fixes)
    self_ok = policy.self_approved_head(pr, CFG)
    ctx = {
        "excluded": policy.exclusion_reason(pr["author"], CFG),
        "category": category,
        "review": review_result,
        "reviewed_sha": reviewed_sha or pr["headRefOid"],
        "approval": approval,
        "fixed_this_run": fixed_this_run,
        "open_issues": open_issues,
        "rules": rules,
        "issue_ok": issue_ok,
        "self_approved_head": self_ok,
        "develop_overlap": list(develop_overlap),
    }
    gate = policy.merge_gate(dict(pr, ci=ci), ctx, cfg)
    hard, bypassed = policy.split_bypass(gate, category, cfg)
    admin = [g["text"] for g in hard if g["code"] in ("admin", "protection") or g["text"].startswith(("CI last ran", "CI predates"))]
    if not self_ok:
        admin = [a for a in admin if not a.startswith("required approval missing")]
    d = policy.decide({
        "excluded": ctx["excluded"], "merged": False, "closed": False, "draft": pr["isDraft"],
        "category": category, "review": review_result, "ci": ci["state"], "approval_counts": approval["counts"],
        "fixed_this_run": fixed_this_run, "prior_fixes": prior, "open_issues": open_issues,
        "self_approved_head": self_ok, "admin_blockers": admin, "bypass": [g["text"] for g in bypassed],
        "issue_needed": policy.needs_issue(category, cfg, pr["author"]), "issue_ok": issue_ok,
    })
    return d, [g["text"] for g in hard], category


def dependabot_pr(title, body, files, **kw):
    return make_pr(
        title=title, body=body, author={"__typename": "Bot", "login": "dependabot"},
        files=[{"path": f} for f in files], changedFiles=len(files), additions=4, deletions=4,
        commits=[{"oid": "dsha1", "headline": title, "parents": 1, "date": "2026-11-21T09:00:00Z"}],
        headRefOid="dsha1", **kw,
    )


LODASH = dependabot_pr(
    "build(deps): bump lodash from 4.17.20 to 4.17.21 in /frontend",
    "Bumps [lodash](https://github.com/lodash/lodash) from 4.17.20 to 4.17.21.\n<details><summary>Commits</summary>Bump x from 1 to 9</details>",
    ["frontend/package.json", "frontend/package-lock.json"],
)

PR4606_BODY = """Bumps the maven-security group with 4 updates in the / directory: com.sun.mail:jakarta.mail, [org.springframework:spring-webmvc](https://github.com/spring-projects/spring-framework), [net.sf.jasperreports:jasperreports](x) and [org.apache.poi:poi](y).

Updates `com.sun.mail:jakarta.mail` from 1.6.5 to 1.6.8

Updates `org.springframework:spring-webmvc` from 6.2.19 to 7.0.9
<details>
<summary>Release notes</summary>
<li>Bump flatted from 3.3.1 to 3.4.2</li>
</details>

Updates `net.sf.jasperreports:jasperreports` from 6.20.0 to 6.20.6

Updates `org.apache.poi:poi` from 5.2.3 to 5.4.0
"""

PR4751_BODY = """Bumps the docker-images group with 1 update in the / directory: maven.
Bumps the docker-images group with 2 updates in the /fhir directory: tomcat and hapiproject/hapi.

Updates `maven` from 3-eclipse-temurin-21 to 3-eclipse-temurin-26

Updates `tomcat` from 9.0.121-jre17-temurin-noble to 9.0.122-jre17-temurin-noble

Updates `hapiproject/hapi` from v6.6.0-tomcat to v6.10.1-tomcat

Updates `nginx` from 1.27-alpine to 1.29-alpine
"""

PR4902_BODY = """Bumps the github-actions group with 6 updates in the / directory:

| Package | From | To |
| --- | --- | --- |
| [actions/checkout](https://github.com/actions/checkout) | `6` | `7` |
| [actions/setup-python](https://github.com/actions/setup-python) | `5` | `7` |
| [actions/setup-java](https://github.com/actions/setup-java) | `5` | `6` |
| [actions/upload-artifact](https://github.com/actions/upload-artifact) | `4` | `7` |
| [actions/setup-node](https://github.com/actions/setup-node) | `6` | `7` |
| [actions/download-artifact](https://github.com/actions/download-artifact) | `7` | `8` |
"""


class Scenarios(unittest.TestCase):
    def test_01_merge_needs_your_own_approval_never_someone_elses(self):
        # user, 2026-12-16: "approved by me (claude), please merge. dont trust someone else's approval"
        pr = make_pr(
            reviews=[review("kakumba", "CHANGES_REQUESTED", "sha1", "2026-11-05T09:00:00Z"),
                     review("kakumba", "APPROVED", "sha2", BEFORE)],
            reviewer_permissions={"kakumba": "write"}, reviewDecision="APPROVED",
        )
        d, gate, category = evaluate(pr)
        self.assertEqual(category, "regular")
        self.assertEqual(gate, ["no approval of the current head"])
        self.assertEqual((d["bucket"], d["actions"]), ("A", ["approve", "merge"]))
        self.assertEqual(d["merge_kind"], "approved-regular")
        mine = dict(pr, reviews=pr["reviews"] + [review("mozzy11", "APPROVED", "sha2", DURING)])
        d, gate, _ = evaluate(mine)
        self.assertEqual(gate, [])
        self.assertEqual((d["bucket"], d["actions"]), ("A", ["merge"]))

    def test_02_previously_approved_with_minor_fix_merges_after_ci(self):
        pr = make_pr(reviews=[review("kakumba", "APPROVED", "sha2")], reviewer_permissions={"kakumba": "write"},
                     reviewDecision="APPROVED")
        d, gate, _ = evaluate(pr, review_result="fixed", reviewed_sha="sha2")
        self.assertEqual((d["bucket"], d["actions"]), ("G", ["wait-ci"]))
        self.assertNotIn("merge", d["actions"])
        fixed = make_pr(
            reviews=pr["reviews"], reviewer_permissions=pr["reviewer_permissions"], reviewDecision="APPROVED",
            headRefOid="fix1",
            commits=pr["commits"] + [{"oid": "fix1", "headline": "rename helper", "parents": 1, "date": DURING}],
        )
        pending = copy.deepcopy(GREEN)
        pending[2].update(status="IN_PROGRESS", conclusion=None)
        d, gate, _ = evaluate(dict(fixed, contexts=pending), fixes=[{"sha": "fix1", "run": "run2"}])
        self.assertEqual(d["bucket"], "G")
        self.assertIn("wait-ci", d["actions"])
        d, gate, _ = evaluate(fixed, fixes=[{"sha": "fix1", "run": "run2"}])
        self.assertEqual(gate, ["no approval of the current head"])
        self.assertEqual((d["bucket"], d["actions"]), ("A", ["approve", "merge"]))
        reapproved = dict(fixed, reviews=pr["reviews"] + [review("kakumba", "APPROVED", "fix1", DURING)])
        d, gate, _ = evaluate(reapproved, fixes=[{"sha": "fix1", "run": "run2"}])
        self.assertEqual(gate, ["no approval of the current head"], "another reviewer's approval never stands in for yours")
        mine = dict(fixed, reviews=pr["reviews"] + [review("mozzy11", "APPROVED", "fix1", DURING)])
        d, gate, _ = evaluate(mine, fixes=[{"sha": "fix1", "run": "run2"}])
        self.assertEqual(gate, [])
        self.assertEqual((d["bucket"], d["actions"]), ("A", ["merge"]))
        after_cr = dict(fixed, reviews=[review("kakumba", "CHANGES_REQUESTED", "sha2"),
                                        review("kakumba", "APPROVED", "fix1", DURING)])
        d, gate, _ = evaluate(after_cr, fixes=[{"sha": "fix1", "run": "run2"}])
        self.assertIn("no approval of the current head", gate)
        self.assertEqual((d["bucket"], d["actions"]), ("A", ["approve", "merge"]))

    def _major_feature(self, **kw):
        files = [{"path": f"frontend/src/components/x/F{i}.js"} for i in range(8)] + [
            {"path": f"src/main/java/org/openelisglobal/x/S{i}.java"} for i in range(8)
        ] + [{"path": "src/main/resources/liquibase/3.6.x.x/040-x.xml"}]
        return make_pr(title="feat(storage): box view for sample storage", files=files, changedFiles=len(files),
                       additions=900, deletions=50, **kw)

    def test_03_major_without_approved_issue_is_approved_not_merged(self):
        pr = self._major_feature(reviews=[review("kakumba", "APPROVED", "sha2")],
                                 reviewer_permissions={"kakumba": "write"}, reviewDecision="APPROVED")
        d, gate, category = evaluate(pr, issue_ok=False)
        self.assertEqual(category, "major")
        self.assertEqual((d["bucket"], d["actions"]), ("B", []))
        self.assertIn(policy.NO_VALID_ISSUE, gate)

    def test_03a_major_without_approved_issue_never_gets_an_issue_comment(self):
        # user, 2026-12-02: never comment on a PR about its issue; only tell the user
        for result in ("clean", "changes", "waiting-on-author"):
            d, _, _ = evaluate(self._major_feature(), review_result=result, issue_ok=False)
            self.assertFalse(any("issue" in a for a in d["actions"]), (result, d["actions"]))
            self.assertNotIn("merge", d["actions"])
            self.assertNotIn("approve", d["actions"])

    def test_03b_major_on_approved_issue_merges_like_regular(self):
        # user, 2026-12-02: big PRs with a validated issue get their nits fixed and merge on green
        pr = self._major_feature(reviews=[review("kakumba", "APPROVED", "sha2")],
                                 reviewer_permissions={"kakumba": "write"}, reviewDecision="APPROVED")
        d, gate, category = evaluate(pr, issue_ok=True)
        self.assertEqual((category, d["bucket"], d.get("merge_kind"), d["actions"]),
                         ("major", "A", "approved-major", ["approve", "merge"]))
        self.assertEqual(gate, ["no approval of the current head"])
        mine = self._major_feature(reviews=[review("kakumba", "APPROVED", "sha2"), review("mozzy11", "APPROVED", "sha2", DURING)],
                                   reviewer_permissions={"kakumba": "write"}, reviewDecision="APPROVED")
        d, gate, _ = evaluate(mine, issue_ok=True)
        self.assertEqual(gate, [])

    def test_03c_major_on_approved_issue_is_approved_and_merged_in_the_same_run(self):
        # user, 2026-12-16: "for PRs where no change request, nitpicks worked on, please merge if they have valid issues"
        d, gate, _ = evaluate(self._major_feature(), issue_ok=True)
        self.assertEqual((d["bucket"], d["actions"]), ("A", ["approve", "merge"]))
        self.assertIn("no approval of the current head", gate)
        pr = self._major_feature(reviews=[review("mozzy11", "APPROVED", "sha2", DURING)],
                                 reviewer_permissions={"mozzy11": "admin"}, reviewDecision="APPROVED")
        d, gate, _ = evaluate(pr, issue_ok=True)
        self.assertEqual(gate, [])
        self.assertEqual((d["bucket"], d["actions"]), ("A", ["merge"]))

    def test_03d_major_on_approved_issue_never_bypasses_protection(self):
        pr = self._major_feature(reviews=[review("kakumba", "APPROVED", "sha2")],
                                 reviewer_permissions={"kakumba": "write"}, reviewDecision="REVIEW_REQUIRED",
                                 mergeStateStatus="BLOCKED")
        d, gate, _ = evaluate(pr, issue_ok=True)
        self.assertNotIn("merge", d["actions"])
        self.assertTrue(any("BLOCKED" in g for g in gate))

    def test_04_new_pr_on_a_valid_issue_is_approved_and_merged_on_green(self):
        pr = make_pr(title="feat(reports): add a site column to the export", additions=70, deletions=5)
        d, gate, category = evaluate(pr)
        self.assertEqual(category, "regular")
        self.assertEqual((d["bucket"], d["actions"], d["merge_kind"]), ("A", ["approve", "merge"], "approved-regular"))
        self.assertIn("no approval of the current head", gate)
        pending = copy.deepcopy(GREEN)
        pending[2].update(status="IN_PROGRESS", conclusion=None)
        d, _, _ = evaluate(dict(pr, contexts=pending))
        self.assertEqual((d["bucket"], d["actions"]), ("G", ["approve", "wait-ci"]))
        big = make_pr(title="feat(reports): new export builder", additions=500, deletions=20)
        d, gate, category = evaluate(big, issue_ok=False)
        self.assertEqual((category, d["bucket"], d["actions"]), ("major", "B", []))
        d, gate, category = evaluate(big, issue_ok=True)
        self.assertEqual((category, d["bucket"], d["actions"]), ("major", "A", ["approve", "merge"]))

    def test_04a_small_pr_without_a_valid_issue_merges_on_green(self):
        # user, 2026-12-17: "remember small PRs can be merged even without a valid issue"
        human = {"__typename": "User", "login": "contributor1"}
        self.assertFalse(policy.needs_issue("regular", CFG, human))
        self.assertTrue(policy.needs_issue("major", CFG, human))
        self.assertFalse(policy.needs_issue("low-risk", CFG))
        pr = make_pr(reviews=[review("kakumba", "APPROVED", "sha2")], reviewer_permissions={"kakumba": "write"},
                     reviewDecision="APPROVED")
        d, gate, category = evaluate(pr, issue_ok=False)
        self.assertEqual((category, d["bucket"], d["actions"]), ("regular", "A", ["approve", "merge"]))
        self.assertNotIn(policy.NO_VALID_ISSUE, gate)
        d, _, _ = evaluate(pr, review_result="fixed", reviewed_sha="sha2", issue_ok=False)
        self.assertEqual((d["bucket"], d["actions"]), ("G", ["wait-ci"]))
        d, gate, _ = evaluate(LODASH, issue_ok=False)
        self.assertEqual((d["bucket"], d["actions"]), ("A", ["approve", "merge"]))

    def test_04c_you_validate_a_contributor_bug_or_improvement_never_a_feature(self):
        # user, 2026-12-17: "if the issue fixes a bug or an improvement, but not a new feature ... if you find
        # the bug reproducible or the improvement necessary ... validate it and consider the issue valid";
        # "be careful about UI improvement that introduces new features"
        open_issue = {"ref": "r#7", "ok": False, "state": "open", "why": "opened by contributor1, not core team"}
        self.assertIsNone(policy.issue_validation_refusal(open_issue, "bug"))
        self.assertIsNone(policy.issue_validation_refusal(open_issue, "improvement"))
        self.assertIn("new feature", policy.issue_validation_refusal(open_issue, "feature"))
        self.assertIn("unknown kind", policy.issue_validation_refusal(open_issue, "chore"))
        self.assertIn("already valid", policy.issue_validation_refusal(dict(open_issue, ok=True, why="opened by core team (pmanko)"), "bug"))
        closed = dict(open_issue, state="closed", state_reason="completed")
        self.assertIn("superseded", policy.issue_validation_refusal(closed, "bug"))
        self.assertIn("not reproducible", policy.issue_validation_refusal(open_issue, "bug", {"verdict": "invalid", "at": "2026-12-17T10:00:00Z"}))
        self.assertIn("not an issue", policy.issue_validation_refusal(None, "bug"))
        d, _, _ = evaluate(self._major_feature(), issue_ok=True)
        self.assertEqual((d["bucket"], d["actions"]), ("A", ["approve", "merge"]),
                         "a big PR on an issue you validated merges like one on a core team issue")

    def test_04d_close_invalid_only_for_a_contributor_issue_nobody_validated(self):
        # user, 2026-12-17: "if you find an invalid issue ie one not created by core team and issue not
        # reproducible, close both the PR and issue with a comment"
        pr = make_pr()
        flag = {"verdict": "flag", "why": "r#7 opened by contributor1"}
        open_issue = {"ref": "r#7", "ok": False, "state": "open", "why": "opened by contributor1, not core team"}
        self.assertIsNone(policy.invalid_close_refusal(pr, flag, open_issue, None, CFG))
        self.assertIn("valid issue", policy.invalid_close_refusal(pr, {"verdict": "ok", "why": "Jira OGC-12"}, open_issue, None, CFG))
        self.assertIn("issue is valid", policy.invalid_close_refusal(pr, flag, dict(open_issue, ok=True, why="validated (bug)"), None, CFG))
        self.assertIn("excluded", policy.invalid_close_refusal(make_pr(author={"login": "pmanko"}), flag, open_issue, None, CFG))
        self.assertIn("bot PR", policy.invalid_close_refusal(LODASH, flag, open_issue, None, CFG))
        self.assertIn("is closed", policy.invalid_close_refusal(dict(pr, state="CLOSED"), flag, open_issue, None, CFG))
        closed = dict(open_issue, state="closed", state_reason="not_planned")
        self.assertIn("superseded", policy.invalid_close_refusal(pr, flag, closed, None, CFG))
        self.assertIsNone(policy.invalid_close_refusal(pr, flag, closed, {"verdict": "invalid"}, CFG),
                          "a second PR on an issue close-invalid already closed is closed too")

    def test_04e_issue_status_reads_your_validations_from_the_ledger(self):
        issue = {"user": {"login": "contributor9"}, "html_url": "https://github.com/r/x/issues/7", "title": "t",
                 "state": "open", "state_reason": None}
        calls = []

        def fake_rest(path, *a, **kw):
            calls.append(path)
            return issue if path.endswith("/issues/7") else []

        saved, prs.rest = prs.rest, fake_rest
        try:
            core = {"pmanko"}
            s = prs.github_issue_status("r/x", 7, "contributor1", core)
            self.assertFalse(s["ok"])
            self.assertIn("not validated", s["why"])
            s = prs.github_issue_status("r/x", 7, "contributor1", core, {"r/x#7": {"verdict": "valid", "kind": "bug", "evidence": "repro"}})
            self.assertTrue(s["ok"])
            self.assertIn("validated (bug)", s["why"])
            s = prs.github_issue_status("r/x", 7, "contributor1", core, {"r/x#7": {"verdict": "invalid", "why": "no repro"}})
            self.assertFalse(s["ok"])
            self.assertIn("not reproducible", s["why"])
        finally:
            prs.rest = saved

    def test_04b_your_approval_given_during_this_run_counts_for_the_merge(self):
        pr = make_pr(reviews=[review("mozzy11", "APPROVED", "sha2", DURING)], reviewer_permissions={"mozzy11": "admin"},
                     reviewDecision="APPROVED")
        d, gate, _ = evaluate(pr)
        self.assertEqual(gate, [])
        self.assertEqual((d["bucket"], d["actions"]), ("A", ["merge"]))
        older = make_pr(reviews=[review("mozzy11", "APPROVED", "sha1", DURING)], reviewer_permissions={"mozzy11": "admin"},
                        reviewDecision="APPROVED")
        _, gate, _ = evaluate(older)
        self.assertIn("no approval of the current head", gate)

    def test_05_new_dependabot_pr_without_issues_merges_on_first_run(self):
        self.assertEqual(policy.classify(LODASH, CFG)["category"], "low-risk")
        d, gate, _ = evaluate(LODASH)
        self.assertEqual(d["bucket"], "A")
        self.assertEqual(d["actions"], ["approve", "merge"])
        self.assertEqual(d["merge_kind"], "first-run")
        approved = dict(LODASH, reviews=[review("mozzy11", "APPROVED", "dsha1", DURING)], reviewDecision="APPROVED")
        d, gate, _ = evaluate(approved)
        self.assertEqual(gate, [])
        self.assertEqual(d["actions"], ["merge"])

    def test_06_dependabot_fixed_in_this_run_stops(self):
        pr = dict(LODASH, headRefOid="fix9", reviews=[review("mozzy11", "APPROVED", "fix9", DURING)],
                  reviewDecision="APPROVED",
                  commits=LODASH["commits"] + [{"oid": "fix9", "headline": "pin peer", "parents": 1, "date": DURING}])
        d, gate, _ = evaluate(pr, review_result="fixed", reviewed_sha="dsha1", fixes=[{"sha": "fix9", "run": "run2"}])
        self.assertEqual((d["bucket"], d["actions"]), ("D", []))
        d, gate, _ = evaluate(pr, review_result="clean", fixes=[{"sha": "fix9", "run": "run2"}])
        self.assertEqual(d["bucket"], "D")
        self.assertIn("fixed in this run: the merge waits for the next run", gate)

    def test_07_dependabot_after_fix_merges_on_next_run(self):
        pr = dict(LODASH, headRefOid="fix9", reviews=[review("mozzy11", "APPROVED", "fix9", DURING)],
                  reviewDecision="APPROVED",
                  commits=LODASH["commits"] + [{"oid": "fix9", "headline": "pin peer", "parents": 1, "date": BEFORE}])
        d, gate, _ = evaluate(pr, fixes=[{"sha": "fix9", "run": "run1"}])
        self.assertEqual(gate, [])
        self.assertEqual((d["bucket"], d["merge_kind"]), ("A", "after-fix"))
        d, gate, _ = evaluate(pr, fixes=[{"sha": "fix9", "run": "run1"}], open_issues=1)
        self.assertEqual(d["bucket"], "C")

    def test_08_dependabot_with_failing_ci_is_not_merged(self):
        red = copy.deepcopy(GREEN)
        red[0]["conclusion"] = "FAILURE"
        d, gate, _ = evaluate(dict(LODASH, contexts=red))
        self.assertEqual((d["bucket"], d["actions"]), ("G", []))
        self.assertTrue(any(g.startswith("checks failing") for g in gate))
        running = copy.deepcopy(GREEN)
        running[2].update(status="IN_PROGRESS", conclusion=None)
        d, gate, _ = evaluate(dict(LODASH, contexts=running))
        self.assertEqual((d["bucket"], d["actions"]), ("G", ["wait-ci"]))
        self.assertTrue(any(g.startswith("checks pending") for g in gate))
        d, gate, _ = evaluate(dict(LODASH, contexts=[]), rules=dict(RULES, required_checks=[]))
        self.assertEqual((d["bucket"], d["actions"]), ("G", []))
        self.assertTrue(any(g.startswith("checks none") for g in gate))

    def test_08b_every_validation_check_must_pass_not_only_required(self):
        """User, 2026-11-23: all PRs must pass validation CI checks before a merge."""
        shard = {"name": "Backend shard ${{ matrix.shard }}", "status": "COMPLETED", "conclusion": "FAILURE",
                 "required": False, "at": "2026-11-23T11:00:00Z"}
        d, gate, _ = evaluate(dict(LODASH, contexts=GREEN + [shard]))
        self.assertEqual((d["bucket"], d["actions"]), ("G", []))
        self.assertTrue(any("Backend shard" in g for g in gate), gate)
        running = dict(shard, status="IN_PROGRESS", conclusion=None)
        d, gate, _ = evaluate(dict(LODASH, contexts=GREEN + [running]))
        self.assertEqual((d["bucket"], d["actions"]), ("G", ["wait-ci"]))
        approved = make_pr(reviews=[review("kakumba", "APPROVED", "sha2")], reviewer_permissions={"kakumba": "write"},
                           reviewDecision="APPROVED", contexts=GREEN + [shard])
        d, gate, _ = evaluate(approved)
        self.assertNotIn("merge", d["actions"])

    def test_09_outdated_pr_is_flagged_and_closed(self):
        pr = make_pr(title="OGC-1234: show the unit on the results page", headRefName="ogc-1234-unit",
                     url="u", closing_issues=[], mergeable="MERGEABLE")
        inv = {"repos": {pr["repo"]: {"merged": [
            {"number": 200, "title": "fix(results): unit on results (OGC-1234)", "headRefName": "x",
             "mergedAt": "2026-11-15T00:00:00Z", "url": "https://github.com/DIGI-UW/OpenELIS-Global-2/pull/200"}]}},
               "prs": {pr["key"]: pr}}
        hints = prs.obsolete_hints(pr, inv, CFG)
        self.assertTrue(any("OGC-1234 also landed in" in h for h in hints))
        d = policy.decide({"closed": True})
        self.assertEqual(d["bucket"], "E")

    def test_09b_automated_series_older_pr_is_superseded(self):
        a = make_pr(key="DIGI-UW/OpenELIS-QA#270", repo="DIGI-UW/OpenELIS-QA", number=270, headRefName="b1",
                    title="Known reds: remove those that passed in run 313",
                    author={"__typename": "Bot", "login": "github-actions"}, closing_issues=[])
        b = dict(a, key="DIGI-UW/OpenELIS-QA#276", number=276, title="Known reds: remove those that passed in run 319")
        inv = {"repos": {a["repo"]: {"merged": []}}, "prs": {a["key"]: a, b["key"]: b}}
        self.assertTrue(any("#276" in h for h in prs.obsolete_hints(a, inv, CFG)))
        self.assertFalse(any("series" in h for h in prs.obsolete_hints(b, inv, CFG)))

    def test_10_core_team_pr_is_excluded(self):
        for author in ({"login": "pmanko"}, {"login": "SamuelMale"}, {"login": "someone", "name": "Samwe Male"},
                       {"login": "reagan-meant"}, {"login": "mherman22"}, {"login": "ibacher"}):
            pr = make_pr(author=author, reviews=[review("kakumba", "APPROVED", "sha2")],
                         reviewer_permissions={"kakumba": "write"}, reviewDecision="APPROVED")
            d, gate, _ = evaluate(pr)
            self.assertEqual((d["bucket"], d["actions"]), ("F", []), author)
            self.assertTrue(any(g.startswith("excluded") for g in gate))
        self.assertIsNone(policy.exclusion_reason({"login": "caseyi", "name": "Casey Iiams-Hauser"}, CFG))
        self.assertIn("own PR", policy.exclusion_reason({"login": "mozzy11"}, CFG))

    def test_11_major_dependency_upgrade_is_not_low_risk(self):
        spring = dependabot_pr("build(deps): bump the maven-security group across 1 directory with 4 updates",
                               PR4606_BODY, ["pom.xml"])
        cls = policy.classify(spring, CFG)
        self.assertEqual(cls["category"], "major")
        self.assertTrue(any("spring-webmvc" in b for b in cls["low_risk_blockers"]))
        d, gate, _ = evaluate(spring, issue_ok=False)
        self.assertEqual((d["bucket"], d["actions"]), ("A", ["approve", "merge"]),
                         "a bot PR needs no issue: green checks and a clean review merge it (user, 2026-12-16)")
        red = copy.deepcopy(GREEN)
        red[0]["conclusion"] = "FAILURE"
        d, gate, _ = evaluate(dict(spring, contexts=red), issue_ok=False)
        self.assertNotIn("merge", d["actions"])
        actions = dependabot_pr("build(deps): bump the github-actions group across 1 directory with 6 updates",
                                PR4902_BODY, [f".github/workflows/w{i}.yml" for i in range(6)])
        self.assertEqual(policy.classify(actions, CFG)["category"], "regular")
        approved = dict(actions, reviews=[review("kakumba", "APPROVED", "dsha1")], reviewer_permissions={"kakumba": "write"},
                        reviewDecision="APPROVED")
        for pr in (actions, approved):
            d, gate, _ = evaluate(pr, issue_ok=False)
            self.assertIn("merge", d["actions"])
            self.assertFalse(policy.needs_issue("regular", CFG, pr["author"]))
        self.assertTrue(policy.needs_issue("major", CFG, {"__typename": "User", "login": "contributor1"}))

    def test_12_low_risk_merges_past_branch_protection(self):
        """User decision 2026-11-23: low-risk maintenance may bypass admin rules."""
        pr = dict(LODASH, reviews=[review("mozzy11", "APPROVED", "dsha1", DURING)], reviewDecision="REVIEW_REQUIRED",
                  mergeStateStatus="BLOCKED")
        d, gate, _ = evaluate(pr)
        self.assertEqual(gate, [])
        self.assertEqual((d["bucket"], d["actions"]), ("A", ["merge"]))
        self.assertIn("GitHub merge state is BLOCKED", d["bypass"])
        self.assertTrue(any(b.startswith("required approval missing") for b in d["bypass"]))
        off = dict(CFG, low_risk=dict(CFG["low_risk"], bypass_protection=False))
        d, gate, _ = evaluate(pr, cfg=off)
        self.assertEqual(d["bucket"], "G")
        self.assertNotIn("merge", d["actions"])
        self.assertIn("GitHub merge state is BLOCKED", gate)

    def test_12b_low_risk_never_bypasses_ci_conflicts_reviews_or_policy(self):
        approved = dict(LODASH, reviews=[review("mozzy11", "APPROVED", "dsha1", DURING)], mergeStateStatus="BLOCKED")
        red = copy.deepcopy(GREEN)
        red[0]["conclusion"] = "FAILURE"
        cases = {
            "checks failing": dict(approved, contexts=red),
            "merge conflicts": dict(approved, mergeable="CONFLICTING", mergeStateStatus="DIRTY"),
            "GitHub merge state is DIRTY": dict(approved, mergeStateStatus="DIRTY"),
            "unresolved review thread": dict(approved, unresolved_threads=1),
            "changes requested by okello": dict(approved, reviews=approved["reviews"] + [review("okello", "CHANGES_REQUESTED", "dsha1")]),
            "draft": dict(approved, isDraft=True),
        }
        for want, pr in cases.items():
            d, gate, _ = evaluate(pr)
            self.assertNotIn("merge", d["actions"], want)
            self.assertTrue(any(want in g for g in gate), (want, gate))
        d, gate, _ = evaluate(approved, review_result="fixed", reviewed_sha="dsha1", fixes=[{"sha": "dsha1", "run": "run2"}])
        self.assertEqual(d["bucket"], "D")

    def test_12c_regular_and_major_never_bypass(self):
        blocked = dict(reviewDecision="REVIEW_REQUIRED", mergeStateStatus="BLOCKED",
                       reviews=[review("kakumba", "APPROVED", "sha2")], reviewer_permissions={"kakumba": "write"})
        d, gate, category = evaluate(make_pr(**blocked))
        self.assertEqual((category, d["bucket"]), ("regular", "G"))
        self.assertNotIn("merge", d["actions"])
        self.assertIn("GitHub merge state is BLOCKED", gate)
        hard, bypassed = policy.split_bypass([{"code": "protection", "text": "x"}], "major", CFG)
        self.assertEqual((len(hard), bypassed), (1, []))


class Rules(unittest.TestCase):
    def test_bump_kind(self):
        cases = {
            ("1.6.5", "1.6.8"): "patch", ("6.2.19", "7.0.9"): "major", ("1.27-alpine", "1.29-alpine"): "minor",
            ("3-eclipse-temurin-21", "3-eclipse-temurin-26"): "unknown", ("v6.6.0-tomcat", "v6.10.1-tomcat"): "minor",
            ("9.0.121-jre17-temurin-noble", "9.0.122-jre17-temurin-noble"): "patch", ("0.3.1", "0.4.0"): "major",
            ("2.0.0", "2.0.0-rc1"): "unknown", ("6", "7"): "major", ("1.2.3", "1.2.1"): "downgrade", (None, "1.0"): "unknown",
        }
        for (a, b), want in cases.items():
            self.assertEqual(policy.bump_kind(a, b), want, (a, b))

    def test_release_notes_are_not_read_as_updates(self):
        ups, expected = policy.parse_updates("build(deps): bump the maven-security group across 1 directory with 4 updates", PR4606_BODY)
        self.assertEqual(expected, 4)
        self.assertEqual({u["package"] for u in ups}, {
            "com.sun.mail:jakarta.mail", "org.springframework:spring-webmvc", "net.sf.jasperreports:jasperreports", "org.apache.poi:poi"})

    def test_docker_flavour_change_blocks_low_risk(self):
        pr = dependabot_pr("build(deps): bump the docker-images group across 4 directories with 4 updates",
                           PR4751_BODY, ["Dockerfile", "fhir/Dockerfile", "frontend/Dockerfile", "nginx-proxy/Dockerfile"])
        cls = policy.classify(pr, CFG)
        self.assertNotEqual(cls["category"], "low-risk")
        self.assertTrue(any("maven" in b and "unknown" in b for b in cls["low_risk_blockers"]))

    def test_table_and_group_limits(self):
        ups, expected = policy.parse_updates("bump the github-actions group with 6 updates", PR4902_BODY)
        self.assertEqual((len(ups), expected), (6, 6))
        many = dependabot_pr("build(deps): bump the npm group across 1 directory with 35 updates", "", ["frontend/package.json"])
        cls = policy.classify(many, CFG)
        self.assertTrue(any("could not read" in b for b in cls["low_risk_blockers"]))
        self.assertNotEqual(cls["category"], "low-risk")

    def test_patch_only_packages_block_minor_bumps(self):
        pr = dependabot_pr("build(deps): bump org.springframework:spring-core from 6.2.11 to 6.3.0", "", ["pom.xml"])
        self.assertNotEqual(policy.classify(pr, CFG)["category"], "low-risk")
        pr = dependabot_pr("build(deps): bump org.springframework:spring-core from 6.2.11 to 6.2.12", "", ["pom.xml"])
        self.assertEqual(policy.classify(pr, CFG)["category"], "low-risk")
        for name, want in (("node", True), ("actions/setup-node", False), ("nginx", True), ("react", True),
                           ("@testing-library/react", False), ("org.hibernate.orm:hibernate-core", True)):
            self.assertEqual(policy.is_patch_only(name, CFG), want, name)

    def test_dependabot_touching_code_is_not_low_risk(self):
        pr = dependabot_pr("build(deps): bump lodash from 4.17.20 to 4.17.21", "",
                           ["frontend/package.json", "frontend/src/index.js"])
        self.assertNotEqual(policy.classify(pr, CFG)["category"], "low-risk")

    def test_docs(self):
        small = make_pr(title="docs: fix a typo in the README", files=[{"path": "README.md"}], changedFiles=1,
                        additions=1, deletions=1)
        self.assertEqual(policy.classify(small, CFG)["category"], "low-risk")
        design = dict(small, repo="DIGI-UW/openelis-work", title="docs: clarify the order flow")
        self.assertNotEqual(policy.classify(design, CFG)["category"], "low-risk")
        spec = dict(small, title="EHR Lab Interface FRS v0.3")
        self.assertNotEqual(policy.classify(spec, CFG)["category"], "low-risk")
        long = dict(small, additions=300)
        self.assertNotEqual(policy.classify(long, CFG)["category"], "low-risk")

    def test_override_rules(self):
        self.assertEqual(policy.apply_override("regular", "major", None), ("major", None))
        self.assertEqual(policy.apply_override("regular", "low-risk", "x")[0], "regular")
        self.assertEqual(policy.apply_override("major", "regular", None)[0], "major")
        self.assertEqual(policy.apply_override("major", "regular", "small feat"), ("regular", None))
        self.assertEqual(policy.apply_override("low-risk", "regular", None), ("regular", None))

    def test_no_approval_over_a_standing_change_request(self):
        me = CFG["self_login"]
        cases = [
            ([review("kakumba", "CHANGES_REQUESTED", "sha1")], ["kakumba"]),
            ([review(me, "CHANGES_REQUESTED", "sha1")], [policy.norm_login(me)]),
            ([review("kakumba", "CHANGES_REQUESTED", "sha1"),
              review("kakumba", "DISMISSED", "sha1", "2026-11-21T00:00:00Z")], []),
            ([review("kakumba", "CHANGES_REQUESTED", "sha1"),
              review("kakumba", "APPROVED", "sha2", "2026-11-21T00:00:00Z")], []),
            ([review("kakumba", "CHANGES_REQUESTED", "sha1"),
              review("kakumba", "COMMENTED", "sha2", "2026-11-21T00:00:00Z")], ["kakumba"]),
        ]
        for reviews, want in cases:
            self.assertEqual(policy.standing_change_requests(make_pr(reviews=reviews)), want, reviews)

    def test_approval_rules(self):
        base = dict(reviewDecision="APPROVED")
        cases = [
            ({"reviewer_permissions": {"kakumba": "read"}}, False),
            ({"reviewer_permissions": {"kakumba": "triage"}}, False),
            ({"reviewer_permissions": {"kakumba": "write"}}, True),
        ]
        for extra, want in cases:
            pr = make_pr(reviews=[review("kakumba", "APPROVED", "sha2")], **base, **extra)
            self.assertEqual(policy.approval_analysis(pr, CFG, RUN_START)["counts"], want, extra)
        dismissed = make_pr(reviews=[review("kakumba", "APPROVED", "sha2"), review("kakumba", "DISMISSED", "sha2", "2026-11-21T00:00:00Z")],
                            reviewer_permissions={"kakumba": "write"})
        self.assertFalse(policy.approval_analysis(dismissed, CFG, RUN_START)["counts"])
        bot = make_pr(reviews=[{"author": {"__typename": "Bot", "login": "copilot"}, "state": "APPROVED",
                                "submittedAt": BEFORE, "commit": {"oid": "sha2"}}], reviewer_permissions={"copilot": "write"})
        self.assertFalse(policy.approval_analysis(bot, CFG, RUN_START)["counts"])
        later = make_pr(reviews=[review("kakumba", "APPROVED", "sha1")], reviewer_permissions={"kakumba": "write"})
        a = policy.approval_analysis(later, CFG, RUN_START)
        self.assertEqual((a["delta"], a["counts"]), ("author-changes", False))
        self.assertTrue(policy.approval_analysis(later, CFG, RUN_START, delta_assessment="minor")["counts"])
        merged_base = make_pr(reviews=[review("kakumba", "APPROVED", "sha1")], reviewer_permissions={"kakumba": "write"},
                              commits=[{"oid": "sha1", "headline": "x", "parents": 1},
                                       {"oid": "sha2", "headline": "Merge branch 'develop' into fix-unit", "parents": 2}])
        self.assertEqual(policy.approval_analysis(merged_base, CFG, RUN_START)["delta"], "base-merges")
        other_merge = dict(merged_base, commits=[{"oid": "sha1", "headline": "x", "parents": 1},
                                                 {"oid": "sha2", "headline": "Merge branch 'feature-y' into fix-unit", "parents": 2}])
        self.assertEqual(policy.approval_analysis(other_merge, CFG, RUN_START)["delta"], "author-changes")
        cr = make_pr(reviews=[review("kakumba", "APPROVED", "sha2"), review("okello", "CHANGES_REQUESTED", "sha2")],
                     reviewer_permissions={"kakumba": "write"}, reviewDecision="CHANGES_REQUESTED")
        d, gate, _ = evaluate(cr)
        self.assertNotIn("merge", d["actions"])
        self.assertIn("changes requested by okello", gate)

    def test_ci_state(self):
        self.assertEqual(policy.ci_state([], ["a"])["state"], "pending")
        self.assertEqual(policy.ci_state([], [])["state"], "none")
        extra = GREEN + [{"name": "Backend shard 3", "status": "COMPLETED", "conclusion": "FAILURE", "required": False, "at": "x"}]
        s = policy.ci_state(extra, RULES["required_checks"])
        self.assertEqual((s["state"], s["other_failing"]), ("failing", ["Backend shard 3"]))
        skipped = GREEN + [{"name": "Docs", "status": "COMPLETED", "conclusion": "SKIPPED", "required": False, "at": "x"}]
        self.assertEqual(policy.ci_state(skipped, RULES["required_checks"])["state"], "green")
        waiting = GREEN + [{"name": "fork run", "status": "COMPLETED", "conclusion": "ACTION_REQUIRED", "required": False, "at": "x"}]
        self.assertEqual(policy.ci_state(waiting, RULES["required_checks"])["state"], "failing")
        rerun = GREEN + [dict(GREEN[0], conclusion="FAILURE", at="2026-11-22T00:00:00Z")]
        self.assertEqual(policy.ci_state(rerun, RULES["required_checks"])["state"], "green")
        old = policy.ci_state(GREEN, RULES["required_checks"], datetime(2026, 12, 30, tzinfo=timezone.utc))
        self.assertGreater(old["age_days"], CFG["ci_max_age_days"])
        pr = make_pr(reviews=[review("kakumba", "APPROVED", "sha2")], reviewer_permissions={"kakumba": "write"},
                     reviewDecision="APPROVED", contexts=[dict(c, at="2026-10-01T00:00:00Z") for c in GREEN])
        d, gate, _ = evaluate(pr)
        self.assertEqual(d["bucket"], "G")
        self.assertTrue(any(g.startswith("CI last ran") for g in gate))

    def test_green_ci_older_than_develop_changes_to_the_same_area_blocks_the_merge(self):
        # 2026-12-07: #5235 (a notifications test) and #5290 (the compliance controller) merged on
        # 5-day-old green runs after develop changed both packages; develop went red on two tests.
        area = policy.change_area
        self.assertEqual(area("src/main/java/org/openelisglobal/notifications/rest/NotificationRestController.java"),
                         "java:notifications")
        self.assertEqual(area("src/test/java/org/openelisglobal/notifications/rest/NotificationRestControllerSecurityTest.java"),
                         "java:notifications")
        self.assertEqual(area("frontend/src/components/admin/Foo.jsx"), "frontend:admin")
        self.assertEqual(area("frontend/src/App.jsx"), "frontend/src")
        self.assertIsNone(area("frontend/src/languages/fr.json"))
        self.assertIsNone(area("frontend/package-lock.json"))
        pr_paths = ["src/test/java/org/openelisglobal/notifications/rest/NotificationRestControllerSecurityTest.java",
                    "frontend/src/languages/en.json"]
        self.assertEqual(policy.develop_overlap(pr_paths, [
            "src/main/java/org/openelisglobal/notifications/service/PushSubscriptionServiceImpl.java",
            "frontend/src/languages/en.json", "src/main/java/org/openelisglobal/result/X.java"]),
            ["java:notifications"])
        self.assertEqual(policy.develop_overlap(pr_paths, ["frontend/src/languages/fr.json"]), [])
        pr = make_pr(reviews=[review("kakumba", "APPROVED", "sha2")], reviewer_permissions={"kakumba": "write"},
                     reviewDecision="APPROVED")
        d, gate, _ = evaluate(pr, develop_overlap=["java:result"])
        self.assertEqual(d["bucket"], "G")
        self.assertNotIn("merge", d["actions"])
        self.assertTrue(any(g.startswith("CI predates develop changes to java:result") for g in gate))
        self.assertEqual(evaluate(pr)[0]["bucket"], "A")
        ci = policy.ci_state(pr["contexts"], RULES["required_checks"], NOW)
        mine = make_pr(reviews=[review("mozzy11", "APPROVED", "sha2")], mergeStateStatus="CLEAN")
        self.assertIn("CI predates develop changes to java:result",
                      policy.approved_merge_blockers(mine, ci, CFG, ["java:result"]))
        self.assertEqual(policy.approved_merge_blockers(mine, ci, CFG), [])

    def test_transifex_pr_is_low_risk_and_merges_on_a_clean_review(self):
        # User, 2026-12-07 (#5354): always approve the Transifex translation PRs and merge where possible.
        locales = [f"frontend/src/languages/{l}.json" for l in ("fr", "es", "pt", "zh_CN")] + \
                  ["src/main/resources/languages/message_fr.properties"]
        bot = {"__typename": "Bot", "login": "openelis-bot"}
        pr = make_pr(title="Update OpenELIS translations from Transifex", author=bot,
                     files=[{"path": f} for f in locales] * 6, changedFiles=30, additions=9008, deletions=3938)
        cls = policy.classify(pr, CFG)
        self.assertEqual((cls["category"], cls["kind"]), ("low-risk", "translation"), cls["low_risk_blockers"])
        d, gate, category = evaluate(pr)
        self.assertEqual(category, "low-risk")
        self.assertEqual(d["bucket"], "A")
        self.assertEqual(d["actions"], ["approve", "merge"])
        with_source = make_pr(author=bot, files=[{"path": "frontend/src/languages/en.json"}] + pr["files"], changedFiles=31)
        self.assertNotEqual(policy.classify(with_source, CFG)["category"], "low-risk")
        with_code = make_pr(author=bot, files=pr["files"] + [{"path": "frontend/src/App.jsx"}], changedFiles=31)
        self.assertNotEqual(policy.classify(with_code, CFG)["category"], "low-risk")
        by_person = make_pr(files=pr["files"], changedFiles=30, additions=9008, deletions=3938)
        self.assertNotEqual(policy.classify(by_person, CFG)["category"], "low-risk")

    def test_linked_issue_numbers_reads_closing_refs_title_and_keywords_only(self):
        # User, 2026-12-07: close the issue of a merged PR when GitHub did not.
        f = policy.linked_issue_numbers
        self.assertEqual(f("fix(env-orders): tick plan tests again (#5190)", ""), [5190])
        self.assertEqual(f("refactor(#5143): move PatientType mapping", ""), [5143])
        self.assertEqual(f("fix(fhir): reject tasks", "Fixes #5381 by rejecting...\nRelated to #12"), [5381])
        self.assertEqual(f("x", "closes: #7, Resolved #8, fixed #9"), [7, 8, 9])
        self.assertEqual(f("Integration: combine PRs #2, #3, #6 and #7", "Part of #4760"), [])
        self.assertEqual(f("fix(security): order entry helpers (#3966)", "", [3966, 4000]), [3966, 4000])
        lint = "chore(frontend): remove unused JavaScript bindings (#3459)"
        self.assertEqual(f(lint, "Removes unused imports, helpers and bindings for #3459."), [])
        self.assertEqual(policy.partial_issue_numbers(lint, "Removes unused bindings for #3459."), [3459])
        self.assertEqual(f("fix(nav): add divider (#4817)", "Refs #4817"), [])
        self.assertEqual(f("fix(rest): reject impossible dates (#5220)", "Fixes #5220\nfor #5220 see the spec"), [5220])
        self.assertEqual(policy.partial_issue_numbers("fix(x) (#5)", "Part of #5", [5]), [])

    def test_gate_refuses_moved_head_conflicts_and_threads(self):
        pr = make_pr(reviews=[review("kakumba", "APPROVED", "sha2")], reviewer_permissions={"kakumba": "write"},
                     reviewDecision="APPROVED")
        _, gate, _ = evaluate(pr, reviewed_sha="sha1")
        self.assertIn("the head moved after the review: review the new commits first", gate)
        d, gate, _ = evaluate(dict(pr, mergeable="CONFLICTING", mergeStateStatus="DIRTY"))
        self.assertEqual(d["bucket"], "G")
        self.assertIn("merge conflicts", gate)
        d, gate, _ = evaluate(dict(pr, unresolved_threads=2))
        self.assertEqual(d["bucket"], "G")
        d, gate, _ = evaluate(dict(pr, isDraft=True))
        self.assertEqual(d["bucket"], "G")
        self.assertIn("draft", gate)

    def test_review_body_guard(self):
        import tempfile
        other = {"author": {"login": "contributor1"}}
        own = {"author": {"login": "mozzy11"}}
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "b.md"
            p.write_text("Walked it end to end " + chr(0x2014) + " looks good.")
            with self.assertRaises(SystemExit):
                prs._check_body(str(p), other, CFG)
            p.write_text("Looks good.\n\nGenerated by Claude Reviewer")
            with self.assertRaises(SystemExit):
                prs._check_body(str(p), other, CFG)
            self.assertIn("Claude Reviewer", prs._check_body(str(p), own, CFG))
            p.write_text("Walked it end to end, looks good.")
            self.assertTrue(prs._check_body(str(p), other, CFG))

    def test_merge_approved_needs_own_approval_of_head_green_and_clean(self):
        ci = policy.ci_state(GREEN, RULES["required_checks"], NOW)
        ok = make_pr(reviews=[review("mozzy11", "APPROVED", "sha2", DURING)])
        self.assertEqual(policy.approved_merge_blockers(ok, ci, CFG), [])
        reply_after = make_pr(reviews=[review("mozzy11", "APPROVED", "sha2"), review("mozzy11", "COMMENTED", "sha2", DURING)])
        self.assertEqual(policy.approved_merge_blockers(reply_after, ci, CFG), [])
        moved = make_pr(reviews=[review("mozzy11", "APPROVED", "sha1")])
        self.assertIn("head moved", " ".join(policy.approved_merge_blockers(moved, ci, CFG)))
        none = make_pr(reviews=[review("maintainer1", "APPROVED", "sha2")])
        self.assertIn("no standing approval of yours", policy.approved_merge_blockers(none, ci, CFG))
        other_cr = make_pr(reviews=[review("mozzy11", "APPROVED", "sha2"), review("someone", "CHANGES_REQUESTED", "sha2")])
        self.assertIn("changes requested by someone", policy.approved_merge_blockers(other_cr, ci, CFG))
        behind = make_pr(reviews=[review("mozzy11", "APPROVED", "sha2")], mergeStateStatus="BEHIND")
        self.assertIn("GitHub merge state is BEHIND", policy.approved_merge_blockers(behind, ci, CFG))
        threads = make_pr(reviews=[review("mozzy11", "APPROVED", "sha2")], unresolved_threads=2)
        self.assertIn("2 unresolved review thread(s)", policy.approved_merge_blockers(threads, ci, CFG))
        red = copy.deepcopy(GREEN)
        red[2]["conclusion"] = "FAILURE"
        red_ci = policy.ci_state(red, RULES["required_checks"], NOW)
        self.assertTrue(policy.approved_merge_blockers(ok, red_ci, CFG)[0].startswith("checks failing"))
        core = make_pr(reviews=[review("mozzy11", "APPROVED", "sha2")], author={"__typename": "User", "login": "pmanko"})
        self.assertTrue(policy.approved_merge_blockers(core, ci, CFG)[0].startswith("excluded"))
        src = (ROOT / "scripts" / "prs.py").read_text()
        body = src[src.index("def cmd_merge_approved"):src.index("def cmd_wait_ci")]
        self.assertNotIn("--admin", body)
        self.assertNotIn("cmd_update_branch", body)
        self.assertNotIn("update-branch\"", body)
        self.assertIn("--match-head-commit", body)

    def test_monitor_follows_every_approved_pr(self):
        def step(failure=None, now=NOW, **kw):
            kw.setdefault("reviews", [review("mozzy11", "APPROVED", "sha2")])
            pr = make_pr(**kw)
            ci = policy.ci_state(pr["contexts"], RULES["required_checks"], now)
            return policy.monitor_step(pr, ci, CFG, failure, now)[0]

        def checks(**conclusions):
            out = copy.deepcopy(GREEN)
            for i, v in conclusions.items():
                out[int(i[1:])].update({"status": "QUEUED", "conclusion": None} if v == "QUEUED" else {"conclusion": v})
            return out

        shard = {"name": "Backend shard 1", "status": "COMPLETED", "conclusion": "CANCELLED", "required": False, "at": DURING}
        self.assertEqual(step(), "merge")
        self.assertEqual(step(author={"__typename": "User", "login": "pmanko"}), "skip")
        self.assertEqual(step(reviews=[review("maintainer1", "APPROVED", "sha2")]), "skip")
        self.assertEqual(step(reviews=[review("mozzy11", "DISMISSED", "sha2")]), "skip")
        self.assertEqual(step(reviews=[review("mozzy11", "APPROVED", "sha2"), review("other", "CHANGES_REQUESTED", "sha2")]), "person")
        self.assertEqual(step(mergeable="CONFLICTING"), "person")
        self.assertEqual(step(unresolved_threads=1), "person")
        self.assertEqual(step(reviews=[review("mozzy11", "APPROVED", "sha1")]), "person")
        merged_base = [{"oid": "sha1", "headline": "fix", "parents": 1}, {"oid": "sha2", "headline": "Merge branch 'develop' into x", "parents": 2}]
        self.assertEqual(step(reviews=[review("mozzy11", "APPROVED", "sha1")], commits=merged_base), "carry")
        self.assertEqual(step(contexts=checks(c0="QUEUED")), "running")
        self.assertEqual(step(contexts=checks(c0="FAILURE") + [shard]), "start")
        report = dict(shard, name="Backend shard report", conclusion="FAILURE")
        self.assertEqual(step(contexts=checks(c0="FAILURE") + [shard, report]), "start")
        self.assertEqual(step(contexts=checks(c0="FAILURE")), "inspect")
        self.assertEqual(step(contexts=checks(c0="FAILURE"), failure="code"), "person")
        self.assertEqual(step(contexts=checks(c0="FAILURE", c1="QUEUED"), failure="code"), "person")
        self.assertEqual(step(contexts=checks(c0="FAILURE"), failure="infra"), "start")
        self.assertEqual(step(contexts=checks(c0="FAILURE", c1="QUEUED"), failure="infra"), "running")
        self.assertEqual(step(contexts=GREEN[:3]), "running")
        self.assertEqual(step(contexts=GREEN[:3], now=datetime(2026, 11, 24, 13, 0, tzinfo=timezone.utc)), "start")
        self.assertEqual(step(contexts=[]), "start")

    def test_monitor_reads_a_merge_refusal(self):
        self.assertEqual(policy.merge_skip_step("5 SKIP CI predates develop changes to java:result"), "start")
        self.assertEqual(policy.merge_skip_step("5 SKIP mergeable is UNKNOWN; GitHub merge state is UNKNOWN"), "running")
        self.assertEqual(policy.merge_skip_step("5 SKIP CI predates develop changes to x; no valid issue (none)"), "person")
        self.assertEqual(policy.merge_skip_step("5 FAILED something new"), "person")

    def test_one_update_onto_develop(self):
        since = "2026-12-28T11:00:00Z"
        cfg = {"monitor": {"max_running": 10, "backlog": {"updated_since": since, "max_running": 200, "prs": [7]}}}
        self.assertTrue(policy.updated_once(7, since, cfg))
        self.assertFalse(policy.updated_once(7, "2026-12-21T16:00:00Z", cfg))
        self.assertFalse(policy.updated_once(7, None, cfg))
        self.assertEqual(policy.max_running([7, 8], cfg), 200)

    def test_the_one_update_is_only_for_the_backlog(self):
        since, later = "2026-12-28T11:00:00Z", "2027-01-01T00:00:00Z"
        cfg = {"monitor": {"max_running": 10, "backlog": {"updated_since": since, "max_running": 200, "prs": [7]}}}
        self.assertFalse(policy.updated_once(8, later, cfg))
        self.assertEqual(policy.max_running([8], cfg), 10)
        gone = {"monitor": {"max_running": 10}}
        self.assertFalse(policy.updated_once(7, later, gone))
        self.assertEqual(policy.max_running([7], gone), 10)

    def test_monitor_never_bypasses(self):
        src = (ROOT / "scripts" / "monitor_approved.py").read_text().split('"""', 2)[2]
        for flag in ("--admin", "--auto", '"merge"]', "pr merge"):
            self.assertNotIn(flag, src)

    def test_merge_command_bypasses_only_for_low_risk(self):
        src = (ROOT / "scripts" / "prs.py").read_text()
        merge_src = src[src.index("def cmd_merge"):src.index("def _verify_evidence")]
        self.assertIn("--match-head-commit", merge_src)
        self.assertIn("assert not any(f in cmd for f in FORBIDDEN_MERGE_FLAGS)", merge_src)
        self.assertEqual(merge_src.count('"--admin"'), 1)
        guard = merge_src.index('if facts["category"] != "low-risk"')
        self.assertLess(guard, merge_src.index('cmd.append("--admin")'))
        self.assertEqual(prs.FORBIDDEN_MERGE_FLAGS, ("--auto",))
        self.assertNotIn("enforce_admins", src)
        self.assertEqual(CFG["repos"], ["DIGI-UW/OpenELIS-Global-2"])
        self.assertFalse(CFG["discover"])

    def test_an_open_ledger_issue_blocks_the_approval(self):
        entry = {"issues": [{"id": "I1", "status": "fixed", "text": "a"}, {"id": "I2", "status": "open", "text": "decide"}]}
        self.assertEqual(policy.open_issues(entry), ["I2: decide"])
        self.assertEqual(policy.open_issues({"issues": entry["issues"][:1]}), [])
        self.assertEqual(policy.open_issues({}), [])
        src = (ROOT / "scripts" / "prs.py").read_text()
        review_src = src[src.index("def cmd_review"):src.index("def cmd_dismiss")]
        self.assertLess(review_src.index("policy.open_issues"), review_src.index('gh(["pr", "review"'))
        merge_src = src[src.index("def cmd_merge_approved"):src.index("def cmd_wait_ci")]
        self.assertLess(merge_src.index("policy.open_issues"), merge_src.index("if blockers:"))

    def test_ui_change_on_valid_issue_needs_screenshots(self):
        """User, 2026-12-24: screenshots on the approval of a valid PR with a valid issue that changes the UI."""
        human = {"__typename": "User", "login": "contributor1"}
        bot = {"__typename": "Bot", "login": "openelis-bot"}
        ui = ["frontend/src/components/admin/AnalyzerTypes.jsx", "src/main/java/org/x/Foo.java"]
        self.assertEqual(policy.ui_paths(ui, CFG), ["frontend/src/components/admin/AnalyzerTypes.jsx"])
        self.assertEqual(policy.ui_paths(["frontend/src/index.jsx", "frontend/src/languages/en.json",
                                          "src/main/webapp/pages/common/Header.jsp"], CFG),
                         ["frontend/src/index.jsx", "frontend/src/languages/en.json", "src/main/webapp/pages/common/Header.jsp"])
        not_ui = ["frontend/src/components/x/__tests__/A.test.jsx", "frontend/src/components/x/A.spec.js",
                  "frontend/src/__mocks__/fileMock.js", "frontend/src/languages/fr.json", "frontend/src/types.d.ts",
                  "frontend/playwright/tests/a.spec.ts", "frontend/package.json"]
        self.assertEqual(policy.ui_paths(not_ui, CFG), [])
        plain = "Walked the analyzer type list end to end."
        shot = plain + "\n\n![Type list](https://raw.githubusercontent.com/mozzy11/OpenELIS-Global-2/abc123/pr5/a.png)"
        why = policy.screenshot_refusal(ui, True, human, plain, CFG)
        self.assertIn("AnalyzerTypes.jsx", why)
        self.assertIn("--no-screens", why)
        self.assertIsNone(policy.screenshot_refusal(ui, True, human, shot, CFG))
        self.assertIsNone(policy.screenshot_refusal(ui, True, human, '<img width="600" src="https://x.test/a.png">', CFG))
        self.assertIsNone(policy.screenshot_refusal(ui, False, human, plain, CFG), "no valid issue: exempt")
        self.assertIsNone(policy.screenshot_refusal(ui, True, bot, plain, CFG), "bots: exempt")
        self.assertIsNone(policy.screenshot_refusal(ui, True, human, plain, CFG, waiver="renamed a prop only"))
        self.assertIsNotNone(policy.screenshot_refusal(ui, True, human, plain, CFG, waiver="  "))
        self.assertIsNone(policy.screenshot_refusal(["src/main/java/org/x/Foo.java"], True, human, plain, CFG))
        self.assertIsNotNone(policy.screenshot_refusal(ui, True, human, "![local](./a.png)", CFG), "a local path renders nowhere")
        src = (ROOT / "scripts" / "prs.py").read_text()
        review_src = src[src.index("def cmd_review"):src.index("def cmd_dismiss")]
        self.assertLess(review_src.index("screenshot_refusal"), review_src.index('gh(["pr", "review"'))

    def test_pr_screens_validates_before_upload(self):
        import tempfile
        import pr_screens
        self.assertEqual(pr_screens.sniff(pr_screens.tiny_png()), "png")
        self.assertIsNone(pr_screens.sniff(b"<html>"))
        self.assertEqual(pr_screens.slug("Analyzer types: new Drafts tab!"), "analyzer-types-new-drafts-tab")
        self.assertIn("dash", pr_screens.caption_problem("Before " + chr(0x2014) + " develop"))
        self.assertIn("brackets", pr_screens.caption_problem("List [after]"))
        self.assertIsNone(pr_screens.caption_problem("Login page: error after a wrong password"))
        self.assertIsNone(pr_screens.caption_problem("Add Order, before: no warning"))
        for bad in ("The type list on develop", "Before: no warning", "Screenshot 1: the list", "Login page:"):
            self.assertIsNotNone(pr_screens.caption_problem(bad), bad)
        with tempfile.TemporaryDirectory() as d:
            png = Path(d) / "a.png"
            png.write_bytes(pr_screens.tiny_png())
            items = pr_screens.plan("pr5671", [(str(png), "Analyzer Types: Drafts tab")], "20261224-120000")
            self.assertEqual(items[0]["path"], "pr5671/20261224-120000-01-analyzer-types-drafts-tab.png")
            txt = Path(d) / "a.txt"
            txt.write_text("not an image")
            with self.assertRaises(SystemExit):
                pr_screens.plan("pr5671", [(str(txt), "Login page: text file")], "20261224-120000")
        md = pr_screens.markdown("mozzy11/OpenELIS-Global-2", "c0ffee", items)
        self.assertTrue(policy.has_screenshots(md))
        self.assertIn("https://raw.githubusercontent.com/mozzy11/OpenELIS-Global-2/c0ffee/pr5671/", md)
        self.assertTrue(md.startswith("**Analyzer Types: Drafts tab**\n\n!["), "the label is visible, not alt text only")

    def test_review_body_is_short(self):
        """User, 2026-12-28: humans don't read long reviews."""
        import importlib.util
        path = ROOT.parent / "review-pr" / "scripts" / "check_review.py"
        spec = importlib.util.spec_from_file_location("check_review", path)
        cr = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cr)
        self.assertIsNone(cr.problem("word " * 150))
        self.assertIn("151 words", cr.problem("word " * 151))
        required = "\n\nRequired changes:\n- x"
        self.assertIsNone(cr.problem("word " * 197 + required))
        self.assertIsNotNone(cr.problem("word " * 198 + required))
        shot = "\n\n**Login page: error after a wrong password**\n\n![Login page: error](https://x.test/a.png)\n"
        self.assertEqual(cr.words("one two" + shot + shot), 2)
        self.assertEqual(cr.words("Decision: Approve\n\none two\n\nGenerated by Claude Reviewer\n"), 2)
        src = (ROOT / "scripts" / "prs.py").read_text()
        self.assertIn("check_review.py", src[src.index("def _check_body"):src.index("def cmd_review")])

    def test_approval_survives_a_later_comment_and_a_new_review_request(self):
        def review(at, state, who="mozzy11"):
            return {"author": {"login": who}, "state": state, "submittedAt": at}
        approved = review("2026-12-28T18:46:28Z", "APPROVED")
        replied = [approved, review("2026-12-28T19:15:20Z", "COMMENTED")]
        self.assertEqual(policy.standing_approval(replied, "mozzy11"), approved)
        for later in ("CHANGES_REQUESTED", "DISMISSED"):
            self.assertIsNone(policy.standing_approval([review("2026-12-28T20:00:00Z", later), approved], "mozzy11"))
        self.assertIsNone(policy.standing_approval([review("2026-12-28T18:46:28Z", "APPROVED", "someone")], "mozzy11"))
        self.assertIsNone(policy.standing_approval(None, "mozzy11"))
        listed = json.dumps([{"number": 5617, "reviews": replied}, {"number": 1, "reviews": []}])
        real, prs.gh = prs.gh, lambda args, **kw: listed
        try:
            self.assertEqual(prs._my_approved_open_prs("o/r", "mozzy11"), [5617])
        finally:
            prs.gh = real


if __name__ == "__main__":
    unittest.main()
