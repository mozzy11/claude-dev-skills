---
name: review-pr
description: Maintainer-style pull request review — read everything, verify claims by running the code, and for any PR with many changed lines or UI changes clone it locally, deploy it on the dev stack and test every changed function strictly through the UI (Playwright MCP) and the API, plus a regression matrix of every existing workflow and scenario the changed files reach; leave only actionable inline comments, and submit a short, natural review as the GitHub action itself (approve, request changes or comment); a "Decision:" line only on a self-review, where GitHub blocks the action. Trigger: "review PR <link>" or "review PR <link> for <author>".
---

# Review PR — maintainer-style pipeline

Given a PR link/number (optionally the author's name), produce a review a
maintainer would sign. Verify by running, not by reading alone.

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

Run **100% autonomously — never ask the user anything.** No permission
requests, no clarifying questions, no AskUserQuestion: fetching, building,
testing, deploying locally, leaving inline comments and posting the review are
all authorized by the trigger phrase. Where the ticket leaves intent open,
review against the code's existing conventions and say in the review which
interpretation you assumed. The two things this skill never does on its own —
merging the PR, or dismissing another reviewer's standing review — are simply
not part of the pipeline; they happen only when a later instruction asks for
them explicitly, so there is nothing to ask about here either.
Commands that never prompt: absolute paths, no `cd` chain, and container
names written out in each call, never `C=<name>; docker exec $C ...` (that
assignment chain raised a permission request in bypass mode, 2026-12-07,
#5430 review). The same holds for any `X=<path>; ... $X` chain and for
`${VAR:-default}`: cleanup `rm -rf` goes alone in its own call with literal
paths (2026-12-23, #5719 r1: an `I=<iso dir>; rm -rf ...; ls $I` cleanup
chain asked for permission in bypass mode; it recurred on 2026-12-24/25 in
the #157 and #5764 r2 cleanups, `S=<oe-sql.sh>; $S ...`, `D=<dir>; rm $D/*`,
`cd /private/tmp; W=...`; 2026-12-29, #5854 r13: `export OE_DB_CONTAINER=...;
Q=<oe-sql.sh>; $Q ...` was retried six times). Put the variable's value in the
command and the container in an inline `OE_DB_CONTAINER=<name>` prefix.
A tool that needs its cwd runs as
`claude-work/bin/in-dir.sh <dir> <cmd> ...`. No zsh parameter expansion (`${(f)VAR}`, `${=VAR}`) and no
`files=$(git diff ...)` followed by a loop over it: pipe once
(`git diff --name-only ... | xargs ...`) or write a scratchpad script and run
it by its absolute path (2026-12-09: two such prompts in bypass mode on the
#5457 review, an en.json key check looping `for f in ${(f)files}`).
Database reads go through `claude-work/bin/oe-sql.sh "<sql>"` (prefix
`OE_DB_CONTAINER=<name>` for another stack), never a hand-typed `docker exec
... psql`: on a wrong column the helper prints the table's real columns, so
the second query is right. Before the first query on a table, take the names
from memory `analyzer-run-sql-columns` or `\d` (2026-12-10: four #5467 rounds
typed `docker exec ... psql` 147 times and hit 38 column errors such as
`si.sample_id` and `sr.last_updated`; the #5471 round used the helper).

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
>   under "fixed".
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

## 0. Ground rules

- **A review is evidence-based.** Every claim you make ("this breaks X",
  "tests pass") must come from a command you ran or a line you read this
  session. If you measured on the wrong environment, say so and re-measure —
  post a correction rather than let a wrong finding stand.
- **Newest information wins.** A later comment that withdraws an earlier
  claim (yours or anyone's) supersedes it.
- **One plain status line at each phase start** (read, structural checks,
  verification runs, CI attribution, posting, cleanup), also between
  back-to-back tool calls: on #5121 (2026-11-17) the harness nudged
  "the user hasn't heard from you" five times during silent stretches.
  In a live walk, write each function row's verdict as one line before the
  first call of the next row (#5127 r2, 2026-11-18: seven nudges again).
- **Never a foreground `sleep`, anywhere in the pipeline.** The harness blocks
  it and the whole chained command is lost (2026-11-03, #4917: `sleep 30;
  docker logs ...` waiting for a redeploy's Liquibase run). Wait with Monitor
  or a bounded `until` loop, then run the check as its own command.
  Key the loop on the process (`kill -0 <pid>`), never on a background
  task's output file being non-empty: an unrelated command's output landed
  there and the waiter fired before `dev-stack up` had finished pulling
  (2026-11-17, #5110). Take the pid from `pgrep -f` in a separate call,
  never inside the loop: the waiter's own `zsh -c` line matches and it
  never exits (2026-11-26, #5202, again despite the memory).
- **One browser call per tool block, always.** Calls in one block run back
  to back without waiting for the page, and a failed one does not stop the
  next. This rule sat only in §3 and was broken four times (#4799, #5007,
  #4858; 2026-12-03, #5392: navigate, click, fill and click in one block
  pressed Generate on an empty form). A target that answers "does not match
  any elements" is not sent again: find it with `browser_find` or a fresh
  snapshot (#5392: the same `role=dialog` snapshot failed five times).
  Since 2026-12-04 a PreToolUse hook enforces it
  (`claude-work/hooks/one-browser-call.py`, after five more slips on
  #5405): a second browser call in a block is denied; take a fresh
  snapshot in a new block and send the call alone. A known sequence of
  keys or clicks goes in one `browser_run_code_unsafe` call that logs the
  state after each step (2026-12-16: #5542's 12-step keyboard walk in one
  call; the hook denied 12 split calls across five reviewer sessions on
  2026-12-15 and 16). The browser tools are deferred: load them with one
  `ToolSearch select:mcp__playwright__browser_navigate,...` before the
  first browser call. Elements go in `target`, `browser_find` takes `text`
  or `regex` (2026-12-21: the #5610 r4 and #5645 reviews skipped it and
  their first click, fill and find failed on the argument names).
  The shape the hook denies most often is an action followed by its own
  reading: a click or navigate, then `browser_console_messages`,
  `browser_take_screenshot`, `browser_evaluate` or `browser_run_code_unsafe`
  in the same block. Read the page in the next block, or make the action the
  first line of the `run_code` that reads it (2026-12-28 to 31: ten denials
  across nine headless rounds of #5854, #5924, #5944 and #5990).
  A browser call that times out at 600 s means a frozen renderer, not a
  slow page: send no other browser call, kill the renderer (hub_walks
  "Frozen renderer") and reopen big admin lists on one row (2026-12-21,
  #5645 r3: three 600 s waits on Calculated Value's 1530 rows, 30 min).
  Carbon selectors that always fail: a Toggle is clicked through
  `label[for="<toggle id>"]` (a `role=switch` click or its visually hidden
  label text times out or hits strict mode); a `hideLabel` Toggle with empty
  `labelA`/`labelB` (table-row switches) has a zero-size label, so click its
  `.cds--toggle__switch` (2026-12-25: #5764 r1 and r2 lost 30 s timeouts on
  `label[for^="enabled-"]` and `.cds--toggle label`), and an id that starts with a
  digit is written `[id="8_finalresult"]`, never `#8_finalresult`
  (2026-12-23: five reviewer sessions on #5716, #5719 and #5724 lost calls
  to both, though hub_walks already held them).
- **A person wrote this code, and you are reviewing it, not grading it**
  (user instruction, 2026-09-21). The author is a colleague who has already
  thought about most of what you are about to notice — often a community
  contributor working unpaid. Read the PR body and the issue thread as their
  reasoning, not as marketing: when they say "nothing reads this yet" or
  "this will raise the count on upgrade", that is a disclosed decision you may
  disagree with, not a defect you discovered. Assume competence and good
  faith, lead with what works, and let small things be small. A review that
  lists every imperfection at equal weight is not rigorous, it is unusable.
- **Blocking is a high bar — most findings are not blockers.** Before you put
  anything under **Required changes**, put it through three questions, and if
  any answer is yes it is almost certainly a comment instead:
  1. **Did the author disclose it?** In the PR body, a commit message, or the
     issue thread. Disclosed design decisions are discussion, not defects.
  2. **Does it only contradict my preference?** Check what was actually
     agreed on the ticket. If the code matches the agreed direction, your
     disagreement goes to whoever owns that decision, not into Required.
  3. **Can a user recover from it in the product?** If the state is fixable
     through the UI with no data lost, it is not blocking.
  4. **Did I see it only on data or schema I built by hand?** Setup SQL,
     planted rows or a partly replayed Liquibase context can produce a shape
     no install has. Before Required, check that the real path makes it:
     every changeset in that context touching the table, in order, or the
     app's own save (2026-12-01, #5268 r5: "tb_method_test is varchar" came
     from setup SQL that copied only the create; 2023092201 makes it numeric;
     the author shipped a fix and a test for it, then removed both: one extra
     CI and E2E cycle).
  **Block only for:** a regression on a shipped screen, data loss or
  corruption, a security hole, a crash, or a function that failed the live
  walk. **Never block for:** config or a helper shipped ahead of the screen
  that reads it, a migration that makes a counter large on upgrade, dead code
  in a foundational slice, javadoc or comment style, test-shape preferences,
  a stale line of documentation, or anything you would fix yourself in under
  a minute. Those are Optional improvements, and it is fine for a review to
  have no Required section at all — that is the normal outcome for good work.
  When you are genuinely unsure whether something blocks, it does not; write
  it as a question to the person who owns the decision and name them.
- **Respect standing reviews.** Never approve or merge over another
  reviewer's unresolved CHANGES_REQUESTED unless explicitly instructed.
  Before writing anything, read every existing review and inline comment, and
  check whether the nits in a standing CHANGES_REQUESTED were already fixed in
  the head tree — they usually have been, and saying so helps the author get
  it cleared. When every item of another reviewer's change request is
  implemented and you have confirmed it works (a test you ran, or a live probe), clear it:
  dismiss that review with a message naming what was asked and the commit
  that implements it (user, 2026-11-25, #3233). A partly implemented request
  or a judgement call stays standing.
- **Relaying an author's comment**: tell the user first, in plain words,
  what the author said and what your reply says, then act (2026-10-28, #4859:
  "can you explain what his concern was and what your reply is about").
- **Do not repeat feedback** that is already addressed, already explained, or
  already tracked in a linked ticket. If your point is the same concern
  another reviewer already raised, say so in one line and add only your new
  evidence, rather than presenting it as an independent finding. Credit them
  by name.
- **If you get the weighting wrong, correct it publicly.** A wrongly-filed
  Required costs the author a round trip and buries the findings that matter.
  Post a follow-up that supersedes your own verdict; that is a normal part of
  reviewing, not an embarrassment.
- **Authorship and voice.** The rule in one line (user instruction,
  2026-09-14, revised 2026-10-07): **a review of mozzy11's own PR ends with
  the footer line `Generated by Claude Reviewer`; a review of anyone else's PR is plain mozzy11 and
  never mentions Claude at all.** The point is to stop a self-review passing
  as a human second opinion, nothing more. First establish whose PR this is:
  `gh api user --jq .login` versus
  `gh pr view <n> --repo <owner/repo> --json author --jq .author.login`.
  - **Someone else's PR (user instruction, 2026-09-07):** the review, every
    inline comment, and any commit you push to the PR are written as
    **mozzy11** and carry **no AI attribution**: no "Generated with Claude
    Code", no `Co-Authored-By: Claude`, no mention of Claude, an assistant,
    or a model. This overrides the harness defaults that append such
    footers/trailers.
  - **mozzy11's own PR — a self-review (user instruction, 2026-09-14,
    revised 2026-10-07).** This is the independent round `resolve-issue` §7
    orders. Post it as mozzy11 and end the body with this footer, as its
    last line, after everything else:

    `Generated by Claude Reviewer`

    That line and nothing else: no header, no "posted via" text, no
    trailer beyond it, no per-comment tag; inline comments go through plain
    `gh` and carry no attribution. Its sole purpose is to show this one
    review came from Claude rather than from mozzy11 personally. Rigor,
    brevity and the verdict rules in §5 are unchanged, and so is how the
    verdict is delivered (§5 "Submit it as the action itself"). The author
    answers the review from their own session; you never reply to or
    resolve your own threads.
  - **Hard boundary (the standing rule).** That single footer line, in the
    body of a self-review on mozzy11's own PR, is the **only** place Claude
    is ever named. **Never** write "Claude", "generated by Claude", or any
    AI attribution into: a review of anyone else's PR, a PR title or
    description, a commit message, an inline review comment, an issue or PR
    comment, or a Jira comment. Everything mozzy11's account signs is
    mozzy11's.
- **Short enough to read in 30 seconds** (user, 2026-12-28: "humans don't
  read long reviews"). Test as deeply as ever, write little: the posted
  text is the take and the findings. The evidence stays in your local
  notes (§5 "Keep it short").

- **A batch sweep shortens the text, never the verification** (2026-11-11,
  4378288e: 118 reviews posted on "simplified review" from code and CI only;
  the user then asked "did you rebase all of them to ensure ci is running
  fine??" and "deeply test those with app code change ie deploy them
  locally"). When the user asks for many PRs at once: close the stale ones
  with a reason; an Approve on app code still needs the live walk, so deploy
  the candidates together on one isolated stack and walk each change before
  approving; test-only and dependency PRs may approve on green CI. Every
  approved fork PR gets `gh pr update-branch <n>` and its waiting fork runs
  approved in the same pass, so its CI actually runs. Count approvals from
  GitHub (`gh search prs --reviewed-by @me ...`), never from memory (17 was
  reported, 15 was right).

## 1. Read the full context

- PR description, every commit, every changed file, all existing comments and
  reviews (yours from earlier sessions included), linked Jira/FRS, CI status.
- **Effective diff, not raw diff**: for branches carrying merge commits,
  review `git diff <base>...<head>` — GitHub's Files-changed view equals this;
  the commit list does not. `git fetch upstream develop` first: a stale
  `upstream/develop` put #5059's files into #5061's one-file diff
  (2026-11-12); compare `--stat` with the PR's `changedFiles`.
- Fetch the branch locally into a **worktree** for anything beyond trivial
  reading; never review a large PR purely from the web diff. For a PR with
  many changed lines, or any UI change, the worktree is also what you build,
  deploy and live-test (§3): reading such a PR is not reviewing it.
- On large PRs, **fan out subagents for the read-heavy half** (one per
  subsystem/dimension, reporting file:line findings only) and keep the main
  context for verification and judgment. Prefer the GitHub/Atlassian MCP
  tools over ad-hoc curl for structured PR/issue data. A subagent finding
  is a lead, not a finding: it enters the review only after a live probe,
  a memory or your own read confirms it (#4753, 2026-10-16: 3 of 13 reader
  leads were wrong, among them a Transifex plural shape that memory
  `project_transifex_plural_shape` lists as uploading fine).
- **Re-review after a fix round:** diff the sha you reviewed to the head,
  run the round's new tests against the previous head's sources (`git show
  <old>:<file>` over the PR copy, restored after; every `cp` and `>` target
  spelled as a literal absolute path, never `$S/$F`: a variable redirect
  target raised a permission prompt in bypass mode on #5156 r2,
  2026-11-23; confirm the restore with `git -C <repo> show <head>:<file> |
  cmp - <file>`: `git diff --no-index <(git show ...)` fails with "cannot
  hash /dev/fd/12", #5202 r3 and r6, 2026-11-30). When the fixes span
  several files, revert them in a second copy instead (`rsync -a` of the
  compiled iso copy, then a script that applies each revert only if its text
  matches exactly once) and run the new tests there beside the head run:
  nothing to restore, and every fix needs at least one red case (#5392 r2,
  2026-12-03: 16 of 30 red, at least one per fix, the rest controls). Walk the fixed rows
  plus every lane the fix's shared code reaches (#5127 r2, 2026-11-18: all
  7 new tests failed on the old files; the `OrderContext` fix reached the
  clinical and vector lanes, walked clean).

## 2. Structural checks that have caught real problems here

Run these before reading logic:

- **Submodule pointers**: for each changed gitlink, check ancestry both ways
  (`git merge-base --is-ancestor`). A pointer that is an *ancestor* of the
  base branch's is a **rewind** — it silently reverts other people's work.
  CI's `Validation / Submodule pins` passes a rewind (it only checks that
  the commit is merged upstream), so check every gitlink the PR touches,
  formatting commits included (2026-12-17, #5474: "Apply spotless
  formatting" moved the analyzer bridge 15 commits behind develop).
- **Liquibase**: changeset filename/number collisions against the base branch
  and against every other open PR that adds a file to the same folder
  (2026-11-28: #5202 and #5203 both added 3.6.x.x `051`; a contributor
  caught it, both reviews missed it), duplicate `(id, author)` pairs, orphaned files, includes that don't resolve,
  and whether reruns are guarded (`preConditions onFail="MARK_RAN"`). Two
  changesets redeclaring the same CHECK constraint = last-writer-wins.
  A data changeset that rewrites a column under a unique index (trim, lower)
  must survive two rows that collide only after the rewrite: insert such a
  pair in `BEGIN; ... ROLLBACK;` and run its SQL (#4722, 2026-10-14: 138
  checked against stored trimmed codes only, so `' X'` + `'X '` stopped the
  upgrade).
  A data changeset that reads rows a configuration loader creates
  (dictionary, sample type, test CSVs) runs before that loader: Hibernate
  depends on Liquibase. It finds nothing on a fresh install and never sees
  later loads (#5010, 2026-11-10: the environmental container import).
  For changesets under a context switched on after an upgrade (`ci_TB`),
  compare a fresh install of that context with a late enable on the same
  code: a scratch test in the iso copy that dumps schema, constraints,
  indexes, changelog (exectype, md5), per-table counts and name-resolved
  rows for each DB, then a diff; also a second boot and a DB that already
  ran the context. Backfills that ran before the late rows existed skip
  them (2026-12-14, #5509: same schema, but 30 TB tests without a PRIMARY
  result component and 330 sample-type links without a display order).
- **Workflow files** (`.github/`): for each change, answer "what runs
  differently on the default branch after merge?" — especially anything
  touching image publish names/tags. Prove default-branch equivalence by
  executing the guard logic, not by eyeballing it. Lint with
  `git show <ref>:<file> | docker run --rm -i rhysd/actionlint:latest -no-color -oneline -`
  (not installed locally; `-color=never` is rejected), then `docker rmi` it.
  For image publishing, check platforms and name collisions with
  `docker buildx imagetools inspect <image:tag>` (#4724, 2026-10-14).
- **Schema/constraint interplay**: new writes against columns with unique
  indexes or NOT NULL constraints; entity graphs with versioned
  (`optimistic-lock`) mappings fed from caches.
- **New or widened endpoints**: for each mapping the diff adds or opens
  up, read its guard (method and class `@PreAuthorize`; memory
  `project_method_preauthorize_no_widen`) and what it does with the ids it
  takes, then call it live as a signed-in user without the screen's role and
  with an id that does not exist: expect 403 and 400, never 200. A write
  that only needs `isAuthenticated()` is a finding (2026-12-18, #5594:
  `sign-results` wrote RESULT signatures for any analysis id from any
  certified user; an outside reviewer found it after the independent review
  approved).
- **Spring wiring**: new service→service edges can close construction cycles
  that only detonate under a different bean-creation order (fix: `@Lazy` on
  the new edge, verified by the full suite, not a single test).
- **Quote grep globs**: `--include='*.jsx'`; zsh aborts an unquoted one with
  "no matches found" and the search never runs (#5006, #5109: three times).
- **Removed symbols**: for every export, class or method the diff deletes,
  `grep -rn <name> frontend/src src` at the head and run each hit's tests
  (#4769, 2026-10-20: `OrderPossibleTestsHeaders` was still imported by
  `sortableHeaders.test.js`, the only red file in CI's Static job).

## 3. Verify by running

- Build the merged/head tree; run the full backend suite in an **isolated
  copy** via `claude-work/bin/iso-suite.sh <repo> <sha> <copy> <log>` (never
  in-repo: IDE rebuilds corrupt `target/`; never a `cd <copy> && mvn` chain;
  a single `-Dtest=` class too: `mvn -f <copy>/pom.xml`, 2026-11-17 #5103 ran
  one in the shared checkout; a `-Dtest=` subset names its classes, since the
  package pattern `**/common/provider/validation/*Test` pulled a plain unit
  test that loaded `DateUtil` with no Spring context, and the Spring classes
  after it failed with NoClassDefFoundError: #5392 r2, 2026-12-03, one
  25-minute rerun),
  and the frontend suite with `npm --prefix frontend run test`. `<repo>` is
  always the main checkout with the PR fetched as a ref
  (`git fetch upstream +pull/N/head:pr-N`, then check `git rev-parse pr-N`
  equals the live head), never a fork clone made for
  pushing: its submodules are empty (2026-10-28, #4864: 1 failure + 150
  errors in 12 analyzer/harness classes, 162/162 green from the main checkout).
  Without the `+` a fetch into an existing ref can leave it on the old head
  with no visible error (2026-12-16, #5444: a data check ran on the previous
  head and was recorded against it).
  Start it with Bash `run_in_background` right after the read and let its
  completion notice end the wait; a Monitor caps at 10 minutes, and on #4771
  (2026-10-20) four re-armed Monitors covered one 50-minute suite. Give it
  `timeout: 7200000`; beside a light stack and other Maven runs it takes
  about 2 hours (2026-12-04, #5405: 10,400 tests, killed at the limit just
  after Maven printed its totals). On a kill notice read the log's last
  `Tests run:` total first; rerun only if Maven had not finished.
  Run the PR's changed test classes first (a named `-Dtest=` list with
  `ISO_KEEP_COPY=1`, then the same list with the fix reverted in the kept
  copy as the inversion check), then the full suite: the first two take
  minutes and carry the verdict, and when `pgrep -f surefire` shows another
  session's suite the full run takes over 2 hours. A full suite stopped
  early is reported with its class count and failures (2026-12-07, #5430
  r2: the full run started first, was stopped at 568 of 1,499 classes after
  70 minutes beside the author's suite, and only then did the targeted run
  and the inversion, 82/82 green and 6 red, settle the review).
  A class red in a long `-Dtest=` list and green when rerun alone is
  order pollution between test classes: rerun every red class alone before
  reading it, and let CI's green shards stand for the order CI uses
  (2026-12-15, #5525: 37 errors in a 49-class list, all green alone).
  The same goes for waiting on the PR's CI before posting: CI's Build + Test
  takes 80 to 90 minutes, so give the background `gh run view` / `gh pr checks
  --watch` waiter `timeout: 7200000` (2026-11-03, #4913: a 70-minute waiter was
  killed with Build + Test still running and had to be restarted). Make it a
  poll loop that retries a failed `gh` call and exits only on `completed`,
  never a bare `gh pr checks --watch`: on #4915 that exited 0 on "connection
  reset by peer" with Build + Test pending, and its exit read as "settled".
  Retry only on empty output, never on a non-zero exit: `gh pr checks` exits
  1 when any check failed and 8 while any is pending, so `|| continue` loops
  on a red check until the 2-hour kill. Also stop the loop when the PR leaves
  OPEN (`gh pr view --json state`): an E2E executor started after the merge
  dies in checkout with git exit 128 on the gone `refs/pull/N/merge`, which
  is not the change; judge it by a later develop E2E run that contains the
  merge commit (2026-11-05, #4962: merged mid-review, the waiter ran 2 h).
  Use `python3 -I claude-work/bin/wait-runs.py <run ids...>` (run ids
  only; it calls `gh api` itself since 2026-11-17), which
  logs every poll and exits on all `completed` (not `action_required`):
  two inline zsh `case` loops never exited on green runs, and #4992 sat
  green overnight (2026-11-10). On any "status" ask, query the runs
  directly rather than trusting a silent waiter. Run one waiter only; a
  second foreground wait on the same runs just times out (2026-11-12, #5053).
  A shard rerun (attempt 2) after an unrelated red: arm a Monitor that
  prints each rerun shard's conclusion and exits on the "E2E Gate" job,
  then re-read the commit status before posting (#5121, 2026-11-17).
  CI that has not started (every run `queued`, a deep repo queue in
  `actions/runs?status=queued`) is not waited on for hours: run its cheap
  jobs locally on the head (`mvn -f <copy>/pom.xml spotless:check`, the
  `npm --prefix` lint and check-format above, the i18n checks' rules on
  the diff) beside the targeted tests and the inversion, and name the CI
  state in the verification line. On a self-review the Decision may rest
  on those, since the merge still waits on CI; on anyone else's PR an
  Approve still waits for green CI (2026-12-14, #5509: 7 runs queued 50
  min behind 344 others).
- A test that fails after you did inversion-style experiments may be running
  **stale bytecode** — rerun in a clean copy before believing it.
- **Live test: mandatory when the PR is cross-stack, behavior-facing, or
  large.** Decide from the effective diff, not the description. A live test
  through the Playwright MCP (UI) **and** the API is **required** when any
  of these hold:
  - files change under both `frontend/` and the backend (`src/main/java`,
    `src/main/resources`, Liquibase changesets, `pom.xml`);
  - a user-visible flow changes (a screen, a form, a validation, a REST
    endpoint a screen calls), whatever the file count;
  - **the PR carries many lines of change** (user instruction, 2026-09-21):
    as a guide, more than about 200 changed lines, more than about 8 files,
    or more than one screen touched, and **any UI change beyond a one-line
    fix**. That is where an integration mismatch hides between two green
    test suites, and reading a large diff is not reviewing it.
  For such a PR the review is **never** submitted from the web diff alone:
  the PR is **cloned locally, built, deployed on the dev stack and tested
  strictly, function by function, through the UI and the API**, and the
  verdict follows what the browser and the API showed. A PR that only
  touches docs, CI, or an isolated pure function may skip it; say so in the
  review. A seed or deploy script that calls the REST API still gets run:
  copy it out of the repo (so the repo's `.env` cannot point it at a real
  stack), serve a small stub of the endpoints it calls, and run it from each
  starting state, the old script included, comparing the logged writes
  (#4773, 2026-10-20: five states plus the old seed, no stack needed while
  the shared one was lent out). `.github/scripts` tests need `pyyaml`: run
  them from a scratchpad venv, or three modules fail to import.
- **A green CI job counts only for the steps it ran.** Path filters skip
  jobs: read the run's job list before citing it as evidence (#4773: "03 -
  E2E" ran Detect Changes and Shared Build only, and the draft had claimed
  its seed step). The shards run in a later `workflow_run` "E2E / Tests"
  run whose headSha is develop's: find it with
  `gh run list --event workflow_run`, then confirm it is yours from its
  "E2E Context" job log, which exists while the run is still going:
  `gh api repos/<repo>/actions/jobs/<E2E Context job id>/logs | grep "PR #<n>: E2E required"`
  (`gh run view --log` prints nothing until the whole run ends) before
  citing core 4/4 (#4842, 2026-10-27: the "03 Checkpoint - E2E" row showed
  0 s; 2026-11-12: four tries to match an in-progress run to #5061).
- **Any change YOU author is live-tested end to end before you push it
  (user instruction, 2026-09-23 — the rule broken most often, and the one
  the user has had to repeat).** Reviewing someone else's code and pushing
  your own fix onto their branch are different acts: the moment you write a
  line, the whole live-test gate applies to *your* line, with no exemption
  for size, layer or "obviously safe". A one-line fix, a SQL expression, a
  Hibernate mapping, a formatter change — all of it.
  - **List the blast radius before you push, not the part you set out to
    fix.** Every screen, report, dashboard, export, scheduled job and
    endpoint that reads or writes what you touched goes on the list, and
    every one of them is driven through the Playwright MCP on the dev stack
    (plus the API where it lives server-side). Derive the list from what the
    code reaches — grep the callers — not from what you were thinking about.
  - **Verifying a layer in isolation proves that layer only.** A SQL
    expression checked in `psql`, a helper covered by a unit test, a green
    suite: none of these is evidence that the screen using it works, and
    none may stand in for driving that screen. If you changed a query the
    dashboard runs, you open the dashboard.
  - **Missing fixture data is not a reason to skip a surface.** Create the
    order, the sampling site, the threshold, the critical range — through
    the UI or the API — and then exercise the screen. Only when that is
    genuinely impossible do you say so **in the message that accompanies the
    push**, naming the surface as unverified. Never discover the gap because
    the user asked.
  - **Make every check discriminating** (the pattern the user confirmed on
    #4380, 2026-09-23: "you should always do this"). An input whose expected
    outcome could also arise without the code under test proves nothing:
    `6.5×10¹` and plain `65` both produced 66, so a fresh order with
    `8.5×10¹` → `86.0` was needed. For every rule, threshold or branch, drive
    **one value that must trigger it and one that must not** (`9.5×10¹` fired
    the `> 90` reflex and alert, `8.5×10¹` fired neither and got the Abnormal
    flag). A claim about an engine stands only when **the UI row, the
    database row and the audit row agree** (here the `notifications` table
    logs each reflex, calculation and alert firing). Use fresh records on
    distinct parents when a table is keyed per patient or per order, so a
    stale binding cannot pass for a result. When the live run contradicts an
    earlier claim of yours, the claim was wrong: correct it in the same
    thread. For a fallback chain (translation, then stored value, then
    English), drive each step on a record where every source above it is
    absent, and drive Reset or Undo after an override has replaced the stored
    value (#4800, 2026-10-21: round one checked Reset on a label Transifex
    translates; round two found Reset wrote English as the shipped French
    on every untranslated row).
    For a status the PR derives from another module's records (a QC
    violation, an NCE, a hold), drive every state that module's own screens
    can set (acknowledge, resolve, close) and re-read the derived status
    after each, and grep which of those states any UI writes: on #4858
    (2026-10-28) Acknowledge was the only QC dashboard action, the workplan
    counted only RESOLVED as cleared, and the tile stayed red for good.
    For a state the PR keeps beside a record (sign-offs, approvals, a
    review level), change the record from every other screen or endpoint
    that writes it (Results page Edit on a pending and on a released
    result, the legacy form save `POST /rest/AccessionValidation`), then
    re-read the state and try the next step: on #5073 (2026-11-13) both
    Required items came from this, a value edited after level 1 kept the
    old signature, and the legacy save released at level 1 of 2.
    For an audit or history view that takes a row's new value from the
    next row or from the record as it is now, change the same field
    afterwards through every other writer (grep the setter's callers) and
    re-read the trail: on #5202 (2026-11-26) an aliquot after a usage, and
    an order cancel after a disposal, wrote no history row, so the usage
    read "blank -> 3.000" and the disposal "-> Entered" (the Required item).
    For a check that parses generated output (a contract test reading a
    built `remoteEntry.js`, a lint over a bundle), run its logic against a
    real artifact with the target removed, not only the PR's fixture: on
    #5110 (2026-11-17) the fixture had one `import()` per expose, a real
    federation entry puts a `loadRemote` helper first, and deleting a page
    chunk still passed the check.
    For a change to where code loads a dependency from (a build preset, an
    SDK shipped as a `file:` link), copy the SDK to a scratch folder with no
    `node_modules` above it and load it against a module root with fake
    marker packages: the head must return the markers and the base must
    not. Run the PR's new test against the base file too (#5112,
    2026-11-17: its only assertion passed on the pre-fix `build.js`).
    For SDK type declarations or a `tsconfig.base.json` option, use the
    same layout with real packages: `git archive` the SDK (head and base)
    and the module branch into the scratchpad, symlink `core`, `npm ci
    --prefix`, then `tsc --noEmit` on head, on base, and on head with the
    option turned off by a scratch `tsconfig` that extends the module's;
    plant one wrong prop (`link: 42`) and import every new subpath with
    one valid and one wrong use (#5121, 2026-11-17: off, the wrong prop
    passed; on, TS2322; base, 39 errors).
    For a frontend contract or federation-runtime change, walk every
    shell/module pair the PR claims, old module on the new shell included:
    `git archive` the example module at its pre-change commit into the
    scratchpad, symlink its `core` to a `git archive upstream/develop
    frontend/packages/module-sdk`, `mvn -f <copy>/pom.xml package` (its
    `npm ci` links that SDK), back up `volume/modules/<id>.jar`, swap, restart
    the webapp, walk card, list, detail and one write, then restore (#5114,
    2026-11-17: "a 1.0 module keeps running" was claimed but never run; it
    held). After `docker start` of a stopped stack, restart the proxy before
    the first probe (memory `project_dev_stack_proxy_after_docker_start`).
    For a client-side cache the PR adds (a module-level Map, a hook that
    loads once), drive two cases: the data changes elsewhere in the same tab
    (`history.pushState` + `dispatchEvent(new PopStateEvent('popstate'))`
    to the editor and back, with a `window.__marker` proving no full
    reload), and the load fails once (patch `window.fetch` in
    `browser_evaluate` to answer 503 for that URL, then restore it and
    re-open). On #5007 (2026-11-10) both found the Required items: an
    unlink stayed invisible until reload, and one failure cached an empty
    Method list.
    The fetch-failure probe applies to every request a new UI reads, not
    only caches: `postToOpenElisServerJsonResponse` and its siblings call
    back with `{ error, status }` on a non-2xx answer, so code reading a
    field of the expected body throws (#5008, 2026-11-10: a 503 on the
    selection summary replaced the run view with the route error page).
    For a page with several sections saved separately (a Save per group or
    tab), leave an edit unsaved in one section, save another, and re-read
    the first; also fail one request of a multi-request save (patch
    `window.fetch` for that URL) and compare the toast with the stored rows
    (#5093, 2026-11-15: the reload wiped the other groups' edits, and a
    half-stored group was reported as not saved; both Required).
    For a stale-save or concurrency guard, make the two tabs save
    different values on a text field (a boolean toggle always lands on the
    other tab's value, so it cannot show whether the page reloaded), read
    the field after the refusal, then click Save once more and read the
    row. Also grep every other client of the guarded endpoint: a field
    the GET now returns may be posted back by a generic edit page that
    has no handler for the new status (#5094, 2026-11-16: the second
    click overwrote the other tab's text, and the Modify page of eight
    menus showed "Server error"; both Required).
    For a client loop that saves rows one after another (Save all, a batch
    release), hold an earlier row's save with `page.route`, edit every field
    of a queued row (value, note, referral, any draft), release, and read
    each request body: a save function captured when the loop started reads
    the drafts of that render (#5594, 2026-12-18: the queued row went out
    with its new value and its old note, and success wiped the new note; an
    outside reviewer found it after the independent review approved).
    For a new refusal on an existing endpoint (a hold, a gate answering
    409 or 403), trigger it from the screen, not only the API, and read
    the message shown: the client already branches on that status (the
    worklist reads any 409 without `waitingRun` as a stale edit). Then
    take each exit the other screens offer (Send for retest, Reject,
    Ignore) and check the record can move again (#5097, 2026-11-16: the
    author's API probe saw the right 409 text, the worklist said "updated
    by another user", and a retested held result could never be saved;
    the Required item).
    For a selection model with an "all in filter" mode, tick a row outside
    that filter after switching it (#5008: the click was dropped).
    For a server-side flag or range judgement, add a specimen-scoped range
    in the catalog and compare with the worklist's `normalRange` on
    `/rest/LogbookResults` (#5008: the run ignored the Plasma range).
    For a gate or count over an order's tests, remove a resulted test in
    the order editor and tick it again: the new analysis sits at revision 0
    under the cancelled revision 1, and `getMaxRevisionAnalysesBySample`
    hides it (#5021, 2026-11-11: a certificate issued with that test empty).
    For an import, run every validation the form enforces (a duplicate or
    taken id, a bad UUID) through a CSV row, preview then apply: a row that
    previews as New and applies as "rejected" with a generic reason is a
    finding (#5053, 2026-11-12: round one saw "The record was not saved" for a
    duplicate fhirId and left it out; round two reported it). Also put two
    new rows sharing one fresh unique value in the same file: a check that
    reads only the database previews both as New (#5059, 2026-11-12, the
    Required item).
    A row aimed at this laboratory (FHIR id rules) matches it only when the
    CSV type is one of its types; the dev DB's Test LIMS has none, so give it
    referralLab in the cloned DB first, or the row previews as New (#5059 r2).
    For a layout fix (grid spans, widths), measure every control's box with
    `browser_evaluate` on develop and the head at the reported width, at the
    breakpoint's lower edge (lg = 1056) and with the longest option selected
    in each select: on #5061 (2026-11-12) the date overlap was fixed but Days
    outstanding shrank to "Stu..." at 1280 and "A" at 1056. Try the
    alternative split in the scratch copy before suggesting it.
    For a new search with its own "not found" message, find a record that
    exists and then set each other filter that can hide it: if the response
    equals the one for a missing record, the message lies (#5024,
    2026-11-11: an Ineligible order under a Compliant filter read "No
    environmental order with lab number ...").
    For a change to how a step loads its record from the URL (`?order=`),
    besides refresh and deep link, reach the URL through history with an
    empty context (dashboard full load, open the order, breadcrumb back,
    reload, Back) and after New Order, then repeat with develop's files
    swapped in: on #5127 (2026-11-18) the first path rendered an empty page
    for good (develop: a blank Enter Order), the second matched develop.
    Never judge a flow on the author's fixtures alone: create one record
    through the screens a user uses (order entry, results, the Validation
    screen's "Validate & release") and drive it to the PR's screen. On
    #5025 (2026-11-11) the author's 096 had no release signature and showed
    Generate PDF; every normally validated order showed only "Reissue with
    Amendment" and printed `Am.1` for a report never issued.
    For analyzer, staging or run PRs, stage values from the shipped
    GeneXpert fixtures through the real Bridge (`activateShippedGeneXpert`
    + `sendGeneXpertFixture`, `cov-plus/positive` and `hivvl/quantified`):
    they carry dictionary calls (`result` = dictionary id, raw text
    beside it) and component-less main values. On #5038 (2026-11-12) the
    author's spec used single-component numeric tests; these two fixtures
    found both Required items ("POS" stored on a type D result; the viral
    load number never accepted). Scratch spec config: `locale: "en"` (the
    browser default renders "Analysers"), `expect: { timeout: 0 }` like
    the harness projects. If `dev-stack up` stops at the login wait, restart
    the proxy and rerun `dev-stack up --skip-build`: the GeneXpert mock is
    provisioned only after that wait.
    To turn staged values into stored results, use the run view: expand the
    row (`run-row-expand-<id>`) and click Accept in `panel-<analysisId>-primary`.
    The analyser import page holds a patient-mismatch row as
    `awaiting_placement` when its note was typed before an earlier Save on
    the same page (#5098 r3, 2026-11-16: three rows stuck, a second seed run).
    For incoming-order (electronic order, referral prefill) PRs, stage a
    real import from a remote FHIR server on the light stack: recipe in
    memory `incoming-order-walk-recipe` (UUID ids, owner fixed at boot,
    HAPI memory, letters-only names; #5042 lost four reboots to these).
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
- **The served WAR must match the head.** Compare the WAR's time with the
  head's last amend (`git reflog`); if older, redeploy per memory
  `project-dev-stack-redeploy-without-mkcert` (`mvn clean` breaks the
  single-file WAR mount, and `dev-stack up` needs mkcert or
  `DEV_STACK_TLS=self-signed`). On #4755 (2026-10-16) the stack served a
  WAR from before two amends. After a rebase or reset every commit carries
  the amend time, so the times prove nothing: unzip the PR's classes and
  `grep -rla <new method or message key>` them (#4771, 2026-10-20: a 09:18
  WAR held all of an 11:12 head's code).
- **Frontend-only PR: no stack of its own.** `git archive pr-N frontend`
  into `claude-work/prN`, symlink `node_modules`, write the light-stack Vite
  config with the proxy target set to the shared webapp's published 8443
  port (`docker ps`), and start Vite in the background; walk develop on
  `https://localhost` for the before (#5061, 2026-11-12: no container
  touched, the shared checkout left alone).
- **Shared stack already serving the PR (check first).** When the PR head
  is already on local develop and deployed, and `git diff <head> HEAD` shows
  that no later commit or working-tree change touches the PR's files or
  methods, walk the shared stack: confirm both contexts carry a PR-only
  symbol (`grep -c <newMethod>` on the class in `OpenELIS-Global` and
  `api#OpenELIS-Global`), or simply GET a new endpoint: a 404 settles it.
  Changeset rows in `databasechangelog` do not prove the served WAR (#5010,
  2026-11-10: rows from an earlier deploy, a WAR another session rebuilt
  without the PR). This avoids a second stack while another session
  runs testcontainers on 5 GB of free disk (#4694, 2026-10-12). Use
  `git show "${R}:<path>"` with braces: in zsh `$R:frontend` is a modifier
  even inside double quotes, so quoting alone fails (2026-12-02, #5308:
  five `git show "$R:frontend/..."` reads died as "pr-5308ontend").
  Take the path from `git diff --name-only <base>...pr-<N>` and paste it
  whole; a second "did not match any files" or "No such file" on the same
  file means the path is being built from the wrong root, not that the file
  moved (2026-12-29: ten tries at one `git show pr-5924:...` read, and
  `cat src/src/main/...` on #5854 r13).
  When the WAR predates the head's commit time, `cmp` every changed class
  (`find ... -name 'X.class' -o -name 'X$*.class'`, no zsh glob) from the
  isolated suite copy's `target/classes` against the unzipped WAR, plus the
  changed resources: 0 differences proves the stack serves the head (#4800,
  2026-10-21: 53 classes identical, no redeploy needed).
  Quicker first test: `find src/main -newer target/OpenELIS-Global.war`
  listing only test files means the WAR holds the head's code (#5073:
  the copied WAR then fed `light-stack-up.sh` with no rebuild).
- **Low disk, later commits on the PR's paths:** use memory
  `project_light_isolated_stack` (cloned DB in the shared Postgres, one extra
  webapp container, host Vite) instead of `dev-stack up`; it fit in 4 GB free
  next to another session's stack (#4700, 2026-10-13). After `git archive`
  and the WAR build, `claude-work/bin/light-stack-up.sh <N>` clones the DB,
  starts the webapp and writes the Vite config (#4713); tear it down with
  `claude-work/bin/teardown-light-stack.sh <N>`. The helper copies the shared
  webapp's env, mounts and networks (2026-10-26, #4824: a hand-written env
  failed on the keystore password and the installation encryption key).
  Mounts the shared webapp lacks (a module JAR directory and its cache) go in
  `EXTRA_MOUNTS="-v ..."`. Wait for a `docker restart` by counting
  "Server startup in" lines, not `docker logs --since`: that matched the
  previous boot and the probes hit a dead webapp (2026-11-03, #4924). Specs
  that seed through `docker exec psql` (`helpers/db-container.ts`) write to
  `clinlims`, not the clone: judge those by CI (critical-callback seeded the
  shared DB and failed on the clone).
  Under ~4 GB free, run the regression specs with `--workers=1`: two
  workers next to two stacks hung the Docker daemon and took the shared
  stack down (#4715, 2026-10-13; recovery in memory
  `project_docker_vm_readonly_kills_postgres`). Read the DB rows you need
  before teardown, in a call of their own.
  While specs run, arm a background guard that kills the run under 400 MB
  free (`df -m /`): a light-stack review fell from 4.4 GB to 719 MB
  (#4722, 2026-10-14).
  Every new `pr<N>-webapp` container explodes the WAR again in its own
  layer (about 2.5 GB of Docker VM growth): under ~5 GB free, boot once,
  drive config variants (an empty or other property) with a unit test in
  the copy, and `docker rm` the container as soon as the walk ends (#4831,
  2026-10-26: one env-variant reboot took 3.2 GB to 385 MB; `docker rm`
  gave 2.6 GB back).
- **How to clone and deploy the PR head.**

  ```bash
  N=<pr-number>
  git fetch upstream "+pull/$N/head:pr-$N"
  W=<work>/pr$N
  git worktree add "$W" "pr-$N"
  mvn -f "$W/pom.xml" clean install -DskipTests -Dmaven.test.skip=true
  # One extra webapp beside the shared stack: cloned database, host Vite.
  # With no shared stack running, first: scripts/dev-stack up --setup light
  # Absolute paths only, never `cd` (a cd chain prompts; 2026-10-13 log).
  <work>/bin/light-stack-up.sh "$N"
  ```

  Confirm the served build via
  `WEB-INF/classes/build.properties` and, for anything the PR removes,
  `unzip -l target/*.war | grep <Class>`. The recreated front-end container
  may 500 on `/src/index.jsx` because the dev image's `node_modules` lag
  `package.json`: that is the image, not the PR. Run `npm ci` inside the
  container and restart Vite; if the PR adds a dependency, add it with
  `npm install --no-save <dep>` the same way. After that, never recreate the
  front-end container again for a WAR change. If a long-lived volume trips an `onFail="HALT"` data gate,
  recreate the volume before concluding the PR is broken. When the review
  is done, run `teardown-light-stack.sh <N>` and then `git worktree prune`,
  so the shared stack still serves develop and the disk is clean.
- **Then test it, carefully, function by function.**
  - **Build two inventories from the effective diff before clicking
    anything**, and write them into the review notes as checklists: the
    *surface inventory* (every screen, menu entry, column, filter, field,
    modal, dialog, drawer, notification, empty and error state the diff
    touches, plus other screens reading the same data) and the *function
    inventory* (every function the PR adds or alters, in user terms, each
    with the action that exercises it, the expected on-screen result, the
    request it should send and the persisted state it should leave). One
    function is one row.
  - **Every row is clicked by hand through the Playwright MCP; a spec run
    never replaces one** (user instruction, 2026-10-15, after the #4410
    review left add cassette, add slide, the Deactivate dialog, the Show
    deactivated switch and the counts to the PR's own specs run from the CLI:
    "manually click through the screen by mcp playwright as i always say, no
    chances for a regression"). Running the Playwright specs is extra
    evidence on top of the hand walk, never instead of it, and that includes
    the author's own specs for the feature. A row only counts as exercised
    once you drove it yourself in the MCP browser and checked the screen,
    the request and the stored row. This applies equally to the rows of a
    fix you push onto the PR and to the regression matrix cells.
  - **UI through the Playwright MCP** (`browser_navigate`, `browser_click`,
    `browser_type`, `browser_select_option`, `browser_snapshot`,
    `browser_console_messages`, `browser_network_requests`,
    `browser_take_screenshot`): log in with the `.env` test credentials and
    walk every row, one action at a time (snapshot, act, snapshot, compare
    with the expected result), never chaining actions and checking only the
    end state. One browser call per tool block (§0); on #4858 a Batches
    tab click right after `browser_navigate` missed four times, so take a
    snapshot scoped with `target` (a tab panel, a `data-testid` tile) after
    each navigation and click by its refs: a full-page snapshot of a
    93-row table cost thousands of tokens per step. Leaving a form with
    unsaved edits (any order entry form, the batch entry setup) raises
    `beforeunload`, and `browser_navigate` waits the full 60 s before
    `browser_handle_dialog` can answer it (#5025; 2026-12-03, #5404 r1 and
    r2: six such waits). Leave a dirty form with `browser_run_code_unsafe`
    that calls `page.once('dialog', d => d.accept())` before `page.goto`,
    and read the new page in the next call, never by re-running (hub_walks).
    Legacy JSP pages (`/api/OpenELIS-Global/*`, the TB page) raise `alert()`
    from AJAX after a Tab, blur or save; a `browser_evaluate` sent before it
    is answered hangs for the MCP's whole idle timeout (2026-12-14, #5509 r2:
    30 min after Tab out of the lab number). After such an action take a
    scoped snapshot first and answer any modal state with
    `browser_handle_dialog`, then evaluate.
    Results entry saves one row per Save button, each with its own
    e-signature; a row left unsaved is not a dropped save. Seed setup data
    (orders, results) with a scratch spec instead: a config in the
    scratchpad with `testDir` there, `node_modules` symlinked from
    `frontend/`, the helpers imported by absolute path and an explicit login
    step (the saved storageState answered HTML). If `createSampleOrder`
    still fails there (#5077, 2026-11-15: "non-JSON response (HTTP 200)"
    after a manual login, four tries), run the PR's own spec in the
    `core-app` project instead: it seeds through the repo's auth setup, and
    its earlier tests leave records to probe (two clear level 1 rows there).
    Cover create *and* edit paths, every modal in both states
    (fresh, and opened on an existing record), every field round-tripped
    through a save and a reload, happy path and negative paths (invalid
    input, empty required field, duplicate, cancel, boundary value), each
    conditional branch forced to render, both sides of any role or config
    gate, empty states, and the flows adjacent to the change. Read the
    console and network panes after each step; a 4xx/5xx or a React error
    is a finding even when the screen looks right. `browser_file_upload`
    accepts only files under the product checkout: copy the CSV into its
    `.playwright-mcp` and delete it after (2026-11-12, #5053). Give
    `browser_take_screenshot` a bare filename (a scratchpad path is refused,
    #4728) and check where it landed: the MCP's root follows the session's
    cwd, so from the product checkout the PNG and the page/console files
    land in the repo root and its `.playwright-mcp` (#4831, 2026-10-26),
    and from `claude-work` in `claude-work/.playwright-mcp` (downloads such
    as `LH-*.pdf` too; #5525, 2026-12-15); move what you keep to
    `claude-work`. `session-cleanup.sh` deletes the `.playwright-mcp` files
    this session's transcript names, under both roots; never sweep
    them by a name glob or by time, since a parallel session writes there
    too (#5016, 2026-11-11: `LH-*.pdf` swept up three of the author's
    certificates), and never with an `rm` loop in Bash (a variable `rm`
    target prompted even in bypass mode, #5392). Repo-root PNGs are still
    yours to delete by name.
    Never pass `filename` to `browser_snapshot` (#4769).
  - **Regression matrix, on every live-tested PR** (user instruction,
    2026-09-26: as much live UI testing through the Playwright MCP as
    possible, every case scenario related to the changed files, so the PR
    breaks no existing workflow). Build it exactly as `resolve-issue` §3b
    describes: per changed file its consumers (grep imports and callers up
    to the screens, reports, exports and jobs), per consumer its workflows
    including the ones the PR description never mentions, per workflow its
    scenarios (happy, negative, lanes and variants, empty / existing /
    legacy data, roles and config gates on and off). Where the expected
    outcome is not obvious, drive the scenario on `upstream/develop` first
    so a change in behavior is attributable. For a frontend file, copy
    develop's version into the PR copy (Vite reloads it), walk a fresh
    record of the same kind, then restore it: on #5042 (2026-11-12) this
    showed a timing fix had exposed a stale-closure write elsewhere (the
    incoming order's requester survived on develop, lost on the PR, the
    Required item). Walk every cell in the
    browser, run the existing Playwright specs for those screens against
    the stack (rerun a failure alone with `--workers=1` before calling it:
    specs that flip site config clash when run in parallel, 2026-10-13
    #4704). Build the spec list with `find <dir> -name <spec>.spec.ts`, never a
    glob inside `$(...)`: in zsh a non-matching glob aborts the substitution,
    the list comes out empty and all 484 core-app specs start (#4717,
    2026-10-14), and record consumer -> workflow -> scenario -> expected ->
    observed. A difference the PR does not claim is a regression finding.
    When the PR changes how stored values are *read* (precedence, origin,
    fallback), grep every writer of those rows and drive each editor's
    save then reload: on #4800 (2026-10-21) Sample Acceptance and
    result-option renames still answered 200 but the new read order hid
    them, a regression no PR test covered.
    Wait for the run's end with an unanchored `grep -aE '[0-9]+ (passed|failed) \('`:
    the line reporter prefixes ANSI codes, so `^\s*N passed` never matched and
    the waiter ran to its timeout (#4720, 2026-10-14). Run specs without a
    `cd frontend && ...` chain (each one raised a permission request, #4728):
    `<repo>/frontend/node_modules/.bin/playwright test -c <repo>/frontend/playwright.config.ts ...`
    with `--output <scratchpad>/pw-out`. Never `rm -rf <repo>/frontend/test-results/*`:
    the checkout is shared, and on #4757 (2026-10-19) that deleted another
    session's failure artifacts. Before a run, rule out the known local
    blockers instead of spending the run on them:
    - On a dev-stack DB, specs that order through
      `createSampleOrder`/`orderTests` answer 500 on fixture provider
      `Person#9000002` (memory `project_local_e2e_ci_parity` item 4). Load the
      fixtures first, or judge those specs by CI.
    - For harness specs, read the author's latest run log in
      `claude-work/missions` and `curl -sk localhost:8085` (the analyzer mock).
      On #4757, `beforeAll` analyzer activation burned 600 s, the same failure
      the author's log already showed, and port 8085 refused.
    - Seeding setups (`participant-auth.setup.ts`) `docker exec` the DB by
      name: export `DB_CONTAINER` and `HARNESS_DB_CONTAINER` as
      `$COMPOSE_PROJECT_NAME-db.openelis.org-1` (from `scripts/dev-stack env`),
      or every spec is skipped behind a failed setup (#4769, 2026-10-20).
      On a light stack the helpers still `psql -d clinlims`, never
      `clinlims_pr<N>`: export nothing (that would seed the shared develop
      DB), run the PR's specs with `--no-deps`, and judge seeding specs by
      CI; light-stack-up.sh prints this (2026-12-25: both #5770 rounds lost
      a run to `No such container: openelisglobal-database`).

    Wait with Monitor (ground rule: no foreground `sleep`). Pass
    spec basenames as filters (`ogc-1483 ogc-1488`), not absolute paths: run
    from another cwd, absolute paths matched nothing ("No tests found", #4731).
    Use the full basename and check `--list` first: a bare `ogc-1507` also
    matched a `manual-only` seeding spec, which wrote an NCE to the shared DB
    (#4800, 2026-10-21).
    For every user-visible string the PR changes (toast, label, error text,
    or a raw key/code it now shows under a name), grep the old text in
    `frontend/playwright` (helpers and demo specs too) at read time, before
    the walk, and run each hit: #4731 changed a save toast that a vector seed
    helper and two CI demo specs still waited for; #4836 (2026-10-27) renamed
    the `pathology.stage.*.enabled` cells and two specs looking them up went
    red in CI, found only after the walk.
    When the PR tightens a save gate (a newly required field or test), read
    every spec that saves on that form (`grep -l "<route>"`, then the steps
    before its Save) and check each one meets the new requirement: the dev
    DB may never reach that Save (#5092, 2026-11-15: ogc-372 saved a vector
    order without a test; locally it stopped earlier on a missing Mosquito
    type, CI went red on the disabled Save).
    When the PR moves screens onto a shared component that changes
    behaviour (a wrapper replacing a library component), list the specs of
    every moved screen (`grep -l` each route) and grep them for the old
    behaviour (`toHaveValue("")` after an invalid `fill`, a cleared field, an
    old message) before the walk (#5095, 2026-11-16: 35 screens moved onto a
    DatePicker wrapper that keeps refused text; unified-results-filters-referral
    still expected it cleared and core 4/4 went red after an Approve draft).
  - **Typed numbers round-trip to the row.** After saving a number typed
    into a Carbon `NumberInput`, read the stored value: a handler that
    clamps state leaves the input showing the typed value (#4757,
    2026-10-19: aliquot typed 2, stored 0, on a tube with no quantity).
    For a decimal typed into a plain `TextInput`, also type `1,5` (French
    decimal) and `abc` and read the request body: `Number()` gives `NaN`,
    `JSON.stringify` sends `null`, and the value vanishes behind a success
    toast (#5047, 2026-11-12, the Required item).
    When a PR swaps a constrained native input (`datetime-local`, `type=date`)
    for a free-text one (Carbon `TimePicker`, a text date), type values the
    old control could not produce (`25:99`, `1430`) key by key, save, and
    read the row: on #5127 (2026-11-18) Received `25:99` stored the next day,
    `1430` dropped the date under a "saved" toast, Collected `1430` gave a
    bare 500 (the Required item). Check refusal messages with
    `pressSequentially`: `fill` + Enter clears a refused date silently.
  - **Unsaved state vanishing mid-walk:** check the Vite log for an `hmr
    update` of the file under test before calling it a bug. Opening the file
    elsewhere can fire one with no change, and it remounts the form (#5047:
    file mtime unchanged; the rows were re-entered and the walk went on).
  - **API** with the session cookie + `X-CSRF-Token` (the `csrf` field of
    `GET /api/OpenELIS-Global/session`; `source claude-work/bin/oe-probe.sh`
    gives `login <user> <pass>` and `call <METHOD> <path> [json]`, pointed
    at the dev-stack BASE_URL; `call` cuts output at 220 characters, so
    pipe JSON you parse through plain `curl -b $CJ -H "X-CSRF-Token: $T"`
    instead; an order save replayed with one sampleXML attribute changed
    goes through `claude-work/bin/sxml-probe.sh`, recipe in hub_walks):
    one call per function row that
    lives server-side, including the edge inputs the PR claims to handle
    and the invalid input each validation must reject. Assert the status,
    the body and the persisted row (a GET or `psql` in the database
    container through `claude-work/bin/oe-sql.sh "<sql>"`, one statement per
    call: with several it prints only the last result, which once read as
    "no row"; a `P="docker exec ... psql"; $P` string fails in zsh, #4858; run it, never `source` it: sourced, `${1:?sql}` aborts with "oe-sql.sh:7: 1: sql", 2026-11-03 #4912). A 200 is not proof; the row is. Snapshot the rows first
    and compare after each probe, and give every probe that might succeed
    a payload that is harmless if it does (each test's own data): on #4694
    an "omitted field" probe returned 200 and wiped two tests' ranges, and
    a later probe wrote one test's set onto another (2026-10-12). Also
    probe an omitted key, not only `null`: Jackson keeps a DTO's
    `= new ArrayList<>()` default, so the null check never fires.
    For every length limit, also send the maximum with spaces around it:
    a check on `trim().length()` over an untrimmed store passes it and the
    column answers 500 (#4722, 2026-10-14: Storage text, reagent unit).
    Also type one character past each text column's size into the form:
    with no `maxLength` and no server check it is a bare 500 (#4833,
    2026-10-27: a 31-character login showed "Oops, Server error").
    For a create form keyed by a unique value (login, code, name),
    double-click Save in the MCP (`doubleClick: true`) and count the rows:
    on #4833 two `login_user` rows landed in one millisecond and that
    login could neither sign in nor be opened in Modify User.
    For a numbered or versioned write (version N+1, a sequence per
    parent), fire two identical requests with `Promise.all`; for a state
    the PR derives (printed, amended, partial), drive the in-between
    states too (a released result sent back for correction, a batch that
    mixes ready and pending records). On #4753 (2026-10-16) these three
    probes found all three Required items; the happy paths all passed.
    For a queue, outbox or scheduled worker, queue more items than one
    batch against a slow target (an unroutable host such as
    `10.255.255.1`) and watch for two attempts on one item within less
    than the retry delay: the WAR runs two workers in one JVM, and on
    #4755 (2026-10-16) a 120 s lease over a 20-row batch let both send
    the same message.
    Inside `browser_run_code_unsafe`, `page.request` needs absolute URLs, and
    `require`, `URL` and `setTimeout` are undefined: a print clicked before
    such a line still happened (#4771); delay a route with
    `await page.waitForTimeout(300)` (#5109, 2026-11-17: a `setTimeout` delay
    threw in the handler and the route outlived the call); the
    one-browser-call hook denies them outside `page.evaluate` since
    2026-12-31. Fetch PDFs with curl by version id instead.
    Nothing survives between two calls (`globalThis` is fresh), so a race
    driven with a held `page.route` is held, checked and released in one
    call, ending with `unrouteAll`; a hold left open hangs that request for
    good (#4822, 2026-10-26: `__release is not a function`). The route
    itself does outlive the call: put `unrouteAll` in a `finally`, or a
    failed check leaves every later load of that URL answering the fake
    503 (#5069, 2026-11-13: a strict-mode locator error left the route on).
    **Never await a save's response inside `browser_run_code_unsafe`**
    (`waitForResponse` on a POST/PUT, then `click`): the MCP goes silent
    and the call dies after 30 minutes. Click Save with `browser_click`,
    then read the stored row with SQL or a GET (2026-11-03, #4925: the same
    Dictionary Add call hung twice and cost an hour although memory
    `project_playwright_second_context_hang` already said so). A
    `browser_run_code_unsafe` `filename` must sit under
    `<repo>/.playwright-mcp` (a scratchpad path is refused, #4926); delete
    it with the other session files, it may hold the test credentials.
  - **Printed reports:** click Generate in the MCP, take the `ReportPrint?...`
    URL from the popup, fetch it with `curl -k -b JSESSIONID=<from
    context.cookies()>` and read it with `claude-work/bin/pdftext.sh` (page
    count, size, text). The UI language switch calls `Home?lang=fr`, so the
    same cookie prints the French report. A referral save that answers 500
    with `UnknownHostException: fhir.openelis.org` in the log means the
    stack's FHIR container is stopped: start it, walk, stop it again (#4747,
    2026-10-15).
  - Lint and format exactly as CI does, from the PR copy:
    `npm --prefix <copy>/frontend run lint` (CI's `eslint --max-warnings=0
    playwright/`) and `npm --prefix <copy>/frontend run check-format`
    (CI's `prettier ./ --check`): `npm run` executes in the prefix folder,
    so `.prettierignore` and ESLint's base path apply. Absolute paths from
    another cwd gave two false findings (2026-12-14, #5509: prettier flagged
    `src/components/reports/...`, which CI's `reports/` ignore line skips,
    and ESLint said "File ignored because outside of base path");
    `npm --prefix frontend exec eslint` finds no files (2026-12-02, #5308).
  - Frontend unit tests: `npm --prefix frontend run test -- --run <file>`;
    `npm --prefix frontend exec vitest` runs from the caller's directory,
    misses the vitest config and fails every file (2026-10-12). Run it on
    the PR's tree, never the main checkout (that is develop: on #4933,
    2026-11-04, the stale menu test passed there and failed on the head):
    `git archive pr-<N> | tar -x -C <scratchpad>/pr<N>`, symlink
    `frontend/node_modules` from the main checkout. Archive the whole tree,
    not `pr-<N> frontend`: five files read outside `frontend/`
    (`scripts/analyzer-harness-*`, `scripts/ci-parity-project-policy`,
    `ConfiguredSideNav`, `legacyOutput`) and fail with ENOENT there
    (2026-11-17, #5104: 19 false failures, green from the full tree). For a `modula`-based
    PR copy develop's `vite.config.ts` over the copy's (it imports
    `@module-federation/vite`, which develop's node_modules lacks). Never
    `git checkout` anything in the shared checkout to do it. Python tests in
    the copy run without a `cd` chain:
    `python3 -m unittest discover -s <copy>/scripts/tests -p 'test_x.py'`
    (no `-t`: scripts/tests is not a package) (2026-11-04, #4940: `cd $S && python3 -m unittest` raised
    a permission request). Run `test_dev_stack.py` from the archived copy,
    not the main checkout: its untracked `.env` (`DEV_STACK_TLS=self-signed`)
    fails `test_domain_uses_public_standard_ingress_and_letsencrypt`
    (2026-11-17, #5103: not a PR defect).
  - **Module pages from the JAR when the proxy is in `--module` mode.** An
    earlier `up --module` leaves nginx answering the entry with a 307 to the
    module's Vite (`grep 5174 /etc/nginx/nginx.conf` in the proxy); if that
    Vite is gone, the module fails with RUNTIME-008. Route only the entry to
    Tomcat's published 8443 in `browser_run_code_unsafe` (`page.route` on
    `**/modules/<id>/remoteEntry.js`, `route.fetch` with every cookie of
    `context.cookies('https://localhost/api/OpenELIS-Global/modules/')`
    and `maxRedirects: 0`, `route.fulfill`); chunks and REST still go through
    the proxy. `unrouteAll` when done (2026-11-17, #5103). A bare
    `cookies('https://localhost')` returns nothing (the cookie's path is
    `/api/OpenELIS-Global`): Tomcat answered a LoginPage redirect and the
    browser was signed out (2026-11-17, #5117). Tomcat's context
    there is `/api/OpenELIS-Global`; `/OpenELIS-Global/...` 404s on
    everything. Any active route disables Playwright's HTTP cache, so for a
    cache or warm-load check drop the route and instead back up
    `projects/analyzer-harness/volume/nginx/nginx.conf`, delete the module's
    307 location, `nginx -s reload` in the proxy, measure, restore; add
    `performance.setResourceTimingBufferSize(20000)` via `addInitScript`
    (Vite dev files fill the 250-entry buffer). A JAR swap goes on the host
    in `<checkout>/volume/modules` (read-only in the container, `docker cp`
    fails), then `docker restart` (2026-11-17, #5108: the routed warm load
    showed full transfers, a false negative).
    `ogc-1637-module-assets` "warm reload ... no request" reads 0 module
    entries on a dev stack without `--module` because it never enlarges that
    buffer: a `length > 0` failure there is the buffer, not the cache; rerun
    it with develop's sources to attribute it (#5109, 2026-11-17).
  - **Compression or caching PRs: check BREACH on every secret-bearing body.**
    Legacy JSP pages are still served and gzip-eligible as `text/html`;
    `ResultValidation`, `LogbookResults`, `ReportConfiguration`,
    `PatientManagement` and `AnalyzerResults` echo a query parameter beside
    `banner.jsp`'s `_csrf`. Fetch a page and `/session` twice and compare the
    tokens: Spring Security 6 masks them per response, and that masking, not
    "only /session holds the token", is what makes compression safe
    (2026-11-17, #5103: the PR body's reasoning was wrong, the conclusion held).
  - For a config variant (an empty property, an env override), recreate only
    the webapp with `claude-work/bin/dev-stack-webapp-override.py <repo>
    <override.yml>` (#4880, 2026-10-29: plain compose on the harness files
    stops on LETSENCRYPT_DOMAIN) and walk both settings.
  - For a new config property, assert the key the server publishes on
    `/rest/configuration-properties`; for a Liquibase changeset, assert the
    `databasechangelog` row and the object it creates. Use a throwaway DB
    volume for fresh-boot/migration verification; leave shared data as found.
  Record expected vs observed for every row. A live result that contradicts
  the PR's tests is a finding: the mock agreed with the author. The review's
  verification line names what was walked and gives both tallies
  (functions inventoried / exercised / passed; regression scenarios listed
  / walked / passed); any row or cell not exercised is named as
  unverified. If the stack cannot be brought up, say so explicitly and do
  not Approve. A required live test that was skipped, or a function that
  failed live, rules out Approve. The prompt cannot waive the walk: "do not
  swap the WAR" leaves the `pr<N>` webapp beside the shared stack; "do not
  deploy" or "use the PR's screenshots and live notes" means Decision:
  Comment with the walk named as unverified, never Approve on the author's
  evidence (2026-12-30: #6005 and #6016 were approved with no browser call
  after such prompts; #6010 and #6023 rightly stayed at Comment).
- A PR last pushed days ago whose CI was re-run fails E2E with
  `container openelisglobal-webapp is unhealthy` on every shard: the re-run
  built its original merge ref, an old webapp against today's service
  images. Compare with other E2E runs of the same hour; if theirs are
  healthy, `gh pr update-branch <n>` and approve the new fork runs instead
  of re-running failed jobs (#4412, 2026-10-15).
- Attribute every failure: introduced by the PR, pre-existing on the base
  (prove with a base-branch run or blob comparison), or environmental.
  Before calling a red E2E spec a race, find the same spec in another PR's
  run against the same base (`workflow_run` runs all show `develop`; the log's
  `pr_number` names the PR): on #4824 it passed on #4721, so "<40.00" was the
  PR's regression (2026-10-26).
  A Playwright setup or spec that fails inside the app's own flow (login
  bounced to `/login`, "Failed to fetch" against localhost) is read from its
  trace before it is called environmental:
  `claude-work/bin/pw-trace.py <run-id> <project>-traces-<shard> --test <name>`
  prints the failed steps, console errors and each request with its timing
  and session cookies (#5413 r1, 2026-12-04: the trace showed a sign-in race
  within 15 minutes, while the author had rerun the shard as a flake and
  lost an hour).
  CI E2E logs print failing specs only, so a spec missing from a green log
  proves nothing. A PR that adds or removes a spec reshuffles the shards: for
  a red spec outside the diff, diff `playwright test --list --shard=k/4`
  with and without the PR (git archive both refs, symlinked node_modules) to
  find the spec it used to share a shard with (#4720, 2026-10-14: ogc-1423
  relied on ogc-1420 refreshing a cached list; memory
  `project_e2e_shard_order_dependency`). The backend has the same trap: a
  new test class that errors in one shard and passes alone depends on seed
  rows an earlier fixture truncated. List every seed table its code path
  reads, then replay the classes the shard log ran before it (`Running
  org...` lines) in front of it with `overlay-test.sh` and
  `-Dsurefire.runOrder=alphabetical` when they sort first; fix all the
  tables in one commit and show the PR head failing in that order (#5496,
  2026-12-14: a one-polluter replay found two of three tables; memory
  `project_test_fixtures_replace_system_role`). A failure that repeats on a
  rerun of the failed jobs is not a flake. Once a run is rerun, `runs/<id>/jobs` lists only the
  latest attempt: read `runs/<id>/attempts/1/jobs`, and fetch each 15 MB job
  log in its own `run_in_background` call (#5098 r3: a two-log loop hit the
  10-minute limit). Take the run and job ids as two `grep -oE` matches,
  never a nested `${${R#runs/}%%/*}` expansion: that raised a permission
  prompt in bypass mode (2026-12-02, review-all-prs session f7fd60a6).
  For a test-only PR whose spec accepts any 4xx, add a log-only
  `console.log` of the response body to archived head and base copies of
  the spec and run both: the body names the field that refused (#5308: the
  base refusal also named `nextVisitDate`, so the test passed for a second
  reason).

### openelis-docker pull requests

Run the PR's own compose on fresh volumes with non-default `.env` values and
build the package; recipe in memory `project-openelis-docker-review-recipe`.
Its webapp has no healthcheck: wait on the "Server startup in" log line, not
`.State.Health.Status` (2026-10-16, #60: a health wait ran 10 minutes to its
timeout). Drive every recovery step the README or `.env` comments document
(re-pair, volume loss) on the image the package ships, and probe each bind
mount a non-root container writes to with a root-owned named volume:
Docker Desktop hides Linux ownership (2026-10-26, #61: the documented re-pair
did nothing on 3.3.0, and the Bridge, uid 9257, could not create import
folders on Linux). Run a release workflow's steps against the inputs it
meets after merge (an existing tag checks out that tag's old files and
scripts), not only the PR head (2026-10-26, #61: pin-versions.sh stops on the
3.3.0 tag, which has no Bridge service, so the rerun the PR asks for fails).
For a proxy or forwarded-header change, test the conf in small containers on
the dev-stack network (the proxy image with the PR conf, plus the 3.3.0 conf
for comparison) and put one gateway nginx in front per documented style: Host
kept, Host rewritten with X-Forwarded-Host (Apache's default), `Forwarded`,
and TLS ended at the gateway with plain HTTP upstream. Compare each redirect's
Location (2026-10-27, #62: only the Apache style failed, the Required item).
The same applies to an OpenELIS-Global-2 PR that changes forwarded headers
or makes ports configurable. Also curl the proxy's HTTP port: a
`return 301 https://$host...` drops a non-default HTTPS port (2026-10-27,
#4841: the redirect still went to 443, the Required item; #62 had templated it).

### Design-document pull requests

A design doc skips the live walk but not verification. Fan one reader out on
its `[confirmed]` citations (counts, paths, lines, PR history), then probe
live each premise a phase depends on: on #4865 (2026-10-28) the dev stack's
JSESSIONID (no SameSite) proved the WAR's `META-INF/context.xml` unread, so
the planned `PostResources` mount had the wrong file, and
`PERMISSION_MODULE_PREFIXES` showed module permission keys never reach
`/session`. Re-count any number a reader gives before citing it (its
"200 properties" was 153).

### Docs and IG pull requests

For the FHIR IG repo, a green build job is not enough: read the IG Publisher
QA line in the build log (`Errors: N, Warnings: N, Info: N, Broken Links: N`)
and compare it with the last clean build on main. Errors or broken links are
Required; new warnings need an explanation. Check every changed profile
comment and every removed Known Issue against the code on develop
(2026-10-12: #21 shipped 1 error and 1 broken link behind a green job).

## 4. Inline comments

- Only where actionable and anchored to a specific line: what's wrong, why it
  matters (failure scenario), and the expected shape of the fix when useful.
  The line must sit inside a diff hunk (GitHub answers 422 "Line could not
  be resolved" otherwise); for unchanged code, anchor on the nearest
  changed line and name the other line in the text (#5073, 2026-11-13).
- Short, direct, respectful — **one or two sentences per comment, three at
  most**: what goes wrong for the user, then the fix. Plain words, one code snippet only when it shows the fix. No style nits unless
  they materially affect correctness, readability, or consistency with the
  file's own conventions.
- **Write to the person, about the code.** State what you observed and the
  consequence, and leave the fix to them unless the shape is genuinely
  useful. Where something is a judgement call rather than a defect, ask
  ("worth confirming with X?") instead of instructing. Never imply
  carelessness, never pile on once a point is made, and do not leave a
  comment whose only content is that you would have written it differently.
- **A suggestion about a file outside the diff** (a follow-up, a "gap remains")
  names that file's role only after checking it: who runs it, which docs
  point at it, which workflow consumes it. (2026-10-15: #4724 follow-up said to
  point `docker-compose.yml`, the deployment compose, at `-dev` images; user:
  "is docker-compose.yml the dev compose file ??", a correction was posted.)
- **Budget your comments.** Ten inline notes on one PR reads as a takedown
  however politely each is worded. Keep the ones that change what someone
  does; drop the rest, or roll several small ones into a single line in
  Optional improvements.
- If you also push fixes to the PR (only when asked or when it's your role on
  that PR), reply to each thread with what you did — and never resolve
  threads you didn't act on.

## 5. Submit the review

Write it the way a colleague would: a short opening sentence in plain words,
then the findings. The `Decision:` line and the footer line exist only in
the self-review case from §0; drop both entirely when reviewing someone
else's PR as mozzy11.

```
Decision: Approve / Request changes / Comment   <- self-review only

[One or two plain sentences: your overall take and what you saw working,
e.g. "I walked order entry through to the report and it works well."]

Required changes:
- [Only blocking items, if any: one sentence each]

Optional improvements:
- [Only useful non-blocking items, if any: one sentence each, at most three]

Tested: [one line: what you walked, then anything important you could not check]

[Labelled screenshots, only when they help: rule below]

Generated by Claude Reviewer   <- self-review only
```

- **Keep it short** (user, 2026-12-28: reviews of 320 to 340 words, #5841
  and #5848, were too long to read). Aim for 60 to 120 words. The limit is
  150, or 200 with a Required changes section; images and their labels do
  not count. Check every body before posting:
  `python3 -I <skill>/scripts/check_review.py <file>`. Write that file with
  a quoted heredoc (`<<'EOF'`) or python, never by echoing the body on the
  command line: a degree sign or any non-ASCII character in a zsh command
  line dies as "character not in range" after the body is already composed
  (2026-12-29, #5854 r12).
  - One finding is one sentence: what the user sees go wrong, and when. The
    cause, file and fix go in its inline comment; do not say it twice.
  - Never drop a Required item to fit: shorten its wording and move its
    detail inline. Cut the praise, the test detail and the weakest optional
    items first.
  - Leave out test counts, inversion runs, lists of passing scenarios, ids,
    SQL and local setup trouble. Put them in
    `claude-work/reviews/pr<N>-evidence.md`. Name one only when it is the
    finding.
  - Write it as you would say it to the author: contractions, everyday
    words, short sentences, no report language. Read it once as the author: anything
    that needs a second read gets rewritten.
  - #5848, from 320 words to about 80:

    ```
    Decision: Request changes

    Consent ticks save, reopen and show in the audit trail correctly. Three
    cases still message a patient wrongly.

    Required changes:
    - Changing the patient on an order keeps the first patient's ticks.
    - An order saved before any test is added never asks for consent, but
      the email still goes out.
    - A lab-wide template that names the test now sends "Your  result is ."

    Optional improvements:
    - The "no phone number" warning ignores mobile numbers.

    Tested: order entry, Modify Order and the audit trail in the browser. SMS was not tested.

    Generated by Claude Reviewer
    ```

- **Label every screenshot** (user, 2026-12-28: "properly label it, if it's
  login page, creating an order"). The label is visible bold text above the
  image, in the form `<Screen>: <what it shows>`, using the screen's name in
  the app: `Login page: error after a wrong password`, `Add Order, before:
  no warning when the sample type is missing`. Never "Screenshot 1", a file
  name, or alt text alone, which readers do not see. Keep it under about 12
  words, one screen per image, in the order a user meets them.
  `review-all-prs/scripts/pr_screens.py` hosts the images, writes the labels
  and refuses one without a screen name.

- Write the draft to `claude-work/reviews/pr<N>-review.md` (a later
  round to `pr<N>-review-r<k>.md`, so round one's text stays), not the
  scratchpad and not `claude-work/pr<N>` (the light-stack teardown deletes
  that copy, 2026-11-10 #5008), so it survives a reboot. If GitHub is unreachable (only github.com times out
  while other hosts answer), report the draft path and stop; do not burn a
  two-hour waiter on a blocked network (2026-11-09: #5003's review waited
  2 h on an api.github.com outage and was posted from a later session).
- **The footer is for self-reviews only, without exception** (user
  instruction, 2026-10-07). A review of anyone else's PR never carries it,
  or anything else hinting at Claude, an assistant or a template: it should
  read as a natural review written by mozzy11.

- **A verdict label only where the action is impossible** (user
  instruction, 2026-10-07). On someone else's PR, never write "Decision:
  ...", "Verdict:", "Status:" or any similar line, in the body or an inline
  comment: the GitHub action you take is the verdict, and the body just
  reads like normal review comments. Only on a self-review, where GitHub
  blocks approve and request-changes, does the body open with
  `Decision: Approve`, `Decision: Request changes` or `Decision: Comment`
  (see below).
- Required and Optional lists only when non-empty (drop the heading
  otherwise). A clean Approve is two or three sentences and the Tested line.
- **Small PRs are fixed, not sent back** (user, 2026-11-30): a PR that is
  not a big feature (a bug fix, typo, refactor, test or minor improvement)
  never gets Request changes. Push the fix for every finding to its branch
  yourself (failing-first test and live walk as §3 requires for your own
  lines), reply on and resolve the threads, and Approve naming what you
  changed; the merge follows on green (review-all-prs §2a step 4). Request
  changes only on a big feature (new workflow, screen or schema). On a
  self-review, push nothing: the author's session addresses the review
  (resolve-issue §7), so write the finding with its evidence as an
  Optional item or inline comment, say it is worth closing in this PR,
  and keep `Decision: Approve` (2026-12-04, #5405: a probe showed
  `formatResultForDisplay` still joined every component's selections).
- Verdict rules, applied only after the three blocking questions in §0:
  **Request changes** for a regression on a shipped screen, data loss or
  corruption, a security hole, a crash, missing tests on changed behaviour,
  or **any function that failed the live UI/API walk** — and only when the
  item survives those three questions. **Comment** for everything else that
  is worth saying, including disclosed design decisions you would argue
  differently, polish, and questions for whoever owns the ticket; this is the
  common verdict and it is not a soft option. **Approve** when you have
  verified, not assumed, that CI is green, nothing blocking remains, and,
  where §3 required a live test, every row of the function inventory was
  exercised in the browser and via the API and passed, and every cell of
  the regression matrix was walked with no unexplained change from develop. A required live test
  that was skipped or could not be completed never yields Approve.
- **Before you submit, re-read your own Required section and cut it down.**
  For each item ask whether you would genuinely hold a colleague's work over
  it. If the honest answer is no, move it to Optional. An empty Required
  section on a well-built PR is the expected result, not a failure to find
  anything.
- **Say what works, first and specifically**, in one sentence of the
  opening, before any concern: the author needs to know their work was
  actually exercised.
- The `Tested:` line names what you ran, in one or two short sentences, and
  any important gap (something you only read, or could not reach). The full
  tally (inventoried / exercised / passed) goes in the evidence file and
  your final message to the caller.
- No signature of any kind on someone else's PR (§0 Authorship). In the
  self-review case the only attribution is the `Generated by Claude
  Reviewer` footer, as the last line; inline comments carry no tag.
- **Submit it as the action itself** (user instruction, 2026-10-07). On
  someone else's PR the verdict is the review event, never a line of text:
  - Request changes → `gh pr review <n> --repo <owner/repo>
    --request-changes --body-file <file>`
  - Approve → `gh pr review <n> --repo <owner/repo> --approve --body-file
    <file>`
  - Comment → `gh pr review <n> --repo <owner/repo> --comment --body-file
    <file>`
  Build the review JSON with every comment body inside a quoted heredoc
  (`<<'EOF'`) or read from a file, never in an unquoted one: there the shell
  ran each backticked identifier as a command and posted the inline comments
  with every code span blank, fixed by `PATCH pulls/comments/<id>`
  (2026-11-12, #5062). Read the posted comments back before reporting.
  Inline comments ride along in the same review (pending review via the
  API, then submit it with the matching `event`: `REQUEST_CHANGES`,
  `APPROVE` or `COMMENT`). Read `headRefOid` again in the same call that
  posts, and if it moved past the sha you reviewed, diff the two and fix the
  body first: on #4769 (2026-10-20) an amend landed seconds before the post,
  a Required item was already fixed, and a correction review was needed.
- **Self-review exception, forced by GitHub.** GitHub refuses approve and
  request-changes on your own PR (422 "Can not approve/request changes on
  your own pull request"), so on mozzy11's own PR submit with `--comment`
  (event `COMMENT`) and put the verdict in the body's first line as
  `Decision: Approve`, `Decision: Request changes` or `Decision: Comment`,
  with the `Generated by Claude Reviewer` footer as the last line. Do not
  try the other events first on a self-review; you already know they fail.
  If GitHub ever refuses the action on someone else's PR for another
  reason, the same fallback applies: comment event plus the `Decision:`
  line, but **never** the footer; that review is still plain mozzy11.
- **Tell the caller in your final message.** End your session output with
  one plain line naming the verdict you applied (approved / requested
  changes / commented) so a calling pipeline can read it from the log.
- Merging afterwards is a separate, explicitly-instructed act — never part of
  the review itself. When told "merge", bypass rules and merge at once (see
  memory `merge-means-now-admin-bypass`). A PR in a native GitHub stack
  (`gh api repos/<o>/<r>/pulls/<n> --jq .stack` is set) can only merge with
  everything below it: run `claude-work/bin/merge-stack-rebase.sh` (records
  heads, moves each next branch onto develop past its squashed parent,
  merge-async with `bypass_rules`, bottom-up).
  A plain stack (each PR's base is develop, but it carries the PR below)
  needs no force push after the lower PR squash-merges as D: build
  `X = git commit-tree D^{tree} -p D -p <lower PR's final head>`, then
  `T = git merge-tree --write-tree X <upper head>`, compare the
  `-`/`+` lines of `old-base..upper` with `D..T` (identical = nothing lost),
  and push `git commit-tree T -p <upper head> -p D` to the upper branch
  (#4969/#4992/#5004, 2026-11-11: both merges clean, 46 and 69 files).
  Merge a companion deployment PR (openelis-docker config) only after the
  product PR it serves; the user asked for that order after #76 went in first.

## Docker teardown (after each PR's test, and before the retro)

Docker here has 7.6 GB and is shared with other sessions, so every stack this
session started is removed before it ends (user instruction, 2026-10-12):
- **Rule: everything extra to the default dev stack is deleted once it has
  been used** (user, 2026-12-22: "anything extra apart from the default
  dev stack must be removed and cleared including images, containers,
  volumes, cache"). The default dev stack (`oe2-*-dev`, with its develop
  images, base images, containers and volumes) stays. Once the review is
  posted, before the next PR, run `teardown-light-stack.sh <N>` or
  `teardown-stack.sh <copy>`. Then `docker rmi` every extra image pulled
  or built for the test (a release tag, a third-party image, a test
  build), and run `docker builder prune -af` once no build is running.
  Stopped containers, their volumes and networks, cloned databases and
  copies all go, and nothing is kept for a later run. Only items a live
  peer session or a running container still uses stay. (pr1802-webapp
  had sat stopped for 46 h with `clinlims_pr1802` and a 1.1 GB copy.)
- **Register everything the moment you create it** (user instruction,
  2026-10-15: "as soon as a session completes its work, it cleans up the
  containers and volumes, data inserted, just not to fill up the memory"):
  `claude-work/bin/session-track.sh <kind> <value>` for every stack
  (`stack <copy-dir|project>`), container, cloned database
  (`db <container>/<name>`), claude-work copy or scratch dir (`dir`), local
  branch (`branch`) and long-running process such as Vite
  (`process <pkill pattern>`). `light-stack-up.sh` registers its own. Test
  data goes into a registered cloned database or an isolated stack, never
  the shared database.
- **When the work is done, run `claude-work/bin/session-cleanup.sh`** (no
  argument; it reads `CLAUDE_CODE_SESSION_ID`). It removes the registered
  items newest first, then prunes unused anonymous volumes (testcontainers
  leftovers), dangling images and the build cache when no build is
  running; named volumes and other sessions' items are never touched. The SessionEnd hook runs the same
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
- Never tear down the shared `openelisglobal-*` stack or another session's
  project; restart any shared container you stopped for memory. Exception:
  a user-requested teardown: check peers, then run `scripts/dev-stack down
  --volumes --yes` yourself, never hand the user the command (2026-12-03).
- Report the teardown in the final message (projects removed, containers
  left = 0, free disk).

## Retro (always, after the review is posted)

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
