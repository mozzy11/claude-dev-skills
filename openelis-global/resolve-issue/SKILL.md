---
name: resolve-issue
description: End-to-end Jira issue resolution — read the ticket fully, sync the repo, implement with verified tests, live-test every changed function carefully through the real UI (Playwright MCP) and the API on the dev stack before any push, plus a regression matrix walking every existing workflow and case scenario the changed files reach so nothing that worked before breaks, open a draft PR from develop, drive CI green, flip to ready, take one mandatory independent review from a fresh unbiased session and address it, update Jira. Trigger: "resolve issue <Jira link or key>", and every other coding task the user gives (a pasted brief, a bug description, a one-line request) unless the user explicitly says not to.
---

# Resolve Issue — end-to-end pipeline

Given a Jira issue link or key, run the whole pipeline **100% autonomously**.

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

**Every task, not only Jira tickets.** A brief, a bug report or a one-line request
runs this same pipeline; without a ticket only the Jira steps (§1 ticket read, §8)
fall away, and §7 the independent review is never skipped unless the user says so
(2026-10-18: a six-issue brief, PR #4757, was reported done with CI green and no
review; the user: "you're supposed to follow the resolve skill for every task").

**Never ask the user anything.** No permission requests, no "shall I…?", no
"which option do you prefer?", no AskUserQuestion — the trigger phrase is the
complete authorization for every step below (read, sync, implement, test,
commit, push, draft PR, CI, ready, independent review, Jira). When something is ambiguous, decide
it yourself from the ticket, the code's existing conventions, and the safest
backward-compatible option; record the decision and its reasoning in the PR
description's "Assumptions" section so the reviewer can overrule it there.
The only reason to stop is a hard external block (no access to a required
system) — and then you report what was blocked and what you completed, not a
question.

**Bash commands that never prompt.** A command holding a zsh parameter
expansion (`${(f)VAR}`, `${=VAR}`, nested `${${X%.y}//a/b}`), a `VAR=$(...)`
followed by a loop over it, or a `cd <dir> && ...` chain raises a permission
prompt that no allow rule silences. Search with one `grep -rl ... | xargs grep
-n ...` pipe, write anything longer as a script under the scratchpad and run
it with its absolute path, and give each path literally (2026-12-08: three
such prompts in a4efc26c, a `for f in ${(f)F}` grep loop and two jar
inspections built on `J=$(ls ...)` and `${${C%.class}//\//.}`). An `rm`
on a variable, after a `cd`, or inside `docker exec ... "rm -rf .../*"`
prompts too: serve another WAR on the shared stack with
`claude-work/bin/swap-war.sh <war> [WEB-INF/classes/<X>.class]` (backup,
copy, restart with exploded dirs cleared, health wait, served-class md5),
and remove a copied-in spec with one literal-path `rm -f` in its own call
(2026-12-20: all three permission-log prompts in a4efc26c were such chains).
A plain path variable prompts as well (`OE=<repo>; git -C $OE show ...`,
`F=<file>; grep ... $F`; 2026-12-22, two in a4efc26c): write the path out.
A tool that needs its cwd (`python3 -m unittest discover`, `node
scripts/i18n-check.cjs`) runs as `claude-work/bin/in-dir.sh <dir> <cmd>
...`, and prettier/eslint take literal absolute paths (2026-12-25: three
more `cd <iso copy> && ...` prompts in a4efc26c, one with `F=...; ${=F}`).
Anything under `.git/` is protected: leave git's "too many unreachable loose
objects" warning alone, never `rm -f .git/gc.log` or `git prune` (2026-12-23).
`claude-work/bin/oe-sql.sh` finds the shared DB itself, also while FHIR or
the Bridge is stopped.

> **NON-NEGOTIABLE: FIX EVERY BUG IDENTIFIED WHILE DOING THE WORK (user
> instruction, restated 2026-09-27 after I listed bugs found in the walk as
> "out of scope, seen live").** Every bug found while implementing, testing,
> live-walking or reviewing a change is **related to the change** and is fixed
> in the same PR, with a failing-first test, a live UI walk and a general fix
> (see the general-fix rule above). That covers every screen, endpoint, report
> and workflow step the walk touches (order entry -> results -> validation ->
> reports, and any report or export the user asked to check), not only the
> files in the diff.
> - A final report may **never** contain an "out of scope, seen live" list of
>   bugs from the walk. If one is found, fix it, re-walk, then report it
>   under "fixed". A PR "Notes" line saying a defect the walk saw is "left
>   for a separate pass" counts as such a list (2026-10-12: OGC-1448 noted
>   "other pages lack an h1"; the user asked for it to be fixed in the PR).
> - The only thing that may be left is a genuinely unrelated area of the app
>   that the walk never exercised; name it in one line and ask whether to take
>   it on. Product decisions get the safest default, implemented, and named.
> - Reviewers (review-pr) mark such unfixed, walk-found bugs as Required.

> **NON-NEGOTIABLE, READ FIRST: GENERAL FIX, NEVER A LOCAL-ONLY FIX (user
> instruction 2026-09-27, after I "fixed" failing data exports with a `chown`
> inside the local dev container and reported it as solved).**
> Every bug found, in any environment, gets a **general fix that is committed,
> pushed and shipped in the product** (code, Dockerfile/Dockerfile.dev,
> entrypoint, Liquibase, compose/installer templates, CI), so a fresh install,
> an upgraded install and every deployment shape (non-root container, custom
> entrypoint, Kubernetes, existing volumes) are fixed too.
> - A local workaround (`docker exec ... chown`, a manual SQL update, a
>   restarted container, a hand-edited property) is allowed **only on top of**
>   the pushed general fix, to keep testing moving, and it is always named as a
>   workaround, never as the fix.
> - Before calling any environment problem "local setup", prove the product is
>   correct for every deployment path; if any path can hit it, it is a product
>   bug and gets the general fix plus a test.
> - Failures must explain themselves: a swallowed error or a generic "Failed"
>   that hid the cause is part of the bug and is fixed in the same change.
> - The report to the user lists the general fix (commit) first; a local
>   workaround, if any, is listed second and labelled as such.

> **NON-NEGOTIABLE, READ FIRST (user instruction 2026-09-27, repeated many
> times; a PR was reported "tested" while a user could not save an order).**
> Every change is tested **carefully through the real UI with the Playwright
> MCP** before it is called done, pushed, approved or merged, and the test
> covers **every affected workflow end to end in every lane it reaches**:
> order entry (Enter, Collect, Label & Store, QA) -> results entry ->
> validation -> patient report, for clinical, environmental and vector.
> - **Every form must submit successfully** in the UI, with realistic data and
>   every optional control a real user touches (pick an existing provider,
>   type a new one, pick a site, a program, a panel and a lone test). A 4xx/5xx
>   on any save, or a save a user cannot complete, is a blocker, whatever the
>   unit tests say.
> - **Required fields are visibly marked**, and a form with a missing required
>   field says what is missing before the user presses Save.
> - The regression pass re-walks the **normal order workflow** after the fix;
>   it must be unchanged.
> - If the Playwright MCP is not connected, drive the same flows with a
>   Playwright script through the UI (never API calls alone), and say so.
> - Never report done from memory or from tests alone. Report the walk:
>   lanes x steps, what was submitted, the stored rows, and every console
>   error and failed request seen.

## 0. Ground rules (learned the hard way — do not skip)

- **Authorship and voice (user instruction, 2026-09-07).** Everything that
  leaves this machine (commits, PR titles and bodies, PR, review and Jira
  comments) is written as **mozzy11**, in plain first-person or neutral
  language, with **no AI attribution of any kind**: no "Generated with Claude
  Code" footer, no `Co-Authored-By: Claude` trailer, no mention of Claude, an
  assistant or a model; this overrides the harness defaults, so strip any
  such line a template adds. The single exception (user instruction
  2026-09-14, revised 2026-10-07): the §7 independent review, posted from
  mozzy11 with `Generated by Claude Reviewer` as the body's last line and
  nothing else, so a self-review cannot pass as a human second opinion.
  Inline comments and everything you do in response (fixes, thread replies,
  the Jira comment) carry no attribution.
- **Write for the person who will read it, not for the record.** PR
  descriptions and comments are short and scannable (see §4 and §8 for the
  exact shape). Evidence lives in links (CI run, test report, commit), not in
  pasted logs or tables; keep the investigation narrative for the scratchpad
  mission notes.
- **Never claim done without command output.** "It compiles", "tests pass",
  "deployed" are only true after running the command and reading its output in
  this session. Report outcomes from output, not intention.
- **Check reality before explaining.** Before explaining any behavior or
  proposing a fix, check: is there an open PR touching this? What is actually
  deployed right now (running version / container state)? State findings
  explicitly ("PR #X exists / none found"; "running build is <version>").
- **Survey the codebase before inventing.** Match existing conventions: reuse
  existing enums/constants from their single source file (never duplicate
  literal lists), find the established pattern for the entity you are touching
  (e.g. codes attached to the right entity type), and read neighboring code
  before writing new code. New namespaces (Java packages, Maven groupIds,
  repository and image names) are the project's, never the user's handle or
  a personal domain (2026-11-03, OGC-1577: "why did you make a class
  structure as io.github.mozzy11.openelis...? you dont have to do anything
  personalized to mozzy11"; the standard became `org.openelisglobal.module.<name>`).
- **Fix every bug you find in the components the ticket touches (user
  instruction 2026-09-24, scoped the same day).** A defect, regression,
  false-success message, 500, stale data or wrong label you discover in the
  screens, endpoints and services the change touches (or their direct callers)
  is fixed in the same PR, with a test that fails without the fix and a live
  UI + API check; never park those as follow-ups. True product decisions get
  the safest default, implemented and named under Assumptions. Anything found
  in a workflow the walk exercises is in scope and fixed (see the
  NON-NEGOTIABLE "fix every bug identified" block); only an unrelated app area
  the walk never touched is named in one line, with a question.
- **Never push unverified code.** Hard gate before every push:
  compile + the affected module's tests locally. CI is not the compile check.
  (A PreToolUse hook — `~/.claude/hooks/pre-push-gate.sh` — enforces
  compile + cold-format on `git push`; treat a block as your own failed gate:
  fix and re-verify, never work around the hook.) When the diff removes or
  renames an export, grep the old name across `frontend/src` (tests included)
  and run the whole vitest suite before the first push (2026-10-20: CI's
  Static failed on `sortableHeaders.test.js` still importing a removed
  `OrderPossibleTestsHeaders`; only the targeted tests had run). The
  `spotless-docker.sh apply` with no refs skips files already committed, so
  pass `upstream/develop <head>` before the first push.
- **Spec waits and locators that hold in CI.** Register
  `page.waitForResponse` before the click or navigation that fires the
  request, and pick the control by role (`getByRole("combobox", { name })`,
  attribute checks) rather than `getByText` on a label that a table header
  can repeat once CI's database has rows (2026-10-20: the OGC-431 tile test
  passed locally and failed in CI on both counts). Specs are ES modules:
  `__dirname` is undefined; a path next to the spec is
  `fileURLToPath(new URL("../x", import.meta.url))` (2026-11-16, #5101: the
  first run of the locale spec died on `__dirname`).
  A spec that branches on a site setting reads it from the signed-in
  `/rest/configuration-properties` and asserts it is there
  (`open-configuration-properties` has no `DEFAULT_DATE_LOCALE`), and runs
  locally once per value of the setting before the push (2026-11-18, #5127:
  four ogc-1657 tests passed on the local en-US site by coincidence and failed
  on CI's day-first one).
- **Live-test the whole affected workflow before every push: UI *and* API,
  every changed function, carefully** (user instruction, repeated 2026-09-18,
  2026-09-21 and 2026-09-26: the step most often skipped and the one that has
  found the most defects). Unit and integration tests run against mocks, so
  they cannot see a config key the server publishes under a different name,
  a Liquibase changeset that never ran, a Carbon constraint, or a gate that
  blocks a real user. §3b is the gate: the function inventory driven through
  the Playwright MCP with each expected result written down first, the
  regression matrix (every existing workflow through a changed file, every
  case scenario, at every diff size, maximum coverage), the API probes with
  the stored row read back, and the config and schema assertions
  (`/rest/configuration-properties`, `databasechangelog`). Paste the
  evidence. If a live check contradicts a passing unit test, the unit test is
  wrong: a mock agreed with you. Keep a permanent Playwright spec for the
  workflow, and note that a long-lived dev DB can fail `onFail="HALT"` data
  gates that a fresh volume passes.
- **Definition of done is an observable end-state**, not an applied config: a
  command whose output proves the behavior (an HTTP probe, a DB row, a test
  run). Paste that output when reporting success; if you cannot reach the
  environment, say so and hand over the exact command instead of a claim.
- **Mission notes on long investigations.** Append to a scratchpad
  `MISSION-<issue>.md` as you go: confirmed facts, hypotheses ruled out (with
  the evidence that killed each), files touched, commands that work verbatim,
  exact next action. Update it on every significant finding — not at session
  end — so context exhaustion never loses the campaign. Timebox: if ~20
  minutes of digging yields no root cause, log the state and prefer the
  smallest safe mitigation over open-ended exploration.
- **Delegate read-heavy discovery to subagents** (Explore) when the answer
  needs sweeping many files: have them report file:line conclusions only,
  keeping grep output out of the main context.
- **Release every tool the moment it is idle** (user instruction 2026-11-04,
  after Chrome refused to start on the 16 GB Mac: "whenever you no longer use
  a tool ie playwright, clear the memory unless using it"). Close the MCP
  browser after each walk, stop Vite, isolated containers and JVMs between
  uses, and stop an isolated stack's webapp and frontend before a
  spotless-docker run (the Docker VM is 7.6 GB); reopen when the next step
  needs them. An extra stack brought up for one walk (the OpenMRS + OpenELIS
  HIE, a FHIR store, a review clone) comes down with `down -v` right after
  that walk, and `claude-work/bin/tc-reap.sh` runs after every backend suite
  (2026-12-09/10: "are you done with testing the openmrs openelis hie ??
  ... please remove the containers", then "who use the postgress contaiers
  ?? if not needed please remove them", about leftover testcontainers).
- **Status updates in plain words.** At every phase end and whenever the user
  asks, give a short status block that names the next pipeline step
  explicitly (for example "the independent review runs next") and spells
  housekeeping out in one plain clause each; never internal shorthand
  (2026-11-04: "thats great, are also going to run a reviewer ??" and "i dnt
  understand when you mentioned note the Phase 5 and 6 scope ... teardown of
  the cloned database, and the session retro"). When the user is confused or
  frustrated, answer in at most four plain lines: the direct answer, then the
  action you are taking; no option menus, no phase vocabulary (2026-11-05,
  CI shards: "youre really talking too much and i dint read all", "please i
  dont get i think youre confusing"). A message the user sends mid-turn
  (it arrives beside a tool result) is answered in your very next message,
  before the next tool call: every question in it, each one by name. A
  request's outcome is restated in the last message the user sees, and a
  loop tick that follows an answer repeats its first line, since step notes
  and tick statuses bury it (2026-12-28: OGC-1821 was filed within two
  minutes and answered 23 minutes later after walk notes, a loop tick's
  status landed on top, and the user wrote "you havent replied to this";
  2026-12-30: "what waittign with the pending Prs", "like what the issues"
  and "how can we get them merge overnight" got three shard notes and no
  answer). A session resumed after hours away (usage
  limit, crash, restart) opens with the status block (done, in flight,
  next step), then re-checks the state (2026-11-30: both resumed sessions
  got "what are you working on now and what the status ??" within four
  minutes; dbe887ad posted three step notes without answering it).
- **"You told me X": search before answering.** Grep this session's
  transcript and the mission notes for X before saying you never said it;
  open with what you did say and what became of it (2026-11-11, 7a0ff29f:
  "I made no SMTP/email change" to "you told me there was a SMTP/email bug",
  then "You're right, I did, and it turned out to be wrong" one message later).
- **A design the user floats mid-task gets options before code.** When the
  user proposes or questions a data-model choice (a new column, flag, setting
  or marker: "does that make sense ??", "look for a better approach"), the
  next message gives two to four options, each with how it works and its
  cost, plus your recommendation; keep other steps moving, and implement the
  recommendation if no answer comes. Never answer with code already written
  (2026-11-12, 7a0ff29f, #5053 this-laboratory marker: the session started
  building a setting and the user had to say "tell me the options you have
  before implementing").

## 1. Read the ticket — all of it

- Fetch the Jira issue via the Atlassian tools: description, acceptance
  criteria, **every comment** (including corrections/withdrawals in later
  comments — the newest comment wins over earlier claims), linked issues,
  remote links, attachments, FRS/design references.
- If referenced artifacts (QA repos, run reports, design docs) are not
  accessible, say so explicitly in the PR later — do not guess their contents.
- Treat reporter hypotheses as leads, not conclusions. Reproduce before
  fixing: a reported correlation (e.g. "session-scoped") may be an artifact of
  how it was observed. Get the actual stack trace / failing output first.
- If requirements are unclear or conflicting, resolve them yourself: the
  ticket's newest comment wins, then the code's existing conventions, then the
  safest backward-compatible behavior. Write the resolution into the PR's
  "Assumptions" section — do not stop to ask.

## 2. Sync the repository

- `git status --porcelain` first — if the working tree has uncommitted work
  that is not yours, stash or stop; never reset over it.
- Fetch upstream; update local `develop` to `upstream/develop`. PRs here are
  squash-merged, so after a merge just `git reset --hard upstream/develop` and
  force-push the fork — no "lost commits" analysis needed.
- **Everything flows through `develop`**: commit on local `develop` → push to
  the fork's `origin/develop` → PR from fork `develop` to upstream `develop`.
  One open PR at a time keeps that flow unambiguous.
- **`develop` carries another session's PR.** Park the finished commit
  (memory `parked-commit-one-pr-at-a-time`; `claude-work/bin/park-tree.sh
  <repo> wip-<ticket> <msg-file>` tags the working tree's changes without
  the index or the 10-minute commit hook, and `parked-check.sh <repo>
  <tag> [<base>] [<other-ref>]` proves a tag against the tree or another
  tag; the hand-written loops prompted three times on 2026-12-03). Once
  `parked-check.sh` proves the tag, clear the ticket's containers:
  `teardown-light-stack.sh <N>` (container, database, copy); the next
  turn redeploys from the tag (2026-12-22: parked OGC-1802 left
  pr1802-webapp stopped for 46 h; the user: "please always clear the
  containers after testing a PR"). Say it plainly in the first
  wait message: "the fix is ready, but your develop branch is carrying the
  OGC-xxxx PR, so this PR cannot open from it yet". Offer the two ways
  forward: wait, or open this one PR from a temporary branch on your fork.
  The temporary branch is the user's call per PR, never the default
  (2026-11-26, OGC-1681 waited a day behind the OGC-1200 campaign; "sorry
  what do you mean cant open ??", then "can temporaliyl make this thru
  another branch , just for this one ??"). When approved:
  `git clone -q --shared --no-checkout <checkout> claude-work/<ticket>/src`,
  add the `fork` and `upstream` remotes, `checkout -b <ticket>` from the
  parked commit with `branch -u upstream/develop` (the pre-push gate then
  checks only this commit), `ln -s <checkout>/frontend/node_modules` into
  the clone's `frontend/` (the gate's `npx --no-install prettier` blocked
  the first push), `push fork HEAD:refs/heads/<ticket>`, and
  `gh pr create --head mozzy11:<ticket> --draft`. Delete the fork branch
  after the merge.

## 3. Implement

- **The PR delivers the outcome the user named.** When the request states a
  goal (cut CI time, make a screen faster), the merged PR must achieve it; a
  staged rollout (shadow mode, a flag left off, a validation phase) that
  leaves the goal undelivered is not the default. Ship the goal with safety
  nets around it and name the staged alternative under Notes (2026-11-05:
  #4960 first shipped shards in shadow mode beside the one-hour run; the user:
  "i clrealy told you we want to cut down time, and now youre runing both").
- **Replacing a job, pipeline or component: inventory every output of the old
  one first** (artifacts, badges, Pages deploys, required check names,
  downstream triggers, notifications) and keep each one or say plainly before
  pushing that it is dropped (2026-11-05: moving develop to shards dropped the
  per-push coverage badge to nightly; the user: "so you hand considered a
  coverage report ??"). A CI path that only runs on push or schedule is proven
  locally with the job's exact commands before the push; the PR's own CI
  never exercises it (that local run caught `dependency:copy` failing on the
  pom's placeholder `artifactItems`).
- Root cause before code: reproduce the bug locally (live stack if needed) and
  capture the real error/stack trace. Fix causes, not symptoms.
- Minimal, focused diff. No drive-by refactors. No inline explanatory comments
  inside method bodies — rationale goes in the commit message or Javadoc.
- **A new Liquibase file takes a number no open PR uses.** Before naming
  it, list the folder on `upstream/develop`, on local `develop` and in every
  open PR (`gh pr list -R DIGI-UW/OpenELIS-Global-2 --state open --limit 300
  --json number,files --jq '.[] | "\(.number) \(.files[].path)"' | grep
  liquibase/<folder>`), and take the next number above all of them
  (2026-11-28: #5202 took 3.6.x.x `051` fifty minutes after #5203 opened
  with `051` and `052`; a contributor caught it, both reviews missed it).
- Multi-part work → one meaningful commit per logical piece; small fix → one
  clean commit. Reference the Jira key in the commit subject. Commit body:
  a few plain sentences on why, no trailers (see §0 Authorship — no
  `Co-Authored-By` lines).
- **A new Playwright spec seeds every precondition through the app's API**
  (checklist items, enrollments, cycles, reference data) and removes or
  retires what it created, by id, never through a "clear all" or "archive
  all" endpoint that also takes the signed-in user's other records
  (2026-10-28: the OGC-427 spec's archive-all archived the walk's own
  batches mid-walk); data that only the dev DB has is not a
  precondition (2026-10-14: ogc-1488 passed locally and failed in CI, which
  has no acceptance checklist, #4731). **When the change alters user-visible
  text** (a toast, label or message), grep `frontend/playwright` and
  `frontend/cypress` for the old text and update every spec and helper in the
  same commit (2026-10-14: the save-toast change broke three vector demo
  specs in CI, #4731). Do it mechanically before the first push: list every
  literal the diff removes from `frontend/src` (`git show <sha> --
  frontend/src | grep '^-'`) and every value a component now renders
  differently (a boolean shown as Yes/No, a `data-testid` or id built from a
  now-translated label), then grep specs, page objects and fixtures for each
  (2026-12-10, #5481: the reviewer found four stale selectors, CI then found
  two more, `toHaveText("false")` and `all-permissions-All-Lab-Units`, at
  about 90 minutes per round).
- **After moving a constant into a package, re-read every assertion that
  compared the two copies**: once the second side imports the first, the test
  compares an object with itself and checks nothing (2026-11-17, #5105 review:
  `expect(sharedSingletons).toEqual(SHARED_SINGLETONS)` after the federation
  config started importing the list; assert what the consumer receives instead).
- **A change claimed to keep behaviour (a refactor, a language conversion):
  pin the behaviour first.** Write tests against the old code, commit them
  green, invert a few on purpose, then convert; prove the conversion by
  building `main` and the branch and comparing the output files with hashes
  normalised (2026-11-18, OGC-1653: the TypeScript rewrite's bundle matched
  `main` 20/20; the user asked "please i hope you dont introduce a
  regression"). Anything that depends on how packages resolve (SDK types, the
  `file:` link into the core) is checked in a copy laid out like CI (core
  without `node_modules`): locally the core's `node_modules` hid that every
  component prop was `any` on CI. Development-only shell code is a
  build-time choice on `import.meta.env.DEV` written inline; grep the
  production image for its strings.
- **Tests for every changed behavior**, and **inversion-verify each new test**:
  revert the fix, watch the test fail, restore the fix. After inversion
  testing in an isolated copy, delete `target/` or rerun clean — stale
  inverted bytecode has produced false failures before. Check the run really
  executed: a report with the previous run's elapsed time, or a compile
  error, is no inversion; in zsh list several files literally
  (`for f in a.java b.java`), since `$F` does not split (2026-10-21, twice).
  A scripted inversion edit must stop the run when it does not apply: chain
  the edit and the test with `&&`, never `;`. Spotless rewraps the line the
  script searches for, the edit fails, and the test passes on the unchanged
  fix (2026-11-26 and 2026-11-30, OGC-1200).
  Run each new unit test class alone once (`-Dtest=<Class>`): a class that
  passes only after another test started Spring is order-dependent
  (2026-10-21, ShippedLabelsTest). A check that reads a build artifact (a
  bundle's entry file, a JAR listing, generated output) is inverted against
  the real artifact, not only its fixture: remove from the real build the
  thing it must catch and watch it fail (2026-11-17, #5110: the expose check
  passed its fixture while a real entry's first import was a loader helper,
  so a deleted page chunk went unnoticed until the review). **A frontend
  fixture copies a real server response:** read one from the stack (or the
  controller that builds it) before writing the mock, and key nothing on a
  field the server does not fill (2026-11-18, #5131: the mocks carried
  `analysisId`, no workplan controller set it, and the same test on two
  samples shared a key; the reviewer found it with an order entered through
  the UI). **Existing tests get the same inversion
  when the change makes what they consumed lazy or asynchronous** (a message
  bundle, a fetched list): plant wrong data in the fixture they read and
  watch them fail; a suite that stays green with planted data has stopped
  testing (2026-11-16, #5101: the regional-locale suites rendered plain
  English once the bundles loaded on demand; the reviewer found it by
  planting text). **An operation that becomes asynchronous gets an
  overtaking test** (start A, then B; B must win, A applies nothing) and a
  live walk with A's response held back through a `page.route` delay (same
  PR: French picked, then English, before the French chunk landed).
- Project specifics that recur (OpenELIS):
  - `frontend/src/languages/en.json`: edit **in place** (targeted
    replace/insert) — never re-serialize the whole file. New keys in en.json
    only; Transifex owns other locales.
  - Backend suites run in an **isolated copy** built with `git archive <sha>`
    (IDE rebuilds corrupt in-repo `target/`) through
    `claude-work/bin/iso-suite.sh <repo> <sha> <copy> <log> [-Dtest=...]`, never a
    `cd <copy> && mvn` chain (2026-10-15: that chain prompted again). It
    clears the copy itself before and after a run: never `rm -rf` an iso dir
    or the copy dir you pass it by hand (2026-12-18: an `rm -rf iso/be-1766r2
    && sed` chain prompted and deleted the shell's cwd; 2026-12-25: `rm -rf
    <scratchpad>/e10/t; JAVA_HOME=... bash iso-suite.sh ...` did both
    again). An abandoned run's copy, an inversion copy or a spare clone goes
    with `claude-work/bin/rm-copies.sh <abs dir>...`: it stops what still
    runs in the dir, keeps a dir another clone borrows objects from, and
    never prompts (2026-12-31: `kill <pids>; C=<iso>; for d in ...; rm -rf
    $C/$d` prompted). Run the **full** backend suite
    on the exact head before the first push of a PR — order-dependent
    failures are real here. A suite-only failure usually means a sibling
    fixture replaced a table the test reads (system_role, site_information,
    the test catalogue, the delivery channels): make the test create its own
    rows with an `ensure*` helper and reset shared state in its cleanup
    (2026-10-16: three suite-only failures on #4755, memory
    `project-test-fixtures-replace-system-role`). Every role a test grants by
    name gets `ensureSystemRole(...)` first, including grants made through
    `saveUserLabUnitRoles` or `roleService.getRoleByName` (a missing role
    becomes id -1 and a `role_fk` error); when the local full suite is skipped
    for disk, write this in before the first push (2026-10-27: #4844 went red
    in CI on an unguarded Results grant). Launch the suite with the
    Bash tool's `run_in_background` (its exit wakes the session) and go on
    with the next step; never grep its log by hand (2026-10-16: 211 grep
    polls of suite logs in one session while every suite already ran in the
    background). A background run's exit is the only signal, so a hang is
    silent: targeted runs carry `-Dsurefire.timeout=900`, and a run past
    twice its usual time gets `jstack` of its `surefirebooter` JVM at once,
    before the turn ends (2026-12-25: a five-test red run, "still going"
    after 44 minutes, sat 11 hours overnight; the dump showed a
    REQUIRES_NEW read waiting on its `@Transactional` test's locks, memory
    `requires-new-in-test-tx-hangs`). **A review-response or CI-fix push on an open PR
    goes out as soon as the targeted tests, their inversion and the live check
    pass**; start the full suite on that head at the same time and treat it as
    part of the merge gate, not the push gate (2026-10-14: "where is the fix
    pushed ??" and "all checks are green ... can you respond to the review"
    while finished fixes waited on the local suite, #4723, #4728).
  - Formatting: run spotless **cold** in the CI-matching container through
    `claude-work/bin/spotless-docker.sh <apply|check> <repo> [<base> [<head>]]`
    (scopes to changed Java/XML/Markdown; Markdown goes through Prettier, which
    #4748 failed CI on, 2026-10-15; `check <repo> all` for a full check); local
    warm caches hide violations CI will flag. Never hand-build the
    `docker run ... $(git diff ...)` one-liner: it prompted five times on
    2026-10-13 (session ae493b76). For a diff whose only spotless-managed
    file is Markdown the helper itself stays out of the container and runs
    spotless cold on this machine (`rm -rf target/spotless-*` then
    `mvn -q spotless:apply -DspotlessFiles='.*/<name>\.md'` with nvm's node
    on PATH, about a minute, matched CI on #5118): the container's apt-get
    for npm sat 25 minutes on 2026-11-16 (#5101) and 12 minutes on 2026-11-17
    (OGC-1643) before being killed. Never wait on it for Markdown.
    Spotless also formats XML test fixtures (`src/test/resources/testdata/*.xml`):
    include changed fixtures in the `-DspotlessFiles` regex, or the push hook
    blocks the push (2026-10-12). Prettier and ESLint on the changed frontend
    files: `claude-work/bin/fe-lint-changed.sh <repo> <base-ref> [<head>]`
    (absolute paths; a hand-built `cd frontend && FILES=$(git diff ...)`
    with `${=FILES}` raised a permission prompt on 2026-12-04). To tell a
    pre-existing ESLint problem from a new one, `fe-lint-changed.sh
    --compare <repo> <base-ref> [<head>]` lints each file at both refs
    through `--stdin` and marks the rules whose count rose; never write
    `__base_<file>` copies into the checkout (two prompts, 2026-12-07). For any
    Playwright spec or fixture change run `npm --prefix frontend run lint`
    (CI's Static check fails on a single warning, e.g. `.catch(() => {})`;
    2026-10-12, #4685). Run frontend tools through `npm --prefix frontend
    test|run ...`, which runs in the frontend directory; `npm exec` keeps the
    caller's directory and cwd-relative tests then fail.
  - Disk: before a full suite, a WAR build or a docker build, check
    `df -h /System/Volumes/Data`; below 10 GB, delete the isolated copy's
    `target/` and old suite logs first. A full disk stops every tool, even the
    shell (2026-10-12).
  - **Light stack by default, always** (user, 2026-12-28: "we dont spin up
    unwanted containers unless needed"; first asked 2026-12-09). Start the dev
    stack only with `scripts/dev-stack up --setup light` (database, webapp,
    front end, proxy); a bare `dev-stack up` starts the full stack.
    - Reuse a running stack first, but only as a light one. At every live test
      and after every resume, run `docker ps`; when no step in hand needs them,
      stop and remove the stack's FHIR, Bridge and simulator containers by
      name (`docker stop` then `docker rm`; the volumes stay). A full stack
      left running is an extra container (2026-12-28: the shared stack ran
      FHIR for 42 hours through reflex and calculated value work that never
      used it; the user: "always run the light dev stack unless you need the
      fhir server"). Never start a second stack beside one that can serve the
      test.
    - Go full (`--setup full`) only when the change or the walk needs the FHIR
      server, the Analyzer Bridge or the analyzer simulator: electronic orders,
      referrals, EQA exchange, shipments, client registry, analyzers. Say which
      one in the status line, and when that part is done remove those
      containers at once (by name, as above) or run `up --setup light` again.
    - A stack another live session is using stays as it is; message that
    session (`SendMessage`), never the user.
  - Docker memory: when a stack you need does not fit, never wait on another
    session or for a go-ahead. In the same turn, remove stopped containers
    and images that no running stack uses, go light, and if still short raise
    Docker Desktop's `MemoryMiB` (recipe: memory
    `feedback_memory_block_find_a_way`; it restarts Docker, so tell the
    other sessions first). Say the plan in one line, and restore the old
    value at cleanup. (2026-12-09, dedb034c: 63 minutes on a watcher, then
    "sorry youre waititng for what ??" and "find a way to test this and
    move"; the 10 GB setting outlived the session and the host could not open
    Chrome the next day.)
  - Live-test on the `scripts/dev-stack` stack (never build.docker-compose.yml).
    After `mvn clean install`, `docker restart` fails on the stale WAR mount:
    recreate only the webapp, then restart the proxy, with
    `claude-work/bin/devstack-compose.py <repo> up -d --no-deps
    --force-recreate oe.openelis.org` (dev-stack's own project, files and
    env; plain compose fails on DEV_STACK_PROJECT, and `dev-stack env`
    fails once the bridge or simulator is stopped, 2026-10-15). A
    `dev-stack up` rebuild changes the published port, so every probe script
    reads BASE_URL from `scripts/dev-stack env` at run time (2026-10-16: five
    ports in one session). A screen edited in a directory created after the
    Vite container started never hot-reloads: `docker restart` the frontend
    container (memory `project-vite-watcher-misses-new-directories`). Wait for the
    recreated webapp with the Monitor tool on `docker inspect --format
    '{{.State.Health.Status}}' <container>` until it prints `healthy`; a
    `sleep N; until ...` chain is blocked by the Bash hook (2026-10-15:
    twenty blocked retries in one session). Bound every Docker Desktop
    restart wait (daemon back, containers up) to about 5 minutes; on expiry
    run the hang recipe in memory `project-docker-vm-readonly-kills-postgres`
    and report it, never wait silently (2026-10-16: 4 h idle on a hung
    restart until the user asked). Verify the deployed build by reading
    `WEB-INF/classes/build.properties`, not by trusting the restart. Probe
    APIs with the session cookie + `X-CSRF-Token` from the `/session` endpoint;
    use documented test credentials from `.env` — never hardcode credentials
    in scripts you commit.
  - Leave live-test data as you found it; clean up probe rows. Everything a
    walk created on the shared DB (orders, patients, providers, sites, NCEs)
    goes at cleanup through `claude-work/bin/purge-rows.sql` (backup, dry
    run, commit), without asking (2026-10-23: user repeated the request after
    the cleanup asked about the orders). Configuration a walk created
    (calculations, reflex rules, seeded ranges) is removed or deactivated in
    the same cleanup: an "OGC1544 calc walk" calculation left active on the
    shared DB blanked Creatinine on every later Serum order (2026-10-26).

## 3b. Live-test gate (mandatory, before any push, in every pipeline)

The user has said this repeatedly and it is the step most often skipped:
**after the backend and frontend tests are written and green, live-test the
change on the dev stack through the real UI and the real API, carefully,
function by function, until every function the change touches has been
shown to perform as expected.** No push, no draft PR, no "ready" before
this section has produced evidence. It applies equally when this skill is
run directly and when `resolve-by-criteria` drives it, and it applies with
more depth, not less, when the diff is large.

**It covers the whole blast radius of the change, not the part you set out
to fix** (user instruction, 2026-09-23, after a change to a dashboard's SQL
and to a range comparison was pushed having exercised neither the dashboard
nor the critical tier). Before pushing, list every screen, report,
dashboard, export, scheduled job and endpoint that reads or writes what you
touched — find them by grepping the callers, not by recalling what you had
in mind — and drive every one through the Playwright MCP. Three corollaries,
each of which has bitten:
- **No exemption for size or layer.** A one-line fix, a SQL expression, a
  Hibernate mapping, a formatter change: all of it goes through the gate.
- **Verifying a layer in isolation proves that layer only.** A SQL
  expression checked in `psql`, a helper with a unit test, a green suite:
  none is evidence that the screen using it works, and none substitutes for
  driving that screen. If you changed a query a dashboard runs, you open the
  dashboard.
- **Missing fixture data is not a reason to skip a surface.** Create the
  order, the site, the threshold, the critical range through the UI or the
  API, then exercise the screen. If a surface is genuinely impossible to
  reach, say so **in the message that accompanies the push**, naming it as
  unverified — never leave it to be discovered when the user asks.
- **Make every check discriminating** (confirmed by the user on #4380,
  2026-09-23: "you should always do this"). An input whose expected outcome
  could also arise without the code under test proves nothing (`6.5×10¹` and
  plain `65` both gave 66; a fresh order with `8.5×10¹` → `86.0` was the
  proof). For every rule, threshold or branch drive **one value that must
  trigger it and one that must not**. A claim about an engine or a save
  stands only when **the UI row, the database row and the audit row agree**
  (the `notifications` table logs each reflex, calculation and alert firing).
  Use fresh records on distinct parents when a table is keyed per patient or
  per order. When the live run contradicts an earlier claim of yours, the
  claim was wrong: correct it in the same thread.
- **A new refusal is walked from the screen and through its exits.** For a
  hold or gate that makes an existing endpoint answer 409 or 403, trigger it
  from the UI and read the message shown, since the client already branches
  on that status; then take each exit other screens offer (Send for retest,
  Reject, Ignore) and save the record again (2026-11-16, #5097: the API probe
  saw the right 409, the worklist showed "updated by another user", and a
  retested held result could never be saved).
- **A new or widened endpoint is called as the wrong caller.** Guard it with
  the screen's role (never `isAuthenticated()` alone for a write), refuse
  ids that do not exist or are not the caller's, and prove both with a
  security slice test plus an inversion and live as a user without the role.
  A client loop that saves rows one after another reads each row's drafts
  when its save is sent, not when the loop started: edit a queued row's
  value and note while an earlier save is held and read the request bodies
  (2026-12-18, #5594: an outside reviewer found both after the independent
  review approved; `sign-results` signed any analysis id for any certified
  user, and a queued row went out with its old note).
- **A change to which stored value wins drives every writer and every
  reset.** When the diff changes precedence (an origin flag, a fallback
  chain, a cache), grep every writer of that storage and save through each
  editor, reload every reader, and walk each reset or restore after an
  override on the weakest data: a value with no upstream translation, and a
  regional locale (for example `fr-HT`) added through Language Management.
  (2026-10-21, #4800: two review rounds found editor renames dropped, a
  regional locale locking Translation Management, and Reset storing English,
  all on paths the walk skipped.)
- **A constrained control swapped for free text keeps its constraints.**
  When a native date, time or datetime input or a select becomes a text
  field, list what the old control could not produce (`25:99`, `1430`) and
  refuse each in the field, at the Save gate and on the server; prove the
  server side by replaying the page's captured save with one value changed
  (`claude-work/bin/sxml-probe.sh`), since a UI gate hides a server that
  never checks (2026-11-18, #5127: round one found `1430` dropping the
  received date; the replay showed the sample-time validator never ran for
  environmental orders).
- **A change to how a step loads its record from the address is walked
  through history**: refresh, deep link, Back after the dashboard was
  reloaded, and Back after New Order, each landing on the addressed record
  (2026-11-18, #5127: refresh worked, reload-then-Back left an empty page).
- **A changed shared component is submitted from every host that renders
  it** (grep its imports). (2026-10-21: InlineNceForm answered 400 from five
  order steps; only the Report NCE page had been walked.)
- **A status read from another module uses that module's own definition**
  (the finder its screens use, e.g. `findUnresolved` = `UNRESOLVED`), and the
  walk drives every state that module's screens can set (acknowledge,
  resolve, retire) and re-reads the new status. (2026-10-28, #4858: the batch
  QC check counted ACKNOWLEDGED violations as open; the dashboard only
  offers Acknowledge, so a recovered lot stayed held. Found by the reviewer.)
- **A module frontend change is installed with the plugin's own npm before
  the stack build**: `<module>/target/node/npm ci` in `<module>/frontend`, not
  the host npm, which may carry user-level config (2026-11-17, #5105: the
  host install passed on a user `legacy-peer-deps`, Maven's `npm ci` refused
  TypeScript 6 on react-intl's peer range and the light `up --build` died).
- **A module-system change is walked with a real module loaded, on both
  stacks** (`scripts/dev-stack up --module <checkout>` for the pages from
  Vite, and the JAR under `volume/modules` or openelis-docker's
  `configs/modules` for the JAR-served pages), through the module's whole
  inventory from its manifest: every menu entry, every route, each extension
  slot in the core page that hosts it, list filters and pager, create, edit,
  every status transition, cancel and delete, the module in a second locale
  (no raw message ids, and no English leaking from server-side labels: enum
  display names through an options endpoint or a `*Label` field stayed
  English in the French walk of 2026-11-17, OGC-1646, and were fixed in the
  PR with one message per value and the API label as the fallback), role
  gating with a user outside the module's
  `defaultRoles` (menu, slot, REST 403, the direct route), and a module
  upgrade (a JAR with a new digest swapped in, the webapp restarted, the
  browser fetching the new entry instead of a stale 304). Seed the deployment
  stack's data through the UI (a referring site, a patient, an order) when it
  is empty; a list page alone is not a module walk. (2026-11-17, #5103: the
  user asked twice, "ensure all is well tested on the module itself" and
  "carefully test everything live with the module", after a walk that had
  covered create/start/complete on one stack and the list page on the other.)
- **An installer, compose or install-script change is accepted on both
  paths of the published artifact**: a fresh install, and an upgrade of a
  site on the previous release that already holds data entered through its
  UI (a patient, an order), after which that data is used on the new version
  (result, validation, report, the integration pages) and any mode switch is
  driven both ways. (2026-10-29, OGC-1546: `upgrade.sh` changed in three PRs
  while only the fresh install was tested, and the ticket's reconciliation
  note had asked for "fresh-install plus existing-site upgrade acceptance";
  the upgrade run came last, from an old site built with
  `git archive <old tag> docker-compose.yml .env configs`.)
- **A deployment stays lean**: never an extra container or service for a
  one-off chore (folder ownership, a copy, a chmod); the install scripts do
  it, or the README gives the one command. (2026-10-29: "we cant run two
  containers just because of a directory", "this is a deployment setup, we
  dont need unnecessary stuff".)
- **Operator instructions are one switch plus the usual command**: ship the
  switch itself (a commented line in `.env`) in the repository and the
  package, so the implementer edits one line and runs `docker compose up
  -d`; never a multi-flag command or a list of steps. (2026-10-29: "instead
  of telling the implementer to run many commands ... it should be there
  already commented".)

0. **Order save path changes need a re-save walk.** When the diff touches
   order save validation or a save side effect (notes, EQA rows, overrides),
   re-save one order at every later step (Prepare Samples, Label, Sample
   Check) for each specimen state it can reach: accepted, rejected in Sample
   Check, resampled, pool-rejected (2026-10-14: a duplicate `sample_eqa` on
   the Collect re-save was found in the walk, but duplicate rejection notes
   and an unsavable resampled order were found only by the reviewer, #4731).
1. **Deploy the exact code you will push.** `mvn clean install -DskipTests
   -Dmaven.test.skip=true`, recreate only the webapp on the light stack
   (`devstack-compose.py`, §3 environment notes), restart the proxy, then read
   `WEB-INF/classes/build.properties` (and `unzip -l target/*.war | grep
   <Class>` for anything you removed) to prove the served build is yours.
2. **UI, via the Playwright MCP: every changed surface and every changed
   function, step by step, carefully** (user-scope server `playwright`;
   tools `browser_navigate`, `browser_snapshot`, `browser_click`,
   `browser_type`, `browser_select_option`, `browser_take_screenshot`,
   `browser_console_messages`, `browser_network_requests`). They are
   deferred: load them all with one `ToolSearch select:` before the first
   browser call and again after every compaction. Elements go in `target`
   (a bare ref or a selector), `browser_find` takes `text` or `regex`
   (2026-12-20/21: calls sent without the schema failed "expected string,
   received undefined → at target" in a4efc26c and in the two reviews that
   skipped the ToolSearch; the three reviews that ran it first had none). **One browser
   call per tool block**: a PreToolUse hook denies the second one (review-pr
   §0); a known sequence goes in one `browser_run_code_unsafe` that logs the
   state after each step (2026-12-19..21: 26 denials in a4efc26c).

   **Build two inventories from the diff before clicking anything.**
   - *Surface inventory.* `git diff upstream/develop...HEAD --stat --
     frontend/src`, then list every screen, menu entry, table column,
     filter, form field, **modal, dialog and drawer**, notification, empty
     state and error state the change touches, plus every other screen
     that reads the same data.
   - *Function inventory.* Read the full diff, frontend **and** backend,
     and list every function the change adds or alters, in user terms
     ("save a provider with a title", "reject a duplicate title", "filter
     the list by X", "export the CSV"). For each row write down, before
     testing it: the user action that exercises it, the expected result on
     screen, the request it should send, and the persisted state it should
     leave. One function is one row; a form with six controls is at least
     six rows.
   Write both lists into the mission notes as checklists. Nothing is ticked
   off until it has been exercised in the browser and the observed result
   matched the expected one you wrote down.

   Then walk it, one action at a time: `browser_snapshot`, one
   `browser_click` / `browser_type` / `browser_select_option`,
   `browser_snapshot` again, compare with the expected result, then the
   next action. Never chain several actions and check only the end state;
   a silent failure in the middle is invisible from the end. Log in with
   the `.env` test credentials, follow the ticket's reproduction steps end
   to end, plus the step before and after the change, in every lane the
   change reaches, and **exercise every row of both inventories
   individually**. Reading the component and reasoning that it must work is
   not testing it.

   Per function, non-negotiable:
   - **Happy path and negative paths.** The valid input, then the invalid
     input, the required field left empty, the duplicate, the cancel
     button, the boundary value. Every validation message the diff adds
     must be seen on screen once, and every error the server can return
     must be made to happen once.
   - **Open every modal and dialog, in both of its states**: created fresh
     (fields must start empty or at their default) and opened on an existing
     record (fields must be pre-filled from that record). These two states
     are where the defects hide. An add form that leaks stale state and an
     edit form that silently blanks a value both pass every unit test and
     both destroy user data in production.
   - **Round-trip every field the change touches**: set it, save, leave the
     screen, come back, confirm the value survived. A save that returns 200
     and drops the field is the most common defect in this codebase.
   - **Force each conditional branch to actually render**, every warning,
     notification, empty state and error path, instead of assuming it
     would. A missing import throws only when the branch renders.
   - **Both sides of every gate.** If the change sits behind a role, a
     permission or a config flag, test it with the flag on and off, and as
     a user who has the role and one who does not.
   - Read `browser_console_messages` and `browser_network_requests` after
     each step: a 4xx/5xx or a React error there is a defect even when the
     screen looks right.

   **Every row of the function inventory is tested individually, whatever
   the size of the diff**, and the regression matrix below is walked on
   top of it. Spot-checking is the same as not testing. A long inventory
   takes as long as it takes; this pipeline is allowed to be slow and not
   allowed to be sloppy.

   **Never await a save's response, or read its body, inside
   `browser_run_code_unsafe` on the main page either**: click Save with
   `browser_click`, read the toast through a recorder armed before the click
   and the stored row in the next call (2026-11-09: a Site Information save
   awaited in one script hung the MCP for the full 30 minutes; memory
   `project_playwright_second_context_hang`). A `{ timeout }` on the
   `waitForResponse` does not bound it (2026-12-25: three alert-rule modal
   saves with 20 to 30 s timeouts each hung the full 600 s). Inside that tool `URL`,
   `require` and `setTimeout` are undefined: hold a route with
   `await page.waitForTimeout(n)` (2026-12-18, OGC-1766: a `setTimeout` in a
   `page.route` handler threw; review-pr already carries this rule). Since
   2026-12-31 the one-browser-call hook denies such code outside
   `page.evaluate` (52 calls in a4efc26c since 12-06: 38 threw, 14 failed
   silently in a route handler or a response predicate). **Changed text goes under a new
   en.json key**: the regional bundles (`en_US`, `en_GB`) overlay changed keys
   until Transifex syncs, so the walk shows the old text (same day, the
   Validation part-validated toast; memory `project_i18n_regional_override`).

   **Each row is clicked by hand through the Playwright MCP; a spec run
   never replaces one** (user instruction, 2026-10-15, after a review left
   five rows to the feature's own CLI specs). Playwright specs, including
   the ones you add, are extra evidence on top of the hand walk. A row
   counts as exercised only once you drove it yourself in the MCP browser
   and checked the screen, the request and the stored row; the same holds
   for every regression matrix cell.

   **Regression matrix: every case scenario the changed files reach
   (mandatory before any push, user instruction 2026-09-26).** The function
   inventory proves the new behavior works; this matrix proves the old
   behavior still does. Build it from the changed files, not from memory:
   - *Per changed file, list its consumers.* Frontend component or util:
     grep its imports up to the routes/menu entries that render it. Java
     service, DAO, valueholder, mapping or SQL: grep the callers up to the
     controllers, then the screens, reports, exports, dashboards and
     scheduled jobs behind them. Shared code (a formatter, a validator, a
     common component, a base DAO) fans out widely; every consumer goes on
     the list. Delegate the grep sweep to an Explore subagent on a wide
     fan-out and keep only the consumer list.
   - *Per consumer, list its workflows*, including the ones the ticket never
     mentions: the list, search, add, edit, delete, print, export and
     navigation on that screen, and the upstream and downstream steps
     (order entry -> results -> validation -> report for a lab flow).
   - *Per workflow, list its case scenarios*: happy path; each negative
     path (invalid, empty, duplicate, cancel, boundary); each lane or
     variant (sample type, test type, result type numeric/dictionary/text,
     patient with and without optional data, single and multiple rows);
     each data state (no records, existing records created before the
     change, legacy or null values in the touched columns); each role and
     config gate on and off; and each locale-sensitive or date-sensitive
     input when the change touches formatting. On a tabbed or multi-step
     form (order entry: Enter Order, Collect, Label & Store, Prepare
     Samples), go forward, back to the first tab and forward again in every
     lane, and check that what was entered is still there (2026-12-09, the
     user found that going back to Enter Order dropped the chosen tests and
     panels; no walk had gone backwards).
   - *Lab data shapes, whenever results, validation or a report are
     touched* (2026-10-15, OGC-932: the user asked twice; this walk found a
     unit breaking mid-word, "<LOD" printing blank and an aliquot crashing
     the report): a multi-component test (one component hidden from the
     report, one left empty), a multi-sample order and an aliquot whose
     primary has no test of its own, an order with no results, partial and
     completed orders, and results below/above normal, critical low/high
     (with the acknowledgement), outside the valid range, and text results
     containing "<". Walk each through entry, validation and the printout.
     A change that adds a partial state (one part validated while its test
     is not) walks every surface that reads the whole record's status in
     that mixed state: the Results status column and chips, the save
     response's sibling rows, Validation, the printout (2026-10-19, #4757:
     per-part validation shipped, and the user found Results showing every
     part "Accepted by technician" and the report only "Awaiting validation").
   - *Dates, whenever a date is parsed, formatted or defaulted*: walk it on
     a month-first and a day-first site (flip DEFAULT_DATE_LOCALE in Site
     Information), and test the component with the settings arriving after
     the first render (2026-10-15: a picker kept the month-first format it
     was created with; only CI's day-first run caught it).
   - *Timers, whenever a screen polls or refreshes on a timer* (the 10 s
     session check, a dashboard refresh): one step waits through a tick
     between focusing a field and typing, and the spec drives the tick with
     `page.clock`. Suites type at once and never see it (2026-12-04, #5413:
     the walk's own pace showed the login page moving focus back to
     Username on every session check, so a password typed after a pause
     went into Username in plain text; on develop for months, green suites).
   - *Baseline where the outcome is not obvious.* When the expected
     behavior of an existing scenario is uncertain, drive it on
     `upstream/develop` first (the reproduce round is the natural time) and
     record what it did; after the fix the same scenario must behave the
     same unless the ticket says it should change. A difference the ticket
     did not ask for is a regression until proven otherwise.
   - *Walk every cell* through the Playwright MCP exactly like the function
     inventory: snapshot, one action, snapshot, compare, console and
     network panes clean. Then run the existing Playwright specs that cover
     those screens (`npm run pw:test*` filtered to them) against the same
     stack. Find them by grepping `frontend/playwright/tests` for each
     changed route, test id and REST path, not only the spec you wrote
     (2026-10-14: OGC-1466 ran its own spec only; ogc-1194 on the same
     import screen failed in review because a preview stopped recording
     names).
     A change that tightens a save gate also means reading each of those
     specs' steps before Save: a spec that skips the new requirement fails
     in CI even when the local DB cannot reach that Save (#5092, 2026-11-15:
     ogc-372 saved a vector order without a test).
     A shared component that changes behaviour on many screens (a wrapper
     replacing a library component) also means grepping every moved screen's
     specs for the old behaviour, such as `toHaveValue("")` after an invalid
     fill (#5095, 2026-11-16: unified-results-filters-referral went red in CI).
   For an access or scope change (lab units, roles, ownership), the matrix
   lists every endpoint that lists, counts, opens or writes the entity, found
   by an Explore sweep of the routes and controllers, not only the screens
   the request names; check each one as at least two scoped users plus admin
   (2026-10-18: PR #4757 scoped the order screens only; the user asked about
   vector and environmental dashboards and the sweep found nine more
   unscoped lists).
   Write the matrix into the mission notes as a checklist (consumer ->
   workflow -> scenario -> expected -> observed). The push is blocked until
   every cell is ticked or explicitly named as unreachable with the reason.
   Any regression found is fixed in the same PR with a test that fails
   without the fix (§0 "Fix every bug you find"), then the matrix is walked
   again on the new build.

   Keep a screenshot of each surface in its fixed state (and, in the
   reproduce round, of the defect on develop): a UI change takes them into
   the PR's Screenshots section (§4). Record in the
   mission notes, per row, what was done and the expected and observed
   result. If something on either inventory was never exercised, it was not
   tested: say so plainly in the PR instead of implying coverage that does
   not exist.
3. **API, function by function.** Session + `csrf` from
   `GET /api/OpenELIS-Global/session`, then one call per function-inventory
   row that lives server-side, with the cookie + `X-CSRF-Token`: the valid
   request, and the invalid input each validation must reject. Assert the
   status, the body, and the persisted row read back (a GET or `psql` in
   the database container). A 200 is not proof; the stored row is. For a
   new config property assert the key the server publishes on
   `/rest/configuration-properties`; for a Liquibase changeset assert the
   `databasechangelog` row and the object it creates.
4. **Permanent e2e spec.** Encode the same walk as a Playwright spec under
   `frontend/playwright/tests/` in the right project bucket, run it with the
   `npm run pw:test*` script (never raw `npx playwright test`), and follow
   `.specify/guides/playwright-best-practices.md` (no `force: true` on
   Carbon inputs, no `response.ok()` as the assertion). Locators use exact
   names (`getByLabel("Port", { exact: true })`, `getByRole("heading", ...)`),
   scoped to the mounted panel, with `.last()` for a stacked dialog's Close;
   a label substring or a hidden tab's toast fails strict mode (2026-10-16:
   five locator retries on the ogc-439 spec). `filter({ hasText: "..." })`
   and `locator(sel, { hasText })` match a case-insensitive substring of
   the whole row, so a random fixture suffix or a longer label matches too:
   pick a row by its own cell (`getByRole("cell", { name, exact: true })`
   or `hasText: /^A2\.1$/`) (2026-12-04, #5413: "Result <id>" also matched
   the "QC result <id>" row, and the pathology spec's `hasText: "A2"`
   matched a stain named "E2E stain mx9ia2nvu5", a CI flake whenever the
   random suffix held "a1" or "a2"). The spec is a
   regression guard for the next change; it does not replace the manual
   Playwright MCP walk above for this one.
   On the dev stack, run specs through `scripts/dev-stack playwright
   --project=<project> <specs> --reporter=line` with
   `DB_CONTAINER=<compose project>-db.openelis.org-1` in the environment: the
   participant setup seeds through `docker exec` on `openelisglobal-database`
   and the whole project fails in setup otherwise (2026-11-17, #5109: two
   runs lost before the override was found). A case that `test.skip`s on the
   default stack (a JAR-served module page while `--module` serves it from
   Vite, a feature flag off) is run once in the configuration where it does
   run before the push (`up` without `--module` with the JAR in
   `volume/modules`, the flag on); a spec that reads `performance` resource
   timings raises the 250-entry buffer first with
   `page.addInitScript(() => performance.setResourceTimingBufferSize(5000))`
   (2026-11-17: the review found the 1637 warm-reload case had never run on
   a Vite stack and failed there).
5. **Record the evidence** in the mission notes: the two inventories and
   the regression matrix with expected vs observed per row and both tallies
   (functions inventoried / exercised / passed; regression scenarios
   listed / walked / passed), URLs walked, request/response pairs, the row read
   back, the screenshot path. Paste a one-line summary of it in the PR's
   "How it was tested" and cite it in the Jira comment.

If a live check contradicts a passing unit test, the unit test is wrong: a
mock agreed with you. Fix the code, then fix the test.

## 4. Draft pull request

> Note: this supersedes the earlier flow of opening PRs directly as
> ready-for-review — create as **draft** first, flip later (newest
> instruction wins).

- Push `develop` to the fork; open a **draft** PR targeting upstream
  `develop`.
- Title: conventional-commit style with the Jira key.
- **One PR per child item.** When the ticket or brief lists child issues, each
  PR maps to exactly one of them and carries that child's key; a PR that maps
  to no listed child is not opened (or merged) without naming why in the
  status update (2026-11-03, OGC-1577: "please make sure you work on a single
  PR per child issue" and "was the pr you merged part of the child items ??").
- Description: **short and readable by the actual user in under a minute** —
  aim for 10–15 lines, four small sections, plain sentences, no tables of
  test counts, no pasted logs, no scratch details or transient ids:

  ```
  Fixes OGC-NNNN.

  **What changed**
  - 2–4 bullets, one line each, in user terms (what a lab user or admin sees).

  **Why**
  - 1–2 lines: the problem or root cause, in plain words.

  **How it was tested**
  - 1–3 lines: unit/integration suites green, live check on dev compose
    (name the functions walked in the browser and via the API, and
    anything on the inventory that was not exercised), CI green — link the
    run rather than quoting it.

  **Screenshots**
  - Only for a visible change (rule below): one label line (screen and what it shows), then the image.

  **Notes**
  - Only if needed: assumptions the reviewer may overrule, follow-ups,
    anything not verified and why. Omit the section when there is nothing.
  ```

- **Screenshots when the change is visible** (user instruction 2026-12-24:
  "attach screen shots to PRs where necessary in case of ui change or new
  screen", then "add the necessary screenshots to help reviewers"). A diff
  that changes what a screen shows gets a Screenshots section before Notes:
  a component, style or on-screen string under `frontend/src`; a new screen,
  modal, tab or state; or a backend change that adds a visible row, status
  or message. Skip it for backend changes nobody sees, tests, docs and CI.
  - What to capture: a changed view before (develop, from the reproduce
    round) and after; a new screen, modal or state once each; a new message
    or validation at the moment it shows (wait for its text, then capture:
    toasts vanish in seconds). Two to six images, each under a visible bold
    label `<Screen>: <what it shows>`, with the screen's name in the app
    (user, 2026-12-28): "Login page: error after a wrong password", "Add
    Order, before: no warning when the sample type is missing".
  - How: 1440x900 viewport, cropped to what changed (an element screenshot,
    or a `clip` that leaves out the side nav). Playwright MCP and run_code
    paths go under `<repo>/.playwright-mcp/<ticket>/`; move the files to
    `claude-work/run/<ticket>-shots/`, name them
    `<n>-<before|after>-<what it shows>.png`, and run
    `claude-work/bin/pr-shot.sh <TICKET> "<file>=<Screen>: <what it shows>" ...`. It uploads them to the
    public repo mozzy11/oe-pr-screenshots (no workflows; a release on the
    fork would run its CI) and prints each label and image to paste.
    Check one URL answers 200 image/png before the body goes up.
  - Only dev-stack test data: no real patient data, credentials or tokens
    in view. Delete walk rows that an earlier build wrote and the final code
    cannot write, so a shot never shows them (2026-12-24, OGC-1506: a
    per-test Skipped row from build 3 sat beside the ready notice).
  - A review round that changes the screen re-captures it under the same
    file name (pr-shot.sh replaces the file, the PR's link stays).

- **A new rule that CI enforces on everyone** (an architecture test, a lint
  rule, a required check) is named in Notes and in the status message before
  the merge, with what it will fail and whether the user asked for it
  (2026-11-05, #4954: an ArchUnit baseline reached develop unnoticed; "but do
  we need tat feature ??", "sorry where was it in the plan ??").

- A line naming the paths a shared method serves, or what a test covers,
  is checked against `git grep <method>` up to each path's entry point
  before it goes in: list only the paths whose call chain reaches the
  method, and only the cases the test drives (2026-12-21, #5645 r3: the
  body said the user-choice reflex path shares the resolver and the IT
  covers it; user-choice never calls it and the IT has no such case).
- No footer, no signature, no "Generated with …" line (§0 Authorship).
- Squash-merge commit body (when merging is instructed): the same four
  sections compressed to 3–6 sentences, again without trailers.

## 5. Monitor CI to green

- A docs-only PR (Markdown, specs, plans; no app code) does not wait for
  CI: mark it ready and squash-merge with `--admin` in the same step
  (2026-10-28, #4867: "please be serious, you cant wait for ci for a doc pr").
- Watch with `claude-work/ci-watch.py <n> <repo> 60 --fail-fast` in the Bash
  tool's `run_in_background` (it exits at the first failing check, so the
  session wakes then), or a Monitor on its log; never `gh pr checks --watch`,
  which exits only once the slowest check (E2E) settled, and never detach
  with `&` or `( ... &)`, which never notifies. Do the same for the reviewer:
  a Monitor that waits for its process to exit. Report a red check or a
  posted review the moment it lands, before the user sees it (2026-10-14/15:
  "also fix e2e failure" and "the PR ci failed and the reviewer posted";
  2026-11-12, 7a0ff29f, #5053: Backend shard 2 failed while a `--watch` waited
  on E2E, the session had just said "nothing has failed so far" and the
  user wrote "looks like becakend failed" first).
- **A green verdict needs the whole check set.** Checks register over several
  minutes after a push, so "nothing pending" at the first reading only means
  the early checks are in. The watcher reports green only when the count
  matches the last green PR on that branch (or every required check by name)
  and none is pending (2026-11-04, #4927: a watcher said ALL_GREEN before
  Build + Test and E2E had registered).
- **`ci-watch.py` ALL_SETTLED does not cover E2E.** The PR's `E2E / Tests`
  is a `workflow_run` that `gh pr checks` does not list; keep a second
  watch on it (found as review-pr §3 describes) and never say "settled" or
  "merging" before it passed. If it has no runner 15 minutes after the
  shared build, check the repo's queued and running jobs (Free plan: 20 at
  once) and cancel develop runs whose commit a newer develop push replaced,
  then tell the user what was queued (2026-11-13, 04fd3047, #5025: the
  watcher said 24 passed, E2E sat queued behind 16 merges' develop runs and
  the user found it: "ci cant take over two hours"). Durations given to the
  user come from the run's measured job times, never a guess (same session:
  "CI takes about 1.5 to 2 hours" was wrong, the backend shards took 20 min).
- **Watch a workflow run by `--workflow <file>`, not by name inside
  `gh run list --limit N`.** One push to a branch starts a dozen runs, so a
  small limit drops the one you filter for and the watch expires silently
  (2026-11-04: the `:modula` image publish completed while its watcher saw
  nothing for 30 min).
- On failure, read the failing job's log (`gh run view --log-failed`) before
  changing anything. Known recurring causes in this repo:
  - Spotless cold-run skew (fix: cold spotless locally, commit).
  - The E2E shared build pins the version the plugins submodule expects —
    version bumps must keep every component pinned.
  - `E2E / Tests` reads artifacts from its triggering `03 - E2E` run: rerun
    the **build** workflow, not the chained test workflow; a push to develop
    cancels in-flight develop runs (`cancel-in-progress`).
  - Transient Maven Central fetch failures → rerun, don't "fix".
  - Every shard failing at the Playwright install ("does not support
    chromium-headless-shell on ubuntuNN") → the runner image moved; the fix
    is a workflow change in its own PR, merged to develop first, because
    `E2E / Tests` is a `workflow_run` that reads develop's file; then update
    the feature branch (2026-10-19, #4764).
  - A red job that looks like runner infrastructure: before a rerun,
    compare that job on other PRs' recent runs and check the tool's
    releases, backports on the previous major included; a rerun of a
    deterministic break only spends hours of queue (dbe887ad and f7fd60a6
    both reran the Cypress crash first, 2026-11-30).
  - Infrastructure means the runner failed outside the app (a download, a
    registry 429, a Docker pull). A Playwright failure inside the app's own
    flow (auth.setup bounced back to `/login`, "Failed to fetch" against
    localhost, a timeout waiting for a page) is a product failure until its
    trace says otherwise, even when the other shards passed: before any
    rerun run `claude-work/bin/pw-trace.py <run-id> <project>-traces-<shard>
    --test <spec or auth.setup>`, which prints the failed steps, console
    errors and every request with its timing, the session cookie sent and
    any Set-Cookie (2026-12-04, #5413: shard 3's auth.setup was rerun as a
    flake and failed again an hour later; the trace showed `/LoginPage`
    answering 20 ms after `ValidateLogin` with a fresh session cookie, a
    sign-in race fixed in the PR; #5392's two auth.setup reruns on 12-03
    were the same shape).
  - The same job red on every PR (a runner image or browser update):
    before building a fix, look for one in flight in the user's open PRs
    (`gh pr list --author @me`, then their diffs) and other sessions' run
    logs. Decide "release X lacks the fix" only from a full search (grep the
    whole compare or changelog), never a `head`-truncated list. `E2E / Tests`
    takes its workflow YAML from develop but checks out the PR head and runs
    `npm ci` on its lockfile, so a dependency bump works from the PR that
    carries it. (2026-11-30: Chrome 158 broke Cypress 15.21.1; dbe887ad
    bumped to 15.21.2 in #5203 at 16:36Z, while f7fd60a6 read 20 of 26
    compare commits, called the fix 16.3-only, built a Chrome pin and asked
    the user for a branch.)
  - A test red on develop and every PR from someone else's merge: carry
    the fix in this PR only when no PR for it is open (`gh pr list --state
    open --search <TestClass>`), keep it a separate commit, and before each
    later push run `git -C <clone> log upstream/develop -- <test file>`;
    once develop has its own fix, drop yours at the rebase. A CONFLICTING
    PR runs only its `pull_request_target` checks, so three green checks
    are not a green PR; `ci-watch.py` exits 2 on it (2026-12-02, #5268: the
    PatientResultsPdfTest fix conflicted with #5299 four hours later and
    cost one CI and E2E cycle).
- Distinguish *caused by this change* from pre-existing/transient; fix the
  former, document the latter. Never mark ready while a relevant check fails.

## 6. Ready for review

- Final pass: effective diff is only the intended files
  (`git diff upstream/develop...HEAD --stat`), tests green, description
  current with what actually shipped.
- `gh pr ready <n>`. Ready is a gate, not the finish: §7 must still run.
- **Do not merge.** Merging (and any branch-protection override) happens only
  on explicit instruction, or under `resolve-by-criteria`, whose §3e merge
  gate also holds the blocker survey and the `enforce_admins` override
  recipe; run directly, this skill never merges on its own. A merge cancels
  in-flight develop CI (`cancel-in-progress`); don't chase the superseded
  run's failure as if it were real.
- **A batch of tickets handed over with one go-ahead is a merge instruction
  for every PR in it.** When the user says "fix all these issues" over a list
  of child tickets, each PR is squash-merged (`--admin`) the moment CI is
  green, the review is addressed and its threads are resolved, with no
  foreign review pending; then Jira, reset, next ticket. Never park a green,
  reviewed PR behind "say merge" in such a campaign (2026-11-17, #5101 sat
  ready for two hours; the user: "i told you to merge all Prs from the child
  items"). A single PR the user asked to see first still waits.
- Never dismiss or override another reviewer's CHANGES_REQUESTED without
  explicit instruction.

## 7. Independent review round (mandatory — at least one, before Jira)

Green CI is not the finish line. Every ticket takes **at least one review from
a session that has never seen this work**, so the approach and any regression
are judged on the diff alone and not on the reasoning that produced it. The
pipeline is incomplete until that round has happened and its findings are
resolved.

**Spawn the reviewer as a genuinely separate session, not a subagent of this
one.** Run it headless from the repo root as a background task, passing it
nothing but the trigger and the PR URL:

```bash
CLAUDE_BIN=$(ls -t ~/.vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude 2>/dev/null | head -1)
nohup "${CLAUDE_BIN:-/opt/homebrew/bin/claude}" -p "Use your review-pr skill: review PR <pr-url>." \
  --model opus --permission-mode bypassPermissions \
  > "<scratchpad>/review-<pr>.log" 2>&1 &
```

- **Prompt form.** Name the skill as above; a bare "review PR <url>" or the
  slash form does not load review-pr in print mode (2026-09-14). Keep `nohup`.
- **One Bash call, nothing chained.** Send the block above as its own Bash
  call (`run_in_background`) from the session's repo-root cwd; never chain it
  with a `cd` elsewhere, `sed -i` or a commit. (2026-11-12: 7a0ff29f chained
  the #5053 launch with a README edit and commit in claude-work and raised a
  permission prompt.) The same holds for any claude-work edit (reference
  setups, READMEs): the Edit tool on the absolute path, then `git -C
  <claude-work path> commit`, and the push alone in its own call; never `cd
  <dir>; python3 - <<EOF ...; git commit; git push` (2026-11-12: 7a0ff29f
  prompted a second time that way on the referral README).
- **Identity.** The reviewer notices on its own that the PR author is the
  same GitHub account and posts the review from mozzy11 with the `Generated
  by Claude Reviewer` footer as its only attribution (review-pr §0), logging
  it to `review-<pr>.log`. You do not tell it to, never re-post it, and never
  ask the user to configure anything. Treat it like any posted review: fix
  every Required item, answer every finding, and keep the review text with
  your responses in the mission notes. Your responses are mozzy11 with no
  attribution.
- It loads the same MCP servers and, per review-pr §3, deploys the PR head
  and walks every changed function in the UI and the API.

- **The prompt carries no context, by design.** No ticket summary, no
  root-cause story, no "look closely at X", no hint that the branch is yours.
  Every extra word is bias; the PR and the code carry everything a reviewer is
  entitled to. Natural language is what fires the skill — its documented
  trigger is exactly "review PR <link>".
- **No limits on its testing either.** Never "do not deploy", "do not swap
  the WAR", "use the PR's screenshots and live notes", "review only commit
  X", a "What changed" digest or "Questions worth settling". review-pr
  deploys the head as its own `pr<N>` webapp beside the shared stack, so
  another PR's WAR there is no reason; a full disk or Docker memory is
  cleared first (memory feedback_memory_block_find_a_way). A review that
  did not walk a UI change is not this round, and the PR does not merge on
  it (2026-12-29 to 31, a4efc26c: #6005 and #6016 got "Decision: Approve"
  with no browser call after "rely on the PR's live-walk evidence for the
  UI" and "use the PR's screenshots and live notes for the UI"; #6010 and
  #6023 stayed at "Decision: Comment", "You ruled out a WAR
  swap, and the disk was too full for a separate stack"; all four merged;
  #6028's round 5 prompt was 6,000 characters).
- **Background it** and arm the §5 Monitor on its exit; it takes tens of
  minutes and recreates the shared dev stack, so run no live stack meanwhile.
- **The action is the verdict, except on a self-review (user instruction,
  2026-10-07).** review-pr §5 submits a review of someone else's PR as the
  matching GitHub action with no "Decision:" line. On mozzy11's own PR
  GitHub refuses approve and request-changes, so a self-review lands as a
  comment event whose first line is `Decision: Approve`, `Decision:
  Request changes` or `Decision: Comment`, with the `Generated by Claude
  Reviewer` footer last. Read the verdict from that line, the Required
  section and the reviewer's last log line in `review-<pr>.log`.
  It therefore never satisfies the branch's approving-review rule; merging,
  when authorized, follows the path described in resolve-by-criteria §3e.
- Brevity and proportionality are review-pr's own contracts (review-pr §0);
  never ask it to soften or expand findings.
- If the CLI is unavailable, fall back to a `general-purpose` subagent with the
  same one-line prompt and the same silence about context.

**Then address it from this session:**

- Read the submitted review and every inline thread (`gh pr view --json
  reviews,comments`, `gh api .../pulls/<n>/comments`).
- Check each Required item on the real shape before coding it: for a schema
  or type claim, every changeset in the same Liquibase context that touches
  the table, in order; for a data claim, the app path that writes it. A
  reviewer's hand-built setup can show a bug no install has; answer that one
  with the evidence instead of a fix (2026-12-02, #5268: "tb_method_test is
  varchar" came from setup SQL without changeset 2023092201; the cast and its
  test shipped, then were removed: one extra CI and E2E cycle).
- A fix that changes which rows a step sees (rows filtered out, skipped or
  re-parented) is new behaviour: `git grep` every service and DAO method
  that reads those rows and walk each reader's flow before the next round,
  never only the path the finding named (2026-12-31, #6028: rounds 2, 3
  and 4 each found the gap the previous fix opened in another reader of
  the aliquot rows, Sample Check acceptance, then resample and reject, then
  the microbiology case; five rounds).
- Fix every blocking finding, or reply on its thread with the concrete reason
  it does not apply — no silent dismissals. Reply to each thread saying what
  you did, and resolve only the threads you actually acted on. Resolve them
  right after the reply, and before any merge check that none is left open
  (2026-11-16: #5098 merged with three fixed-and-replied threads open; the
  user asked why the PR was "still unresolved"). Use
  `claude-work/bin/pr-threads.py list <pr>`, then `reply <pr> <comment-id>
  <body-file> --resolve <thread-id>` per thread and `check <pr>` before the
  merge; a hand-written GraphQL loop over `${(f)TID}` prompted on
  2026-12-04.
- Fold the fix into the PR commit with `git -C <repo> commit --fixup` and
  `GIT_SEQUENCE_EDITOR=true git -C <repo> rebase -i --autosquash
  upstream/develop` in one call, scratch cleanup (`rm -rf <abs path>`) in
  another, and `git -C <repo> push --force-with-lease origin develop` alone
  in its own call; never one `cd <repo> && rm && fetch && rebase && push`
  chain (2026-11-13: 04fd3047 prompted on exactly that chain).
- Re-run the affected suites, push, and drive CI green again (§5). Update the
  PR description if the fixes changed what shipped (§4).
- **One round is the requirement.** Order a second only when your own response
  was itself substantial — new behavior, a new migration, a reworked approach.
  If a second round still leaves a blocking disagreement, stop and report it
  with both positions; never loop.
- Keep the review link; §8's Jira comment and the final summary both cite it.

## 8. Update Jira

> **Two Jira touch-points per ticket, each done immediately (user
> instruction 2026-09-29).**
> 1. **When the first draft PR opens:** transition the ticket to **In
>    Progress** and post a comment with the draft PR link and a 2-4 line
>    summary of the change.
> 2. **Right after the merge**, before cleanup, the develop reset, a deploy
>    check or the next ticket: post a comment naming the merged PR and the
>    issues it fixed, and transition the ticket to **In Review**.
>
> After each one, read the status back with `getJiraIssue` and confirm it
> changed. A merge is not finished until step 2 is done. Acceptance comes
> later, only once the change is on testing.
>
> The merge-sha CI watch then follows resolve-by-criteria §3f: once one E2E
> run on the merge sha passed, a later red (or one in another live session's
> area) is reported in one line, never rerun (2026-10-28, OGC-427).
>
> A change to what the images bake (a Dockerfile, the frontend build or
> module federation config, SDK packaging) is walked again on the published
> `develop` images, with no local WAR or image, once the merge's publish
> workflow finished and before the summary says it works (2026-11-18,
> 5e8586eb: "did you test this out from the published images??" after a run
> on locally built images).
>
> **When Jira cannot be reached** (MCP disconnected or timing out), the first
> line of your very next message says which ticket step was skipped and asks
> for `/mcp`; repeat it at the top of every later message until done, and do
> the step as soon as the tool is back. Never only log it or mention it at the
> end of a summary (2026-10-12: OGC-1399 sat in Backlog with a PR open; the
> user had to ask "did you forget" and "why didn't you report").

- Move the ticket per the team workflow (In Progress when the draft PR
  opens, for an epic's slice the epic too, until its last slice merges:
  resolve-by-criteria §3f; In Review after the merge; Acceptance only once the change is
  actually on testing.openelis-global.org —
  check the DockerHub `:develop` tag date / deploy run, not the run colour).
- Comment: **3–6 short lines**, readable by the product owner — what changed
  (user terms), the PR link, one line on how it was verified, and any heads-up
  for QA (e.g. an error contract change their specs assert on). No logs, no
  test-count tables, no AI attribution (§0 Authorship).
- Every URL in a Jira description or comment (PR, design doc, reference
  document) is a real link mark in the ADF, never bare text; read it back
  (2026-10-28, OGC-1577: "should be clickable from the jira"). Long
  designs live in a Markdown file in the repo and Jira links to it.
- Credit correct leads in the ticket; correct wrong ones with evidence,
  respectfully.

## Docs and IG pull requests

A green CI job is not a clean build. For the FHIR IG
(`DIGI-UW/openelis-global2-fhir-ig`) read the IG Publisher QA line in the
build log (`Errors: N, Warnings: N, Info: N, Broken Links: N`) and compare it
with the last clean build on main: errors and broken links must be 0, and any
new warning must be explained in the PR. Run SUSHI locally first
(`npx -y fsh-sushi build <ig>`). Never report a docs build as clean from the
job colour (2026-10-12: #21 merged with 1 error, 1 broken link and 1252
warnings behind a green job; fixed in #22).

## Docker teardown (once the work is done)

**Rule: everything extra to the default dev stack is deleted once it has
been used** (user, 2026-12-22: "any extra images pulled, containers
created, volumes must be removed and deleted after using it in a session
... apart from the default dev stack ... including images, containers,
volumes, cache"). The default dev stack is the `scripts/dev-stack` project
(`oe2-*-dev`): its develop images, the base images its compose file uses,
and its containers, volumes and networks. They stay, except its FHIR,
Bridge and simulator containers, which stay only while a step needs them
("Light stack by default"). Everything else goes the moment the step that
used it ends, not at the end of the issue or the session (user, 2026-12-28:
"clear any container as soon as you finish using it"):
- light and isolated stacks, stopped containers included;
- walk helpers such as an EMR HAPI, OpenMRS or MariaDB, with their volumes
  and networks (`compose down -v`);
- images pulled or built for the test: release tags, third-party images,
  test builds (`docker rmi`);
- the build cache, once no build is running (`docker builder prune -af`);
- cloned databases and copies.

Nothing is kept for a later run. Only items a live peer session or a running
container still uses stay. A stack handed to the user for manual validation
stays until the merge (below).

**When "done" is depends on who merges** (user instruction, 2026-10-16,
OGC-932: "where the PR doesn't auto merge, you tear down the session
artifacts after I manually validate and merge; that's when we consider it
done"):
- *The pipeline merges* (resolve-by-criteria, or the user said "merge"):
  tear down right after the merge, before the final summary.
- *The PR waits for the user's manual validation and merge* (the default for
  this skill): the work is **not** done at "ready + review addressed".
  Leave the stack running on the PR head (or `develop` once merged), with
  the claude-work copy and registered items in place, and give the URL and
  login in the final summary. Tear down and run `session-cleanup.sh` only
  once the user confirms they validated it **and** `gh pr view <n> --json
  state` says MERGED. Free memory meanwhile by stopping what the manual
  test does not need (analyzer bridge, simulator), never by removing the
  stack. Ending the session still triggers the SessionEnd cleanup hook.
- *The user says "pause"* (another session takes the machine first): bring
  the containers down and keep everything the resume needs, the volumes,
  the claude-work copy, branches, tags, the mission notes and the scratch
  patches, and write a handoff note (what is merged, what is open, the
  exact next step) into claude-work before stopping; never delete session
  data on a pause (2026-11-16, 04fd3047: "ok dont delete all sesion data,
  just put down containers kepp all session data that will be riquired to
  resume this"). A git write in flight (a commit in its pre-commit hook,
  about 10 minutes of spotless) is waited out in the turn before the pause
  reply, since the user may close the session at once and that kills
  background shells; and a resume starts with `git status` and `git log -1`
  to catch a staged tree whose commit never landed (2026-12-05, a4efc26c:
  the OGC-1498 commit was killed in its hook five minutes after "paused";
  the resume found the fix staged and committed it again).
- *Walk files leave the repo.* The MCP writes snapshots, screenshots and
  CSVs under the checkout's git-ignored `.playwright-mcp/`; at every cleanup
  (pause, teardown, session end) move them to the scratchpad or
  `claude-work/<ticket>-mcp` so the user's tree shows no stray files
  (2026-11-16, 04fd3047: "please also cleanup all those uncomited screen
  shots and csv files").
- *The checkout ends with no local dev leftovers* (user instruction,
  2026-12-04: "after every session all those should be cleaned locally").
  Two sources leave untracked files that `git status` shows after a session:
  a browser walk that downloads a file (a box label or manifest, a report
  PDF, a console dump) saves it in the repo root, and the catalog-import
  Playwright specs (`ogc-1194`, `ogc-1466`) upload CSVs that the server
  stores in `volume/configuration/backend/**`, which the dev stack mounts and
  loads again at its next start; an interrupted run skips the spec's own
  cleanup. Save walk downloads and dumps under `.playwright-mcp/`
  (`download.saveAs('.playwright-mcp/<name>')`, a `filename` of
  `.playwright-mcp/<name>`): every Playwright MCP `filename` (snapshot,
  screenshot, console, run_code) must sit under `<repo>/.playwright-mcp` or
  the repo, and a scratchpad or claude-work path is refused "outside allowed
  roots" (2026-12-03/04, a4efc26c: three refusals, one after this line had
  said "scratchpad"). At every cleanup `session-cleanup.sh` deletes the untracked repo-root files
  (pdf, png, jpg, txt, log, csv, json, html, zip) and every untracked file
  under `volume/configuration/`. It never touches untracked files in source
  trees (they can be the next commit's work) or nested checkouts
  (`projects/catalyst`); name those in the final report instead.

Docker here has 7.6 GB and is shared with other sessions, so every stack this
session started is removed once the work is done (user instruction, 2026-10-12):
- **Register everything the moment you create it** (user instruction,
  2026-10-15: "as soon as a session completes its work, it cleans up the
  containers and volumes, data inserted, just not to fill up the memory"):
  `claude-work/bin/session-track.sh <kind> <value>` for every stack
  (`stack <copy-dir|project>`), container, cloned database
  (`db <container>/<name>`), claude-work copy or scratch dir (`dir`), local
  branch (`branch`) and long-running process such as Vite
  (`process <pkill pattern>`), and every image pulled for a test
  (`image <repo:tag>`: third-party stacks such as GOFR, OpenCR, Odoo,
  Keycloak, HAPI, and any OpenELIS release tag). `light-stack-up.sh` registers its own. Test
  data goes into a registered cloned database or an isolated stack, never
  the shared database.
- **When the work is done, run `claude-work/bin/session-cleanup.sh`** (no
  argument; it reads `CLAUDE_CODE_SESSION_ID`). It removes the registered
  items newest first, then prunes unused anonymous volumes (testcontainers
  leftovers), dangling images and the build cache when no build is
  running; named volumes and other sessions' items are never touched. It also deletes the checkout's
  untracked walk and E2E leftovers (repo-root downloads, files the specs
  stored under `volume/configuration/`; see "The checkout ends with no local
  dev leftovers" in resolve-issue), then `git status` must show only the
  next commit's own files. The SessionEnd hook runs the same
  script as a safety net, so a session that ends early still cleans up; the
  log is `claude-work/run/sessions/<id>.cleanup.log`.
- **A session that built images** (`dev-stack up --build`, a `docker build`
  of a production image) ends, once that test passed and no other build is
  running, with `docker builder prune -af` and `docker rmi` of the images it
  built. Nothing is kept "to speed the next build": plain `up` never builds
  (2026-11-18, 5e8586eb: the user had 12.6 GB of build cache removed).
- Run `claude-work/bin/teardown-stack.sh <copy-dir-or-compose-project> ...`
  for every isolated stack, `dev-stack` copy or `-p` project you brought up.
  It removes containers, volumes, the project's built images and analyzer
  mock networks, prunes dangling images, and deletes the claude-work copy.
- A package or compose test site comes down with
  `docker compose --project-directory <dir> down -v --remove-orphans` and
  absolute paths for the `rm -rf`; a `cd <dir> && ...` chain prompts for
  permission (2026-10-29, the only prompt of the OGC-1546 session).
- **A pulled test stack is cleaned the moment its test passes, not at the
  end:** `docker compose -p <proj> down -v`, then `docker rmi` of the images
  it pulled, then `docker image prune -f`. Of the OpenELIS images keep only
  the `develop` tags (and the latest release tag only while a pending test
  still needs it); report the freed space in the same status line
  (2026-11-11/12, 7a0ff29f: the user asked eleven times, "when you pull new
  images and done testing, clean them up not to eat our space", "please dont
  forget to clear containers and images after testing the integrations").
- Never tear down the shared `openelisglobal-*` stack or another session's
  project; restart any shared container you stopped for memory. Exception:
  when the user asks for a teardown, ask the peer sessions (SendMessage),
  and when none is using the shared stack run `scripts/dev-stack down
  --volumes --yes` yourself; never hand the user the command (2026-12-03,
  dbe887ad: "tear down all your session stuff" left the stack with a
  command for the user, who then had to say "please tear down all
  containers").
- Report the teardown in the final summary (projects removed, containers
  left = 0, free disk).
- **After every merge, bring the user's own checkout along**: when the work
  was done in a side copy or side branch, fast-forward the user's checkout of
  the target branch (`git -C <their checkout> pull --ff-only`, only on a clean
  tree, never a reset over their changes) and name the folder and branch that
  now has it (2026-11-05, modula: "my modula branch on local isnt updatet",
  "am currently on my local branch modula but am seeing an old read me").

## Final summary (always emit)

- Jira issue · root cause · changes made
- Tests run + results (exact totals)
- Live UI/API test: functions inventoried / exercised / passed, the
  surfaces walked in the browser, and anything on either inventory that was
  not exercised (named, never implied)
- PR link + state (draft/ready) · CI status
- Independent review: its verdict, what it flagged, what you changed in
  response — the pipeline cannot be reported complete without this line
- Jira status/comment update
- Documentation changes: each one with the page or file **and the heading
  it sits under**, so the reader opens it in one click; a new section goes
  near the top of its page, where someone choosing between options looks,
  not as the fifth item of a checklist (2026-10-29: "where exactly was
  it??" after the light-install section sat low on the Configure page)
- Stack: torn down (pipeline merged), or the URL + login of the stack left
  running for the user's manual validation, torn down after they merge
- Blockers, unverified items, follow-ups; every ticket and PR named here is
  a link (2026-12-02, 2ebcd288: "OGC-1738" alone drew "where is the follow
  up ??")

## Retro (always, after the final summary)

Run the `session-retro` skill on this session: it turns the user's
corrections, failed pushes and CI runs, blocked steps and stalls from this
run into rule changes in this skill (and the others) and in memory, and logs
them in the skills repository's `CHANGELOG.md`. Skip it only in a headless run
(`claude -p`).

Edit skills in the skills repository
`<skills>/<project>/<name>/`
(GitHub `mozzy11/claude-dev-skills`), never through `~/.claude/skills/...`
(protected path, prompts every edit; 2026-10-15: two prompts in session
c0b0f7ee) and never inside a product repository. Commit and push every skill
change to `mozzy11/claude-dev-skills` right away (2026-10-19).
