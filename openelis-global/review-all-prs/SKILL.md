---
name: review-all-prs
description: Sweep every open pull request in DIGI-UW/OpenELIS-Global-2. Leaves the core team's PRs untouched, classifies the rest as low-risk maintenance, regular or major, reviews them with the review-pr skill, fixes minor issues on the PR branch, merges a low-risk maintenance PR on a clean first review with green checks (past branch-protection rules if needed), approves and merges every small PR, and every big PR on a valid issue (a Jira key, a GitHub issue the core team created or approved, or a contributor's bug or improvement issue it validated on develop, never a new feature), once its nits are fixed, no change request stands and every check is green (never past protection), fixes the nits of a big PR without a valid issue but never approves or merges it and lists it for the user's approval (never commenting on the PR about its issue), closes a PR together with its contributor issue when the issue does not reproduce, closes PRs on verified evidence that they are obsolete and PRs whose author has been inactive for over 90 days while they have merge conflicts, attaches the live walk's screenshots to the approval of a UI change on a valid issue, and reports the run in sections A to H. Then keeps following every approved PR in the session until it merges: restarts cancelled or stale CI a few PRs at a time, merges each one when it is green, and settles what blocks the rest. Resumable through a ledger. Trigger: "monitor the approved PRs", "review all PRs", "review all open PRs", "PR sweep".
---

# Review all PRs

This skill **orchestrates**. The review itself is the `review-pr` skill; read
its §0 to §5 before the first deep review of a run. The rules that decide
what happens to a PR live in code, so they are applied the same way every
run:

- `scripts/policy.py`: classification, approval, CI and merge-gate rules and
  the decision table (pure functions, pinned by `tests/test_policy.py`).
- `scripts/prs.py`: GitHub access, the ledger, and the only commands that
  approve, merge or close. `merge` and `close` re-read GitHub and refuse on
  any blocker.

Run **autonomously; never ask the user anything.** The trigger authorizes:
reviews, approvals, change requests, minor fixes pushed to PR branches,
`update-branch`, approving fork workflow runs, merges that `prs.py merge`
accepts and closures that `prs.py close` accepts. Anything else (a judgment
call on a product decision, a possibly obsolete PR without proof) goes into
the report for the user.

## Where things live

**Paths.** `<app>` (the OpenELIS-Global-2 checkout), `<docker>` (the
openelis-docker checkout), `<work>` (run state, logs and helpers; written
`claude-work/` below) and `<skills>` (this skills repository) are folders on
this machine. Print them once with
`python3 -I <skill-dir>/../../shared/paths.py`, then write the printed path out
in full in every command. Never ask the user which folder: of several clones it
picks the one on the default branch with the newest commit. If there is none,
run the clone command it prints and continue. When a helper named under `claude-work/bin` is not on this
machine, do its step with plain commands.

**The one thing to ask about: changing a remote server** (user, 2026-12-28).
Before any change to a remote test server or a remote database server (deploy,
restart, configuration, or data and schema writes over SSH, SQL or its API),
ask the user and wait for a yes. Finish everything else first, then ask in one
plain message: which server, what changes, how to undo it. An older yes does not
cover a new change. In a headless run, leave the change undone and report it.
Reading from a remote server needs no question; neither do the local stacks and
databases, GitHub, Jira, or a merge whose CI deploys by itself.

- Skill: `<skills>/openelis-global/review-all-prs`
- `prs.py` below means
  `python3 -I <skills>/openelis-global/review-all-prs/scripts/prs.py`;
  write it out in full in every command (a variable in a command can raise
  a permission prompt in bypass mode). The same goes for scratch work: `gh`
  with `--repo` needs no `cd`, and a cleanup `rm -rf` goes in its own call;
  a lockfile check uses literal paths (`npm --prefix <literal dir> install
  --package-lock-only`), never `S=...; D=$S/...; cp ... $D` (both 2026-12-02
  permission-log entries, f7fd60a6).
- State (durable, not the scratchpad):
  `<work>/review-all-prs/`
  with `ledger.json` (every PR this skill touched, across runs),
  `runs/<id>/run.json` + `inventory.json` (one run), `reports/<id>.md`,
  and `checkouts/` (disposable clones for pushing fixes). Walk probes and
  other helpers written during a run go in `runs/<id>/tools/` and its logs
  in `runs/<id>/`, never the scratchpad: a reboot mid-run on 2026-12-07
  wiped the probe helpers and stopped every background job.
- Config: `config.json` next to this file (repositories, excluded authors,
  low-risk and major thresholds, budgets). The scope is
  **DIGI-UW/OpenELIS-Global-2 only** (user, 2026-11-23): `repos` lists it and
  `discover` is empty. To widen it later, add repositories to `repos` or set
  `discover` to `{"org": "DIGI-UW", "name_regex": "(?i)openelis",
  "exclude_regex": "(?i)-ghsa-"}`. After changing the config or `policy.py`,
  run `python3 -I <skill>/tests/test_policy.py`.
- Review drafts: `claude-work/reviews/pr<N>-<run id>.md`, one per run
  (2026-11-24: writing `pr<N>-review.md` again overwrote the earlier
  run's posted drafts of #3233 and #3069).

## 0. Ground rules (they override other skills where they differ)

1. **Bypass only what the user allowed, only through `prs.py merge`.**
   Merge only with `prs.py merge`, which re-checks live data and merges with
   `--match-head-commit`. Close only with `prs.py close`. A refusal is final
   for this run, and the PR goes into the report with the unmet rule.
   - **Low-risk maintenance may bypass branch-protection rules** (user,
     2026-11-23): a missing required approval or code-owner review, and a
     BLOCKED or BEHIND merge state. When those are the only blockers left,
     `prs.py merge` adds `--admin` and the report names what was bypassed.
     Switch it off with `low_risk.bypass_protection: false`.
   - **Never bypassed, for any PR:** any validation check that is not green
     (see rule 2); CI older than 14 days; green CI that predates develop
     changes to the same code area (`CI predates develop changes to
     java:<package>`: kick it and let CI run again; 2026-12-07, #5235 and
     #5290 merged on 5-day-old runs and turned develop red); merge conflicts; someone else's
     change request that is not implemented; unresolved review threads; a
     draft; a moved head; a review that is not clean; the "fixed in this run,
     merge next run" rule.
   - **Clear a change request that is implemented** (user, 2026-11-25, on
     #3233: "clear the change request as long as you're sure the requested
     change was implemented"). Read the reviewer's review and inline
     comments, list each thing they asked for, and find the commit on the
     head that implements each one, then confirm it works: a test you ran
     that fails without the change, or a live UI/API probe for behaviour
     (user, same day: "only if the change was implemented and you're sure
     it works"). Only when every item is implemented and verified working:
     `prs.py dismiss <key> --reviewer <login> --asked "..." --evidence-sha <commit> --message-file <file>`.
     The message is in mozzy11's voice, names what was asked and the commit
     that implements it (the full 40-character sha goes in `--evidence-sha`
     and the message quotes it, or `dismiss` refuses; it can outlast two
     minutes, so run it in the background: 2026-12-24, #5630 and #5652),
     and thanks the reviewer; a dismissal stays on the
     timeline for good, so it must be accurate. Anything not implemented, or
     a request that is a judgement call rather than a defect, stays: report
     it in G or C. Excluded PRs are never touched.
     **This covers your own change requests too, and comes before any
     approval** (user, 2026-12-14: "if there was a request changes from you
     or some one else and it was full addresed, please cancel that request
     with a comments so that the PR can merge. dont approve a PR when theres
     still a requested change"). `prs.py review --event approve` refuses
     while any reviewer's latest decisive review is a change request
     (`policy.standing_change_requests`): dismiss each addressed one first,
     yours with `--reviewer mozzy11`, and leave the PR unapproved while one
     is not addressed. Find them all with
     `python3 -I <skill>/scripts/standing_crs.py` at the start of every run
     (§1) and again before the report (§7); every `VERIFY` line is worked
     in that run: each item checked on the head, by a test that fails
     without the change or by a live probe, its thread replied to and
     resolved, then the dismissal (user, 2026-12-15: "before you approve,
     cancel all fully addressed and tested Change Requests"). An item the
     author answered without changing the code is not addressed, even when
     a project guide backs the answer: it goes to the user in G with the
     guide line (#5267: Agaba-derrick asked for an integration test,
     the author cited `backend-testing-best-practices.md` line 18).
   - **Regular and major PRs never bypass anything else.** Never `--auto`,
     never toggle `enforce_admins`, never edit branch protection or
     rulesets, never resolve a thread you did not act on or verify as
     addressed. If `--admin` itself is refused, report it (G); do not go
     further.
   - **A PR the user tells you to merge** (2026-11-25, #3069: "ensure it's
     thoroughly and carefully tested and all reviews are addressed, please
     merge") merges outside the category gate after that verification:
     every check green on the head, every review and thread addressed
     (resolve the addressed ones), then `gh pr merge --squash
     --match-head-commit <sha>`, adding `--admin` only for the up-to-date
     rule (memory `merge-means-now-admin-bypass`).
   - **Merge every approved PR, in every run** (a big one only on a valid
     issue, §2c)
     (user, 2026-12-16: "merge all approved PRs as long as they have valid
     issues, and all CI checks are green"; "the only PRs you didn't merge
     are the ones which don't have a valid issue either jira or github,
     those need my approval, but for PRs where no change request,
     nitpicks worked on, please merge if they have valid issues"; and
     2026-11-26: "don't rebase, merge each one at a time without rebasing
     the next"). `prs.py merge-approved --dry-run`, then `prs.py
     merge-approved`, right after `standing_crs.py` in §1 and again before
     `reconcile` in §7, and whenever the user says "merge all the approved
     PRs". It merges every open PR whose own latest decisive review (thread
     replies are COMMENTED and do not count) approves the current head,
     approvals posted in this run included, with a valid issue for a big
     PR (small PRs, low-risk maintenance and every bot PR need none: a bot
     update needs only every validation check green, user 2026-12-16),
     every check green and fresh, no change
     request, no open thread and GitHub CLEAN; no update-branch and no
     `--admin` between merges. A big PR without a valid issue is skipped
     even when it carries an approval (#5231): it goes to B and the final
     message for the user's approval. For each other SKIP, act on the reason: a moved head gets
     the new commits reviewed, a thread the code already addresses gets a
     reply and resolve, red or stale CI gets a kick, then rerun the command
     for those keys. Report every PR not merged with its reason.
   - This replaces review-pr §5 ("merge means now") and resolve-by-criteria
     §3e inside this skill. Your account can bypass the develop rulesets
     (`current_user_can_bypass: always`), so GitHub may not stop a wrong
     merge. The gate in `prs.py` will.
2. **Every PR must pass every validation check before it merges** (user,
   2026-11-23: "all PRs must pass validation CI checks"). That means every
   check run and status reported on the head, required or not, is
   SUCCESS, NEUTRAL or SKIPPED, and every required check has reported. A
   failing optional shard, a cancelled job or a fork run waiting for approval
   (ACTION_REQUIRED) blocks the merge like a red checkpoint. Low-risk PRs
   included: a bypass covers branch-protection rules only, never a check.
3. **Excluded PRs get no action of any kind**: no review, comment, label,
   push, update-branch, rerun or close. The author is the PR's opener
   (matched by login and display name in `config.json`
   `excluded_authors`): Piotr (pmanko), Samuel Male (samuelmale), Herman
   (mherman22), Reagan (reagan-meant), Ian (ibacher). Your own PRs are also
   excluded, because resolve-issue owns them. `prs.py review/close/
   update-branch/approve-runs` refuse excluded PRs. To add a person, add
   `{"login": ..., "names": [...]}` to the list.
4. **The approval a regular or big PR merges on is yours alone**: your
   approval of the current head, posted in this run or earlier. Someone
   else's approval never stands in for it, however senior (user,
   2026-12-16: "even for Big PRs with a valid issue, as long all nitpicks
   are fixed or the change request is fully addressed, and ci is green and
   its approved by me (claude), please merge. dont trust someone else's
   approval"). New commits after your approval need your review and a new
   approval of that head. A big PR also needs a valid issue (§2c) and
   every PR your clean review of the head.
5. **Low-risk is mechanical** (`policy.classify`). You can raise a category
   (`record --category major --why ...`). You can lower major to regular
   only with a reason. You can never make a PR low-risk by hand. When unsure,
   raise it.
6. **The review method is review-pr**: its §0 rules (the blocking bar,
   respecting standing reviews, authorship as mozzy11 with no AI attribution
   and no "Decision:" line on other people's PRs), §1 reading, §2 structural
   checks, §3 verification by running (including the live UI and API walk
   where §3 requires one, and its "batch sweep" rule), §4 inline comments
   and §5 review text. This skill changes only who merges, when, and how the
   batch is run.
7. **One PR at a time, at most two parallel tool calls or agents.** One
   status line at each phase and after each PR.
8. **Never a foreground `sleep`.** Long waits (`wait-ci`, a slow
   `inventory`) run with `run_in_background`, and their completion notice
   ends the wait.
9. **GitHub is the source of truth; the ledger is the memory.** Every claim
   in the report comes from a command run in this session.

## 1. Start or resume

```
prs.py run-start      # resumes an open run younger than 12 h, else starts a new one
prs.py inventory      # every open PR + branch rules + merged history; ~5 min for ~230 PRs (Bash timeout 600000)
prs.py plan           # one line per PR: step, category, CI, approvals, hints, in processing order
prs.py stale          # conflicting PRs whose author has been inactive > 90 days; close each with close-stale (§4)
standing_crs.py       # every standing change request; work each VERIFY line before approving anything (§0 rule 1)
monitor_approved.py watch   # in the background, for the whole session (§6b)
```

- A resumed run keeps its id and start time, so the "this run" rules hold
  across an interruption. A low-risk PR fixed before the interruption still
  waits for the next run. Re-run `inventory` on a resume only if it is more
  than about two hours old. `show`, `decide` and `merge` always read live
  data anyway.
- `run-start` lists PRs carried in section D from the previous run; they are
  processed first (step `verify-fixes`).
- Tell the user the plan's `steps:` line and the deep-review budget line.

## 2. Work the plan, in order, one PR at a time

For each PR: `prs.py show <key>` (live facts, the ledger entry, the plan),
then the step below, then `prs.py decide <key>`, then carry out its actions
(§2b), then one status line. `<key>` is `owner/repo#n`, `repo#n` or the URL.

| Step | What to do |
|---|---|
| `exclude` | Nothing. It is reported under F. |
| `skip-draft` | Nothing. `decide` puts it in G (draft). |
| `check-base` | The PR targets another branch. If that branch is retired, use §4. Otherwise `decide` puts it in G with the reason. |
| `check-obsolete` | §4. If it is not obsolete, continue with the step shown as `(then ...)`. |
| `gate` | The head is unchanged since your last clean review. Read the comments and reviews posted since that review: `python3 -I <skill>/scripts/gate_activity.py <n>...` over every gate PR at once prints what others posted after your last review or comment. If nothing new, go straight to `decide` (no re-review, no re-test). If something new, review it as `re-review`. Every gate PR gets its `decide` in the loop, not at the report (2026-12-24: 72 gate PRs had none and the first report put 76 in N). |
| `verify-fixes` | §5e: verify the fixes from an earlier run. |
| `waiting-on-author` | A **small** PR, or a big PR whose standing request is only nits (§2a step 4): do the requested changes yourself, then approve and merge it on green; a big one only on a valid issue (§2c; without one: fix, do not approve, B). A big PR with a major request: `prs.py record <key> --review waiting-on-author`, then `decide` (C), with no new review or comment. |
| `low-risk-review` | §3. |
| `review-approved`, `re-review`, `review-major`, `review` | Deep review, §2a. |

**No budget: every PR outside the core team is reviewed in the run**
(user, 2026-11-25: "why would you miss reviewing this PR #5083? ... please
review all PRs, except from the core team"; the old cap of 6 left 97 PRs in
N). `deep_review_budget` is 10000, so nothing is `[queued: budget]`. Work in
plan order: PRs you already approved first, then re-reviews, majors,
then never-reviewed PRs, oldest first. A run that outlives a session resumes
from the ledger (`run-start` within 12 h) and carries on where it stopped;
the report's N section lists only what the run truly did not reach, with the
reason, and the final message names that count.

### 2a. Deep review (regular and major PRs)

1. Run review-pr §1 to §3 on the PR. For a previously approved PR or a
   re-review, use review-pr §1 "Re-review after a fix round": diff the
   approved sha (`show` → `facts.approval.approved_sha`) to the head, and
   for author commits after the approval record `--delta minor` or
   `--delta substantial`. When the head equals the sha of your last
   review or comment and nothing new was said, it is `waiting-on-author`,
   not a deep review, and it does not use a budget slot (2026-11-24:
   #4021, #2552 and #4133). For each ledger issue (`show` →
   `ledger.issues`) the author's new commits fix, record `--issue-fixed
   I<n>` before `--review clean`; an open one keeps the review from
   counting as clean (#3233).
2. Confirm the category from the diff, not the heuristics. Record
   `--category major --why ...` for a new workflow, a new screen, a schema
   change, an architectural change or a substantial change to existing
   behaviour. Record `--category regular --why ...` to lower a heuristic
   major, for example a `feat:` title on a 60-line change.
3. Live test exactly where review-pr §3 requires it, with its "batch sweep"
   rule: deploy several app-code candidates together on one isolated stack
   and walk each before approving. Dependency and test-only PRs may approve
   on green CI. Disk first: with under about 6 GB free, remove stale
   copies (`claude-work/iso/*` of merged tickets) before any copy, WAR
   build or extract, and give a script test a `git archive <sha> <paths>`
   of only what it reads. Your own fix clones go first: once a fix is
   pushed and recorded, `<skill>/scripts/prune_clones.sh <n>...` removes
   each clone whose HEAD the PR's head on GitHub contains and keeps the
   rest (2026-12-21: 16 clones held 6 GB and the disk fell to 2.7 GB
   before a WAR build). A whole-tree extract next to a running
   `iso-suite.sh` and another session's Playwright took the disk from
   4.1 GB to 0, Docker hung and the shared stack had to be restarted
   (2026-11-24, memory `project_docker_vm_readonly_kills_postgres`).
   `iso-suite.sh` deletes its copy when it exits; to rerun one class after
   a fix, use the light-stack copy (`mvn test` without `clean` keeps the
   mounted WAR). To run one PR's test class or spotless check on an
   already built copy, use `claude-work/bin/overlay-test.sh <copy> <repo>
   <pr ref> <log> <mvn args>` (lays the PR's files over the copy, runs
   Maven, restores the copy); a hand-written backup/overlay/restore chain
   with `$(...)` and loops raised a permission prompt five times on
   2026-11-25.
   CI on a fork head: if its waiting runs are more than a day old, or no
   `03 - E2E` run exists on the head, run `prs.py update-branch` before
   `approve-runs`. Approving #3074's 2026-11-11 runs built E2E from that
   day's merge ref and every shard failed against today's specs; #3233's
   head had no E2E run at all (2026-11-24, memory
   `project_ci_rerun_stale_merge_ref`).
   GitHub sometimes creates no run for one workflow on a new head (four
   heads sat a day with `02 Checkpoint - Frontend` or `03 Checkpoint - E2E`
   missing, 2026-11-26); `kick_ci.py` now names a missing one, and a second
   kick fixes it.
   Do not kick CI by hand after a review: approve the PR and leave its CI to
   the monitor (§6b), which starts a few at a time and refreshes a green
   one only when develop changed the same code. Refreshing about 100 at once on 2026-12-28
   filled the queue for a day, 26 of them already green (#5886), and 38
   approved PRs kicked in two waves on 2026-12-21 were cancelled and sat red
   for a week. `kick_ci.py <n>` (update-branch, approve the waiting runs,
   carry the clean review to the new head) stays for one PR the monitor
   names. Start any background job with Bash `run_in_background`, never a
   trailing `&`.
   Every walk runs on the light setup (review-pr, "Light stack by
   default"); walk the PRs that need the FHIR server or the Bridge together,
   so the full setup is up once and briefly.
   Batch walks (several PRs merged on one light stack): build the batch ref
   with `<skill>/scripts/build_batch.sh <ref name> <pr>...` (merge-tree on
   upstream/develop, no checkout; a PR it reports as CONFLICT goes to its
   own batch), `git archive` that ref into `claude-work/pr9001`, build the
   WAR, then `light-stack-up.sh 9001`. To put a fix into the copy, first
   fetch the fix clone's HEAD into the shared checkout
   (`git fetch <clone> +HEAD:refs/review/pr-<n>-fix`), then write files
   from that ref: `git show <sha>:<path> > <file>` with a sha the shared
   checkout lacks empties the file (2026-12-08, #5439). When a batch
   subset fails in classes no PR touches, run the class alone; green alone
   means a new plain test in the batch pollutes the fork (memory
   `project_mock_springcontext_freezes_statics`). Before approving the
   batch, run its PRs' new tests once with develop's main sources laid
   over the copy (tests kept): each must fail there. A copy's frontend
   tests run as `npm --prefix <copy>/frontend exec -- vitest run --root
   <copy>/frontend <files>`; without `--root` vitest searches from the
   shell's directory and runs the shared checkout's and `.claude/worktrees`
   copies of those files instead (2026-12-07, 2026-12-20, 2026-12-21). One that still
   passes does not reproduce its bug; on a small PR strengthen it
   yourself (2026-12-20: #5570's inactive-rule test passed on develop
   because its fixture rule had no action). Where a PR test calls a
   method the PR adds, revert only the behaviour line so it compiles
   (#5607). Sort the batch before the first inversion run: a PR whose
   tests use a method, inner type or widened visibility its main diff
   adds gets a behaviour-line mutation script, the rest one file revert
   (2026-12-24: one combined revert failed to compile three times, on
   #5659, #5710 and #5713). Worked example: `claude-work/review-all-prs/runs/20261219-205050/tools/invert-b2.sh`
   (backup, overlay, one `mvn -o test`, restore, compare with the batch
   ref). A `ReferenceError`
   can come from another PR in the batch (#4737 deleted the then-unused
   `handleResolveAlert` that #4008 starts calling; git merged both
   cleanly): diff the other batch PRs on that file, walk with the binding
   restored in the copy, and note the order on both reviews.
   For a PR that only removes bindings (unused imports and variables,
   the #3459 series), lint the PR's changed files on a merge with today's
   develop with `--rule '{"no-undef":"error"}'` and run their tests:
   develop keeps adding code that uses a binding the PR dropped (#4737
   removed `fireEvent`, then a new develop test used it, 2026-11-26).
   `light-stack-up.sh` takes `WEB_PORT` when another session's stack
   holds 18443. On the plain-http Vite the login form fails (its redirect
   goes to https); log in from the page with `fetch(ValidateLogin?apiCall=true)`.
   A PR that
   adds shipped configuration CSVs needs `CONFIG_DIR=<copy>/volume/configuration`
   on `light-stack-up.sh` (startup then loads the copy's CSVs for a few
   minutes). Seed walk data with the repository's API-only helpers
   (`seed-pathology-data.ts`, `program-order.ts`) from a minimal
   Playwright config in the copy with no setup projects; never run a repo
   spec project on a light stack, since `participant-setup` seeds through
   `docker exec <db> psql -d clinlims`, the shared database.
   **Screenshots for a valid PR on a valid issue that changes the UI**
   (user, 2026-12-24: "attach screen shots where there are ui changes or
   new screen shots for a valid PR with valid issue"). The UI is what
   `screenshots.ui_globs` in `config.json` names (React components and
   styles, `en.json` wording, legacy JSPs; tests excluded). During the
   walk, screenshot each new screen (its main view, plus each new modal or
   empty state the walk opens) and each changed screen in the state the
   PR changes; for a changed screen add the same view on develop from the
   default dev stack (read only) when it serves develop, labelled
   before and after. Label each as review-pr §5 says, `<Screen>: <what it
   shows>` ("Login page: error after a wrong password"); the script
   refuses a label without a screen name. Scope each shot to the changed element or the
   viewport (`browser_take_screenshot` with `ref` and `element`), never a
   full page of a long table, with walk data only: no `.env` credential,
   token or typed password in view. Move the PNGs from where the MCP put
   them (review-pr §3) to `runs/<id>/screens/pr<N>/` before the teardown
   below. When you write the approval draft (step 5), host them:
   `python3 -I <skill>/scripts/pr_screens.py <n> --shot <png> "<Screen>: <what it shows>" [--shot ...] --out <run dir>/screens/pr<N>/embed.md`.
   GitHub has no upload API for comments, so it commits them under
   `reviews/pr<N>/` of the public repo `mozzy11/oe-pr-screenshots` (no
   workflows; resolve-issue's `pr-shot.sh` uses it too), checks that each
   URL serves the image and prints markdown pinned to that commit, which
   no later upload can change; put it at the end of the body
   under a "Screenshots from the walk:" line. A re-approval after new
   commits reuses that markdown unless they change the screen. `prs.py
   review --event approve` refuses such a PR whose body embeds no image;
   when the UI files change nothing visible (a hook refactor, a renamed
   prop), pass `--no-screens "<why>"`, which the ledger keeps. Bots and
   PRs without a valid issue need none. `pr_screens.py --check` tests the
   hosting path.
   **Delete everything a PR's or batch's test created or pulled as soon
   as it ends** (user rule, 2026-12-22: "always delete images,
   containers, cache after using it"): once its reviews are posted, stop
   Vite, run `teardown-light-stack.sh <N>` (container, database, copy),
   `docker rmi` any extra image pulled or built for it and prune the
   build cache, before the next batch or PR, not at §8 (review-pr "Docker
   teardown"). A stopped container still counts; the default dev stack
   and its develop images stay.
4. Findings. **Small PRs are finished by you, never sent back** (user,
   2026-11-30, after #3074 and #3293 sat for weeks on change requests:
   "only request changes for PRs that introduce a big feature; for small
   bug fixes, typos, minor code improvements, on the first review fix all
   the nit picks and approve, and merge on the next run once CI is
   green"). A small PR is any PR that is not a big feature: a bug fix, a
   typo or docs fix, a refactor, a test addition, a dependency or config
   tweak, a minor improvement. For it, on the first review: fix every
   finding yourself on its branch (§5, the scope limit in §5a does not
   apply), including a missing regression test, a conflict with develop, a
   changeset renumber, formatting, scope noise and review-thread nits from
   anyone (Copilot included); reply on and resolve those threads; then
   **approve it in the same run**, with or without an issue (user,
   2026-12-17: "remember small PRs can be merged even without a valid
   issue"), with a body naming what you changed, and merge it in the same
   run as soon as every check is green on that head (`merge-approved` in
   §7 catches the ones that turn green late). A
   standing change request of yours on a small PR is converted the same
   way when the run reaches it (`waiting-on-author` included): do the fix,
   then approve. Only when the fix needs a product decision you cannot
   default safely (which of two behaviours the lab wants), name it in G
   and still fix everything else.
   **Big PRs depend on their issue** (user, 2026-12-02: "the only big PRs
   you fix and merge are the ones with valid issues"; widened to every PR
   on 2026-12-16, back to big PRs on 2026-12-17; "only request
   changes if the changes requested are major ... a change in strategy, a
   regression introduced ... for minor nit picks fix those, wait for CI and
   merge"; "in case a PR has no valid issue, you do everything you've been
   doing, simply let me know the PRs without a valid issue"). `prs.py
   show`/`decide` carry the issue verdict; a contributor's issue gets
   validated or closed now, during the review (§2c).
   **Never post anything on a PR about its issue link, its issue's author
   or core-team approval**: no comment, no review line, no question. That
   judgement goes only into the report and the final message (user,
   2026-12-02, after 15 such comments had to be deleted). Your validation
   comment goes on the issue; the only PR comment about an issue is
   close-invalid's (§2c).
   - **On a valid issue** (§2c): nits are fixed by you exactly
     as on a small PR, then approve; it merges on that approval and green
     checks like a regular PR (`approved-major`), never past branch
     protection. A **major problem** (a regression, a wrong approach or
     strategy, missing core behaviour, a security or data-integrity flaw,
     a schema decision that needs the author) becomes `--issue "..."` and
     a change request; you do not fix anything on that PR, the author
     does all of it.
   - **Without a valid issue** (none linked, a contributor's issue asking
     for a new feature, or a bug you could not test): review it and
     fix its nits as for a PR on a valid issue (a change request only for
     a major problem), but **never approve it and never merge it** (user,
     2026-12-02: "a PR without a valid issue doesn't get approved, only fix
     its nitpicks, just show it to me in the summary report"; 2026-12-16:
     "those need my approval"). `decide`
     puts it in B with no approve action, `prs.py review --event approve`
     refuses it and `prs.py merge` refuses it. Post nothing on it about
     the issue or the missing approval; list it for the user in sections B
     and I and the final message. If it later links a valid issue,
     it is approved and merged like the PRs above.
5. Record what you found:
   `prs.py record <key> --review clean|fixed|changes --sha <head you reviewed> --summary "..." --findings "..." --tests "..."`
   adding `--issue "..."` for each blocking finding. With `--review
   clean`, write the approval body to the review draft file at the same
   time, from the walk and test evidence (with the screenshot markdown
   where step 3 asks for it), so whoever posts it when CI
   turns green (a resumed session included) has it (2026-11-25: 79 of 82
   drafts were missing at the end and had to be rebuilt from the logs).
6. `prs.py decide <key>`, then §2b.

### 2b. Carrying out the decision

- **approve**: write the body per review-pr §5 (a colleague's voice, 60 to
  120 words, labelled screenshots) to the review draft file, then
  `prs.py review <key> --event approve --body-file <file> --sha <head>`.
  It does nothing if you already approved this head. It refuses a body over
  review-pr's word limit (`check_review.py`; shorten it, never split it into
  two posts), one with
  an em or en dash, or with any AI attribution on someone else's PR, and
  a UI change on a valid issue whose body embeds no screenshot (§2a step 3).
- **request-changes**: post with inline comments per review-pr §4 and §5
  (pending review through the API, then submit with `REQUEST_CHANGES`),
  then `prs.py record <key> --posted request-changes`. A body-only review
  can go through `prs.py review <key> --event request-changes`. On a bot PR
  nobody answers a change request: comment instead and leave it in C.
- **merge**: `prs.py merge <key>`. Never `gh pr merge` directly. If it
  refuses, the PR is in G with the reason; do not retry with anything else.
  After an approve, `merge` re-checks the live review decision, which is
  where a branch rule your approval does not satisfy (code owners, a second
  reviewer) shows up. For a low-risk PR that rule is bypassed with
  `--admin` (`decide` lists it under `bypassed_for_low_risk`); for any other
  PR it is a blocker.
- **After every merge, close the PR's issue** when GitHub left it open
  (user, 2026-12-07: "always close the corresponding issues of merged
  PRs"). `prs.py merge`, `merge-approved` and `reconcile` do it
  themselves; for a merge made any other way run `prs.py close-issues
  <key>...`. The issue is GitHub's closing reference, a "(#N)" in the
  title or a Fixes/Closes/Resolves #N in the body. It stays open, and the
  report says why, when the body calls it partial ("Part of", "Refs", "for
  #N") or when other open or merged PRs also name it (a series: #3966 has
  open PRs; #3459 had four merged lint PRs while develop still showed 725
  of its ESLint errors). Close a series issue by hand once its work is
  done. Until then, **define what is left** (user, 2026-12-07: "if PRs did
  part of the work, ... define the remaining work", "leave them under To
  Do"): measure it on upstream/develop (the controllers still without a
  guard, the lint count by rule from develop's Static job, the services
  still without a test class), then post one comment on the issue with
  the merged PRs, the done items ticked and a "Remaining" checklist; no
  label, no status change, the issue stays open. Post a new one only after
  another PR naming the issue merges. The closing comment is "Fixed by #<pr>, merged as <sha>."; the
  report lists the outcome under each merge. (First backfill, 2026-12-07:
  #2492, #4130 and #5220 closed out of 112 merged PRs; GitHub had left
  #4130 and #5220 open despite "Closes"/"Fixes".)
- **wait-ci**: post the review now, then add the key to the CI sweep (§6)
  and go on. A clean review whose checks are still running gets its
  approval at once, with a last line saying where CI stands ("The backend
  and frontend checks are green; E2E is still queued", or "CI is still
  running on the current head, which only adds a merge of develop"); only
  the merge waits for green, and `prs.py merge` still enforces that. A
  check that is red because of the PR blocks the approval; a red job you
  traced to infrastructure gets one rerun and a note in the body; when the
  same job is red on every PR, follow resolve-issue §5's develop-wide rule
  (look for a fix in flight first) before writing one. (User,
  2026-11-25, after two hours of recorded but unposted reviews: "please
  review all PRs including #5083"; #5083 had been walked and recorded
  clean, but nothing showed on GitHub while E2E waited in the queue.)

### 2c. Valid issues, and validating a contributor's issue

**A valid issue is one a core team member created or approved** (user,
2026-12-17). Only big PRs need one to merge; small PRs, low-risk
maintenance and bots never do. `show`, `decide` and `issue-check` give the
verdict, and `issue-check` prints `VALIDATE <issue>` for each one to judge.

- **Valid without you:** a Jira key, once looked up (a key that does not
  exist gets `record --issue-flag "OGC-n not found in Jira"`). `issue-check`
  ends with a `JIRA LOOKUP` line naming every key; run that one
  `mcp__claude_ai_Atlassian__searchJiraIssuesUsingJql` call (cloudId
  `uwdigi.atlassian.net`) before the report. The session-start notice that
  `atlassian` or `claude.ai Atlassian MCP` "requires authentication" is
  not evidence that Jira is down: only a failed call is (2026-12-24, third
  time: the run reported Jira unreachable without one call, the user asked
  "what do you mean you couldn't connect to jira", and the first call
  answered; branch `feat/ogc-5490-...` named a key that does not exist).
  Also valid: a GitHub issue opened by `issue_check.core_team`, or one a core
  team member assigned to the PR author. A core team member's comment that
  approves the issue ("go ahead", "yes, please fix this") counts too:
  `prs.py validate-issue <key> --issue <n> --core-approval <comment URL>`
  records it and posts nothing.
- **A contributor's issue you validate yourself** (user, 2026-12-17: "if
  the issue fixes a bug or an improvement, but not a new feature ... if you
  find the bug reproducible or the improvement necessary like an API
  improvement ... validate it and consider the issue valid"). Read the
  issue and the PR, then sort the issue:
  - **Bug:** reproduce it on upstream/develop with a test that fails there,
    or with the issue's steps on the dev stack running develop (fresh
    page, modals answered: memory `verify-before-registering-defect`). The
    PR's regression test failing on develop counts.
  - **Improvement:** an API improvement, performance, validation,
    accessibility, wording, or the styling or layout of something that
    exists. Confirm on develop that the problem it names is real.
  - **New feature:** anything that adds a capability, such as a new screen,
    page, field, button, report, workflow or setting, or a new endpoint.
    **Never validate it** (user, 2026-12-17: "be careful about UI
    improvements that introduce new features"); `record --issue-flag "new
    feature: <what>"`, and the PR stays in B for the user. A PR that adds a
    feature beyond its bug or improvement issue gets the same flag.

  Reproduced or confirmed: `prs.py validate-issue <key> --issue <n> --kind
  bug|improvement --evidence "<what you ran and saw>" --develop-sha <sha>
  --comment-file <file>`. It posts the comment on the issue, never the PR,
  and records the issue valid in the ledger for every PR that names it.
  The comment is two or three lines in mozzy11's voice: thanks, what you
  checked, and that it is valid ("Thanks for reporting this, @x. I
  reproduced it on develop: <steps and result>. This is a valid issue.").
  The PR then continues as a big PR on a valid issue (§2a step 4).
- **Not reproducible: close the PR and the issue** (user, 2026-12-17: "if
  you find an invalid issue ie one not created by core team and issue not
  reproducible, close both the PR and issue with a comment"). Only after a
  real attempt with the issue's steps, data and setup on develop. A repro
  that needs what you lack (an analyzer, the Bridge, a site's data) is
  untested, not unreproducible: B, with that reason. An improvement whose
  problem is real but whose value you doubt is the user's call (B). Then
  `prs.py close-invalid <key> --issue <n> --why "<what the issue says,
  what develop does>" --tried "<steps or test>" --develop-sha <sha>
  --issue-comment-file <f> --pr-comment-file <f>`. It refuses a PR with a
  Jira key or any valid issue, a core team issue, one you validated, and
  excluded or bot PRs; it closes the issue as not planned, then the PR,
  each with its comment, and records E. Both comments thank the person,
  say what you tried on which develop commit and what happened, and invite
  a reopen with steps, data or a screenshot. It lists other open PRs that
  name the issue: check each and close it the same way. This holds for a
  small PR too.
- Section V of the report lists every issue validated or closed in the run.

## 3. Low-risk maintenance PRs

Low-risk means a Dependabot or Renovate update where every bump is a patch,
or a minor that is not a core framework or runtime, with at most 10 updates
and only manifests, lockfiles, workflow pins or image tags touched. It also
means a small docs-only or simple-config change that is not a design
document. Major bumps, changed image flavours, groups of more than 10 updates,
schema or code changes, and documents in `openelis-work` are never low-risk
(`show` lists the blockers). There is **no previous-approval requirement**
for this category: that exception is deliberate.

**Transifex translation PRs are low-risk whatever their size** (user,
2026-12-07, on #5354: "always approve transifex PRs and merge where
possible"): an `openelis-bot` PR whose files are all locale files
(`config.json` `translation_globs`) and never the English source strings
(`en.json`, `message_en.properties`). Review it as data: every file parses,
no key outside `en.json`, every changed value keeps `en.json`'s
placeholders (ICU plural keywords and branch text aside):
`git fetch upstream +pull/<n>/head:refs/review/pr-<n>`, then
`python3 -I <skill>/scripts/tx_check.py <main checkout> $(git merge-base upstream/develop refs/review/pr-<n>) refs/review/pr-<n>`
(an ICU parser; a regex check counted translated plural branch text as a
renamed argument and a posted comment had to be corrected, #5444,
2026-12-16). Then approve it and merge it on green in the same run. A
renamed argument in a locale the app loads (en_GB, en_LK, en_PG and every
non-English file; en-US reads `en.json`) blocks the PR: one plain comment
naming the keys for a Transifex fix, then C. A shape problem in the source
strings (memory `project_transifex_plural_shape`) goes to the report, not
onto the bot's PR. A contributor's PR that edits non-English locale files
fails the `Translation source-of-truth check` by design (only the bot's
`chore/update-transifex` branch passes it): do not fix or approve those
edits; keep any `en.json` change, and name the PR and its keys in G for a
Transifex correction (2026-12-25: #5748 was fixed and approved, then red
on that check).

In plain terms (user, 2026-11-23):
- **Low-risk maintenance and bot PRs need no issue** (user, 2026-12-16:
  "we exclude bot updates from the issue requirement, the only condition
  for bot updates is the PR passes all validation checks"). A bot bump
  above the low-risk limits (a major version, more than 10 updates) is
  reviewed the same way and merges on a clean review and green checks;
  one that breaks the build is still closed, never fixed. A human's small
  PR merges on a clean review, your approval and green checks, in the
  same run (§0 rule 4); a big one also needs a valid issue (§2c), and
  without one it is never approved or merged by this skill (B, the user
  approves it).
- **The review finds nothing** (a clean version bump) and **every validation
  check is green** → merge it in this run.
- **You push a fix** → stop. Its checks run, and the **next** run verifies
  the fix and merges it once every check is green.
- **Anything else** (a check red or still running, an issue you cannot fix)
  → not merged.

Review it fully, on the first encounter:

1. Read the whole diff (`gh pr diff <n> --repo <repo>`). Only the announced
   packages and their own lock entries change, the versions match the PR
   text, and there are no new registries, `resolved` hosts or install
   scripts in a lockfile.
2. Read each package's release notes between the two versions (breaking
   changes, changed defaults, new minimum runtime). For a minor, read that
   minor's notes.
3. Security: `gh api "/advisories?ecosystem=<maven|npm|pip|actions>&affects=<package>@<to>"`
   shows no advisory for the new version. For a security bump, confirm the
   advisory it fixes is covered by the new version.
4. Compatibility: grep the code for anything the notes deprecate or remove.
   For an image tag, check that it exists for the platforms used
   (`docker buildx imagetools inspect <image:tag>`). For a workflow pin,
   run actionlint per review-pr §2.
5. Docs-only: read every line, and check each link and each stated fact
   against the code.
6. CI: `decide` shows every check on the head (`required`, `other_failing`,
   `other_pending`); all must pass (§0 rule 2). Results older than
   `ci_max_age_days` (14) need `prs.py update-branch <key>` first; for
   Dependabot that comments `@dependabot rebase`. Then wait-ci.

Outcomes:

- **No issues and checks green** → `record --review clean --sha <head>` →
  `decide` gives A with `approve, merge` → approve (a two-line body: what
  you checked) → `prs.py merge <key>`. This is a **first-run merge**. If a
  branch rule your approval does not satisfy remains (code owners, a BLOCKED
  merge state), the merge bypasses it with `--admin` and the report says so.
- **Issues you can fix safely** (§5) on a docs or config PR (never a
  dependency bot PR, see below) → fix, push, confirm CI started, then
  `record <key> --review fixed --sha <head you reviewed> --issue "..." --fix-sha <sha> --fix-summary "..." --issue-fixed I<n>`
  → `decide` gives D. **Stop there for this PR**: no approval and no merge
  in this run, even if CI turns green while the run continues. The next run
  verifies and merges it (§5e).
- **Issues you cannot fix** → `record --review changes --issue ...` and
  request changes (comment on a bot PR) → C.
- **CI failing** → attribute it per review-pr §3. Infrastructure: rerun the
  failed jobs once (`gh run rerun <id> --failed`) and wait-ci. Caused by
  the change: on a dependency bot PR see below; on a docs or config PR, the
  fix path above. Never merge with any check red or pending, required or
  not.

**Dependency bot PRs are never fixed; a bump that breaks the build is
closed** (user, 2026-12-02: "dont fix dependant bots PR, if it breaks the
code, just close with a reason"). This holds for every Dependabot or
Renovate PR, whatever its category or size. No push to its branch: no
import migration, no reformat, no lockfile edit. When a check on the
current head fails because of the bump (a compile error, a failing test, a
format or lint check the new version changes), read the failed job's log
to confirm the bump is the cause (an infrastructure failure gets one rerun
first), then close it:
`prs.py close-broken-bot <key> --why "<what breaks, from the log>" --failed-job <job URL> [--failed-job <job URL>] --comment-file <file>`.
It refuses unless the author is a dependency bot and every job URL is a
failed job on the PR's current head. The comment is two or three plain
lines: what fails, the job link, the first error lines, and that the
update needs the code migrated in its own PR first. Report it in E. When
the needed migration is small and clearly worth doing, name it in the
report for the user; never open that PR on your own. (2026-12-02: #5265,
96 Maven bumps, compile errors on `javax.validation` and
`liquibase.repackaged`; #5260, 35 npm bumps, Prettier restyles 10 files.)

## 4. Outdated and superseded PRs

The plan's hints are leads, never reasons. Close a PR only when all five
hold, each shown by a command in this session:

1. **History read**: `gh pr view <n> --repo <repo> --comments`, its commits,
   its reviews, and its last activity.
2. **Linked issue read**: the GitHub issue, or the Jira key's status through
   the Atlassian tools.
3. **Equivalent work is on the default branch**: the merged PR or commit
   that does the same thing, compared with this PR's diff (`gh pr diff` of
   both, or `git log -S '<key line>' upstream/develop`).
4. **Why it is obsolete**, in one sentence.
5. **Nothing useful is lost**: anything this PR has that the replacement
   lacks (a test, a fix, documentation) is named in `--salvage`. If it is
   worth keeping, do not close: report it in G as "needs your decision".

Then
`prs.py close <key> --why "..." --evidence <merged PR, closed issue or commit URL> --salvage "..." --comment-file <file>`.
It refuses unless at least one evidence URL checks out as a merged PR, a
closed issue or a commit on the default branch. The comment is plain and
kind, in mozzy11's voice: thank them, name what landed (with its link and
date) and what it covers, say it is closed as superseded, add the salvage
line if any, and invite them to reopen if it still adds something.

- **Stale PRs: author inactive over 90 days and merge conflicts → close**
  (user, 2026-12-02: "PRs with no response in over 3 months and have merge
  conflicts, please close them with a decent comment; this doesn't apply to
  PRs where the author has been responding to reviews"). Run `prs.py
  stale` once per run, right after `plan`: it lists every open PR outside
  the core team and the bots whose GitHub state is CONFLICTING and whose
  author has had no activity on it (their own commits, comments, review
  replies; your pushes and other people's comments do not count) for more
  than 90 days. Close each with `prs.py close-stale <key>`, which re-checks
  both conditions live, posts the standard comment (thanks, last activity
  date, the conflicts, reopen after updating the branch) and records E.
  Age alone, or conflicts alone, is never a reason to close; a PR whose
  author answered within 90 days stays open however old it is.
  (2026-12-02: #3021, the four manroop-2005 TypeScript PRs and #4010.)
- **Automated series** (a bot that opens one PR per run with a numbered
  title): close an older one only after checking that the newest PR contains
  its changes. If each run's PR changes different entries, they are not
  superseded.
- **Two open PRs fix the same issue**: approve one, the issue author's or
  else the first opened, and leave the other unapproved with `record
  --remaining "second fix for #<issue>, after #<pr>"` (`decide` still
  says approve; it does not see the pair). Once one merges, close the
  other with `prs.py close` (2026-12-17: #5465 and #5468 for #5464).
- **Uncertain** → leave it open, `record <key> --remaining "possibly
  superseded by <link>: <why unsure>"`, and `decide`. It ends in the
  report for the user.

## 5. Minor fixes on the PR branch

**5a. What qualifies:** formatting, naming, a small refactor inside the
changed lines, documentation corrections, lint, small test improvements, a
missing message key in `en.json`, a lockfile regeneration. On a small PR
(§2a step 4) everything the review finds qualifies, including a regression
test, a conflict resolution and a scope trim; only a big feature's design
issues go back to its author. review-pr §3 "Any change YOU author" applies to every
line you write: test it, and walk it live where the PR needed a walk.

**5b. Can you push?** Never to a dependency bot PR (§3: a bump that breaks
the build is closed, not fixed). Yes for a fork PR with
`maintainer_can_modify` true or a same-repository branch (`show` prints
both). Otherwise put the change in a review comment as a suggestion and
treat it as an issue for the author.

**5c. How:**
- No worktree and no branch in the main checkout. Use a disposable clone
  that shares the main checkout's objects, with the PR branch tracking the
  fork, registered for cleanup, made by one command (every step below is
  in it; a hand-made clone without the `node_modules` link was blocked at
  push again on 2026-12-07):
  ```
  <skill>/scripts/fix_clone.sh <n>    # -> claude-work/review-all-prs/checkouts/OpenELIS-Global-2-<n>
  ```
  It clones with `--shared --no-checkout`, registers the clone with
  `session-track.sh`, adds the `fork` and `upstream` remotes, checks out
  the head branch tracking `fork/<branch>`, and links the main checkout's
  `frontend/node_modules`; rerun on an existing clone, it keeps local commits.
  The `node_modules` link is part of every clone, not only a frontend fix:
  the gate runs `npx --no-install prettier` on the frontend files in the
  push's diff, and a merge of develop brings frontend files into a
  backend-only PR (#4008, 2026-11-26; #3930, 2026-12-02: a backend fix plus
  a develop merge was blocked once more).
  The tracking branch matters: the pre-push gate diffs against `@{u}`, and
  from a detached HEAD it falls back to develop and checks develop's own
  changes. A `--filter=blob:none` clone of a contributor fork took over 10
  minutes; the shared clone fetches only the PR's new objects (2026-11-23,
  #3922). For a repository other than OpenELIS-Global-2, share its local
  checkout the same way, or clone it blob:none if there is none.
- Commit as mozzy11 with a conventional message and no AI trailer. Format
  what you touched inside the clone itself: `mvn -o -q -f <clone>/pom.xml
  com.diffplug.spotless:spotless-maven-plugin:apply
  '-DspotlessFiles=.*/(NameA|NameB)\.(java|xml|md)'` (offline, about 10 s,
  works on the submodule-less clone), and `npm run format` for the frontend.
  Name **every** file you touched, not only the Java. CI's spotless also
  formats markdown and test-resource XML, and the pre-push gate checks
  spotless only when Java, `src/main/resources` or `pom.xml` changed.
  (2026-12-14: test data XML on #5486 and an AGENTS.md line on #5483 passed
  the gate and turned Formatting red.) Copying files into an iso copy,
  formatting there and copying them back raised four permission prompts on
  2026-11-30 (#3923, #3079).
- Test from the main checkout as review-pr §3 says (`git fetch upstream
  +pull/<n>/head:pr-<n>` after the push, `iso-suite.sh` for backend runs),
  never from the clone: its submodules are empty.
- Push without force: `git -C <that path> push fork HEAD:<head branch>`.
  If it is rejected, the author pushed meanwhile: fetch, re-review, and
  start again.
- Confirm CI started: `prs.py approve-runs <key>` approves fork workflow
  runs waiting for a maintainer (a normal maintainer step, not a bypass).
  Then check that runs exist for the new head:
  `gh api "repos/<repo>/actions/runs?head_sha=<sha>" --jq '.workflow_runs[]|"\(.name) \(.status)"'`.
  Record it with `--ci-note`.
- Reply on each review thread you acted on and resolve only those
  (review-pr §4).

**5d. Record** (one fix commit per call):
`prs.py record <key> --review fixed --sha <head you reviewed> --issue "<what was wrong>" --fix-sha <pushed sha> --fix-summary "<what you changed>"`,
then `--issue-fixed I<n>` for each issue the commit fixes.

**5e. Next run (`verify-fixes`):** diff your fix commits and confirm each
recorded issue is fixed (`--issue-fixed` for any still open). Review the
whole updated diff for anything new, including author pushes since. Record
`--review clean --sha <head>`, then `decide`. A low-risk PR merges as
**after-fix**. A regular PR, or a big PR on a valid issue, is approved and merges as approved-regular or approved-major.
A PR with issues left stays in C.

## 6. CI sweep (after the per-PR loop)

For every key that got `wait-ci` in this run (a regular or major PR you fixed,
a PR whose checks were still running, a PR whose branch you
updated), and **never a D PR**:

```
prs.py wait-ci <key> <key> ... --minutes 120
```

Run it with `run_in_background` and Bash `timeout: 7200000`; its completion
notice ends the wait. Then for each key:
- A regular or major PR you fixed: confirm the head is your fix on top of
  what you reviewed. Record `--review clean --sha <new head>`, then
  `decide`, then act (it is approved and merged; a big PR without a valid
  issue stays in B).
- A PR whose branch you updated: the head moved to your base merge, so
  `decide` says "the head moved after the review". Confirm the head's
  parents are the reviewed sha and the base, and that `gh pr diff` shows the
  same lines you reviewed; then `record --review clean --sha <new head>
  --delta minor`, `decide`, and act (2026-11-23: #4263 fell to N on a green
  head until re-recorded).
- A low-risk or regular PR that was only waiting for checks: `decide`, then
  act.
- Still running at the deadline: `decide` gives G ("checks still
  running"), and the next run picks it up.
- Red checks: `python3 -I <skill>/scripts/red_checks.py classify <n>...`
  marks each failing job INFRA (Maven Central downloads, network, a lost
  runner read from the job's annotations) or CODE?. Give INFRA one rerun
  with `red_checks.py rerun-when-done --minutes 120 <run id>...` in the
  background (GitHub refuses `--failed` while a run is going). A CODE? job
  gets its log read before anything is said about it.
  A red `CodeQL` check (code scanning, on develop since #5729 on
  2026-12-25; `red_checks.py` says "no failed job found") lists its alerts
  as `github-advanced-security` review comments on the PR. Test-only ones
  are fixed on the branch like any nit: `java/spring-disabled-csrf-protection`
  in a MockMvc test chain -> drop `csrf.disable()` and send `.with(csrf())`
  on the writes (`FacilityLocationRestControllerSecurityTest` does);
  `js/insecure-randomness` on `Math.random` names in Playwright ->
  `randomInt` from `node:crypto`. Resolve those threads once CodeQL is
  green on the fix (2026-12-25: #5617, #5224, #5225, #4684; develop has
  dozens of both patterns, so the config question went to the user in G).
- Read the queue before every `wait-ci`, the first included:
  `gh api "repos/<repo>/actions/runs?status=queued&per_page=1" --jq .total_count`.
  Over about 150 queued, skip the wait and go to §7; over about 100 after a
  first wait in which no key turned green, go to §7 too. The approved PRs
  keep their approval and the monitor (§6b) merges them
  (2026-12-14: two 2-hour waits, 173 queued, none of 56 green;
  2026-12-17: one 2-hour wait from 171 queued, none of 92 green, the queue
  grew to 320).

## 6b. Follow every approved PR until it merges (never stops with the run)

User, 2026-12-28, on 67 approved PRs that nobody had looked at for a week:
"continuously monitor a list of all approved PRs without more changes to
ensure they all merge", and "the session should run continuously". An approval
is not the end of the work; the merge is.

Start it right after `standing_crs.py` in §1, with Bash `run_in_background`
and `timeout: 7200000`, and keep it going through the whole run and after the
report:

```
monitor_approved.py watch     # works the list every 20 minutes for one shift
monitor_approved.py status    # one line per approved PR; changes nothing on GitHub
```

It merges each green PR through `prs.py merge-approved`, carries an approval
over merges of develop, and restarts CI that was cancelled, failed on
infrastructure, went stale or never ran, with at most `monitor.max_running`
approved PRs in flight (`config.json`). Its completion notice is your next
step, every time, without asking the user:

**Temporary, for the 2026-12-30 backlog only: one update, then merge on
green.** The user, 2026-12-29: "rebase all the approved PRs ... once, and once
their ci pass, just merge all of them without rebasing each of them after a
merge"; 2026-12-30: "dont create the no rebase as a rule, its just a temporary
fix to clear the current backlog". It covers only the PRs listed in
`monitor.backlog.prs` (`config.json`), with up to 200 in flight. Every other
PR keeps the normal rules: the "CI predates develop changes" rule of §0, and
`monitor.max_running` in flight. Never add a PR to the list without the user
asking. When every listed PR is merged or closed, delete the `backlog` block
and this paragraph. Merges stay one at a time, each re-read for conflicts,
approval and checks just before it. Because backlog PRs merge untested against
each other, read develop's own CI after a batch and fix what it shows first.

- **`ATTENTION #n <why>`**: start `watch` again first (it does not repeat a
  reason on the same head), then settle each one named:
  - *new commits*: review the delta, `record --review clean --sha <head>
    --delta minor|substantial`, approve the new head;
  - *a check failed on this change*: read the log. A failure develop has
    since fixed is one `kick_ci.py <n>`; anything else is fixed on the branch
    (§5), a dependency bot PR closed (§3), a big PR's major problem sent back;
  - *unresolved thread, conflict, change request*: §2a step 4 and §5;
  - *no valid issue*: the user's decision, listed once in the report;
  - *CI was started 3 times*: find out why before starting it again.
- **`SHIFT OVER`**: start `watch` again.
- **`ALL MERGED`**: say so and stop.

End the run's report (§7) as usual while the watch goes on. Tell the user
about it when something merged or needs them, not after every pass. It lives
in this session: when the session closes it stops, so on a resume, or when the
user says "monitor the approved PRs", start `watch` again; what it already did
is in `monitor.json`.

## 7. Report and close the run

```
waiting_runs.py     # NEW: PRs opened after the inventory (review them now); WAITING: heads with runs awaiting approval
prs.py reconcile    # records PRs you merged outside prs.py (merge loops, by hand) as A in the run and ledger
prs.py issue-check  # flags big PRs without a valid issue (section I); VALIDATE lines are worked per §2c
standing_crs.py     # again: a request answered during the run is cleared now, not next run
prs.py merge-approved --dry-run; prs.py merge-approved   # every approved PR (a big one on a valid issue) that turned green
prs.py report       # sections A to I and V from the run records, written to reports/<id>.md
prs.py run-end      # stores each PR's state in the ledger for the next run
```

- Always `reconcile` first: a merge loop's `gh pr merge` never reaches the
  ledger, and without it the report counted 9 merges where GitHub showed
  57 (2026-12-02, run 20261130-041750).
- Before `report`, every PR touched in the run has a `decide` after its
  last `record`; a recorded review without one shows in N. Once kicks and
  carries are done, `python3 -I <skill>/scripts/undecided.py` lists the
  run's PRs that need one, by plan step, and `--decide` (background, about
  15 minutes for 130) decides them, safely beside a running kick wave since
  `prs.py` locks per command; run it after any compaction too
  (2026-12-25: 173 PRs, 112 of them gate, had none at §7).
- Then act on what moved during the run, which `decide` shows as N with
  "the head moved after the review":
  - Only base merges landed: run `carry_review.py <n>...`.
  - Author commits after a change request: the author answered it, so
    re-review now. Verify every item (a test that fails without the
    change, or a live probe), reply and resolve each thread, clear the
    request with `prs.py dismiss`, then approve. Leaving it for the next
    run keeps the PR blocked on a request that is already met (user,
    2026-12-14: "if there was a request changes from you or someone else
    and it was fully addressed, please cancel that request with a
    comment"; #5426 pushed its fixes an hour after the change request).
  - Author commits after your approval: review the delta and record
    `--delta minor` or `substantial`.
  Then act on `waiting_runs.py`: each NEW PR gets its review in this run
  (#5540 and #5542 were opened mid-run on 2026-12-16), and each WAITING
  head gets the step the line names, `prs.py approve-runs` under a day
  old, `kick_ci.py` past that. An author push from a fork leaves its
  Backend, Frontend and E2E runs in action_required until a maintainer
  approves them; #5505 waited five hours and #5491 three on 2026-12-14.
- Over about 150 open PRs, `merge-approved --dry-run` takes more than the
  10-minute foreground limit (2026-12-16: 95 PRs read, moved to the
  background mid-call): start it with `run_in_background` and act on its
  completion notice.
- When the CI queue cannot clear in the run, end the run as soon as every PR
  is reviewed: the monitor (§6b) goes on and merges each approved PR as its
  checks turn green (2026-12-07: 397 to
  451 runs queued, 3 to 5 running).
- **Issue link check** (user, 2026-12-02: "every other PR must have a link
  to the issue being worked on ... created or at least approved by a core
  team member"; 2026-12-17: big PRs only, and a contributor's bug or
  improvement issue you validate counts, §2c). The verdict decides whether
  a big PR may be approved and merged (§2a step 4). `issue-check` reads
  GitHub's linked issues, issue URLs and `#n` references in the title and
  body (a `#n` that is a PR is ignored), Jira keys in the title, body or
  branch, and the ledger's validated and closed issues; a flagged PR shows
  the reason and any core team activity on the issue (a label, a comment).
  Every `VALIDATE` line is worked in the run (§2c) before the report. The
  final message lists section I in full (link, author, reason, one line
  each) and the issues of section V.

- `report` exits 5 if the buckets do not add up to the PRs inspected. Fix
  the records (a PR without `decide` lands in N); never edit the numbers.
- The script lists the facts. Add what each section needs where a record is
  thin: for A, a one-line description and the tests and CI verified; for B,
  why manual validation is recommended; for C, what remains; for D, the CI
  status at report time; for E, the evidence. Re-run `report` after any
  `record` change.
- Final message (be direct): one line with the counts (merged,
  awaiting your merge, waiting for CI, changes requested, closed, blocked).
  Then the B list (big PRs awaiting the user's decision: link, what it
  does, the issue verdict, whether the code is clean), the G items that
  need the user's decision, and the report path.

## 8. Teardown and retro

Tear down as review-pr "Docker teardown" says (`session-cleanup.sh`, every
stack and clone registered, the `checkouts/` clones included). Run
`scripts/prune_clones.sh` on the run's clones first: it removes a clone
only when GitHub's PR head contains its HEAD (update-branch moves included)
and names the ones it keeps; `session-cleanup.sh` then removes the rest of
what the session registered. A hand-written `rm -rf` of several clones
raised a permission prompt (2026-12-08). Then run
`session-retro` on this session unless the run is headless (`claude -p`).
Edit skills only in the skills repository and commit and push every change
to `mozzy11/claude-dev-skills` at once.

## Decision table

`prs.py decide` applies this (`policy.decide` and `policy.merge_gate`); the
right column names the test that pins each row of the user's scenarios.

| Situation | Outcome | Test |
|---|---|---|
| Regular (small), with or without an issue, requested changes addressed, review clean, every check green, mergeable (another reviewer's approval does not count) | Approve if not yet on this head, then merge on your own approval (A, approved-regular) | `test_01`, `test_04a` |
| Regular, minor issues you fixed this run | wait-ci; green → re-check your commits → approve → merge (A) | `test_02` |
| A human's big PR without a valid issue (no Jira key, no GitHub issue the core team created or approved, none you validated) | Reviewed and nits fixed; never approved or merged (B), listed for the user's approval; nothing about the issue is posted on the PR | `test_03`, `test_03a`, `test_11` |
| Contributor's issue: a bug you reproduce on develop, or a needed improvement (API, styling, layout) | `validate-issue`, thanks posted on the issue; the big PR merges as on a core team issue | `test_04c`, `test_04e` |
| Contributor's issue asking for a new feature (UI or other) | Never validated; `--issue-flag`, big PR stays B | `test_04c` |
| Contributor's issue that does not reproduce on develop, nobody on the core team created, approved or validated it | `close-invalid`: issue and PR closed with comments (E) | `test_04d` |
| Author inactive more than 90 days and the PR has merge conflicts (not core team, not a bot) | `prs.py close-stale` with its standard comment (E) | user, 2026-12-02 |
| Big PR on a valid issue, review clean (nits fixed by you), checks green | Approve, then merge (A, approved-major), never past protection | `test_03b`, `test_03c`, `test_03d` |
| Regular, or big, on a valid issue, never reviewed, review clean, checks green | Approve and merge in the same run (A); checks running → approve, wait-ci | `test_04` |
| Small PR (not a big feature) with findings, first review or an old change request of yours | Fix every finding on its branch, resolve the threads, approve, merge once green on the fix; no issue needed. No change request | user, 2026-11-30, 2026-12-17 |
| Your approval posted during this run, on the current head | Counts for the merge (green checks, and a valid issue for a big PR, still required) | `test_04b` |
| Low-risk, first encounter, no issues, checks green, rules met | Approve and merge (A, first-run) | `test_05` |
| Low-risk, issues you fixed and pushed this run | D; stop, even if CI turns green | `test_06` |
| Low-risk, fixed in an earlier run, fixes verified, checks green | Merge (A, after-fix); an issue still open → C | `test_07` |
| Low-risk, checks failing / running / absent | G / wait-ci / G | `test_08` |
| Any PR with a required check green but another check red or running (an optional shard, a cancelled job, a fork run awaiting approval) | Not merged | `test_08b` |
| Verified obsolete or superseded | Close with an explanation (E) | `test_09`, `test_09b` |
| Core team or your own PR | F; no action | `test_10` |
| Major dependency upgrade (a bot PR) | Never low-risk (regular, or major for a core framework or runtime, 30+ updates), but no issue needed: approve and merge on a clean review and green checks; red because of the bump → close | `test_11`, user 2026-12-16 |
| Low-risk, clean, checks green, only branch-protection rules unmet (code owners, review decision, BLOCKED/BEHIND) | Merge with `--admin`, bypass named in the report (A) | `test_12` |
| Low-risk with red CI, conflicts, a change request, open threads or a draft | Never bypassed: G or C | `test_12b` |
| Regular or major with branch-protection rules unmet | G with the unmet rule; never bypassed | `test_12c` |
| Your approval followed by author commits | Review the new commits; approve the new head, then merge on green | `test_04b`, `test_approval_rules` |
| Someone else's change request, every item verifiably implemented | `prs.py dismiss` with the evidence commit, then decide as usual | user, 2026-11-25 |
| Someone else's change request, not (fully) implemented | Not merged (G or C); left standing | `test_approval_rules` |
| Change requested, nothing pushed since | C, waiting on the author | plan step |
| Head moved after your review, conflicts, unresolved threads, draft, CI older than 14 days | Not merged until resolved | `test_gate_refuses_moved_head_conflicts_and_threads`, `test_ci_state` |
| Green CI that predates develop changes to the same code area | Not merged: kick, let CI run again | `test_green_ci_older_than_develop_changes_to_the_same_area_blocks_the_merge` |
