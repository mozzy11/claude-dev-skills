# Skill changelog

## 2026-12-31 retro of a4efc26c (resolve-by-criteria campaign, from the 2026-12-26 retro at 17:39Z, reviewed through 2026-12-31T18:50Z, still running) and the queue: 15 headless review-pr rounds (#5985 f4bda1a6, #5999 ad21fbe6 0ea4e025, #6005 cefa1c2e, #6010 cd9cdb53 0d3e9819, #6016 be73b745, #6023 c6dd3b06 465024a7, #6028 r1-r5 4db542a9 1aa2e45f 94a5d8dd 3778a745 ff855452, #6036 cb1fd52a), Talk reply 49166ecd; d806adcf dropped (retro in-session)
- resolve-issue §7, resolve-by-criteria §3e condition 3, review-pr §3: the reviewer's prompt sets no limits on its testing ("do not deploy", "use the PR's screenshots and live notes", "review only commit X", digests, questions); review-pr deploys its own `pr<N>` webapp beside the shared stack; a review that did not walk a UI change does not count for the merge, and a reviewer never approves on the author's evidence. Evidence: #6005 and #6016 were approved with no browser call after "rely on the PR's live-walk evidence for the UI" and "use the PR's screenshots and live notes for the UI"; #6010 and #6023 merged on "Decision: Comment" reviews that said "You ruled out a WAR swap, and the disk was too full for a separate stack" and "It isn't an Approve because I didn't walk the screens myself"; #6028's round 5 prompt ran to 6,000 characters.
- resolve-by-criteria §3f and resolve-issue §8: an included epic moves to In Progress with its first slice's draft PR and stays there until its last slice merges. Evidence: the user, "it was 7 since like last thursday , how comes you close issues but am still still seing 7 issues under backlog yet youre working" (12-28, 11 OGC-1506 slices merged in Backlog); the rule lived only in memory and OGC-1200, OGC-527 and OGC-1111 got comment-only slices again on 12-29 and 12-30. Memory feedback_jira_status_right_after_merge and the campaign handoff note updated (the three epics are still in Backlog: the next resume moves them).
- resolve-issue status rule: every mid-turn question is answered by name, a request's outcome is restated in the last message the user sees, and a loop tick after an answer repeats its first line. Evidence: "you havent replied to this" (12-28, the OGC-1821 answer sat under walk notes and a tick status); "what waittign with the pending Prs", "like what the issues", "how can we get them merge overnight" (12-30) got three shard notes and no answer. Memory feedback_proactive_status_updates updated.
- resolve-issue §7: a review fix that changes which rows a step sees is walked through every reader of those rows before the next round. Evidence: #6028 took five rounds; rounds 2 to 4 each found the gap the previous fix opened in another reader of the aliquot rows (Sample Check acceptance, resample and reject, the microbiology case).
- `claude-work/hooks/one-browser-call.py` (+ `test_one_browser_call.py`): denies `browser_run_code_unsafe` code that calls setTimeout, setInterval, require, URL or Buffer outside a page-side body (evaluate, waitForFunction, addInitScript, $eval); `/* globals-ok */` skips it. Evidence: the rule was in resolve-issue and review-pr, yet a4efc26c sent 52 such calls since 12-06; 38 threw ReferenceError and 14 failed silently in a route handler or response predicate. A replay over its 4,599 run_code calls denies exactly those 52. resolve-issue and review-pr name the hook.
- New `claude-work/bin/rm-copies.sh <abs dir>...` (resolve-issue backend suites line): stops processes still running in a copy (never its own parent shells), keeps a dir another clone borrows objects from, removes the rest, refuses paths outside claude-work/iso, claude-work/run and the scratchpad. Evidence: the permission-log line (a4efc26c 19:23, `kill 766 868 869; ...; C=<iso>; for d in copy-r5-inv2 ...; rm -rf $C/$d`), after `rm -rf` chains in the log on 12-14, 12-18, 12-23, 12-25 and 12-28. Tested on scratch dirs (live process stopped, borrowed dir kept, refusals).
- Memory: project_servlet_urls_spa_bounce gains the REST paths for walk scripts (six order-seeding run_code calls on 12-27 to 29 posted to `/api/OpenELIS-Global/SamplePatientEntry` without `rest/` and parsed HTML); hub_ci gains the superseded-run cancel trap (without `event=push` the develop-sha filter matched #5988's and #5854's E2E executors).
- Applied in-session, no CHANGELOG entry until now: f9b267f (12-28, the user's "you should always run the light dev stack unless you need the fhir server. please update the skill"). The 12-29/30 no-rebase merges were temporary by the user's words ("this is not an update in skill"), and the parallel-issue grant is in memory feedback_branching_user_controls.
- Queue: the headless reviews had no user correction; they were read for the prompt evidence above. 49166ecd had no errors. All 17 lines dropped. Permission log: the a4efc26c line above, plus one from this retro's own helper test (a fake clone's `.git/objects/info/alternates`, a protected path; nothing to silence). Log cleared.

## 2026-12-31 retro of the 27 queued sessions (2026-12-28 to 31: headless review-pr rounds of #5854 r7 to r13, #5924, #5944, #5948, #5952, #5954, #5968, #5988, #5990, plus the Talk reply of thread 2612) and d806adcf (#5990 r3, in-session)

- review-pr §0: the one-browser-call hook denies an action and its own reading in one block most often (click or navigate, then console_messages, take_screenshot, evaluate or run_code). Evidence: ten denials across nine of these rounds, and one more in d806adcf.
- review-pr §3: take a PR file's path from `git diff --name-only <base>...pr-<N>`; a second "did not match any files" means the path is built from the wrong root. Evidence: ten tries at one `git show pr-5924:...` read; `cat src/src/main/...` on #5854 r13.
- review-pr §0: no `Q=<helper>; $Q` chain; the container goes in an inline `OE_DB_CONTAINER=` prefix. Evidence: that chain retried six times on #5854 r13.
- review-pr §5: compose a review body with a quoted heredoc or python, never echoed on the command line. Evidence: `(eval):33: character not in range` on a body with a degree sign, #5854 r12, after the text was already written.
- Memory hub_walks: a `page.route` armed after a component cached its list never fires (two probes on #5990 r3 read the cached list as proof); a `beforeunload` inside `run_code` loses the return but not the run, so re-read before repeating a write.
- Queue: all 27 lines dropped, none had a user correction. Permission log: one line, a `gh` call already allowed; cleared.

## 2026-12-30 f25e0123 (found while monitoring)
- review-all-prs `monitor_approved.py`: a pass that loses GitHub is reported and tried again at the next pass instead of ending the watch. Evidence: one connection reset at 08:46Z stopped the monitor, and no approved PR was merged until 16:28Z.

## 2026-12-30 f25e0123 (user correction)
- review-all-prs §6b: the one update without a later refresh is temporary, limited to the PRs listed in `monitor.backlog` (`policy.in_backlog`, tested); all others keep the freshness rule and `max_running` 10. Evidence: the user, "dont create the no rebase as a rule, its just a temporaly fix to clear the current backlog".

## 2026-12-29 f25e0123 (user instruction)
- review-all-prs §6b: an approved PR is updated onto develop once (`monitor.updated_since`, `policy.updated_once`, tested), then merges on green without another update; `max_running` 10 to 200. Evidence: the user, "rebase all the approved PRs ... once ... just merge all of them without rebasing each of them after a merge".

## 2026-12-29 f25e0123 (found while monitoring)
- `merge-approved` and the approved-PR monitor find approvals through `policy.standing_approval` (tested) instead of GitHub's `latestReviews`, which drops an approval once its reviewer comments again or is asked for another review. Evidence: #5617 and #5590 had left the list with their approvals standing.

## 2026-12-28 e48aea (user instruction, Talk thread 2612)
- review-all-prs §6b, new `scripts/monitor_approved.py` (rules in `policy.monitor_step`, tested): every approved PR is followed in the session until it merges. Evidence: the user, "do you ever follow up the previous approved Prs to ensure their ci runs ??" and "the session should run contiounlys"; 153 approved PRs were open, 43 of them red only from runs cancelled a week before.
- review-all-prs §2a: no more CI waves after a review; at most ten approved PRs in flight, a green one is never refreshed. Evidence: #5886, about 100 refreshed at once and a queue of 440 runs.

## 2026-12-28 queue scan before a Talk reply: headless review-pr #5854 r6 (0ef3bd24), Talk reply thread 2533 (a5ec4a0c)
- No skill change. Signals scanned, transcripts not read in full; no user correction in either. The one blocked call was the hook that allows one browser call per tool block. Permission log empty.

## 2026-12-28 queue scan before a Talk reply: 03b15014 (thread 2608), 4a132711 (thread 2629)
- No further skill change. Signals scanned, transcripts not read in full; every user correction in them is already in the two entries below, applied in-session.
- Permission log: two `cd <dir>; ...` chains the rules already forbid (use `git -C`). Log cleared.

## 2026-12-28 (user instruction, Talk thread 2608)
- reply-openelis-talk §1: every post, screenshot, attachment and link is opened before drafting; new `scripts/fetch_thread.py` downloads them and lists what to open. Evidence: the first reply went out with none of the six screenshots opened; the user, "you must read each and eeyr thing on the talk post".
- reply-openelis-talk §1: fetch the thread again before a revision. Evidence: the first draft was already posted when the user asked for a new one.

## 2026-12-28 500158251807 (user instruction, Talk thread 2629)
- reply-openelis-talk §3: open in full every class and folder the thread and its issue name before drafting, siblings and admin half included; quantity words need a count. Evidence: the user, "have you read the entire issue and the formfields"; the first draft left out `AdminFormFields` and said "a few" for more than ten fields.
- reply-openelis-talk §6: every revision is the whole reply again, never edits to merge. Evidence: the user, "give me one response please".

## 2026-12-28 queue scan before a Talk reply: headless review-pr #5872 (bddfbe24), #5854 r5 (c327d5c7)
- No skill change. Signals scanned, transcripts not read in full; no user correction in either. The tool errors are CI log output and two one-off Playwright walk errors.

## 2026-12-28 f25e0123 (review-all-prs run 20261228-113105, reviewed through 2026-12-28T13:45Z) and headless review-pr #5854 r4 (7868fcd2)
- `prs.py review --event approve` refuses while the ledger holds an open issue on the PR (`policy.open_issues`, tested). Evidence: #5603 was approved with I2, a product decision, still open; the approval had to be dismissed.
- `prs.py merge-approved` skips a PR with an open ledger issue: #5371 and #5444 still carried an approval from before their issue was found, and green CI alone would have merged them.
- `red_checks.py classify` reads four PRs at a time (19 PRs outlasted a 280 s limit) and knows Playwright's failure summary: #5652's own two failing specs were called INFRA.
- `kick_ci.py` no longer waits five minutes for a new head when the branch already holds develop (1700985).
- review-all-prs §7: `undecided.py --decide` may run beside a kick wave, since `prs.py` locks per command.
- Memory hub_walks: how to run a repository Playwright spec on a light stack.
- No change from 7868fcd2 (scanned, no user correction). Permission log: two chains the rules already forbid (`cp ... && sed`, `cd ... && rm -rf ./*`). Log and queue cleared.

## 2026-12-28 queue scan before a review-all-prs run: headless review-pr #5849 r1-r2 (3c08daef, c72766a2), #5854 r1-r3 (ff470b07, b2eba538, bd4adcde); 157f6082 dropped (retro in-session, nothing after its sixth instruction)
- No skill change. The five reviews were scanned, not read in full; none shows a user correction. The one error in two sessions (SSL error on the light stack's Vite port after a signed-out request is redirected to https) is already in memory project_light_isolated_stack.
- Permission log: four chains the rules already forbid (scratchpad and work-file `rm -rf`, `F=...; ${=F}`, `cd <dir>; ...`). Log cleared.

## 2026-12-28 157f6082 (sixth user instruction: one exception to never-ask)
- The seven skills that run code or touch servers: ask before changing a remote test server or remote database server, and only then. Reads, local stacks, GitHub, Jira and CI deploys after a merge need no question; a headless run leaves the change undone. Evidence: the user, "only ask if we are makong changes to a remote test sever or db sever".

## 2026-12-28 157f6082 (fifth user instruction: never ask, pick the clone)
- `shared/paths.py` never stops on several clones: it takes the one on the default branch, then the newest commit, and saves it; with none, the skill runs the printed clone command itself. Evidence: the user, "never ask a user anything", "use the one on the default branch and which is updated".
- prepare-for-next-release states the never-ask rule in full; its safety-rules.md said "stop and ask", now "stop and report".

## 2026-12-28 157f6082 (fourth user instruction: skills anyone can clone)
- New `shared/paths.py` finds the OpenELIS-Global-2 and openelis-docker clones by git remote (environment variable, saved choice, current directory, home folder search) and the work folder; `install.sh` prints them. Choices sit in `paths.local.json`, ignored by git. Every skill, script and config now uses it instead of the author's folders. Evidence: the user, "make the skills reusable in case anyone else decides to clone".
- Checked against the previous commit: every script resolves the same paths on the author's machine. One old fault fixed: `rt.sh` started from the application checkout took that as the repository under test.
- Never write a machine path into a skill: use `<app>`, `<docker>`, `<work>`, `<skills>`.
- Still open: the helpers in `claude-work/bin` are not in this repository.

## 2026-12-28 157f6082 (third user instruction: light stack by default)
- resolve-issue, review-pr: rule "Light stack by default, always"; resolve-by-criteria, review-all-prs and validate-issues point at it. Evidence: the user, "i had emphasized that the skills should by default use a light version"; it lived only in memory, no skill said it, and a bare `dev-stack up` starts the full stack.
- prepare-for-next-release: runs start on the deployment's docker-compose.light.yml; new `rt.sh setup light|full`; full is used only for the FHIR and analyzer parts of phases 3 and 9, which stay mandatory. Runs created before this keep the full setup.
- Steps naming `dev.docker-compose.yml`, which develop no longer has, now recreate only the webapp.
- `claude-work/bin/devstack-compose.py` keeps the recorded setup (it always assumed full); `light-stack-up.sh` copies the empty FHIR store address, so a PR webapp beside a light stack does not call a missing server.

## 2026-12-28 157f6082 (second user instruction)
- reply-openelis-talk §5 and example: replies aim for 80 to 150 words, at most 200 (was 150 to 300, up to 350), in a more conversational voice. Evidence: the user, "make it more human like", "nit too much text". Fact checks and the hand-over are unchanged.
- review-pr §5: one line on voice (contractions, no report language).

## 2026-12-28 157f6082 (user instruction), with the retro of 9 headless review-pr sessions (#5823 r1-r3 84e6b215 b2cf866a 890c08eb, #5826 r1-r2 4efbc33f 2d080b2b, #5833 d73bc202, #5839 dbd2d5a2, #5841 b1f9f8f3, cbcb8fe4)
- review-pr §0, §4, §5: reviews aim for 60 to 120 words, limit 150 (200 with Required changes); the Summary list is gone, one sentence per finding, one Tested line, evidence kept in `claude-work/reviews/pr<N>-evidence.md`. Evidence: the user, "Human dont read long stuff"; #5848 was 320 words and #5841 340. Testing depth and verdict rules are unchanged.
- New `review-pr/scripts/check_review.py` counts the words; `prs.py review` runs it and refuses a longer body.
- Screenshots carry a visible bold label `<Screen>: <what it shows>` (review-pr §5, review-all-prs §2a, resolve-issue §4). `pr_screens.py` and `claude-work/bin/pr-shot.sh` refuse a label without a screen name. Evidence: the user, "properly labe it"; #5755 had its captions in alt text only.
- The nine sessions had no user correction beyond this one; their signals were scanned, not read in full.

## 2026-12-26 retro of a4efc26c (resolve-by-criteria campaign, from 2026-12-21T14:18:54Z, reviewed through 2026-12-26T17:39Z, still running), 719eedb4 tail (14:45Z to its end, report only), headless review-pr #5780 r1-r2 (baf7c2aa, d00b5f49), Talk replies 4857ab5f and d48ca8ea; 13df2a12 dropped (validate-issues, retro in-session as 0ad0721, nothing after it)
- resolve-issue backend suites: a background run's exit is its only signal, so targeted runs carry `-Dsurefire.timeout=900` and a run past twice its usual time gets `jstack` of its `surefirebooter` JVM before the turn ends. Evidence: a4efc26c's OGC-1506 E10 red run of five tests, launched 19:57Z, was "still going" at 20:41Z, the turn ended, and it hung until the user's "status" at 06:59Z (11 hours); the dump showed a REQUIRES_NEW `TransactionTemplate` read in `@Transactional` `PriorityAwaitingValidationTest` waiting on the test transaction's locks, fixed by a separate class with no test transaction. New memory `project_requires_new_in_test_tx_hangs.md`, linked from hub_backend_tests.
- resolve-by-criteria §3a: a bare "status" is about the campaign and opens with "Today: N done (keys), M remaining", then the current issue. Evidence: on 2026-12-24 two replies covered only OGC-1506's suite (no Jira line) and the user asked "i mean how many isssues done today and how many remaining". Memory feedback_worklist_priority_order updated.
- resolve-issue walk: a `{ timeout }` on `waitForResponse` does not bound the run_code save hang. Evidence: three alert-rule modal saves on 2026-12-25 (20 to 30 s timeouts) each hung the full 600 s, 30 minutes in all; memory project_playwright_second_context_hang updated.
- resolve-issue iso-suite line: never `rm -rf` the copy dir passed to iso-suite.sh either. Evidence: the one permission-log entry (a4efc26c, 2026-12-25T17:53, `rm -rf <scratchpad>/e10/t; JAVA_HOME=... bash iso-suite.sh ...`), which also deleted the shell's cwd as on 2026-12-18. Log cleared.
- No change: 32 one-browser-call hook denials and five deferred-schema errors after compactions (rules exist, hook-enforced); four Playwright `filename` refusals outside `.playwright-mcp`, none after the 12-24 screenshot rule. The cleanup and screenshot requests were applied in-session (8e84ed7, fc7f449).
- Kept: #5780 r1's own probe test (`RaisedBeforeSaveProbeTest`) found the UnexpectedRollback that a missing analysis causes in the pre-save read, the bug a4efc26c is fixing; the user said "great" after #5770 merged. The headless reviews were not corrected; the Talk replies had no errors.

## 2026-12-25 719eedb4 (review-all-prs run 20261225-105439), reviewed through 2026-12-25T14:45Z
- review-all-prs §6: a red `CodeQL` check (code scanning, on develop since #5729, merged by this run's §1 merge-approved) gets the test-only fix recipe: drop `csrf.disable()` in MockMvc test chains and send `.with(csrf())`; `randomInt` from `node:crypto` for Playwright names; resolve the alert threads once CodeQL is green. Evidence: #5617, #5224, #5225 and #4684 turned red on it within hours; memory hub_ci gets the same fact for new tests.
- review-all-prs §7 and new `scripts/undecided.py`: lists the run's PRs that still need a decide by plan step and `--decide` runs them. Evidence: 173 PRs (112 gate) had none at §7 after the compaction, the second run in a row (2026-12-24: 72 gate PRs); the decide list was rebuilt by hand twice in this session.
- review-all-prs §3: a contributor's PR editing non-English locale files fails the `Translation source-of-truth check` by design; do not fix or approve those edits, name the keys in G. Evidence: #5748 was fixed and approved, then red on that check.
- `scripts/kick_ci.py`: `head()` retries a reply that is not JSON, not only an empty one, and names what came back. Evidence: a kick wave died on a JSONDecodeError at line 34.
- Kept: inversion runs before every approval (the #5741 timeout test passed on the old pattern at 800 spaces and was raised to 2000; #5475's no-lab-unit test fails only under its mutation). No user corrections; queue and permission log empty.

## 2026-12-25 validate-issues run 20261225-135706 (this session; its opening retro is 109f98f)
- validate-issues §4 and `scripts/apply.py`: `good first issue` goes only on an issue nobody has claimed in its body or comments; the claim patterns moved from assignments.py into apply.py and both use them. Evidence: 9 labels applied, then 8 removed minutes later once §4b assigned their claimants (#5644, #5648, #5651, #5717, #5728, #5736, #5747, #5760); a replay of the run with the fix labels only #5753.
- validate-issues §4b: `"keep": true` only keeps a stale assignee. The old line ("Set assign and keep: true") would, read literally, have cancelled the #3337 and #4261 unassignments. `"decision"` is named there too.
- validate-issues §4b: a request for one part of a multi-part or tracking issue is declined with that reason (#3885 printBarcode folder, #3950 one endpoint's size limit, #3966 one controller batch); "if no one else picks it up" is named as a conditional offer (#5744).
- Kept: the evidence re-check before assigning caught that develop had moved (4672bcf3ef to c3d34c07f8) and that #5274 touched the controller behind #5644 (edit path only, so it held). No user corrections; permission log empty.

## 2026-12-25 retro of 13 headless review-pr sessions (#5735 b6db4acf, analyzer-bridge #157 853455d1, #5743 r1-r2 eacbea11 39f15ed2, #5750 r1-r2 14f229df 65a8e86a, #5754 r1-r3 179da945 34ddcf88 fca4e4c2, #5764 r1-r2 b0ffb08f cb03f4cb, #5770 r1-r2 d830ab37 a879b2a0)
- review-pr §0 Carbon selectors: a `hideLabel` Toggle with empty labelA/labelB has a zero-size label; click `.cds--toggle__switch`. Evidence: #5764 r1 timed out on `label[for^="enabled-"]` (30 s) then succeeded on the switch; r2 timed out on `.cds--toggle label`. Memory project_carbon_tag_toggle_walk_gotchas updated.
- review-pr spec-run blockers and `claude-work/bin/light-stack-up.sh`: on a light stack the Playwright helpers `psql -d clinlims`, never `clinlims_pr<N>`, so export nothing, run `--no-deps`, judge seeding specs by CI; the script now prints this. Evidence: both #5770 rounds failed `participant-auth.setup.ts` on `No such container: openelisglobal-database` (28 specs did not run in r1). A product follow-up would let the helpers take a DB name.
- New `claude-work/bin/in-dir.sh <dir> <cmd>`; resolve-issue and review-pr never-prompt rules name it. Evidence: the permission log's seven Bash lines were all chains the rules already forbid (a4efc26c `cd <iso> && python3 -m unittest` x2 and `cd .../frontend && F=...; ${=F}`; 853455d1 `S=`/`D=` chains; cb03f4cb `cd /private/tmp; W=...`), so the rules now offer the replacement. Log cleared. d03db1a9's three settings.json edits were the user-directed Jira guard hook (protected path, nothing to silence).
- No user corrections; every session skipped the queue as non-interactive, as the rule allows. Other errors were one-offs (oe-sql column guesses answered by its hints, a 49 s curl timeout on a CI artifact, a deleted cwd after a scratchpad `rm -rf`).

## 2026-12-24 d03db1a9 (user instruction after review-all-prs run 20261223-205101)
- review-all-prs §2a step 3, step 5 and §2b: the approval of a PR on a valid issue whose diff changes the UI (config `screenshots.ui_globs`: React components and styles, en.json, legacy JSPs; tests excluded) embeds the live walk's screenshots: each new screen with its new modals or empty states, each changed screen, with the develop view as before and after where the default dev stack serves develop. Evidence: the user, "update this skill to attach screen shots where there are ui changes or new screen shots for a vlid PR with valid issue".
- New `review-all-prs/scripts/pr_screens.py <pr> --shot <png> "<caption>"`: one commit under `reviews/pr<N>/` of mozzy11/oe-pr-screenshots (the repo resolve-issue's pr-shot.sh created today), each raw URL checked to serve an image, markdown pinned to the commit so no later upload changes an old review; `--check` uploads a 1-pixel PNG. Live: 200 image/png, GitHub's markdown API renders it as an img. A branch on the fork was tried first and deleted to keep one host.
- `prs.py review --event approve` refuses such a PR whose body embeds no image (`policy.screenshot_refusal`); `--no-screens "<why>"` waives it for UI files that change nothing visible, and the ledger keeps the reason. Bots and PRs without a valid issue are exempt. 45 tests pass; the new test fails with the image check stubbed. A no-post harness on live PRs: #5671 (Jira key, UI) refused without an image, passed with one or a waiver; #5726 (core team issue) refused; #5733 (contributor's own issue) passed.

## 2026-12-24 a4efc26c (user instruction during the OGC-1506 slice)
- resolve-issue §4: a PR whose change is visible (a component, style or on-screen string, a new screen, modal, tab or state, or a backend change that adds a visible row, status or message) gets a Screenshots section before Notes: before/after for a changed view, one shot per new screen or state, messages captured when they show, two to six cropped images with one-line captions, test data only, walk rows from earlier builds deleted first; a review round that changes the screen re-captures under the same name. §3b now keeps the develop shot from the reproduce round for it. Evidence: the user, "attach screen shots to PRs where necessary in case of ui change or new screen" and "add the necessary screenshots to help reviewers".
- resolve-by-criteria §3c and prepare-for-next-release §10 point at that rule.
- New `claude-work/bin/pr-shot.sh <TICKET> <images>`: uploads to the public repo mozzy11/oe-pr-screenshots through the contents API (created on first use; replaces a file of the same name) and prints the markdown lines. A release on the fork was ruled out: the fork has Actions enabled and backend.yml, frontend.yml and e2e-playwright.yml run on `release: published`. First used for OGC-1506 (4 images, all 200 image/png).

## 2026-12-24 retro of d03db1a9 (review-all-prs run 20261223-205101; its opening retro is 778daeb), reviewed through 2026-12-24T00:10Z
- review-all-prs §0 rule 1: `dismiss` takes the full 40-character evidence sha, the message must quote it, and the call can outlast two minutes (run it in the background). Evidence: #5630 was refused twice on `2612904c02`, and #5652 was refused with "the message must name the commit that implements the request" after a 120 s foreground timeout.
- review-all-prs gate step and new `scripts/gate_activity.py`: one call lists what others posted after my last review on every gate PR, and each gate PR gets its decide inside the loop. Evidence: 72 gate PRs had no decide until the report showed 76 in N, and the activity check ran only at the end (it found kansalshivam's open questions on #5371 and #5475).
- review-all-prs §2a step 3: sort the batch before the first inversion run (mutation script for PRs whose tests use symbols the PR adds or widens, file revert for the rest). Evidence: the combined file revert failed to compile three times (#5659 providers, #5710 inner types, #5713 visibility) before being split.
- review-all-prs §2a step 3: a wave job waiting for the queue to drop below a low mark never sends when the queue holds above 150; stop it before §7 and report the unkicked keys. Evidence: kick_waves waited from 00:01 to 02:20Z at 174 to 195 queued, and 69 of 85 PRs were never kicked.
- `review-all-prs/scripts/fix_clone.sh`: points the clone's origin/develop at upstream/develop. Evidence: #4530's `test_git_diff_check_runs_cleanly_on_current_repo` failed in the clone with no origin/develop, then passed 10/10 once the ref was set.
- resolve-issue "Bash commands that never prompt": a plain `X=<path>; ... $X` prompts, and `.git/` is protected (leave the loose-objects warning alone). Evidence: the permission log's three a4efc26c lines (`OE=...; git -C $OE show`, `F=...; grep ... $F`, `rm -f .git/gc.log && git prune`). Log cleared.
- No user corrections this session (one message, "review all prs").
- Follow-up 2026-12-24, user correction: "what do you mean you couldnt connect to jiira". The run reported Jira unreachable from the session-start auth notice alone (third time, after 2026-11-19 and 2026-12-08); the first `getAccessibleAtlassianResources` call answered. `prs.py issue-check` now ends with a `JIRA LOOKUP` line naming every key and the PRs behind it, and review-all-prs §2c makes that one JQL call a step before the report. The lookup found OGC-5490 (#5671's branch) does not exist; the six other keys are real.

## 2026-12-23 retro of 22 headless review-pr sessions (#5665 r1-r2 e5604c0d 37e90468, #5668 r1-r2 ac62edfa d8ccb459, #5676 66324929, #5683 2c796716, #5692 874d777b, #5702 3c465b8c, #5704 r1-r2 909af1e2 89f1429d, #5716 r1-r3 22432c33 7b7c4e74 4fd20f9c, #5719 r1-r5 db6b965b f17bd4e9 7081b821 a95a8569 03387e0e, #5724 r1-r3 de543d5b 4f5ae9f2 1e8c8316, #5732 f096f185); 8d405aec (retro in-session, 1a93a93) and f5264787 (nothing after the 12-22 entry) dropped
- review-pr §0: Carbon Toggles are clicked through `label[for=<id>]` and digit-leading ids are written `[id="8_x"]`. Evidence: toggle clicks timed out in 1e8c8316, 22432c33 and 7b7c4e74 (30 s each, plus a strict-mode hit on the hidden "Show deactivated" label), and `#8_finalresult` / `#510_toggle` failed as CSS in db6b965b and de543d5b, two days after hub_walks gained the digit-id line.
- review-pr "Commands that never prompt": any `X=<path>; ... $X` chain and `${VAR:-default}` count like the container-name chain; cleanup `rm -rf` goes alone with literal paths. Evidence: db6b965b's permission-log entry (bypass mode, `I=<iso>; rm -rf ...; ls $I ...; echo ${CLAUDE_CODE_SESSION_ID:-unset}`). Its log line cleared; a4efc26c's three lines stay for that session's retro.
- No user corrections and no review outdone afterwards. Other errors were one-offs or already on record (wrong column guesses answered by oe-sql.sh hints, `URL is not defined` in run_code, one-browser-call hook denials).

## 2026-12-22 f5264787 (user instruction after review-all-prs run 20261221-145205)
- review-all-prs §2a step 3, review-pr "Docker teardown", resolve-issue park step: clear a PR's containers (`teardown-light-stack.sh <N>`: container, database, copy) as soon as its testing ends or its ticket is parked, not at session end. Evidence: the user, "please always clear the containers after testing a PR" and "clear containers, cache and memory"; pr1802-webapp sat stopped 46 h after OGC-1802 was parked, with `clinlims_pr1802` and a 1.1 GB `iso/oe-1802` copy.
- `claude-work/bin/teardown-light-stack.sh`: when `claude-work/pr<N>` is a symlink, it also removes the `claude-work/iso/` copy it points to. Evidence: the 1802 teardown removed only the link and left `iso/oe-1802`.
- Standing rule in resolve-issue, resolve-by-criteria, review-pr, review-all-prs and prepare-for-next-release teardown sections: delete everything a test created or pulled the moment it ends. That covers containers (stopped ones too), volumes, networks, images (develop and release tags no longer kept), the build cache when no build runs, cloned databases and copies. Only what a live peer session or a running container uses stays. Evidence: the user, three times in one turn: "always clear and remove all docker artifacts used for testing", "always delete imges , containers , cache after using it please it should be a rule", "dont leave stuff you have created and pulled hanging".
- `claude-work/bin/session-cleanup.sh`: the build cache is pruned when no build is running.
- Correction (user: "note am talking about extra images rather than the default develop images used. Please anything extra apart from the default dev stack must be removed and cleared including images, containers, volumes, cache"): every rule above now says "extra to the default dev stack". The `oe2-*-dev` project, its develop images and base images, containers and volumes stay. session-cleanup.sh keeps `itechuw/openelis-global-2*:develop` images again.

## 2026-12-21 retro of 8d405aec (review-pr #5645 round 3, self-review)
- review-pr §0 one-browser-call rule: a browser call that times out at 600 s is a frozen renderer; send no other browser call, kill the renderer, reopen big admin lists on one row. Evidence: Calculated Value rendered the clone's 1530 E2E calculations, and navigate, run_code, snapshot and tabs then waited 600 s each (21:03 to 21:33Z) until the renderer pid was killed.
- review-pr §5: a later review round writes `pr<N>-review-r<k>.md`. Evidence: round 3 would have overwritten round 1's `pr5645-review.md`.
- resolve-issue §4: a PR body line naming the paths a shared method serves, or what a test covers, is checked against the callers first. Evidence: #5645's body said the user-choice reflex path uses the resolver and the IT covers it; user-choice never calls it (TestReflexUtil:293, 376) and the IT has no such case, the review's only Optional item.
- `claude-work/bin/oe-sql.sh`: on "relation ... does not exist" it lists the tables sharing a word of five or more letters with the missing name. Evidence: `test_calculation` printed no hint (the tables are `calculation`, `calculation_operation`).
- Memory: hub_walks gains "Frozen renderer" (the kill recipe, `?id=` for Calculated Value, `[id="0_x"]` for ids that start with a digit; two selector errors this session).
- Kept: swapping develop's AutoComplete.jsx into the PR copy showed the fix also covers Calculated Value (6 TypeErrors on develop, 0 on the PR), and the inversion with 572decea5e's TestReflexUtil proved the thread replies. No user corrections; permission log empty.

## 2026-12-21 retro of f5264787 (review-all-prs run 20261221-145205, reviewed through 18:40Z, still running); cc3cef8f (Talk reply, no friction) and 23097142 (headless review-pr round 2 of #5645, not corrected) dropped
- review-all-prs §2a step 3 and §8, new `scripts/prune_clones.sh <n>...`: once a fix is pushed and recorded, remove each fix clone whose HEAD GitHub's PR head contains (it keeps the rest and says why). Evidence: 16 clones held 6 GB and the disk fell to 2.7 GB just before a WAR build; the script freed it to 8.3 GB with every clone confirmed contained.
- review-all-prs §2a batch walks: a copy's frontend tests run with `vitest run --root <copy>/frontend`. Evidence: the third session to run vitest from the shared checkout's root (stray `.claude/worktrees` copies failed 6 tests that had nothing to do with #5654); the memory line alone did not stop it.
- kick_ci.py: an update-branch refused for conflicts ends that PR's kick at once. Evidence: GitHub's `mergeable` was still UNKNOWN for #3930, #5477, #3980 and #4530, so the conflict check passed and each waited out the 300 s run poll. Earlier in the session (621ae62): `head()` retries an empty `gh pr view` reply.
- Memory: project_dev_compose_redeploy_gotcha gains the light-stack case (health answers 200 before the context deploys; wait for `Server startup in`, md5 the class under `api#OpenELIS-Global`, log in again).
- No user corrections (the only message was the request). Permission log empty. review-all-prs SKILL.md is 929 lines, over the ~700 target; trimming it is left for a retro with fewer open runs.

## 2026-12-21 retro of 4c04b6cb (Talk reply, thread 2584)
- reply-openelis-talk §3: write the full `git -C <path>` per command, or a function, never a `G="git -C ..."` variable. Evidence: the run's first code check (`$G grep ...`) failed three times with "no such file or directory: git -C ..."; the trap is already in the zsh memory (2026-11-03) and recurred because the skill did not name it.
- No user corrections; the retro of 11 queued sessions in that run went to a background fork. Permission log empty.

## 2026-12-21 retro of a4efc26c (resolve-by-criteria campaign, from the b90b6c1 retro through 2026-12-21T14:18:54Z, still running), 6a5d47f0 tail (validate-issues), headless review-pr sessions 005be306, 154b0cb7 (labonfhir #76, #77), 47d2783d, 7a134db3, b875bfc3, c3fef361 (#5610 r2 to r4), 69fb451e (#5645); 2faa1e0a tail (18 lines, nothing) and bcd7a641 (Talk reply, no errors) dropped
- validate-issues §4b: before assigning, re-check each issue's decisive evidence on today's upstream/develop; the report names the sha. Evidence: user, after 14 assignments on 2026-12-17 verdicts, "did you validte the issues that the bugs exist or the imrpovement is necesary ??"; the re-check took two calls and all 14 held. New memory feedback_recheck_verdict_before_assigning.
- resolve-by-criteria §3a: every status carries a Jira line ("Jira re-checked <HH:MMZ>: N open assigned, none new") even when nothing is new. Evidence: a4efc26c ran the JQL at 07:27Z, its 08:42Z status left it out, and the user asked "i hope you have included all new assinged issues to your que", the fourth such question since 2026-12-07. Memory feedback_worklist_priority_order updated.
- resolve-issue walk step and review-pr §0: load the deferred browser tools with one ToolSearch before the first browser call (and after a compaction); elements go in `target`, `browser_find` takes `text` or `regex`. Evidence: c3fef361 and 69fb451e skipped it and their first click, fill and find failed on argument names; 47d2783d, 7a134db3 and b875bfc3 ran it and had none; a4efc26c hit the same three errors.
- resolve-issue walk step: the one-browser-call-per-block rule (hook-enforced, until now only in review-pr) is stated there too. Evidence: 26 hook denials in a4efc26c's walks since 2026-12-19.
- resolve-issue "commands that never prompt": `rm` on a variable, after `cd` or inside `docker exec ... rm -rf .../*` prompts; new helper `claude-work/bin/swap-war.sh <war> [class]` serves another WAR on the shared stack in one call (backup, copy, clear both exploded contexts, health wait, served-class md5). Evidence: the three permission-log entries (a4efc26c, 2026-12-20 01:42, 01:48, 06:09) were such chains. Log cleared.
- `claude-work/bin/oe-sql.sh`: when `scripts/dev-stack env` prints nothing (a full-setup stack with FHIR, the Bridge and the simulator stopped), the DB container comes from the compose project of the webapp that mounts the shared WAR; with none, a clear message. Evidence: 7a134db3, b875bfc3 and 69fb451e each failed their first query with "unknown shorthand flag: 'b' in -b.openelis.org-1". Memory hub_dev_stack and project_dev_compose_redeploy_gotcha updated.
- Kept: the live walks caught what the tests missed. b875bfc3 found that #5610's 58df3c51cf fix did nothing from the real Results page (it sends `"multiSelectResultValues":"{}"`, the new tests omitted the field); the labonfhir #76 and #77 reviews found four and six points, all fixed before merge. No headless review was outdone afterwards. 7a134db3 ended on the spend limit and was rerun as b875bfc3.

## 2026-12-20 retro of 2faa1e0a (review-all-prs run 20261219-205050, reviewed from its start retro to its end); 6bf9bdd2 dropped (headless review-pr of #5610, not corrected); a4efc26c left queued (still running)
- review-all-prs §2a batch walks: before approving a batch, run its PRs' new tests once with develop's main sources laid over the copy; a test that still passes does not reproduce its bug, and on a small PR it is strengthened before the approval. Evidence: #5570's inactive-rule test passed 21/21 on develop (its fixture rule had no action and no sample-type link); the strengthened test (808a568862) failed without the fix and passed with it. #5607's test called a method the PR adds, so only its behaviour line could be reverted. Worked example kept in the run's tools.
- red_checks.py: a status that links a whole run (the `03 Checkpoint - E2E / build-*` status) is followed to the run's first failed job, and "image publish failed: cancelled" is INFRA. Evidence: 30 approved PRs showed only "no job link" for E2E Gates that failed because the 2026-12-17 shared fork-image build was cancelled; #5397 now classifies as INFRA.
- build_batch.sh: a ref name given with `refs/review/` no longer becomes `refs/review/refs/review/<name>`.
- Memory: project_playwright_second_context_hang gains the 600 s tool limit case (two walk calls hung with response listeners around a save; fill, click, wait and psql ran clean); its hub_walks line now says any page, not only a second context.
- No user corrections (the user's only message was "review all Prs"). Repeated traps already on record and not changed: vitest without `--root` from the shared checkout (hub_walks, rerun with `cd` into the copy), `setTimeout` undefined in run_code.
- Permission log: its two lines are a4efc26c's and stay for that session's retro.

## 2026-12-19 session-retro: one retro at a time; validate-issues run 20261219 (session 6a5d47f0)
- session-retro §1: a retro takes `claude-work/retro.lock` (mkdir) first; a lock under 2 hours old or uncommitted changes in the skills repo mean another retro is running, so the queue is left to it. Evidence: this session's SessionStart retro started at 20:50Z, a minute after a4efc26c's retro subagent a055010e, while that subagent's resolve-issue edit was still uncommitted; the queue's `git add -A` commit step would have swept it into the wrong commit. This session stood down and the other retro committed b90b6c1 and 332fce8.
- validate-issues run 20261219-235028: 180 open, 1 new (#5585, core, test) added to Todo, assigned to its author with PR #5587. Assignments 20261219: 125 Todo, no stale assignee, 14 assigned on request, #2892 declined (a question, not a request) and #5585's request declined (author has PR #5587). No skill change: the 2026-12-17 review rules covered every case.

## 2026-12-19 retro addendum: #5594 was out-reviewed after its independent review approved (session 0e37fea8)
- Correction to the b90b6c1 entry below: one headless review was outdone afterwards. 0e37fea8 approved #5594 (OGC-1766) round 1; avanishkasar then found that `sign-results` needed only `isAuthenticated()` and took any analysis id, that a queued Save all row went out with its new value and old note, that paging dropped edits (the review had reported search only) and that signatures stayed for rows that never saved (the review had called it no worse than the row's own Save). All were fixed in 35335dbe78 before merge.
- review-pr §2 "New or widened endpoints": read each new mapping's guard and id handling, then call it live as a user without the screen's role and with an unknown id (expect 403 and 400). review-pr §3: for a client loop that saves rows one after another, hold an earlier save, edit every field of a queued row and read each request body. resolve-issue live-test rules gain both checks for the author.
- Memory: project_local_tooling_gaps no longer says jq is missing (Homebrew jq 1.8.2 since 2026-09-16; the 2026-12-18 reviews ran it); project_method_preauthorize_no_widen gains the #5594 no-role case.
- Queue: a4efc26c's line is put back for its own retro (the session is still running past the b90b6c1 retro).

## 2026-12-19 retro of a4efc26c (OGC-1793 #5579 r3, OGC-1766 #5594, reviewed from the 12-18 retro to its end), five headless review-pr sessions (df6c9bb6, 043e6455 distro-png #18 r2/r3; 598f66ec, 28d29477 #5579 r2/r3; 0e37fea8 #5594 r1); a5df55f1 and 71266524 tails dropped (no new work)
- resolve-issue walk: `URL`, `require` and `setTimeout` are undefined inside `browser_run_code_unsafe`; hold a route with `page.waitForTimeout`. Evidence: a4efc26c's OGC-1766 race walk threw "setTimeout is not defined" in a `page.route` handler; review-pr had the rule since #5109, resolve-issue did not.
- resolve-issue backend suites: iso-suite.sh clears its copy itself; never `rm -rf` an iso dir by hand. Evidence: the one permission-log entry (a4efc26c, 2026-12-18T22:32, `rm -rf iso/be-1766r2 && sed ...`), which also deleted the shell's cwd. Log cleared.
- red_checks.py: the runner port-bind fault ("failed to set up container networking ... programming external connectivity") is INFRA; memory hub_ci. Evidence: #5594's E2E core 1/4 died before any test, twice in one run.
- No user corrections. The headless reviews were not corrected afterwards; 28d29477's one `URL is not defined` is already a review-pr rule. a4efc26c ended on an API ENOTFOUND outage after "please continue, also include new issues assigned to me", which no skill can act on.

## 2026-12-18 retro queue empty at the a4efc26c resume (already processed); memory only

- feedback-be-direct: name PR relations exactly ("independent" or "X must merge first because ..."). Evidence: the user asked "what do you mean my changes buit on it ... do you need to merge it first" after "builds on #5538".

## 2026-12-18 validate-issues: declined requests are remembered (session 71266524)
- assignments.py: apply records every eligible request the review did not assign in claude-work/validate-issues/assignments-declined.json (with its "decision" reason), and scan marks it declined instead of proposing it again. Evidence: the 2026-12-18 rescan re-proposed #3602, #5056, #5065 and #5523, all declined on review the day before; seeded with the 10 declines from 20261217-assignments.
- Run 20261218-assignments: 124 Todo issues, no new stale assignee, Junaidarmaan assigned #3536 and Swati89923 #5343 on request.

## 2026-12-18 retro: four headless review-pr sessions and a Talk reply, no skill change (sessions ecb4d80f, 2355855c, cb4cb3f1, 4918e7fd, 72e4ba3e)
- No user corrections. The headless reviews (#5563 twice, distro-png #18, #5579) were not corrected afterwards. Their repeated "One browser call per tool block" hook blocks are already a review-pr §0 rule that the hook enforces. The webapp start waits on distro-png #18 hit the 120 s timeout and continued in the background, which happened in one session only.
- Permission log: empty.

## 2026-12-17 review-all-prs, review-pr: run 20261217-074413 lessons (session a5df55f1)
- review-all-prs §6: read the CI queue before the first wait too; over about 150 queued, skip the wait and close the run once every key is kicked. Evidence: one 2-hour wait from 171 queued, none of 92 approved PRs turned green, the queue grew to 320.
- review-all-prs §4: two open PRs fixing the same issue get one approval (the issue author's, else the first), the other a `--remaining` note; `decide` cannot see the pair. Evidence: #5468 came up as "approve" while #5465 (same files, issue #5464) was already approved.
- review-pr §2: CI's `Validation / Submodule pins` passes a rewound gitlink; check every gitlink a PR touches, formatting commits included. Evidence: #5474's "Apply spotless formatting" moved the analyzer bridge 15 commits behind develop with the check green.
- Memory (fixtures): a test insert at MAX(id)+1 behind the sequence breaks once a loader pins the sequence; #5551's shard 4 replay (311 tests) went from 5 errors to 0 with a nextval insert.

## 2026-12-17 validate-issues: assignment upkeep on Todo and In Progress (session 71266524, user request)
- New §4b and scripts/assignments.py: every run unassigns anyone with no activity on a Todo or In Progress issue for 90 days (activity: assignment, comments, events, their PRs or commits on the issue), comments inviting others, moves In Progress back to Todo, and assigns whoever asked in the body or a comment within 90 days. Each proposed assignment is reviewed against the replies that follow it. Evidence: user, "if theres no activity for three months un assign and move it to TO DO ... if some one request on the issue to be assigned the issue, assign it to him or her".
- Review rules from the first run: a scope question is not a request (#3602); a requester who closed their own PRs has withdrawn (manthansharma6767, #5011/#5056/#5065); the issue author who claimed it keeps it (#5500); an open PR by someone else gets its author the issue (#3408, #5419). GitHub refuses assignees who never commented (#5056, #5523): leave those for the PR.
- Run 20261217-assignments: 125 Todo issues checked (none In Progress), 14 issues unassigned (10 people), 22 assigned on request, 2 refused, 14 issues whose only requests are older than 90 days left alone.

## 2026-12-17 validate-issues: first run done, three fixes (session 71266524)
- §0: the skill refreshes the gh project scope itself (background `gh auth refresh`, opens the device page, hands the user only the code). Evidence: user, "please why dont you run the commands yourself", after being asked to run it; memory feedback_run_auth_commands_myself.
- scripts/todo_audit.py, run before the report: lists every Todo item with its ledger verdict and kind and flags any that is not an open, validated bug or improvement. Evidence: the first audit found #3328 (a feature) and three migration epics with stale kinds on Todo.
- brief: a DUPLICATE must point to an issue that is still open. Evidence: C2 proposed #2795 -> #1890 and #2961 -> #2743, both closed as duplicates minutes earlier; repointed to #1975 and #2633 by hand.
- Run 20261217-triage: 265 open issues, 87 closed with evidence, 125 on Todo, 23 features and 4 held off the project, 14 unsure, #3250 and #3252 left for the user.

## 2026-12-17 validate-issues: no feature on Todo (session 71266524, user request)
- A feature never goes on the project, a core team member's included; only validated bugs and improvements (tests, CI chores and docs count) get Todo. A low-confidence VALID or an unclassified epic is held. Evidence: user, 2026-12-17, "please ensure the issues marked as TO DO are valid, ie valid bugs, valid improvements, no new feature"; 15 core features and 3 placeholders had been put on Todo from kinds guessed from titles and were taken off.
- apply.py: re-running a run skips what was applied and takes off the project an issue the skill added that no longer qualifies (never one someone else put there); the project status option is matched without spaces ("Todo"); the ledger records whether the skill added each item. brief.md drops core_approved and the epic kind.

## 2026-12-17 new skill validate-issues (session 71266524, user request)
- openelis-global/validate-issues: "validate issues" takes every open issue on no project, core team first, validates each against upstream/develop with at most two batch agents, closes fixed, obsolete, duplicate and invalid ones with an evidence comment, adds validated ones to org project 6 as To Do, labels simple ones good first issue, comments only where needed, and leaves a contributor's new-feature issue open and off the project. scripts/worklist.py (worklist, core signals, batches), scripts/apply.py (dry run, ledger, project-pending when the token lacks the project scope), references/brief.md. Evidence: user, 2026-12-17, "validate the issues especially prioritize those from core team members ... close those that are invalid"; "a non core member should not create an issue that introduces a new feature. dont close that issue, just dont assign it to the OpenELIS issues dashboard"; "if the issue is simple, assign it the label good first issue".
- session-retro: validate-issues joins the skills it improves.

## 2026-12-17 review-all-prs: valid issue redefined, contributor issues validated or closed (session a5df55f1, user request)
- A valid issue is one a core team member created or approved: a Jira key, a GitHub issue the core team opened, assigned or approved in a comment (`validate-issue --core-approval`), or a contributor's issue validated by you. Only big PRs need one again: config issue_check.categories = major, reverting the 2026-12-16 widening. Evidence: user, "remember small PRs can be merged even without a valid issue".
- New §2c and `prs.py validate-issue`: a contributor's bug reproduced on develop, or a needed improvement (API, styling, layout), is validated with thanks posted on the issue (never the PR) and recorded in ledger.json `issues`, so the big PR merges as on a core team issue. A new feature is never validated (policy.issue_validation_refusal), above all in the UI. Evidence: user, "if the issue fixes a bug or an improvement, but not a new feature ... validate it"; "be careful about UI improvement that introduces new features".
- New `prs.py close-invalid`: an issue that nobody on the core team created, approved or validated, and that does not reproduce on develop, is closed as not planned together with its PR, each with a comment (policy.invalid_close_refusal). An untested repro (missing analyzer, Bridge, data) stays for the user. Evidence: user, "if you find an invalid issue ie one not created by core team and issue not reproducible, close both the PR and issue with a comment".
- `issue-check` prints VALIDATE lines; the report gains section V (issues validated or closed in the run). Tests: test_04a (small PR merges without an issue), test_04c, test_04d, test_04e; 43 pass. Dry run of both commands on #5231/#5143 with writes stubbed: every refusal fired and the close path ran issue comment, issue close (not planned), PR comment, PR close.

## 2026-12-17 resolve-by-criteria: worklist ordered by Jira priority (session a4efc26c)
- §2 orders the worklist by Jira priority (Highest, High, Medium, Low, Lowest; oldest first within a level). Parked or nearly finished commits do not jump ahead, new assignments are slotted in at their level, and only the user's own words override the order. §3a re-sorts after every JQL re-run. Evidence: the user, mid-run, asked "Order the list based on their level of priority ie Highest priority comes first". The worklist had been kept in found order, with parked work (OGC-1786, OGC-1787, both Low) ahead of High issues.

## 2026-12-17 retro queue: 11f7169b, 67d58bb3, 00efcabc, c3bb3931, af29c24c dropped
- All five are headless review-pr self-reviews (#5543 rounds 1 and 2, #5550 rounds 1 to 3) with no user corrections; both PRs merged on their final round. Errors were stale snapshot refs, locator timeouts and two one-browser-call hook denials, all covered by review-pr §0 and hub_walks. No skill change.
- Kept: #5543 round 1 found the Prepare Samples Edit regression on a dispatched referral and #5550 round 1 found three required e-signature items; both were fixed before merge. Permission log empty.

## 2026-12-16 retro of a5df55f1 (review-all-prs run 20261216-054147, reviewed from the 2026-12-15 retro); queue: ed1e6c15, 479be375, 5aca8968, e202e06c, da85c4cb, 87d06cab dropped
- review-all-prs `scripts/waiting_runs.py`, run first in §7: NEW lists open PRs that are not in the run (opened after the inventory) and WAITING lists PR heads with runs awaiting approval, naming `prs.py approve-runs` under a day old and `kick_ci.py` past it. Evidence: #5540 and #5542 were opened mid-run and only an ad hoc script found them; #5474, #5468 and #5391 had runs waiting a day.
- review-all-prs §7: over about 150 open PRs, `merge-approved --dry-run` runs in the background. Evidence: the call passed the 10-minute foreground limit after 95 PRs and was moved to the background mid-call.
- review-pr §0 browser rule: a known sequence of keys or clicks goes in one `browser_run_code_unsafe` call that logs state after each step. Evidence: the one-browser-call hook denied 12 split calls across the five queued reviewer sessions; #5542's 12-step keyboard walk ran in one call.
- Memory: hub_walks gains the Chrome check for focus fixes (jsdom does not blur a button that becomes disabled: #5528), the component harness walk when the light stack lacks the Bridge (#5542) and the shared-data restore after a reorder walk (#5528); local tooling gaps: `git grep -E` has no `\b`, use `-P` (#5540); proactive status updates: a line before each PR and each walk (four harness nudges).
- prs.py report puts PRs that joined the run after the inventory into their bucket, not only merged and closed ones. Evidence: #5540, #5541 and #5542 were decided in the run but missing from every section (75 B, 162 inspected; 76 and 165 after the fix, rebuilt from a copy of the run).
- Kept: the red-before inversion on #5528 and #5542 and the develop baseline in Chrome showed the focus bugs were real before approving.
- Queue: the six sessions are headless review-pr self-reviews (#5525 r2 and r3, #5534 r1 and r2, #5537, #5539) with no user corrections; their only repeated friction is the browser-call denials above. Permission log: three `cd`-chain entries from a4efc26c (an ad hoc prettier, grep and loop in the shared checkout, not a skill command); no allow rule fits a `cd` chain, cleared.

## 2026-12-16 review-all-prs merges every approved PR with a valid issue (session a5df55f1, user request)
- A valid issue (a Jira key, or a GitHub issue the core team opened or assigned to the author) is now required to approve and merge every regular and big PR, not only big ones; low-risk maintenance stays exempt. A PR without one is reviewed and its nits fixed, never approved or merged, and goes to B for the user's approval. config issue_check.categories = regular, major; policy.needs_issue and NO_VALID_ISSUE. Evidence: user, 2026-12-16, "the only PRs you didn't merge are the ones which don't have a valid issue either jira or github, those need my approval".
- A PR on a valid issue with a clean review, no standing change request and every check green is approved and merged in the same run: your approval of the current head counts for the merge, whenever it was posted (merge_gate "no approval of the current head" replaces "no qualifying approval from before this run"; decide approves on running checks and merges on green). `merge-approved` runs at the start of every run and again before reconcile. Evidence: user, 2026-12-16, "merge all approved PRs as long as they have valid issues, and all ci checks are green"; "for PRs where no change request, nitpicks worked on, please merge if they have valid issues".
- Tests: test_03c, test_04 and test_04b rewritten to the new rule, new test_04a (regular PR without a valid issue goes to B, low-risk exempt), test_11 (a bot bump above low-risk has no issue: B).
- Bot PRs (Dependabot, Renovate, Transifex, any size) are exempt from the issue rule: a bot update merges on a clean review and every validation check green; one that breaks the build is still closed. policy.needs_issue takes the author. Evidence: user, 2026-12-16, "we exclude bot updates from the issue requirement, the only condition for bot updates is the PR passes all validation checks ie ci". test_11 now pins it.
- A merge needs your own approval of the current head; another reviewer's approval never stands in for it (merge_gate drops approval.counts). Evidence: user, 2026-12-16, "even for Big PRs with a valid issue, as long all nitpicks are fixed or the change request is fully addressed, and ci is green and its approved by me (claude), please merge. dont trust someone else's approval". test_01, test_02, test_03b pin it.
- `prs.py review --sha` takes a short sha as `record` prints it (prefix match on the live head); a 10-character sha was refused as "the head is now ..." on #5491 although it was the head.
- review-pr and review-all-prs fetch a PR as `+pull/<n>/head:...` and check the ref equals the live head: without the `+` the #5444 data check ran on the previous head and was recorded against it.
- review-all-prs `scripts/tx_check.py` (+ tests/test_tx_check.py): the Transifex data check with an ICU argument parser. A regex version counted translated plural branch text as a renamed argument and a posted #5444 comment had to be corrected (4 keys to 3, en_US 13 to 11). The Transifex rule names the command and what blocks the PR (a renamed argument in a loaded locale; en-US reads en.json).

## 2026-12-15 retro of ccd1e007 (review-pr self-review of #5525, OGC-1745)
- claude-work/bin/session-cleanup.sh sweeps the transcript-named `.playwright-mcp` files under both the checkout and claude-work: the MCP root follows the session's cwd. Evidence: started from claude-work, the cleanup printed "removed 0 Playwright MCP files" and left 192 (page snapshots, LH-DEV01260000000001370.pdf, captured save bodies) in claude-work/.playwright-mcp.
- review-pr MCP files line: names claude-work/.playwright-mcp as the second root, downloads included. Evidence: `ls .../OpenELIS-Global-2/.playwright-mcp/LH-DEV01260000000001370.pdf: No such file or directory`.
- review-pr targeted run: a class red in a long `-Dtest=` list and green alone is order pollution between classes; rerun the red ones alone before reading them. Evidence: 49 classes, 570 tests, 1 failure and 36 errors; ComplianceCertificateGate 8/8, EnvironmentalReportPrintDetails 6/6, ComplianceDashboardQueryService 21/21 and SamplePatientEntryRestController 25/25 alone.
- Memory: new order-save-capture-without-send (rejecting fetch wrapper captures a save body, edit and curl-replay, staleSave lastupdated) and mcp-files-root-claude-work.
- Kept: the fix-revert inversion copy (13 of 154 red, at least one per fix) and the API probes of save shapes the UI cannot send settled the review. Permission log: 2 entries from session a4efc26c (cd chains), left for that session's retro. No user corrections.

## 2026-12-15 review-all-prs standing change requests (session a5df55f1, user request)
- New scripts/standing_crs.py lists every standing change request on open PRs outside the core team, with commits pushed after it, open threads, and whether a later mozzy11 review already re-checked it. SKILL.md runs it at the start of a run and before the report, and every VERIFY line is verified and dismissed before any approval. Evidence: user, 2026-12-15, "before you approve, cancel all fully addressed and tested Change Requests".
- An item the author answered without a code change is not addressed, even when a project guide backs the answer; it goes to the user in G. Evidence: #5267, Agaba-derrick's integration-test request answered with backend-testing-best-practices.md line 18.

## 2026-12-15 review-all-prs red_checks.py (session a5df55f1, after the run)
- red_checks.py classify: a job log with failed tests (Maven "There are test failures" / "<<< FAILURE!", Jest "Tests: N failed") is always CODE? and lists the failing tests. Evidence: #5516's Backend shard 1 failed DBOrderPersisterMergedPatientTest (1 failure, 2 errors) and was labelled INFRA because a "connection reset" line appeared elsewhere in the 3800-test log.

## 2026-12-15 retro of a5df55f1 (review-all-prs run 20261214-192106)
- review-pr CI attribution: a new backend test class that errors in one shard and passes alone depends on seed rows an earlier fixture truncated; list the seed tables its code path reads and replay the shard's preceding classes in order before fixing. Evidence: #5496's first fix covered address parts, a second round found the test catalog, and the author found status_of_sample (13 errors on the PR head in the replayed order, 13/13 after the fix).
- claude-work/bin/overlay-test.sh prints the surefire "Tests run" line of every class it ran: with `mvn -q` a green run printed no counts, and each of four #5496 runs needed extra calls to read target/surefire-reports.
- Memory: the system_role fixture note now covers status_of_sample, address_part and the test catalog, with the seeding pattern and the replay method; hub_ci gains the intermittent Maven Central failure in the analyzer-components Bridge jobs (#5255, #5492, #5508, #5516).
- Kept: the gate rescan of the prior-approved PRs surfaced new author comments on #5496 and #5498 in time to act on them in the run. Permission log: empty. No user corrections.

## 2026-12-14 retro of 063790ea (review-pr second self-review of #5509); 5f7355a9 dropped (43 lines after its 15:00 UTC retro, no user messages)
- review-pr walk step: on legacy JSP pages (TB, `/api/OpenELIS-Global/*`) an AJAX `alert()` follows Tab, blur or save; snapshot and answer it with `browser_handle_dialog` before any `browser_evaluate`. Evidence: a `browser_evaluate` sent 3 s after Tab out of `#labNo` hung for the MCP's full 1800 s idle timeout; `browser_handle_dialog` cleared it at once.
- `~/.claude.json`: the playwright MCP server gets `"timeout": 600000`, so a missed dialog costs 10 min at most (long `filename` walks still fit).
- Memory: hub_walks gains the legacy-page dialog line.
- Kept: base-vs-head inversion runs through iso-suite.sh while the walk continued. Permission log: empty.
- ff9d7b60 (reply-openelis-talk, thread 2520): no user corrections, no tool friction; no change.

## 2026-12-14 retro of 5f7355a9 (review-all-prs run 20261214-070938, reviewed through 15:00 UTC)
- review-all-prs §7: before the report, act on everything `decide` shows as N "head moved":
  - Base merges only: carry the review.
  - Author commits after a change request: re-review now, verify each item, clear the request with `prs.py dismiss`, then approve.
  - Author commits after an approval: record the delta.
  - Then approve waiting fork runs on the current heads of reviewed PRs.
  Evidence: the user's mid-run message ("if there was a request changes ... fully addressed, please cancel that request with a comment"). #5426 answered its change request at 10:46 and was only caught in the final decide pass. #5505's and #5491's author pushes left their runs in action_required for five and three hours.
- review-all-prs §6: added `scripts/red_checks.py`:
  - `classify` reads the job annotations, so a lost runner counts as INFRA; it also matches Maven's "Failed to retrieve plugin descriptor".
  - `rerun-when-done --minutes N` rejects anything that is not a run id.
  Evidence: the run-local helper took the minutes as its first argument; called with only a run id, it exited at once and reran nothing. #5353's lost runner read as CODE? because its log stops mid-step.
- review-all-prs §6: allow one CI wait while the queue is the blocker. Before a second wait, read the queued count; if it is over about 100 and nothing turned green, close the run. Evidence: two 2-hour waits, 173 queued and 11 running, 0 of 56 prior-approved PRs green.
- The rule never to approve over a standing change request was already enforced by `prs.py review` (94b9c44, earlier today, after the user's message).
- Memory: project_method_preauthorize_no_widen rewritten. On CommonValidationsRestController (#5505) a method guard did widen the class guard (slice 14/14, inversion 403), the opposite of QCRestController, so it is now "prove with a slice test plus an inversion".
- Kept: re-verifying a change request live before clearing it (#5426: picker after save, last-entry credit, 6 concurrent reconciles giving one booking, 3 concurrent voids giving one credit, rollback NOT VALID), and frontend inversions (4 of 23 tests red on the pre-fix components).
- review-all-prs §5c: run spotless apply on every file a fix touches (xml, md), not only Java. Evidence: my test-data XML on #5486 and an AGENTS.md rewrap on #5483 turned CI's Formatting red, because the pre-push gate (~/.claude/hooks/pre-push-gate.sh, a protected path, left for the user) runs spotless only when Java, src/main/resources or pom.xml changed. Both fixed with follow-up pushes (2b8baf175d, 2f642ae690).
- Permission log: one compound `update-ref -d; rm -rf` call; the skill already puts each cleanup `rm -rf` in its own call. Cleared. Queue: 046fdfc5 already had its retro; dropped.

## 2026-12-14 retro of 046fdfc5 (review-pr self-review of #5509, OGC-1738, Decision: Approve)
- review-pr lint/format: run CI's own scripts from the PR copy (`npm --prefix <copy>/frontend run lint` and `run check-format`) instead of eslint/prettier with absolute paths. Evidence: from another cwd prettier flagged a file CI's `.prettierignore` (`reports/`) skips and ESLint said "File ignored because outside of base path"; both were false.
- review-pr Liquibase: for a context switched on after an upgrade, diff a fresh install of the context against a late enable (schema, constraints, indexes, changelog md5, counts, name-resolved rows), plus a second boot and an already-ran DB. Evidence: it showed identical schema but 30 TB tests without PRIMARY components and 330 links without display order, the review's main Optional item.
- review-pr CI: CI that has not started (all runs queued behind a deep queue) is replaced by the local cheap jobs plus targeted tests and inversion, named in the verification line; a self-review Decision may rest on them, anyone else's Approve still waits for green CI. Evidence: 7 runs queued 50 min behind 344 others.
- Memory: claude-work `tb-page-walk-recipe.md` updated (late ci_TB enable boots with #5509, browser resave via hidden sampleId, letters-only requester names, jQuery 1.8 has no responseJSON); hub_walks TB line marked as pre-#5509.
- Kept: inversion per fix (15/27 backend, 2/18 frontend red on base); dropping the status-row label lead after the live walk showed no SAMPLE status history row is written. Slips: three bundled browser-call blocks, all stopped by the one-call hook (no state change).
- Permission log: one entry from 5f7355a9 (a `${(f)FILES}` loop in a #5492 review), already forbidden at the top of review-pr; cleared.

## 2026-12-14 retro of 74a763c4 (headless review of openelis-analyzer-bridge #128, skipped)
- No user corrections; the two failing Maven runs were the intended inversion checks against the Bridge develop parser. Permission log empty. No skill change.

## 2026-12-14 retro of a4efc26c (resolve-by-criteria campaign, reviewed through 2026-12-14T09:45Z, still running); dedb034c dropped (76 lines after its 12-11 retro, no user messages)
- resolve-issue spec hygiene: before the first push, list every literal the diff removes from frontend/src and every value rendered differently (Yes/No for a boolean, a test id built from a translated label) and grep specs, page objects and fixtures for each. Evidence: #5481 lost two CI rounds after the review (`toHaveText("false")`, `all-permissions-All-Lab-Units`).
- resolve-issue release-tools: an extra stack brought up for one walk (HIE, FHIR store, review clone) comes down right after it, and tc-reap.sh runs after every backend suite. Evidence: "are you done with testing the openmrs openelis hie ?? ... please remove the containers" (12-09) and "who use the postgress contaiers ??" (12-10).
- resolve-issue regression matrix: tabbed and multi-step forms are walked forward, back and forward again in every lane. Evidence: the user found Enter Order dropping tests and panels after a tab switch (12-09); no walk had gone backwards.
- resolve-by-criteria 3a: rerun the criteria JQL plus every open assignment at each resume, each status and before the next issue, and name new keys. Evidence: "please refrect all the newly assigned to me" (12-07), "also include all the new issues assigned to me" (12-14).
- Kept: the 12-10 memory pause was handled by project (suite stopped, stack stopped by project, CI watchers only), and remote-only work (spec fix, merge, Jira) continued without touching Docker; #5481 merged, deployed to testing, Jira Acceptance.
- Permission log: empty.

## 2026-12-11 retro of dedb034c (iSantePlus mapping campaign, PR #5482 loader fix), 9245075d and 0f9e8356 (headless reviews of #5481 and #5482, skipped), c94e417a (talk reply, already covered by 200bc43)
- resolve-issue §3 project specifics: a Docker memory block is resolved in the same turn (clean unused containers and images, go light, raise Docker Desktop `MemoryMiB`, restore at cleanup), never by waiting on another session. Evidence: dedb034c 2026-12-09, 63 min on a watcher, "sorry youre waititng for what ??" and "find a way to test this and move"; the 10 GB raise unblocked it, then stayed set until 2026-12-11 while the user "cant even open chrome".
- Memory: new feedback_memory_block_find_a_way (recipe and restore), linked from the dev-stack hub; project_docker_vm_readonly_kills_postgres records the restart hang recurring on the restore (kill -9 recovered at once) and the MemTotal 0 false start; project_test_results_loader_inactive_dups now records the #5482 fix, the reload API path (Catalog Import has no test-results) and the header-first CSV rule. MEMORY.md compacted from 19.6 KB to 16.2 KB with every entry kept.
- Kept: the #5482 pipeline ran clean end to end (full suite, live walk through startup and the reload API, CI 19/19 plus E2E, independent review approved with nothing required, merge with a separate branch the user approved for this one PR).

## 2026-12-10 reply-openelis-talk: every line defensible in plain words
- §4: the user posts the reply as their own, so each condition or guard rail states in plain words what it prevents, and a bullet never chains conditions without their reasons. Evidence (from the retro of d5cfc18f): the user asked "explain to me this Spring Boot jars" about the thread 1748 bullet that packed three guard rails (version pin, no `@EnableAutoConfiguration`, dependency tree diff) into one sentence.

## 2026-12-10 retro of ten sessions: #5467 review rounds (75674ac5, a72bf8a3, 4597657c, 79f685ce), #5471 review (691cc988), wiki examples page (ec164941), reply-openelis-talk creation (d5cfc18f), GSoC 2027 post and page (34a00240), SATUSEHAT module summary (57acc0f4), 118229fd (no work)
- review-pr §0: database reads go through `claude-work/bin/oe-sql.sh`, never a typed `docker exec ... psql`. The four #5467 rounds ran 147 direct psql calls and hit 38 column errors (`si.sample_id`, `sr.last_updated`, `o.observation_type_id`, ...); the helper prints real columns on the first miss, and the #5471 round, which used it, recovered at once. The rule sat only deep in the API-probe step.
- resolve-by-criteria run log: write it with Edit or one `printf >>` in its own call, never tailed onto a `cd && git reset --hard && rm -rf` chain; points at resolve-issue's never-prompt rule. Evidence: the one Bash entry in the permission log (a4efc26c, 2026-12-10 17:36 local).
- Permission log: read-only Slack search/read tools (118229fd, four prompts) and claude-artifacts read tools (57acc0f4, one prompt on a Claude Doc link) added to the allow list. Log cleared.
- Memory: analyzer-run-sql-columns gains the new guesses; feedback-be-direct records two more "too much" corrections (ec164941 wiki page, 57acc0f4 summary accepted at 160 words after 935/352/255/352) and the shape for text the user hands on; integration-wiki-section records the stale Confluence editor draft after an API PUT and the `status=draft` check.
- Kept: the #5467 rounds each found or cleared a real defect (side-nav Enter Order kept the previous order's selections; a saved vector order's requestor renamed on save; both fixed and approved), and the #5471 review confirmed the one-clock fix across time zones. d5cfc18f's reply-openelis-talk corrections were applied in-session (4de9d5f to 690b401). 34a00240 and ec164941 already saved their memories in-session.

## 2026-12-10 reply-openelis-talk: the user is Moses_Mutesasira
- §2: posts from `Moses_Mutesasira` are the user's own (an earlier run of this skill), so the reply follows up on the user's last post, answers what came after it and never treats Moses as a third party; the linked post comes first, and other unanswered questions to the user since that post get a short part of the same reply. Evidence: thread 2307 #9, "am the one who post as Moses Mutesasira. so my reply was still from you ... always put into consideration where i reply".

## 2026-12-10 reply-openelis-talk: confirmed shape
- The rendered thread 2533 reply (bold labels, bullets, one ping, issue links wrapped in text, about 330 words) drew "great. that was nice". It replaces the icy example as the target shape; §6 keeps the rendered-only rule with its reason and drops the quoted complaints.

## 2026-12-10 reply-openelis-talk: rendered for good
- §6 and the description: the reply is rendered markdown, never a code block. The code-block version pasted literal `**` into Discourse a second time ("youre repeating the same mistake i earlier mentioned"); the user wants the rendered format with clickable issue and PR links. The earlier code-block entry below is superseded.

## 2026-12-10 reply-openelis-talk: code block again, links wrapped in text
- §6 back to one three-backtick `markdown` block: the rendered reply had no copy button ("i told you i only need to just press copy and paste"). The forum runs Discourse 2026.12, whose rich editor parses pasted markdown (`markdown-paste` extension) and whose markdown editor renders in the preview, so the formatting stays ("i like the formating, only make the Prs links clickable").
- §5: every issue, PR, commit or page is a markdown link wrapped in descriptive text, never a bare `#5552` or URL ("all the links should be clickable ... wrap up the actual Prs and issue links"); the title comes from `gh issue view` / `gh pr view`.

## 2026-12-10 reply-openelis-talk: rendered, never a code block
- §6 and the description: the reply is the whole final message, rendered in the chat. The user copied the four-backtick block's raw markdown into the Discourse composer and it showed the `**` literally ("please make this rendereable in doscource, now there are ** shit"); a select-and-copy of the rendered message keeps the formatting.

## 2026-12-10 reply-openelis-talk: the reply alone, one ping
- §6: the final message is only the copyable block. The talk thread 2533 reply opened with a "Written for" line and closed with check-before-posting notes; the user: "dont put shit like written for so and so. make it natural. just create a response to the thread and probably just ping someone specific". §5: only the person answered is pinged, everyone else is named in plain text; the example's second @mention became a plain name.

## 2026-12-10 new skill: reply-openelis-talk
- openelis-global/reply-openelis-talk: "reply to openelis talk <thread link>" fetches every post from Discourse's `/raw/<topic id>`, works out what is still open, checks claims against OpenELIS-Global-2 at upstream/develop (read-only, no checkout), and returns the reply in one four-backtick `markdown` block for the copy button. Built from the talk thread 2307 reply: the user liked the Discourse formatting but wanted it shorter and higher level without losing the important details, so the skill targets 150 to 300 words and carries the condensed version as its example.

## 2026-12-09 retro of six headless review-pr rounds (#5455: a937846d; #5457: 287dac36; #5459: 0b37b70b; #5463: 399584a1; #5466: 8fe76f08; #5467: 92919d05) and 88d723ca's tail after 2026-12-08T08:03Z
- review-pr: the never-prompt line now also bans zsh parameter expansions and a `files=$(...)` loop; two permission-log entries from 287dac36 (#5457, bypass mode) looped `for f in ${(f)files}` over git diff output to check en.json keys. The same rule already sat in resolve-issue only.
- Permission log: nine more entries from a4efc26c (resolve-by-criteria campaign started 2026-12-03), all `${(f)PATHS}` or `VAR=$(...)` chains; that session loaded resolve-issue before the 2026-12-08 rule, so no new rule. Log cleared.
- No change from the six rounds: none was corrected, the one-browser-call hook denied three calls, and #5459, #5463 and #5466 merged. 88d723ca's tail held one inventory call.

## 2026-12-08 retro of 88d723ca (review-all-prs run 20261208-060931)
- review-all-prs prs.py (df6f1b4): every command except `show` and `wait-ci` takes an flock on `.prs.lock`. A kick_ci.py wave rewrote ledger.json beside four `record` calls and dropped them (#3920, #3930, #4828, #5255 re-recorded).
- review-all-prs prs.py: `report` keeps PRs merged or closed earlier in the run when a mid-run `inventory` lists only open PRs (it showed 1 merge where the run made 3 and 0 of the 2 stale closures), and `decide` on a merged PR keeps its merge kind from the run record or the ledger (a decide over the run's keys had turned #5192's and #5264's "approved-regular" into None).
- review-all-prs SKILL §2a: kick waves start with `run_in_background`, never `&` (wave 7 needed a `kill -0` waiter); a red PR whose failing tests develop has since fixed is a kick, judged by run `createdAt` against the fix (18 PRs red on runs created before #5428); a workflow GitHub never created on an unmoved head goes in the report. Batch copies take fix files only from refs fetched into the shared checkout (`git show <missing sha>:<path> > file` emptied two #5439 files), and a subset failing in untouched classes is checked class by class for pollution.
- review-all-prs SKILL §8: confirm each fix clone is in its PR head, then let session-cleanup.sh delete it; the hand-written multi-path `rm -rf` was this session's only permission-log entry. Log cleared.
- Memory: new project_mock_springcontext_freezes_statics (a plain test mocking SpringContext froze SampleEditServiceImpl's canceled status id, 20 errors later in the fork; an unrestored MessageUtil broke DateUtil); hub_walks role-user recipe gains the CSRF header, global role ids and the Pathology/IHC/Cytology lab-unit requirement; the Jira fallback memory records a recurrence (Jira called blocked from the session-start notice, then the first call worked).
- Kept: the batch live walk confirmed #5437's pathology report path and role denials, #5439's duplicate lab number refusal, #5443's rename without restart and #5438's modal text; the inversion runs (4 failures on #5437's head, 20+4 on #5439's) drove both pushed fixes.

## 2026-12-08 retro of 825bf853 (dev updates after the 12-07 headless-review retro) and 2f2e8261 (review-all-prs session tail after 2026-12-07T13:07Z)
- resolve-issue: "Bash commands that never prompt" near the top: no zsh parameter expansions (`${(f)VAR}`, `${=VAR}`, nested `${${...}}`), no `VAR=$(...)` then a loop, no `cd` chain; one `grep | xargs` pipe or a scratchpad script with its absolute path. Evidence: the three permission-log entries (a4efc26c, 2026-12-08T03:03 to 04:30), a `for f in ${(f)F}` grep loop and two jar inspections built on `J=$(ls ...)` and `${${C%.class}//\//.}`. Log cleared.
- No change from 825bf853 (dev updates ended on "great") or 2f2e8261's tail (#5354 merged by another account while its pins check waited; remaining-work comments posted; ended on "thanks").

## 2026-12-07 retro of two headless review-pr rounds (#5430 r1: 474bafc4; r2: 6f42f945)
- review-pr §3: the PR's changed test classes and their inversion check run before the full suite, and a full suite stopped early is reported with its class count and failures. #5430 r2 started the full suite first beside the author's suite, stopped it after 70 minutes at 568 of 1,499 classes, and only then ran the targeted classes (82/82) and the inversion (6 red), which settled the review.
- Kept: r1's live walk found two real defects (two instrument runs mixed in one stored result; the 1.1, 1.2, 1.1 case ending at 1.2) and r2 confirmed both fixed on the stack. The "Continue" turn in r2 was the session's own fallback wake, not the user; it caught one wrong class count in the posted review, edited in place.
- Permission log empty.

## 2026-12-07 (session 2f2e8261, user instructions after run 20261207-065622)
- review-all-prs: Transifex translation PRs are low-risk whatever their size (user: "please always approve transifex PRs and merge where possible", on #5354). `policy.classify` gives an `openelis-bot` PR whose files all match `config.json` `translation_globs`, and never the English sources (`translation_source_files`), the kind `translation` with no low-risk blocker; a clean review with every check green approves and merges it in the same run. §3 says how to review one. Test `test_transifex_pr_is_low_risk_and_merges_on_a_clean_review`. #5354 approved; it merges when its pins check reports.
- review-all-prs: after every merge the PR's GitHub issue is closed when GitHub left it open (user: "once a PR is merged, if the corresponding issue is not closed automatically by github, please close it"). `prs.close_linked_issues` runs in `merge`, `merge-approved` and `reconcile`; `prs.py close-issues <keys>` covers merges made elsewhere. `policy.linked_issue_numbers` reads GitHub's closing references, a "(#N)" title and Fixes/Closes/Resolves; `partial_issue_numbers` drops a title reference the body calls partial, and `prs_naming` keeps an issue open while other open or merged PRs name it (a series). The first dry run would have closed #3459 (an ESLint cleanup with 725 errors still on develop) through #4738 and #4739, which is why the series rule exists. Backfill over 112 merged PRs closed #2492, #4130 and #5220. Test `test_linked_issue_numbers_reads_closing_refs_title_and_keywords_only`.
- review-all-prs: an issue that merged PRs only partly fixed gets its remaining work defined (user: "if prs did part of the work, please ... define the remaining work", then "leave them under To Do"). §2b: measure what is left on upstream/develop and post one comment with the done items ticked and a "Remaining" checklist; no label, the issue stays open; post again only after another PR naming it merges. `close_linked_issues` notes now say so. First done on #3966, #3459 and #3759.
- Memory: feedback_transifex_prs_approve_merge, feedback_close_issues_of_merged_prs.

## 2026-12-07 retro of 2f2e8261 (review-all-prs run 20261207-065622, in-session, reviewed through 2026-12-07T12:10Z) and c747aa75 (architecture diagram update)
- review-all-prs merge gate: green CI that predates develop changes to the same code area blocks the merge (`CI predates develop changes to java:<package>`, never bypassed; `merge-approved` too). `policy.change_area`/`develop_overlap` map a path to its org.openelisglobal package (main and test alike) or frontend component folder and skip translation files and lockfiles; `prs.develop_files_since` lists develop's files after the PR's head commit with one commits call and one compare call. Evidence: this run merged #5235 and #5290 on green runs from 12-02; develop had changed notifications (12-04) and the compliance error handler (#5423, 77 minutes before) and went red on two tests, which then failed four other PRs' shards; the fix went onto #5271. New test `test_green_ci_older_than_develop_changes_to_the_same_area_blocks_the_merge`; checked live (#3980 flagged, #5192 and #5271 clear).
- review-all-prs: new `scripts/carry_review.py`, called by `kick_ci.py` after an update-branch, carries a clean review to the new head when only base merges landed and the PR's own patch-id (or changed lines) is unchanged. Evidence: the report put 47 reviewed PRs in N because each kick moved the head off the reviewed sha; a one-off script re-recorded 26 of them by hand.
- review-all-prs §5c: new `scripts/fix_clone.sh <n>` makes the fix clone with every step (shared objects, session-track, fork and upstream remotes, tracking branch, node_modules link) and keeps local commits on a rerun. Evidence: the pre-push gate blocked a push twice this run on a hand-made clone without the link, the third session after the 12-02 and 12-06 rule lines. Tested twice on #5192.
- review-all-prs §7: `decide` over the run's keys before `report`; end the run once every PR is reviewed and kicked when the queue cannot clear (397 to 451 queued, 3 to 5 running), since this run's approvals count only in the next. Helpers and logs live in `runs/<id>/tools/`: a reboot wiped the scratchpad copies and every background job mid-run.
- prs.py takes a bare PR number as a key when one repository is configured ("cannot read PR key '5355'").
- review-pr §0: write container names into each command, never `C=<name>; docker exec $C`: the one permission-log entry (474bafc4, #5430 review cleanup). Log cleared.
- Memory: hub_ci (develop red from merges on old green runs, how to find it); hub_walks (vitest `--root`, Vite import cache after a .jsx/.tsx swap, `browser_close` with no page launches Chrome and hangs 180 s, notification template and referral event names); project_transifex_plural_shape (a leading plural then plain text leaves its tail untranslated; 16 en.json keys, found on the #5354 review).
- c747aa75: no change. The user narrowed the request mid-turn ("only update the diagram please"), the session changed only the diagram and ended on "great thanks"; its recipe is already in project_integration_wiki_section.

## 2026-12-07 retro of seven headless review-pr rounds (#5421 r1 to r4: 3d386275, 4bda5453, 4b60e43e, 7f329a0a; #5423 r1 to r3: 317eddd5, 3ef6c307, b0a964ea); f7fd60a6 dropped (nothing after the 12-06 retro)
- `claude-work/bin/fe-lint-changed.sh --compare <repo> <base> [<head>]`: lints each changed frontend file at both refs through ESLint's `--stdin --stdin-filename`, prints base and head counts per rule with the head-only messages, and exits 1 only when a rule's count rose. Replaces a4efc26c's loop that wrote `__base_<file>` copies beside the compliance files, linted and removed them (the two permission-log entries, 2026-12-07T06:03). Tested on e8c2098c8a (both directions: clean compare rc 0, reversed compare marks `react-hooks/set-state-in-effect` NEW with rc 1) with the checkout left untouched. resolve-issue's lint line names it. Log cleared.
- No change from the seven rounds: none was corrected, each round found a real gap in the code the previous round's fix added (order entry Edit details sync, duplicate site code, length limits; compliance delete handlers, server-side list paging), and both PRs merged (#5421, #5423). The one-browser-call hook denied four calls across them.

## 2026-12-06 retro of a4efc26c (resolve-by-criteria campaign from 2026-12-03T07:58Z, still running, reviewed through 2026-12-06T08:03Z), f7fd60a6 (review-all-prs tail after 2026-12-02T09:34Z, idle since 2026-12-03T08:10Z) and six headless review-pr rounds; 415ddac1 dropped (nothing after its in-session retro)
- resolve-issue §5 CI triage: infrastructure means the runner failed outside the app; a Playwright failure in the app's own flow (auth.setup bounced to `/login`, "Failed to fetch" on localhost) is read from its trace before any rerun. #5413's core shard 3 auth.setup was rerun as a flake at 18:18Z and failed again at 19:20Z; the trace showed `/LoginPage` answering 20 ms after `ValidateLogin` with a fresh session cookie (a sign-in race, fixed in the PR). #5392's two auth.setup reruns on 12-03 had the same shape.
- New helper `claude-work/bin/pw-trace.py <run-id> <project>-traces-<shard> --test <name>` (or a local trace.zip): failed steps, console errors and the request table with timings, cookie sent and Set-Cookie. Three trace parsers had been written by hand (a4efc26c twice, 1bb47ac4). Tested on run 47391737944's `core-traces-3`: it shows the race in one table.
- review-pr §3 attribution: same rule for the reviewer, citing the good outcome (#5413 r1, 1bb47ac4, read the trace and named the race within 15 minutes while the author's rerun was queued).
- resolve-issue §4 spec locators: `hasText` is a case-insensitive substring of the whole row; pick a row by its own cell. #5413: "Result <id>" matched "QC result <id>", and the pathology spec's `hasText: "A2"` matched a stain named "E2E stain mx9ia2nvu5" (a CI flake whenever the random suffix held "a1" or "a2").
- resolve-issue §3b regression matrix: a *Timers* scenario (wait through a poll between focus and typing; `page.clock` in the spec). Kept: the MCP walk's own pace found the login page stealing focus on every 10 s session check, so a paused password went into Username in plain text; green suites had missed it for months.
- resolve-issue pause: an in-flight git write (the commit hook's 10 minutes of spotless) is waited out before the pause reply, and a resume starts with `git status`/`git log -1`. 12-05: the OGC-1498 commit was killed in its hook five minutes after "paused" when the session closed; the resume found the fix staged and committed it again.
- resolve-issue cleanup: corrected the 12-04 line that said to give MCP tools a scratchpad `filename`; every Playwright MCP `filename` must sit under `<repo>/.playwright-mcp` (three "outside allowed roots" refusals in a4efc26c).
- review-all-prs §5c: the `node_modules` link is part of every fix clone. #3930 (backend fix plus a develop merge) was blocked by the gate's prettier on 12-02 because the old line said "for a fix that touches frontend/".
- Considered and dropped: a PreToolUse deny for `browser_run_code_unsafe` awaiting a write's response. a4efc26c lost 30 minutes to one more such hang (NotifyUser Submit, `resp.text()`) and an hour to a wedged MCP on 12-03, but a replay of 136 transcripts found about 105 such calls and 3 hangs, so a deny would cost more than it saves; the written rule stays and the memory records the numbers.
- Permission log: six a4efc26c entries, all hand-written loops. New helpers replace them: `parked-check.sh` (tag against tree or another ref, three entries), `park-tree.sh` (park the tree as a tagged commit through a temporary index, one), `pr-threads.py list|reply|check` (review threads, one), `fe-lint-changed.sh` (prettier and ESLint on changed frontend files, one). Each was tested on scratch repos or read-only against real PRs; `pr-threads.py reply` was not run against GitHub. resolve-issue names them where the loops were written. Log cleared.
- Memory: new project_e2e_auth_setup_signin_race (hub_ci); project_playwright_mcp_tool_facts (filename roots, `hasText`, hang replay); feedback_proactive_status_updates (say whether the session must stay open while watchers run: f7fd60a6 "so you keep watvhing them or i rerun the whole review session ??"); project_parked_commit_one_pr_at_a_time (helpers).
- No change from the headless reviews e76e012b and 4f7964c6 (#5405 r2, r3), 5a553b50 and 84ffdb74 (#5411 r1, r2), 1bb47ac4 and 5614b720 (#5413 r1, r2): none was corrected and all three PRs merged. The one-browser-call hook denied nine calls across them, so it is working.

## 2026-12-04 (session a4efc26c, user instruction)
- resolve-issue + resolve-by-criteria: the checkout ends every session with no local dev leftovers. Explained the two sources (walk downloads saved to the repo root; catalog-import specs storing CSVs under volume/configuration, which the dev stack reloads) and made session-cleanup.sh delete untracked repo-root downloads and untracked files under volume/configuration, never source trees or nested checkouts. Evidence: user asked why label-BOX-001.pdf, manifest-BOX-001.pdf and *-e2e.csv files remain after sessions.

## 2026-12-04 retro of 415ddac1 (review-pr #5405, in-session, reviewed through 2026-12-04T01:05Z)
- New PreToolUse hook `claude-work/hooks/one-browser-call.py` (matcher `mcp__playwright__.*`, registered in `~/.claude/settings.json`): denies a browser call that follows another browser call in the same assistant message, found through the transcript by tool_use_id, and fails open. The written rule was broken in five blocks this session (click+snapshot, navigate+type, select+find, click+find, select+snapshot; three stale refs, two "does not match") after four earlier sessions. Replayed on those five blocks: every second call denied, first calls, single calls and a browser+Bash block allowed. review-pr §0 names the hook. It takes effect in the next session.
- review-pr §3: the local suite gets `timeout: 7200000`; beside a light stack and two other Maven runs it took 2 h (10,400 tests) and was killed at the limit just after Maven printed its totals. On a kill notice, read the last `Tests run:` total before rerunning.
- review-pr §5: on a self-review of a small PR, push nothing; the finding goes in as an Optional item or inline comment with its evidence, and the decision stays Approve. Settling the small-PR rule against fix-every-bug took four memory and skill reads this session.
- Memory hub_walks: test alert walks (catalog Alerts section, `clinlims.notifications`, `is_enabled`; two failed queries guessed the names) and no React UI for quantified dictionary results (integration test only).
- Kept: the evidence rule reworded two draft lines (patient report "unchanged" without a develop comparison) before posting; the probe on base and head proved the multi-select gap was pre-existing before the review called it out.
- Permission log: a4efc26c's five lines stay for its own retro (still running).

## 2026-12-04 retro of e045c47b, f9fe0885 (headless review-pr #5404 r1, r2) and 01a76b32 (tail after 2026-12-03T17:02Z)
- review-pr §3 walk: leave a dirty form through `browser_run_code_unsafe` with `page.once('dialog', d => d.accept())` before `page.goto`, never a plain `browser_navigate`, which waits the full 60 s on the beforeunload dialog. Both #5404 rounds hit it six times (order entry, batch entry setup), about six minutes; the old line only named the recovery.
- No other change: neither review was corrected (r2's threads were fixed by the author and #5404 merged); the 01a76b32 tail was the known en_US PatientResultsPdfTest failure (hub_backend_tests).
- Permission log: a4efc26c's five lines stay for its own retro (still running).

## 2026-12-03 retro of 01a76b32 (review-pr #5392 r2, in-session)
- review-pr §1 re-review: when the fixes span several files, revert them in a second compiled copy with exact-once text reverts and run the new tests beside the head run; nothing to restore, and every fix needs a red case (#5392 r2: 16 of 30 red, at least one per fix, 14 controls).
- review-pr §3: a `-Dtest=` subset names its classes. The package pattern `**/common/provider/validation/*Test` pulled a plain unit test that poisoned `DateUtil` for the fork, and the Spring classes after it failed with NoClassDefFoundError; one 25-minute rerun.
- Memory: new project_dateutil_poisoned_by_plain_test (indexed in hub_backend_tests); hub_walks lab-number line corrected (the Admin Lab Number page applies the format at once, no restart) and given the TB patient report's ReportPrint-only check.
- Kept: the evidence rule held the package line to the four packages that had finished; the posted body named only those, with CI's shards for the rest.
- Permission log: a4efc26c's four lines stay for its own retro (still running).

## 2026-12-03 retro of 0bcb94e0 (review-pr #5392, in-session)
- review-pr §0: "one browser call per tool block" raised from §3 into the ground rules. It had been broken four times (#4799, #5007, #4858, and now #5392, where navigate, click, fill and click in one block pressed Generate on an empty form). A target that answers "does not match any elements" is not re-sent (the same `role=dialog` snapshot failed five times).
- review-pr walk cleanup: `claude-work/bin/session-cleanup.sh` now deletes the `.playwright-mcp` files the session's transcript names. The skill no longer sweeps by time, since a parallel session writes there too, and never with a Bash `rm` loop, whose variable target raised the only permission prompt of the session in bypass mode. This session's log line was cleared; a4efc26c's four lines are left for its own retro (still running).
- Memory hub_walks: lab-number format walks (site_information keys, by-lab-number lookup only finds the current format, compare by patient, curl re-login after a restart).
- Kept: the evidence rule caught an unproven claim in the draft (a Results-made referral keeping its range), which was dropped before posting.

## 2026-12-03 retro of dbe887ad (tail after 2026-11-30T18:40Z, ended), 2ebcd288 (tail after 2026-12-02T02:11Z, ended), 6c7daba9, dfb034e7; a15c5d6b dropped (retro on 2026-12-02)
- resolve-issue, resolve-by-criteria, review-pr teardown: a user-requested teardown covers the shared stack once no peer session uses it; run `scripts/dev-stack down --volumes --yes` yourself. dbe887ad: "tear down all your session stuff" ended with the command handed to the user, who then had to say "please tear down all containers".
- resolve-issue final summary, resolve-by-criteria final report: every ticket and PR named is a link (2ebcd288: "OGC-1738" alone drew "sorry where is the follow up ??").
- review-all-prs "Where things live": no `cd` before `gh --repo`, cleanup `rm -rf` in its own call, literal paths for a lockfile check (both 2026-12-02 permission-log entries, f7fd60a6). Log cleared.
- Memory feedback_be_direct: links for tickets, and explain a concept by where it lives plus one example (dbe887ad config-loader explanation took three clarifying questions).
- No change from 6c7daba9 (Slack answer on PostgreSQL 14; image cleanup already a memory) or dfb034e7 (peer heads-ups only).

## 2026-12-02 (session f7fd60a6, review-all-prs run 20261202-022854): user rules for bots, big PRs and stale PRs
- Dependency bot PRs are never fixed; a bump that breaks the build is closed with the failed job (`prs.py close-broken-bot`). User: "dont fix dependant bots PR, if it breaks the code, just close with a reason". Closed #5265, #5260, #5184, #4751.
- Big (major) PRs: nits are fixed by me, a change request only for a major problem (regression, wrong approach, security or data flaw). Approval and merge need a core-approved issue (Jira key, or a GitHub issue opened by or assigned by `issue_check.core_team`); `prs.py issue-check` lists the rest (report section I). Without one: fix the nits, never approve (`prs.py review` refuses), never merge (`merge` and `merge-approved` refuse), report it to the user.
- Never post anything on a PR about its issue link or core-team approval. I had posted 15 such comments after misreading the user; all were deleted at the user's request and `request-issue-link` was removed.
- Stale PRs: author inactive over 90 days and merge conflicts → `prs.py stale` lists, `prs.py close-stale` re-checks live and closes with a standard comment. Replaces "never close for inactivity". Closed #3021, #3823, #3884, #3895, #4010, #4028.
- Agaba-derrick counts as core team for issue approval only (user).
- Memory: feedback_dependency_bot_prs_close_not_fix, feedback_big_prs_need_approved_issue, feedback_close_stale_conflicting_prs (new); feedback_small_prs_fix_and_approve and feedback_review_all_prs_no_bypass point at the big-PR rule.

## 2026-12-02 retro of a15c5d6b (review-pr self-review of #5308) and the permission log
- review-pr §3 shared-stack note: `git show "${R}:<path>"` with braces. The old line said quoting was enough; `git show "$R:frontend/..."` failed five times as `pr-5308ontend`. Memory project_zsh_no_word_split_reset_trap records the recurrence.
- review-pr §3 frontend tests: a lint recipe for a few changed files (`node_modules/.bin/eslint -c <repo>/frontend/eslint.config.js --max-warnings=0 <absolute paths>`); `npm --prefix frontend exec eslint` found no files from the caller's cwd.
- review-pr §3 failure attribution: take run and job ids as two `grep -oE` matches, never a nested `${${R#runs/}%%/*}` (the one permission-log entry, review-all-prs session f7fd60a6); and for a test-only PR whose spec accepts any 4xx, log the response body in archived head and base copies (#5308: the base refusal also named `nextVisitDate`).
- Permission log: 1 entry (f7fd60a6, nested expansion, no allow rule can silence it), handled by the rule above; log cleared. Queue empty. No user corrections this session.

## 2026-12-02 retro of 2ebcd288 (OGC-1713, #5268 merged; reviewed through 2026-12-02T02:11Z, still running), 9711031a (headless r5, corrected by r6), and the queue
- resolve-issue §5: a test red on develop from someone else's merge is fixed in the PR only when no PR for it is open, as its own commit, and dropped at the rebase once develop has its own fix; a CONFLICTING PR runs only its `pull_request_target` checks. #5268 carried the PatientResultsPdfTest fix, #5299 landed the same fix four hours later, the conflict skipped the PR's CI and E2E, and the watcher said ALL_SETTLED on three checks.
- resolve-issue §7: check each Required item on the real shape before coding it (every changeset of the Liquibase context for a schema claim). #5268 shipped a cast and a test for r5's "tb_method_test is varchar", which came from setup SQL without changeset 2023092201; both were removed after r6: one extra CI and E2E cycle.
- review-pr §0 blocking bar: a fourth question, "did I see it only on data or schema I built by hand?", from the same r5 item.
- Helper `claude-work/ci-watch.py`: exits 2 when checks settle on a CONFLICTING PR or without the OpenELIS-Global-2 gates (01/02 Checkpoint).
- Memory: new project_base_test_no_rollback (BaseWebContextSensitiveTest is NOT_SUPPORTED, a planted row hit a duplicate key on the next test), linked from hub_backend_tests; ugrep treats `|` as alternation (a merge-commit watcher exited at once), in project_local_tooling_gaps; hub_walks points at the claude-work tb-page-walk-recipe, whose stale "cast added anyway" line now records the removal and OGC-1738.
- Permission log (2 entries, f7fd60a6 cleanup chains): allow rules for `rm -f` and `sh` on claude-work paths, `pkill -f vite`, `docker ps`; log cleared.
- Queue: 6b1d199f dropped (retro on 2026-11-30); cdc5a7fb, a63eba9c, 5e349292, e018b6b0, fcd29d04, 7a077882, 9f2772c3, 24cac78f, 3736cbc4 are headless reviews nobody corrected, no change; 9711031a covered above. User messages in 2ebcd288 were status questions and the temporary-branch approval; no corrections.

## 2026-11-30 retro of f7fd60a6, dbe887ad, 2ebcd288 (tails, reviewed through 2026-11-30T18:40Z, all three still running) and 6b1d199f (dev updates)
- resolve-issue §5 CI triage: compare a red infrastructure-looking job across PRs and check releases (backports included) before a rerun (both sessions reran the Cypress crash first); a job red on every PR gets a search for a fix in flight (the user's open PRs, other sessions' logs) before a new fix, and "release X lacks the fix" only from a full search. f7fd60a6 read 20 of 26 compare commits, concluded Cypress 15.21.2 lacked the Chrome 158 fix, built a Chrome 157 pin and asked the user for a temporary branch; dbe887ad had bumped to 15.21.2 in #5203 at 16:36Z. Also notes that `E2E / Tests` installs from the PR's lockfile, so a dependency bump works from the PR.
- review-all-prs §2b wait-ci: points the "red on every PR" case at that rule.
- resolve-by-criteria §3e item 2: wait for `E2E / Tests` however long the queue and never offer an early merge (2ebcd288, #5202: "thats not allowed"); the memory said the rule lived there, but the skill did not have it.
- Memory: new project_cypress_chrome158_crash (cause, 15.21.2 fix in #5203, lockfile vs workflow), linked from hub_ci.
- No change from 6b1d199f (dev updates, no correction) or from the connector questions in dbe887ad. Permission log empty.

## 2026-11-30 retro of 007df519, a260996b, cfaca7fb, 998691a9 (headless review-pr rounds r3 to r6 of #5202) and the permission log
- review-pr §1 re-review: confirm an inversion's restore with `git show <head>:<file> | cmp - <file>`. Two rounds (r3, r6) checked it with `git diff --no-index <(git show ...)`, which failed with "fatal: cannot hash /dev/fd/12" and needed a second call.
- review-all-prs §5c: run spotless inside the fix clone (`mvn -o -q -f <clone>/pom.xml ...spotless-maven-plugin:apply -DspotlessFiles=...`, verified offline in about 10 s on the 3079 clone). All four permission prompts in the log (f7fd60a6, #3923 and #3079) came from copying files into an iso copy, formatting there and copying them back with variable `cp` targets.
- The reviews were not corrected: each round found real bugs (r3 Remove Sample audit row, r4 three walk-found bugs, r5 collection date wiped on multi-test tubes) and r6 approved; no rule change. The oe-sql repeats were state reads after UI steps, not failures. Permission log cleared.

## 2026-11-30 (session f7fd60a6, review-all-prs run 20261130-041750)

- review-all-prs §2a step 4, §5a, waiting-on-author row, decision table: small PRs (bug fix, typo, refactor, test, minor improvement) are finished by me on the first review: fix every finding on the branch, resolve threads, approve in the same run, merge next run on green; change requests only for big features; old change requests on small PRs are converted the same way. Evidence: user, "only make request change for PRs that introduce big feature ... fix all the nit pick and approve and merge on the next run once ci is green" after #3074 and #3293 sat on change requests.
- review-pr §5: same rule at the verdict step.

## 2026-11-30 retro of dbe887ad (tail after 04:24Z, OGC-1200 #5203 review round)
- resolve-issue §3 inversion: a scripted inversion edit is chained to the test with `&&`. Twice a Spotless-rewrapped line made the edit fail ("ValueError: substring not found", 11-30; an AssertionError on 11-26) and the test then passed on the unchanged fix.
- Memory parked-commit-one-pr-at-a-time: check untracked files after moving develop between slices; 15 parked 10a files stayed untracked after the reset to the 9d head, compiled into the 9d stack and failed four vitest files.
- The mid-turn status question was answered in the same turn (rule from the earlier 11-30 entry held). #5202 already renumbered its changeset to 053, so the Liquibase clash is resolved. Permission log empty.

## 2026-11-30 retro of 2ebcd288 and dbe887ad (tails, reviewed through 2026-11-30T04:24Z, both still running), 08f498fc (review-all-prs, tail), 93dc6e3e and ed4f718c (headless reviews of #5203 and #5202); 6fe09b27 dropped (retro in-session)
- resolve-issue §2: when `develop` carries another session's PR, the first wait message says so plainly and offers a temporary fork branch as the user's choice for that PR, with the steps that opened #5202 (shared clone, branch tracking upstream develop, linked `frontend/node_modules` for the gate's prettier, push to `fork <ticket>`). 2ebcd288: OGC-1681 waited a day behind the OGC-1200 campaign with "say OGC-1681 first" as the only offer; user: "sorry what do you mean cant open ??", then "can temporaliyl make this thru another branch , just for this one ??". Memory branching-user-controls records the one-PR approval.
- resolve-issue §3 and review-pr Liquibase check: a new changeset number is checked against every open PR's files, not only develop. #5202 took 3.6.x.x `051` fifty minutes after #5203 opened with `051` and `052`; a contributor caught it on 11-28, the self-review and both headless reviews missed it.
- resolve-issue §0 status: a mid-turn message is answered in the next message, and a resumed session opens with the status block. After the 11-30 resume both sessions got "what are you working on now and what the status ??" within four minutes; dbe887ad posted three step notes without answering. Memory proactive-status-updates updated.
- session-retro: `retro_signals.py --since <time>` reads a resumed session from its last retro (dbe887ad is 138 MB); §1 says how resumed and still-running queued sessions are read and dropped.
- No change from 08f498fc's tail (its lessons were committed in-session in 2fbeb72 and 4e08aee; the zsh glob abort and padded sha are already covered) or from 93dc6e3e and ed4f718c (not corrected; ed4f718c stopped at the weekly usage limit before posting). Permission log empty.

## 2026-11-26 retro of 6fe09b27 (review-pr #5202, self-review, request changes)
- review-pr §3: for an audit or history view that derives a row's new value from the next row or the current record, change the same field afterwards through every other writer and re-read the trail. The walk found the Required item this way (aliquot after usage read "blank -> 3.000", order cancel after disposal read "-> Entered").
- review-pr ground rules: take a waiter's pid from `pgrep -f` in a separate call; a background `until ! kill -0 $(pgrep -f ...)` matched its own zsh line again despite the memory. Memory pgrep-waiter-self-match notes the repeat.
- Permission log empty.

## 2026-11-26 retro of afae697d (headless #5200 round 2, not corrected; #5200 merged)
- No skill change. Memory zsh-no-word-split-reset-trap: `grep -c ... || echo 0` prints two zeros on no match and broke a Monitor's `$((n+1))`. Permission log empty.

## 2026-11-26 review-all-prs: lessons from run 20261126-051820 (this session)
- `prs.py record --review clean` warns when ledger issues are still open: three re-reviews (#5064, #5081, #5154) landed in C because their earlier issues were not marked fixed.
- `kick_ci.py` names a workflow GitHub never created on the new head: #4184, #4765, #4961, #5082 sat a day with a required checkpoint missing until a second update-branch.
- SKILL.md §5c: link `frontend/node_modules` into a fix clone before pushing a frontend change (the gate's `npx --no-install prettier` blocked #4008's push).
- SKILL.md §2a: binding-removal PRs get an ESLint `no-undef` pass on a merge with today's develop (#4737 dropped `fireEvent`, a new develop test used it); `light-stack-up.sh` `WEB_PORT`; Vite-http login through `fetch(ValidateLogin?apiCall=true)`.
- policy.approval_analysis: an in-run re-approval no longer voids the same reviewer's approval from before the run. `decide` asked to approve #4008's fixed head first, and the merge was then refused ("no qualifying approval from before this run"); test_02 now covers it.
- claude-work/bin: `overlay-test.sh` gains `OVERLAY_TWO_DOT` for inversions; `light-stack-up.sh` gains `WEB_PORT`. Memory hub_walks: light-stack login, role users, module-permission 401s, TB and compliance data absent on the dev site.

## 2026-11-26 retro of cf108ef8 (review-all-prs, tail) and eight headless OGC-1200 reviews (b49582ab, 640c977e, bf44ac5e, f9ecc103, 567397a6, d48e3413, fa117f9a, 85c8fea2)
- User in cf108ef8: "please go ahead and merge all the PRs approved, don't rebase ... merge each one at a time without rebasing the next". It worked (28 merged, user: "thanks") through scratchpad scripts, now lost, and the first gate read a thread reply (COMMENTED) as the latest review. New `prs.py merge-approved [--dry-run] [keys]` with `policy.approved_merge_blockers` (own latest decisive review approves the head, all checks green and fresh, no other change request, no open thread, GitHub CLEAN; no update-branch, no --admin); one new policy test, 31 pass. SKILL.md ground rule 1 names it.
- Permission log (5 prompts, all cf108ef8): hand-written backup/overlay/restore chains to run one PR test or spotless check on a scratch copy. New `claude-work/bin/overlay-test.sh`; SKILL.md §2a points at it; `Bash(<claude-work>/bin/*)` allow rule added.
- The eight reviews were not corrected (all OGC-1200 PRs merged after their rounds): no review-pr change. All eight again guessed SQL column names (`result_run.created_at`, `ar.is_control`, `ts.typeofsample_id`). `claude-work/bin/oe-sql.sh` now prints the columns of each named table on "column does not exist"; memory analyzer-run-sql-columns says to read that line.

## 2026-11-25 review-all-prs: post reviews at once, only the merge waits for CI (user)
- User: "please review all prs including #5083" while #5083 had been walked and recorded clean but nothing was on GitHub: approvals were held for CI with 40 to 84 runs queued. SKILL.md §2b: wait-ci now posts the approval at once with a CI-status line; `prs.py merge` still enforces green. Memory: feedback_post_reviews_without_waiting_for_ci.

## 2026-11-25 review-all-prs: batch walks, early CI kicks, drafts at record time (session cf108ef8)
- SKILL.md §2a: kick a fork PR's CI right after its review is recorded, in waves of 7 or 8 (`scripts/kick_ci.py`, moved from the scratchpad); kicked at the end, the 40 to 84 queued runs kept most approvals out of the session.
- SKILL.md §2a: write the approval draft when recording `--review clean`; 79 of 82 drafts were missing at the end of the run.
- SKILL.md §2a batch walks: `scripts/build_batch.sh` (merge-tree batch ref, no checkout); a ReferenceError can come from another batch PR (#4737 removed the `handleResolveAlert` #4008 calls); `CONFIG_DIR` for PRs that ship configuration CSVs; seed with the repo's API-only helpers from a minimal config, never a repo spec project (its participant-setup runs psql on the shared clinlims).
- claude-work/bin/light-stack-up.sh: `CONFIG_DIR` overrides the configuration mount (#5102 ships `pathology-stains.csv`).
- Memory hub_walks: batch walk traps (cross-PR bindings, psql-seeding setup project, Nairobi zone, accession generator on seeded data, per-row Save in Unified Results, CONFIG_DIR).

## 2026-11-25 review-all-prs: no deep-review budget (user)
- User: "why would you miss reviewing this PR #5083? Are there PRs skipped for any reason? ... please review all PRs, except from the core team." The cap of 6 deep reviews per run had left 97 PRs queued in N. `deep_review_budget` is now 10000 and SKILL.md says every non-core PR is reviewed in the run, resuming across sessions from the ledger.

## 2026-11-25 review-all-prs and review-pr: clear implemented change requests; user-directed merges (user)
- User: "for cases like 3233 where there's a change request from someone but the issues were fixed, please clear the change request as long as you're sure the requested change was implemented." New `prs.py dismiss <key> --reviewer --asked --evidence-sha --message-file`: refuses excluded PRs, a reviewer without a standing change request, an unknown commit, and a message that does not name the commit; logs the dismissal in the ledger. SKILL.md ground rule 1 and the decision table now say implemented change requests are cleared, unimplemented ones stay. review-pr §0 "Respect standing reviews" says the same.
- User on #3069: "ensure it's thoroughly and carefully tested and all reviews are addressed, please merge." SKILL.md: a PR the user tells you to merge merges outside the category gate after that verification.
- Memory: respect-existing-reviews and review-all-prs policy updated.

## 2026-11-25 retro of 872b93f2 (headless #5180 round 2, not corrected; #5180 merged)
- No skill change. Memory: `lab_unit_roles` has no `id`, and `analyzer_run.label` was guessed again despite the column memory. Permission log empty.

## 2026-11-24 review-all-prs fixes from run 20261124-191420 (session cf108ef8)
- prs.py `record` refuses a `--sha`/`--fix-sha` that is not a full 40-character commit GitHub knows: a padded sha (`f307ccc7c4` plus zeros) was recorded for #3776 before the real head was. Both bad forms now exit 2 and change nothing; 30 policy tests pass.
- SKILL.md §2a: a head unchanged since your last review or comment is waiting-on-author and takes no budget slot (#4021, #2552, #4133); mark each ledger issue the author fixed with `--issue-fixed` before `--review clean` (#3233 decided C until I1 was marked).
- SKILL.md §2a: disk first under about 6 GB free; script tests get a `git archive` of only the paths they read. A whole-tree extract next to an iso-suite run and another session's Playwright filled the disk, Docker hung and the shared stack was restarted. iso-suite deletes its copy on exit, so a rerun after a fix uses the light-stack copy.
- Review drafts are per run (`pr<N>-<run id>.md`): rewriting `pr<N>-review.md` overwrote the previous run's drafts of #3233 and #3069.
- Memory: Docker disk-full hang variant and its recovery added to project_docker_vm_readonly_kills_postgres.
- SKILL.md §2a: update-branch before approve-runs when a fork head's waiting runs are over a day old or it has no E2E run (#3074's approved 11-11 runs failed every E2E shard from a stale merge ref; #3233 had no E2E run).

## 2026-11-24 retro of twelve headless reviews (bfa5856b #5161, c68df4ad/e27a507a #5162 r1/r2, aa7fc989 #5165, 689a21f7/b2091d11 #5166 r1/r2, fef26813/fd18e190 #5168 r1/r2, afff08f2 #5170, 765624ff #5171, 81b8fb4f #5174, dc0fb98f #5180)
- No skill change: none of the twelve was corrected (eight PRs merged after the rounds, #5180 open), and the three request-changes rounds were answered by fix commits, so the review rules held.
- Memory: the Add User recipe for a lab-scoped walk user (Save stays disabled with no visible error for a digit in the login or `-` in the password; four reviews retried it), and four more guessed SQL column names (organization_type.short_name, report_definition.last_updated, test_alert_rule.is_enabled, no actor_id on the run event table). Permission log empty.

## 2026-11-23 retro of 2ebcd288 (first review-all-prs run, 3 merged) and 245b04ce (self-review of #5160)
- review-all-prs §5c: fix clones are now `git clone --shared` from the main checkout, with a `fork` remote and the PR branch tracking it. A blob:none clone of a contributor fork passed 10 minutes, and the push from a detached HEAD was blocked because the pre-push gate fell back to develop and checked develop's frontend changes (#3922).
- review-all-prs §6: after `update-branch`, the head is your base merge and `decide` reports "the head moved after the review". Confirm the parents and the unchanged diff, then `record --review clean --sha <new head> --delta minor` (#4263 sat in N on a green head until re-recorded).
- Memory: the SQL column-name trap now also lists `history.reference_table` and `localization_value.locale/value`; both sessions failed on guessed names (`h.tbl_id`, `l.english`). 245b04ce had no user corrections. Permission log empty.

## 2026-11-23 retro of 5208f15b (built review-all-prs) and dbe887ad (criteria run, tail after the 2026-11-19 retro)
- No skill change. 5208f15b's corrections (OpenELIS-Global-2 only, low-risk bypass, every check green) were applied in-session (f62648e, ff8a28d, dbe992e). dbe887ad's later user messages were status pings answered by ECONNRESET/OAuth errors and a resume request already covered by resolve-by-criteria (re-run the resolved JQL); its MCP traps (`main` snapshot, screenshot outside allowed roots) are already in memory. Permission log empty.

## 2026-11-23 review-all-prs: every validation check must pass; first-run merge is for low-risk only (user)
- "All PRs must pass validation CI checks": `policy.ci_state` now requires every check on the head to pass (SUCCESS, NEUTRAL or SKIPPED), not only the required ones; a red optional shard, a cancelled job or a fork run awaiting approval blocks the merge, for low-risk PRs too. On the live plan this changed one PR (#4978: checkpoints green, a backend shard red). `test_08b` pins it, and putting back required-only CI fails two tests.
- SKILL.md §3 states the low-risk flow in the user's words, and that the first-run merge never applies to feature PRs (regular needs a prior approval; major is only approved for the user). 30 tests.

## 2026-11-23 review-all-prs: OpenELIS-Global-2 only; low-risk maintenance may bypass protection (user)
- Scope narrowed to DIGI-UW/OpenELIS-Global-2 (`repos` only, `discover` empty); a live plan read 170 open PRs, 36 excluded.
- Low-risk maintenance may merge past branch-protection rules (missing required approval or code-owner review, BLOCKED or BEHIND merge state) with `--admin`, named in the report; `low_risk.bypass_protection` turns it off. Red, pending or stale CI, conflicts, change requests, open threads, drafts and the fixed-this-run rule are never bypassed; regular and major PRs never bypass. 29 tests; the category guard, the protection code and the DIRTY state each fail a test when mutated.

## 2026-11-23 retro of 057541f2 (self-review of #5159, decision approve, not corrected)
- No user corrections and no skill change. dbe887ad left queued: it is still running and owns its retro.
- memory (hub_walks): `browser_snapshot` target "main" never matches on OpenELIS pages (six failures in 057541f2) and `browser_run_code_unsafe` has no `URL` global.

## 2026-11-23 new skill: review-all-prs
- `openelis-global/review-all-prs`: "review all PRs" sweeps every open PR in the OpenELIS repositories (configured list plus every DIGI-UW repository named openelis*, security-advisory forks excluded). It orchestrates review-pr; the rules live in `scripts/policy.py` and the state in a ledger under `claude-work/review-all-prs/`.
- Policy as the user set it: core team PRs (pmanko, samuelmale, mherman22, reagan-meant, ibacher) and your own get no action; low-risk maintenance merges on a clean first review with green checks and no prior approval; a low-risk PR fixed in a run stops and merges on the next run; a regular PR merges only on an approval given before the run; major PRs are approved and left for a manual merge; a PR is closed only on a verified merged PR, closed issue or default-branch commit.
- Unlike resolve-by-criteria §3e, this skill never bypasses: `prs.py merge` re-checks live data, merges with `--match-head-commit`, and never passes `--admin` or `--auto` (the develop rulesets let this account bypass, so the gate is in code).
- Validation: 27 tests (the user's 12 scenarios plus classifier cases built from the real bodies of #4606, #4751 and #4902), each key rule mutated to confirm a test fails; a read-only live inventory and plan over 233 open PRs in 33 repositories; refusal paths (merge on red CI, review of a core team PR, close without evidence) exercised live with no GitHub write.

## 2026-11-23 retro of five headless reviews (31696c37 #5151, 855650ce #5152, 04fdafd0 #5153, ebbcf2b7 and 3602570c #5156 r1/r2)
- No user corrections; each review's findings were taken up by the author's next round. dbe887ad left queued: it is still running and owns its retro.
- review-pr re-review rule: the old-file swap spells every `cp` and `>` target as a literal absolute path. Evidence: the permission log's one entry, 3602570c's `git show ... > $S/$F` raised a prompt in bypass mode.

## 2026-11-23 retro of 85274e4e (headless review of #5142, approve, not corrected: skipped) and 64c6e8ff (integration wiki pages)
- No skill change. 64c6e8ff's only correction ("what do you mean ??" after an offer that named no page or section) is covered by the named-locations and be-direct memories; the Mermaid `;` trap is already in the integration-wiki memory.

## 2026-11-19 dbe887ad (per-issue retro, OGC-1647 #5131)
- resolve-issue: a frontend fixture copies a real server response; key nothing on a field the server does not fill (#5131 R1: mocks had analysisId, no controller set it).
- claude-work/bin/wait-runs.py splits each argument on spaces (zsh passed `$ids` as one argument and the merge-sha watch never started).
- memory: Transifex sync can redden develop's i18n tests; Jira fallback via the claude.ai Atlassian connector.

Kept by the session-retro skill: one entry per retro, each change with its evidence.

## 2026-11-20 retro of three headless reviews (1aa128e7, e62cac03 for #5131 R1/R2; a10d1610 for #5133)

- No user corrections in any of them; review findings stood (the #5131 R1 analysisId key was fixed by the author). No skill change.
- AccessionValidationSequentialSignOffTest red in both suites: already in memory (order dependency), develop ffa0674eb9 (OGC-1668) targets it.
- Permission log: one ad-hoc `cd <repo> && docker exec` chain from dbe887ad, not a skill command; cleared.

## 2026-11-18 retro after OGC-1657 (session dbe887ad, PR #5127 merged as 4fc36f9193)

- Queue: 88015a5a (round-2 reviewer) already had its retro in-session, dropped. Permission log empty. No user messages since the run started.
- resolve-issue §0 spec rule: a spec branching on a site setting reads the signed-in `/rest/configuration-properties` and runs once per value locally. Evidence: four ogc-1657 tests passed locally on en-US by coincidence and failed on CI's day-first site (open-configuration-properties has no DEFAULT_DATE_LOCALE).
- resolve-issue §3b: a constrained control swapped for free text keeps its constraints in the field, the Save gate and the server, the server proven by a captured-save replay. Evidence: round-one Required item (`1430` dropped the received date, `25:99` stored the next day); the replay showed the sample-time validator never ran for environmental orders (it stopped at pre-bound patient errors).
- resolve-issue §3b: a change to an address-driven record load is walked through refresh, deep link, Back after a reload and Back after New Order. Evidence: round-one Required item (reload then Back left an empty Label & Store).
- Kept: running the existing specs for the touched screens found the reopened-order "Unsaved changes" regression (ogc-1192) before the push.
- memory: light-stack webapp recreate resets a date-locale flip; MCP walk typing into Carbon date pickers.

## 2026-11-18 retro after the #5127 round-2 self-review (session 88015a5a)

- Queue: ebd7f7f1 already had its retro in-session, dropped. Permission log empty. No user corrections.
- review-pr: re-review rule (diff from the reviewed sha, the round's new tests against the previous head's files, walk every lane the fix's shared code reaches). Evidence: 7 new tests failed on 15e82898's sources; the OrderContext fix reached clinical and vector, walked clean.
- review-pr: in a live walk each function row's verdict is written before the next row's first call. Evidence: seven "hasn't heard from you" nudges in a 25-minute walk, after five on #5121.
- claude-work/bin/sxml-probe.sh: replays a captured order save with sampleXML attributes changed and prints the status, field errors and stored times (env, vector and clinical probes this session).
- memory: hub_walks (TimePicker invalid icon intercepts a centred click; cleared clinical Received Time refills; save-body capture recipe), v4 order entry recipe (sample type is a searchable input; legacy Add Order needs a requesting site the dev DB lacks), compliance recipe (env manifest ids, Tests & Panels button name).

## 2026-11-18 retro after the #5127 self-review (session ebd7f7f1)

- No user corrections; queue and permission log empty.
- review-pr: a PR that swaps a constrained native input for free text gets the values the old control could not produce, typed key by key, saved and read back; refusal messages are checked with `pressSequentially`. Evidence: Received `25:99` stored the next day, `1430` dropped the date under a "saved" toast, Collected `1430` gave a bare 500 (Required item); `fill` + Enter cleared a refused date with no message.
- review-pr: a change to a step's URL load is also reached through history with an empty context and after New Order, compared with develop's files swapped in. Evidence: dashboard reload then Back rendered an empty Label & Store for good (Required item); the New Order path matched develop.
- memory hub_walks: live site date-locale flip recipe and its request-date trap (400 on orders entered under the other locale); `run_code` leave-page dialog returns a modal state after the actions ran.

## 2026-11-18 retro of the 5e8586eb tail (03:19 to 13:02)

- resolve-issue and review-pr cleanup: a session that built images prunes the build cache and removes the images it built once the test passed. Evidence: "we dont build dev images literaly, we just pull by default, so remove that cache" (12.6 GB removed).
- resolve-issue post-merge: a change to what the images bake is walked again on the published develop images. Evidence: "did you test this out from the published images??" and "please test this fully from the pushed images".
- Memory was already updated in-session (dev-stack-published-images, cleanup-test-images). Permission log empty.

## 2026-11-18 retro at the start of a resolve-by-criteria run (689f0352, 3f7093b2, f0342e18, 04fd3047)

- 04fd3047 (ended 12:47): its tail after 11-16 was the #5098 merge, "was its ci green ??" (answered with run evidence) and the pause; the thread-resolution rule from that session is already in resolve-issue §7 and resolve-by-criteria §3e.
- f0342e18: the dev-updates skill and the Slack-format memory were written in-session (fe0ddf5, c8cee64).
- 689f0352 (module PR #6) and 3f7093b2 (#5123): headless reviewers, not corrected; their locale-switch locator misses are already in hub_walks. Dropped.
- Permission log empty. No skill changes.

## 2026-11-18 retro after OGC-1653 and OGC-1654 (session 5e8586eb)

- resolve-issue: "pin the behaviour first" for refactors and conversions (tests on the old code, bundle comparison, CI-layout copy, build-time dev-only switch with an image grep). Evidence: the user's repeated "no regression" requests on the TypeScript rewrite; the CI-layout copy found component props untyped on module CI (fixed in #5121); the first production image of #5123 still carried the dev hook.
- memory: module-system build facts (SDK types on CI, type-only conversion proof, dev-only build switch, Vite index fallback for public/), dev-stack hub (dev-stack tests used to kill the module Vite, module checkout switch needs the .vite cache cleared, `npm ci` blinks the editor, polling delay), walks hub (MCP reads scripts only under the core checkout, modal close animation).

## 2026-11-17 retro after the #5121 self-review (session 46799682)

- Queue empty. Permission log empty. No user corrections.
- review-pr: `wait-runs.py` takes run ids only (it calls `gh api` itself since 2026-11-17); the `<ghapi>` wrapper is gone from the skill, a scratch helper was written for nothing. A shard rerun after an unrelated red is watched by a Monitor that exits on the "E2E Gate" job.
- review-pr: SDK type declarations or a `tsconfig.base.json` option are verified in a CI-like scratch layout: tsc on head, base, and head with the option off, plus a planted wrong prop and every new subpath with a valid and a wrong use (#5121: the probe separated `preserveSymlinks` on and off; base gave 39 errors).
- review-pr: one plain status line at each phase start, also between back-to-back tool calls (#5121: five "the user hasn't heard from you" nudges).

## 2026-11-17 retro after OGC-1645, OGC-1643 and OGC-1646 (session 5e8586eb)

- Queue: f67ceae0 already had its retro in-session (the entry below); 6b698455 was the headless review of module PR #5 (approved, not corrected): both lines dropped. Permission log empty. No user corrections in this stretch.
- claude-work/bin/spotless-docker.sh: a Markdown-only diff runs spotless cold on this machine with nvm's node instead of entering the container; the container's `apt-get install npm` sat 12 minutes on 2026-11-17 (OGC-1643, killed) after the 25 minutes of 2026-11-16, while the local run took a minute and CI Formatting agreed (#5118).
- resolve-issue: the formatting rule names that local command and the helper's new behavior; the module-walk rule adds "no English leaking from server-side labels" to the second-locale check (2026-11-17, OGC-1646: the action types came from an enum through `/options` and stayed English in French; fixed in the PR).
- memory project_module_review_followup_tickets: all eleven review children merged; traps (bundles are read from the JAR even with the module dev server running; the pre-existing react-is dev-server warning; `check-format` outside the module's `mvn verify`).

## 2026-11-17 retro after the #5117 self-review (session f67ceae0)

- Queue empty. Permission log empty. No user corrections.
- review-pr: the module-entry route recipe now reads cookies with the API path (`cookies('https://localhost/api/OpenELIS-Global/modules/')`) and `maxRedirects: 0`; the bare origin returned no cookie, Tomcat redirected to LoginPage and the walk was signed out once.
- memory hub_walks: header locale switch needs the User panel opened and selection by value; the IntlProvider key remount means a window marker proves "same document".

## 2026-11-17 retro after the #5114 self-review (session 0c6dc0b2)

- Queue: 6e33f3c0 dropped (retro already in-session). Permission log empty. No user corrections.
- review-pr: contract/runtime PRs walk every claimed shell/module pair, the old module on the new shell included (scratch build at the pre-change commit against develop's SDK, JAR swap, restore); #5114 claimed it without running it.
- review-pr: after `docker start` of a stopped stack, restart the proxy first; memory already had this and three probes were lost before it was read.

## 2026-11-17 retro after the #5112 self-review (session 6e33f3c0)

- Queue empty. Permission log empty. No user corrections, no failed steps.
- review-pr: dependency-loading changes (build preset, `file:`-linked SDK) are probed from a scratch SDK copy with no `node_modules` above it against a module root of fake marker packages, and the PR's new test is run against the base file; on #5112 the only new assertion passed on the pre-fix `build.js`.

## 2026-11-17 retro after the #5105 self-review (session 75813b03)

- Queue: 13456edb dropped (retro already in-session). Permission log empty.
- #5105: one reader agent gave 8 leads, 5 confirmed by reading, 1 dropped (the d.ts mirrored the source's own `RequestPayload`); the existing "a subagent finding is a lead" rule did its job. No user corrections, no failed steps. No skill changes.

## 2026-11-17 retro after the #5104 self-review (session 13456edb)

- review-pr: archive the whole PR tree for the frontend unit suite; a `pr-N frontend` archive gave 19 false failures in 5 files that read outside `frontend/`.
- Permission log: one entry from session 5e8586eb (`rm -f .git/gc.log`, a protected path); no allow rule can silence it, `git gc --prune=now` clears that file itself. Log cleared.

## 2026-11-17 retro after the #5103 self-review (session 8554aa2c)

- review-pr: a single `-Dtest=` class also runs from a copy (`mvn -f`), never the shared checkout; this session ran one in-repo.
- review-pr: run `test_dev_stack.py` from the archived copy; the checkout's untracked `.env` (`DEV_STACK_TLS=self-signed`) fails one TLS test locally.
- review-pr: when the proxy is left in `--module` mode (nginx 307 to a dead module Vite, RUNTIME-008), route only `remoteEntry.js` to Tomcat's 8443 with the session cookie to walk the JAR-served pages.
- review-pr: compression PRs get a BREACH check on legacy JSP pages (query echo beside `_csrf`) and a twice-fetched token comparison; per-response masking is what made #5103 safe, not the PR's stated reason.

## 2026-11-16 retro after OGC-1636 (session 5e8586eb, PR #5101)

- resolve-issue §3 tests: existing tests get the planted-data inversion when a change makes what they consumed lazy or asynchronous, and an operation that becomes asynchronous gets an overtaking test plus a route-delayed live walk (the #5101 review found both: regional-locale suites rendering plain English, and a French-then-English switch race).
- resolve-issue §3 spec rules: specs are ES modules, no `__dirname` (the first run of ogc-1636-locale-bundles.spec.ts died on it).
- resolve-issue §3 formatting: skip spotless-docker for a Markdown-only diff (its container sat 25 min with no output; the commit hook and the push gate cover Markdown).
- resolve-issue teardown: "pause" means containers down, every session datum kept, a handoff note written; walk files under `.playwright-mcp/` leave the repo at cleanup (04fd3047: "ok dont delete all sesion data, just put down containers", "please also cleanup all those uncomited screen shots and csv files").
- Memory: openelis-docker main private env contract and the local checkout being behind upstream; Playwright MCP facts (select_option `target`, no `setTimeout` in run_code, performance entries over `browser_network_requests`, fresh context for transfer sizes).
- Queue: 49b88e52 dropped (headless #5101 reviewer, not corrected); 04fd3047 processed (its last write was two hours old and the user had paused it); its review-thread lesson was already in resolve-issue §7.
- Permission log empty.

## 2026-11-16 retro at the start of the #5101 review session

- a44bcc59 dropped (retro already in-session). 04fd3047 left in the queue: its process (resumed in VS Code) is still alive, transcript written at 21:15. Permission log empty. No skill changes.

## 2026-11-16 new skill dev-updates (shared)

- Added `shared/dev-updates`: "dev updates" collects last week's merged, open and reviewed PRs across every repository (`gh search prs`), Jira issues and Confluence pages the user touched, plus pointers they give, and returns a three-to-five bullet Slack message. Evidence: the first hand-written weekly update drew four corrections in a row (every bug listed, PR by number, bare URLs, code fence); the user asked for it to be a skill they trigger with "dev updates". Rules encoded: bugs summarized by area, links wrapped in text, plain text that pastes into Slack, opening line only on request.

## 2026-11-16 retro of a44bcc59 (review-pr #5098 round 3, Decision: Approve)

- review-pr §3: stage stored results for run PRs from the run view's expanded-row Accept, not the analyser import page. Evidence: accepting from the import page after an earlier Save held three rows as awaiting_placement (the note stayed on screen but left the request), costing a second seed run. The defect itself went into the review as an outside-the-PR finding.
- review-pr §3 CI attribution: after a rerun, read `attempts/1/jobs` (the plain jobs list showed attempt 2 only, three empty queries), and fetch each 15 MB job log in its own background call (a two-log loop was killed at 10 minutes).
- No user corrections. Permission log empty.

## 2026-11-16 retro at the start of the #5098 round-3 review session (d60946cf, 33b9dddd)

- d60946cf (review-pr #5098 round 1, Decision: Request changes) and 33b9dddd (round 2, Request changes): no user corrections, reviews posted and read back. Retried SQL probes on run tables already covered by the analyzer-run column memory; stale MCP refs ("does not match any elements") already covered. No skill changes.
- 04fd3047 left in the queue: its transcript was still being written at 13:12. Permission log empty.

## 2026-11-16 retro at the start of the module follow-up session (ded7be76, review-pr #5098)

- ded7be76 ended mid-review (the harness spec run exited 137 when the session was closed); no user corrections, no CI or review follow-ups to learn from. One environment trap kept as a project memory: four SQL probes failed on guessed column names of the run tables (`iscontrol`, `sampitem_id`, no `label` on `analyzer_run`, no `sys_user_id` on `result_run_test_disposition`), one query retried 14 times. Stale Playwright refs after each save: rule already exists.
- 04fd3047 left in the queue again: its transcript was modified at 08:54, it is the session still working on #5098. Permission log empty. No skill changes.

## 2026-11-16 retro at the start of the #5098 review session

- a4a42bae dropped (retro already in-session). 04fd3047 left in the queue: its transcript was still being written at 08:36. Permission log empty. No skill changes.

## 2026-11-16 retro of a4a42bae (review-pr #5097 self-review, Decision: Request changes)

- review-pr §3 and resolve-issue §3b: a new refusal on an existing endpoint is triggered from the screen (the client already branches on the status) and walked through every exit other screens offer. Evidence: the author's API probe saw the right 409 "A control for this test failed in RUN-12"; from the worklist the same 409 showed "updated by another user", and a held result sent for retest could never be saved. The Required item.
- Full suite red in two known order-dependent classes (DeliveryOutboxServiceTest, AccessionValidationSequentialSignOffTest); both green alone. Already in memory and the PR body.
- Two browser calls sent in one block twice; one failed on a strict-mode locator, nothing changed. Rule already exists. No user corrections. Permission log empty.

## 2026-11-16 retro at the start of the #5097 review session

- 10b99e63 dropped (retro already in-session). 04fd3047 left in the queue: its transcript was still being written at 05:23. Permission log empty. No skill changes.

## 2026-11-16 retro of 10b99e63 (review-pr #5095 self-review, Decision: Request changes)

- review-pr §3 and resolve-issue §3b: when a PR moves screens onto a shared component that changes behaviour, grep each moved screen's specs for the old behaviour before the walk. Evidence: the live walk passed 7/7 and an Approve draft was written; CI core 4/4 then failed unified-results-filters-referral:177, which still expected refused date text cleared.
- Base reds attributed by comparing with develop's E2E run on the same base (QC, shipment, sidenav, labels, reporting, ogc-1153; Cypress barcode also on #5094).
- One block sent three browser calls (click, type, click); the third failed on a strict-mode locator, nothing saved. Rule already exists. No user corrections. Permission log empty.

## 2026-11-16 retro at the start of the #5095 review session

- b7c8f22d dropped (retro already in-session). 04fd3047 left in the queue: its transcript was still being written at 02:35. Permission log empty. No skill changes.

## 2026-11-16 retro of b7c8f22d (review-pr #5094 self-review, Decision: Request changes)

- review-pr §3: for a stale-save guard, make two tabs save different text values, read the field after the refusal and click Save once more; grep every other client of the guarded endpoint. Evidence: the boolean two-tab probe could not tell whether the page reloaded; the text probe found the refused draft kept and overwritten on a second click, and the endpoint grep found GenericConfigEdit showing "Server error" on 409. Both Required.
- No user corrections. Permission log empty. Two browser calls were sent in one block twice; both ran clean, and the rule already exists.

## 2026-11-15 retro at the start of the #5094 review session

- fe55c418 dropped (retro already in-session). 04fd3047 left in the queue: its transcript was still being written at 23:52. Permission log empty. No skill changes.

## 2026-11-15 retro of fe55c418 (review-pr #5093 self-review, Decision: Request changes)

- review-pr §3: for a page with sections saved separately, leave one section edited and unsaved, save another, re-read the first; fail one request of a multi-request save and compare the toast with the rows. Evidence: both Required items on #5093 came from these two probes; the PR's 9 specs and 103 unit tests passed.
- Develop's E2E core 1/4 failed the same 15 specs (navbar, analyzer list, barcode, microbiology) on #5092 and #5093: attributed to the base, not the PR.
- No user corrections. Permission log empty.

## 2026-11-15 retro at the start of the #5093 review session

- 00114636 dropped (retro already in-session). 04fd3047 left in the queue: its transcript was still being written at 18:08. Permission log empty. No skill changes.

## 2026-11-15 retro of 00114636 (review-pr #5092 self-review, Decision: Request changes)

- review-pr §3 and resolve-issue §3b: when a change tightens a save gate, read every spec that saves on that form and check it meets the new requirement. Evidence: #5092's walk passed 9/9 and 4/4 and the PR spec passed, but `ogc-372-vector-add-order-density` saved a vector order without a test. Locally it stopped earlier on a missing Mosquito type; CI core 4/4 went red on the disabled Save.
- No user corrections. Permission log empty.

## 2026-11-15 retro at the start of the #5092 review session (168d0536, dbd51d6b, 04fd3047)

- 168d0536 (review-pr #5088 self-review, Decision: Request changes): no user corrections. Walk friction (calendar overlay covering the "To" field, a heading locator hitting the idle-session modal) recorded in memory project_carbon_tag_toggle_walk_gotchas. Good outcome kept: the regression matrix found the required change in CustomDatePicker, outside the diff.
- dbd51d6b dropped (retro already in-session). 04fd3047 left in the queue: its transcript was still being written at 16:31.
- Permission log empty.

## 2026-11-15 retro of 7a0ff29f (integration wiki, reference setups, #5037 #5041 #5042 #5048 #5053 #5059 #5061; 23819 lines)

- resolve-issue §5: watch CI with `ci-watch.py <n> <repo> 60 --fail-fast` in run_in_background, never `gh pr checks --watch` (exits only after the slowest check). Evidence: #5053 Backend shard 2 failed while the `--watch` waited on E2E; the session had said "nothing has failed so far" and the user wrote "looks like becakend failed" first. Helper `claude-work/ci-watch.py` gained `--fail-fast` (exit 1 at the first FAIL).
- resolve-issue Docker teardown: a pulled test stack is cleaned (down -v, rmi of its images, image prune) the moment its test passes; pulled images are registered with the new `session-track.sh image <repo:tag>` kind, which `session-cleanup.sh` removes (keeps develop tags and images a container uses). Evidence: the user asked eleven times in this session despite memory feedback_cleanup_test_images ("when you pull new images and done testing, clean them up not to eat our space").
- resolve-issue §0: "you told me X" is grepped in the transcript and mission notes before any denial. Evidence: "I made no SMTP/email change", then "You're right, I did, and it turned out to be wrong" one message later.
- resolve-issue §0: a data-model design the user floats mid-task gets two to four options and a recommendation before code, implemented as recommended if no reply. Evidence: #5053 this-laboratory marker, "tell me the options you have before implementing" after the session had started building it.
- Memory: new feedback_floated_design_gets_options; recurrence notes in feedback_monitor_own_prs, feedback_be_direct, feedback_cleanup_test_images.
- Queue: 7a0ff29f and 197fbf4a removed; 04fd3047 left (still running, does its own retro). Permission log empty.

## 2026-11-15 retro of dbd51d6b (review-pr #5077 self-review, Decision: Comment)

- review-pr §3: when a scratch spec cannot create orders, run the PR's own spec in the `core-app` project and probe the records it leaves. Evidence: `createSampleOrder` from the scratchpad failed four times (non-JSON 200, then HTML); the PR spec run passed 4/4 and left two clear level 1 rows.
- Good outcome kept: the two-user concurrent probe (review-pr §3 `Promise.all` rule) found the only live failure, a 500 on `pk_analysis_review_plan`.
- Docker was stopped at session start; `open -a Docker` plus a bounded `docker info` loop brought the shared stack back. Another session edited the shared checkout's frontend during the walk; none of it touched the PR's screens. Permission log empty.

## 2026-11-15 retro at the start of the #5077 review session (7a0ff29f, 04fd3047)

- Queue: 197fbf4a dropped (retro already in-session).
- 04fd3047 (resolve-by-criteria campaign, 11-09 to 11-14): resolve-issue §5 now keeps a second watch on the PR's `E2E / Tests` workflow_run, which `ci-watch.py` ALL_SETTLED does not cover, frees the 20-job cap by cancelling superseded develop runs after 15 queued minutes, and gives durations only from measured job times. Evidence: #5025 "24 checks passed" while E2E sat queued; user: "ci cant take over two hours"; the "1.5 to 2 hours per PR" estimate was wrong.
- 7a0ff29f (integration wiki and reference setups): its corrections are already in memory (image cleanup, uncommented properties, this-laboratory marker, diagram style). Memory project_integration_wiki_section now records the user's question about the Mermaid source blocks under each diagram.
- Permission log empty.

## 2026-11-13 retro of 197fbf4a (review-pr #5073 self-review, Decision: Request changes)

- review-pr §3: for a state kept beside a record (sign-offs, approvals), change the record from every other writer (Results Edit pending and released, legacy form save) and retry the next step. Both Required items on #5073 came from this.
- review-pr §3: `find src/main -newer <war>` as the first check that a shared WAR holds the head; the copied WAR fed the light stack with no rebuild.
- review-pr §4: inline comments must sit inside a diff hunk (422 "Line could not be resolved" on the controller's unchanged line 381); anchor on the nearest changed line.
- claude-work oe-sql.sh: `OE_DB_NAME` targets a light-stack clone (a scratch wrapper was needed). Memory project_light_isolated_stack: probe the webapp on 18443, not through Vite (SSL error); SQL flag flips need a config reload (one wasted probe).

## 2026-11-13 retro of 343bba4f (review-pr #5069 self-review, Decision: Approve)
- review-pr §3: a `page.route` outlives the `browser_run_code_unsafe` call; unroute in a `finally`. Evidence: a strict-mode locator error left the 503 route on until a second call removed it.
- No user corrections; permission log empty. The walk found two Optional items (a 500 on concurrent duplicate adds, an unmarked required select).

## 2026-11-13 retro at the start of the #5069 review session
- Queue: d96e9bb9 dropped (retro already in-session).
- Permission log: 04fd3047 prompted on `cd <repo> && rm -rf <iso> && git fetch && rebase -i --autosquash && push --force-with-lease`. resolve-issue §7 now folds review fixes with `git -C`, cleanup in its own call and the push alone. Log cleared.

## 2026-11-12 retro of d96e9bb9 (review-pr #5062 self-review, Decision: Approve)
- review-pr §5: comment bodies go in a quoted heredoc or a file, and the posted comments are read back. Evidence: an unquoted heredoc blanked every backticked identifier in both inline comments; they were repaired with PATCH.
- Permission log: the same unquoted-heredoc post raised a request (command substitutions inside it); the quoted-heredoc rule removes it. Log cleared.
- No user corrections. The walk found two Optional items (an eager FHIR edge after `@Lazy` moved, and a 500 on an unknown test id) and one question.

## 2026-11-12 retro at the start of the #5062 review session
- Queue: 420efa62 dropped (retro already in-session).
- 3aafdd23 (review-pr #5061 re-review, Decision: Approve): review-pr §3 matches an in-progress workflow_run E2E run to its PR through the E2E Context job log ("PR #<n>: E2E required"). Evidence: `gh run view --log` returned nothing on the running run, four tries to find the PR. No user corrections; permission log empty.

## 2026-11-12 retro of 420efa62 (review-pr #5061 self-review, Decision: Comment)
- review-pr §1: fetch `upstream develop` before the effective diff. Evidence: the stale ref showed #5059's backend files in a one-file PR.
- review-pr §3: layout fixes are measured at the reported width, the lg lower edge and with the longest select option. Evidence: the PR fixed the date overlap but clipped Days outstanding to "Stu..." (1280) and "A" (1056), the review's main point.
- review-pr §3: frontend-only PRs walk on a host Vite from a git-archive copy proxied to the shared webapp. Evidence: no container or shared-checkout change needed.
- No user corrections; permission log empty.

## 2026-11-12 retro at the start of the #5061 review session
- Queue: ca041ce5 dropped (retro already in-session). No user corrections to process.
- Permission log: 7a0ff29f prompted on `cd claude-work/reference-setups/...; python3 heredoc; git commit; git push` for the referral README. resolve-issue now extends its "nothing chained" rule to every claude-work edit (Edit tool, `git -C`, push alone). Log cleared.

## 2026-11-12 retro of ca041ce5 (review-pr #5059 re-review, Decision: Approve)
- review-pr §3 import probes: a this-laboratory row needs the org typed as the CSV type. Evidence: the own-id probe previewed as New until Test LIMS got referralLab in the clone.
- Queue: 1ea5b41d dropped (retro already in-session). Permission log empty. No user corrections.
- Noted, no change: E2E core 2/4 failed once on ogc-1442-server-unreachable (Try now detached) and passed on a failed-jobs rerun.

## 2026-11-12 retro of 1ea5b41d (review-pr #5059 self-review, Decision: Request changes)
- review-pr §3 import probes: add two new rows sharing one fresh unique value in one file. Evidence: the in-file duplicate fhirId previewed New twice and Apply refused the second, the Required item.
- session-retro §0: the skills push runs alone with a literal path. Evidence: three pushes from the product checkout's session were blocked by the pre-push gate on another session's unformatted Java.
- No user corrections; permission log empty.

## 2026-11-12 retro at the start of the #5059 review session
- Queue: 9b24e01f dropped (retro already in-session). No skill changes. Permission log empty.

## 2026-11-12 retro of 9b24e01f (review-pr #5053 re-review, Decision: Approve)
- review-pr §3 import probes: run the form's validations through a CSV row, preview then apply. Evidence: round one saw a duplicate-fhirId row rejected as "The record was not saved" and left it out; round two reported it.
- review-pr §3: `browser_file_upload` only reads files under the product checkout (scratchpad path refused); copy to `.playwright-mcp`, delete after.
- review-pr §3 CI wait: says what `<ghapi>` is (gh api wrapper) and to run one waiter; a second foreground wait timed out.
- No user corrections; permission log empty.

## 2026-11-12 retro of de782ed6 (review-pr #5053, Decision: Request changes)
- No user corrections, no permission prompts. Two-lab referral stack and shared-stack pause/restore went cleanly; the 25 tool errors were MCP selector misses retried in place. No skill change.
- The author pushed four commits after the review; the next session re-reviews them.

## 2026-11-12 retro at the start of the #5053 review session
- Queue: 16bad9fb and 45590b30 dropped (retros already in-session).
- Permission log: 7a0ff29f launched the headless #5053 reviewer chained with `cd` into claude-work, `sed -i` and a commit; resolve-issue now says the launch is its own Bash call with nothing chained. Log cleared.

## 2026-11-12 retro of 45590b30 (review-pr #5047 self-review, Decision: Request changes)
- review-pr §3 typed numbers: type `1,5` and `abc` into decimal TextInputs and read the request body. Evidence: `Number("1,5")` became `minVolume: null` behind "saved", the only Required item.
- review-pr §3: when unsaved state vanishes, check the Vite log for an `hmr update` first. Evidence: a spurious HMR of ContainersSection.jsx (mtime unchanged) wiped three unsaved rows at 07:19:24.
- No user corrections; permission log empty.

## 2026-11-12 retro of 16bad9fb (review-pr #5048 self-review, Decision: Comment)
- No user corrections. Formatting (Spotless prose wrap on docs/dev_setup.md) was the only red check; review-pr already reads the CI job log, no change.
- One slip: a partial `git archive pr-N scripts` copy gave 9 false errors; the existing full-tree archive rule covers it.
- memory agent-bash-own-session: every Bash call is its own session, so #5048 pull-once-per-terminal never applies to agents.

## 2026-11-12 retro at the start of the second #5048 review session
- Queue: f1bac4a7 dropped (its retro is the entry below; the session ended right after it, before the review started). No skill changes. Permission log empty.

## 2026-11-12 retro at the start of the #5048 review session (f1bac4a7)
- Queue: 2c6b2766 dropped (retro already in-session).
- Permission log: 7a0ff29f called AskUserQuestion (Docker memory for a two-lab referral test) despite the never-ask memory; added `AskUserQuestion` to permissions.deny in ~/.claude/settings.json and recorded the safe default in memory feedback-never-block-on-questions. Log cleared.

## 2026-11-12 retro of 2c6b2766 (review-pr #5042 self-review, Decision: Request changes)
- review-pr §3 regression matrix: for a frontend file, swap develop's version into the PR copy and walk a fresh record of the same kind. Evidence: develop's Index.jsx stored the incoming order's requester (DEV...116, provider 81), the PR head did not (DEV...114), the Required item.
- review-pr §3 fixtures: incoming-order PRs stage a real import from a remote HAPI; memory incoming-order-walk-recipe. Evidence: HAPI OOM at 700m, non-UUID owner and ids, a digit in a family name and XML without Accept cost four re-seeds and one webapp reboot.
- No user corrections. One block held two hovers (existing one-call rule; harmless). Live stack waited ~30 min on Docker memory held by other sessions; recipe in the memory.

## 2026-11-12 retro at the start of the #5042 review session
- Queue: c689c1ef dropped (retro already in-session). No skill changes.
- Permission log: one request from 7a0ff29f (`rm -rf <claude-work dir>; gh pr view ...` in default mode); added allow rules `Bash(gh pr view *)` and `Bash(rm -rf <claude-work>/*)` to ~/.claude/settings.json, log cleared.

## 2026-11-12 retro of c689c1ef (review-pr #5038 self-review, Decision: Request changes)
- review-pr §3 fixtures: analyzer/run PRs are staged from the shipped GeneXpert fixtures (dictionary calls, component-less main values) through the real Bridge, plus the scratch-spec locale/timeout settings and the `dev-stack up --skip-build` rerun after a login-wait stop. Evidence: the author's single-component numeric spec passed in CI while cov-plus/hivvl fixtures showed "POS" stored on a type D result and the viral load number unacceptable; the scratch spec failed twice on "Analysers" and once on the unprovisioned GeneXpert mock.
- memory proxy-after-docker-start: the login-wait timeout of `dev-stack up` was this proxy reset, and the rerun provisions the harness scenarios.
- One rule slip (two browser calls in one block for password + Sign) caused no harm; no change.

## 2026-11-12 retro of e17ae984 (review-pr #5041 self-review, Decision: Request changes)
- No user corrections. The boot-failure probe (IP lookup down at start, then back up for two cycles) found the Required item: no retry, and the registry position was replaced by none. Kept as a good outcome of the existing in-between-state rule.
- memory light-isolated-stack: property variants through a bind-mounted extra.properties rewritten in place plus `docker restart`, and a host stub for external services.

## 2026-11-12 retro of 4378288e, 8499bcdc, a3e7b84e, 865d4dd6, 082f8b82, ee36c6a7 (bulk external-PR sweep; reviews of #5027, #5033, #5037, #5039, #5040)
- review-pr §0: a batch sweep shortens the text, never the verification: app-code approvals need the live walk (one shared isolated stack), approved fork PRs get update-branch plus fork-run approval in the same pass, approval counts come from GitHub. Evidence: 4378288e approved app code from code and CI only; user asked "did you rebase all of them" and "deeply test those with app code change"; 17 approvals reported, 15 real.
- memory zsh trap: `while read sha path` emptied PATH (zsh ties `path` to `$PATH`), so the #5027 submodule copy failed with "command not found: mkdir".
- The five single-PR reviews had no user corrections; MCP selector misses were one-offs. b1a70944 dropped (retro already in-session). Permission log empty.

## 2026-11-11 retro of d2819aa6 (review-pr #5025, self-review, Request changes)
- review-pr §3: drive at least one record through the normal screens (order entry, results, Validate & release) to the PR's screen, never only the author's fixtures. Evidence: author's 096 had no release signature and offered Generate PDF; fresh orders 103 and 105 offered only "Reissue with Amendment" and printed Am.1 for a never-issued report (the Required item).
- review-pr §3 MCP: `beforeunload` on the env order editor hangs browser_navigate 60 s, use browser_handle_dialog; results entry saves per row with its own e-signature (first misread as a dropped save).
- Kept: three browser calls were sent in one block once; the existing rule already covers it.
- Memory project_compliance_report_release_gate. Queue empty; permission log entries belong to session 7a0ff29f, left for its retro.

## 2026-11-11 retro of b1a70944 (review-pr #4969, #4992, #5004 for WodPachua, approved and merged)
- review-pr §3: CI waits use claude-work/bin/wait-runs.py (logs each poll, exits on completed and not action_required); evidence: two inline zsh case-loop waiters never exited on green runs and #4992 sat green from 13:52 to the next morning.
- review-pr §5: plain-stack merge recipe without force push (commit-tree X with the lower PR's final head, merge-tree, line-set comparison, merge commit); both stack merges clean. Companion deployment PRs merge after the product PR; evidence: user said "as soon as the main PR is merged" after openelis-docker#76 went in first (then "its fine").
- memory zsh trap: `$VAR:x` history modifiers broke `git show $T:path` and a `$M:refs/...` refspec; brace them.
- Good outcome kept: the live walk found the post-move unlock race (fixed in 948761b with two red-first tests). Queue: 793a23c0 dropped (retro already in-session). Permission log empty.

## 2026-11-11 retro of 793a23c0 (review-pr #5024 self-review, Decision: Request changes)
- review-pr §3: a new search's not-found message is probed with an existing record hidden by each other filter; evidence: the Compliant filter on an Ineligible order showed "No environmental order with lab number ...", and a filtered-out eligible order answered the same bytes as a clinical number, the Required item.
- Stack check worked as written: the served WAR held the cherry-pick from before the "crowd fix" amend (old DAO method name), found by class size/grep and redeployed before the walk. No rule change.
- memory compliance-walk-recipe: lab number field id and the flatpickr Date To fill quirk. Queue: 73735d4b dropped (retro already in-session). Permission log empty, no user corrections.

## 2026-11-11 retro of 73735d4b (review-pr #5021 self-review, Decision: Request changes)
- review-pr §3: for a gate or count over an order's tests, remove a resulted test and tick it again; evidence: the re-added test (revision 0 under a cancelled revision 1) was hidden by getMaxRevisionAnalysesBySample and the certificate was issued with it empty, the Required item.
- Repeat: two blocks with several browser calls (the existing one-call-per-block rule); the Search click ran before the page rendered. No rule change.
- memory compliance-walk-recipe: remove/re-add selectors and the cancel-reason dialog. Queue: a3c32f42 dropped (retro already in-session). Permission log empty, no user corrections.

## 2026-11-11 retro of a3c32f42 (review-pr #5016 self-review, Decision: Request changes)
- review-pr §3: pick this session's `.playwright-mcp` files by time, never by a name glob; evidence: an `LH-*.pdf` move swept up three of the author's certificates (put back).
- Good outcome kept: the in-between-state probe (a released result sent back for correction) found the Required item: an unvalidated 5.3 went onto a reissued certificate, and the dashboard counted cancelled tests.
- memory: compliance walk recipe (new); e-signature step added to the result-correction recipe. Queue empty, permission log empty, no user corrections.

## 2026-11-10 retro of 5fb33802 (review-pr #5013 self-review, Decision: Request changes)
- No user corrections. The same-page state probe found the Required item (Validation policy summary stale after a blockSelfValidation change). No skill changes.
- memory delivery-outbox-test-flake: DeliveryOutboxServiceTest retry test failed the full suite with "attempt 1 is due", passed alone; second sighting (also 8a67dc7d).
- Queue: 25ab7cd9 dropped (retro already in-session). Permission log empty.

## 2026-11-10 retro of 25ab7cd9 (review-pr #5010 self-review, Decision: Request changes)
- review-pr §2: a data changeset reading rows that a configuration loader creates runs before the loader (Hibernate depends on Liquibase); evidence: #5010's environmental container import created 0 rows, a Required item.
- review-pr §3: on the shared-stack check, a GET of a new endpoint settles it, and databasechangelog rows do not prove the served WAR; evidence: OGC-1611 rows existed while the mounted WAR (rebuilt by another session) answered 404.
- Good outcome kept: the overlong-field and fetch-failure probes produced the other two Required items. Permission log empty, no user corrections.

## 2026-11-10 retro of 3e38732d (ad hoc: summarize last week's work)
- memory be-direct: a summary for updates is exactly the points asked, each at most two short lines; evidence: user asked again for "a max of two lines" per point. No skill changes (no skill ran).
- Queue: 80dfb049 dropped (retro already in-session). Permission log empty.

## 2026-11-10 retro of 80dfb049 (review-pr #5008 self-review, Decision: Request changes)
- review-pr §3: the fetch-failure probe covers every request a new UI reads (the JSON POST helper calls back with `{ error, status }`), plus an all-in-filter selection probe and a specimen-scoped range probe for server-side flags; evidence: these three produced #5008's Required items (route error page on a 503, dropped row click, a critical value under Normal).
- review-pr §5: the draft goes to claude-work/reviews/pr<N>-review.md; evidence: claude-work/pr5008 was the light-stack copy that teardown deletes.
- light-stack-up.sh: note that Vite falls to the next free port when 15173 is held by another session (#5008 ran on 15174).
- Queue: 1321871b dropped (retro already in-session). Permission log empty. No user corrections.

## 2026-11-10 retro of 1321871b (review-pr #5007 self-review, Decision: Request changes)
- review-pr §3: a client-side cache the PR adds gets two probes, a same-tab change through pushState/popstate with a window marker and a one-off fetch failure; evidence: both produced #5007's Required items (stale Method list after unlink, empty list cached after a 503).
- review-pr §3: the one-call-per-block rule now says a failed call does not stop the next; evidence: Save ran after a failed type on #5007 (repeat of #4799/#4858).
- memory playwright-mcp-tool-facts: snapshots can be empty for a whole session; drive by selector and read with browser_evaluate; Results has duplicate result-input ids.
- Queue: be06e9ec dropped (retro already in-session). Permission log empty.

## 2026-11-10 retro of be06e9ec (review-pr #5006 self-review, Decision: Approve)
- No user corrections. The non-admin probe found a real R-34 gap (a Reception user could cancel a resulted test); the author's session fixed it mid-review (e713d98), and the existing "read headRefOid before posting" rule caught both head moves. A CI failure on e713d98 was the PR's own spec waiting for Keep's old text; the existing "grep the old text in playwright" rule applies to the author, no change. No skill changes.
- memory zsh trap: unquoted `--include=*.ts` aborts grep with "no matches found" (hit twice). Permission log empty.

## 2026-11-10 retro of 78acb370 (review-pr #5003 self-review, Decision: Approve)
- review-pr §5: review drafts go to claude-work/pr<N>/review.md, and a GitHub-only outage ends in a reported draft instead of a 2 h waiter; evidence: api.github.com timed out for over two hours while Google and npm answered, the draft sat in the scratchpad, the review was posted later from another session.
- settings: allow mcp__claude_ai_Github_Cowork__* (12 pull_request_read prompts from b1a70944 in default mode). Permission log cleared.
- Good outcome kept: the walk proved the banner save fix in both locales and that the origin flags are read-only over the API.

## 2026-11-09 retro of 705542ee (review-pr #5001 self-review, Decision: Request changes)
- No user corrections; the review found a real defect (Copy from test left a blank required primary), fixed before #5001 merged. Retries were walk probe iterations and one guessed column name, no pattern. No skill changes. Permission log empty.

## 2026-11-09 retro of 04fd3047 (resolve-by-criteria, OGC-1608 merged as #5001)
- resolve-issue §3b: never await a save's response inside browser_run_code_unsafe on the main page either; changed text goes under a new en.json key. Evidence: a Site Information save awaited in one script hung the MCP 30 min; the reworded Validation toast showed old text under en-US.
- memory: patient reports are versioned (reprint returns the stored PDF, walk report fixes on a fresh order); proxy TLS reset after Docker start (restart the proxy); second-context hang memory extended to the main page.
- Good outcomes kept: the walk found two real defects (Release all clear reported a held test as released; stale toast text) and the reviewer found a third (copy left a blank required primary); all fixed in the PR with failing-first tests.

## 2026-11-09 retro of 735f4b71, ff68fb5a, e523f672, 1bf4dac8
- 735f4b71 was the 11-06 retro session itself; the user asked "sync local repo" twice and again mid-turn while the retro ran. One instance, no rule change; noted so a repeat makes the retro defer to a quick user request.
- ff68fb5a, e523f672 and 1bf4dac8 had no user messages after the 11-06 retro (SessionEnd stubs only), dropped. Permission log empty.

## 2026-11-06 retro of e523f672 (after its 11-04 retro: OGC-1577 #4933 to #4954, dev-stack, #4962), 943ec2e3 (openelis-docker #74), ff68fb5a, ad6e07f0, 1bf4dac8
- resolve-issue §4: a new CI-enforced rule (architecture test, lint, required check) is named in the PR Notes and the status before merge; evidence: #4954 carried an ArchUnit baseline into develop, "but do we need tat feature ??", "sorry where was it in the plan ??".
- resolve-issue teardown: after every merge done from a side copy or branch, fast-forward the user's checkout of the target branch and name it; evidence: "my modula branch on local isnt updatet", "am currently on my local branch modula but am seeing an old read me".
- memory no-ai-attribution-concise-prs: Slack posts are about five short items with titled links, never bare URLs; evidence: "wrap the link in a title . this looks bogus on slack".
- memory light-stack-no-fhir-no-bridge: replicas: 0 services are still pulled, pull_policy: never (#74); check with `--dry-run pull`, since `--dry-run up -d` hangs on healthchecks (943ec2e3).
- ad6e07f0 and 1bf4dac8 had their retro in-session, dropped; ff68fb5a had only resume stubs after its retro. Repeat evidence for existing memories (merge means now, be direct, dev-stack automates everything); no new rule. Permission log empty.
- Good outcomes kept: the frontend compression fix was measured on testing before merge (25.4 MB to 6.4 MB layout chunk); a tagged module release was proven end to end and then deleted.

## 2026-11-05 retro of ad6e07f0 (review-pr #4962 self-review, Decision: Approve)
- review-pr §3 CI waiter: retry only on empty `gh pr checks` output (it exits 1 on a failed check, 8 on pending) and stop when the PR leaves OPEN; a post-merge E2E dies in checkout on the gone merge ref, judge by a later develop run; evidence: the waiter looped on `|| continue` until its 2 h kill after the PR was merged at 16:48 and E2E failed with git exit 128.
- Good outcome kept: a control image (same conf minus the two proxy directives) behind the same HTTP/1.0 and Via gateways made the proxy check discriminating; a derived image (published runtime + one COPY) tested a config-only change in minutes.

## 2026-11-05 retro of ff68fb5a (resolve-issue: backend CI shards, PR #4960 merged)
- resolve-issue §3: the PR delivers the outcome the user named; a staged/shadow rollout is not the default (evidence: "i clrealy told you we want to cut down time, and now youre runing both").
- resolve-issue §3: replacing a job inventories every output first, and a push-only CI path is proven locally with the job's exact commands (evidence: "so you hand considered a coverage report ??"; the local proof caught `dependency:copy` failing on the pom placeholder).
- resolve-issue §0 status: four plain lines when the user is confused (evidence: "youre really talking too much and i dint read all").
- memory: project-backend-ci-shards (new), feedback-deliver-stated-goal (new), feedback-be-direct (repeat evidence).
- Good outcomes kept: the strict completeness report caught two classes skipped on a case-insensitive checkout before the push; the independent review approved and its three suggestions were applied. Permission log empty.

## 2026-11-05 retro of a176082a (headless review-pr #4960)
- Skipped per §1: headless reviewer run with no later correction; its background-task retries were output polling, not a failure. No changes.

## 2026-11-05 retro of 1bf4dac8, 29a3efa5, e7a96ded, 4ec6e357, de9b501d, 14548132
- resolve-by-criteria §0 scope guard: a user override that includes epics or linked items drops the standing exclusions for what was named, and every open child of an included epic (Feature Doc children too) becomes its own run-log row; evidence: 1bf4dac8 "did you also work on the child item OGC-1414 ... nothing is commented on it yet its part of the epic ??".
- review-pr §3 archive copy: run Python tests with `python3 -m unittest discover -s <copy>/scripts/tests -p <file>`, no `cd` chain; evidence: permission log entry from de9b501d (#4940).
- memory child-items-user-specifies: same override rule.
- 29a3efa5, e7a96ded, 4ec6e357, de9b501d, 14548132: headless reviewer runs with no later correction, skipped per §1. 39731bc1 and e523f672 dropped (already had entries). Permission log cleared.

## 2026-11-04 retro of 39731bc1 (review-pr #4933 self-review, Decision: Request changes)
- review-pr §3 frontend unit tests: run them in a git-archive copy of the PR head (modula PRs need develop's vite.config.ts), never in the main checkout; evidence: GlobalMenuManagement.test.jsx passed 5/5 on the main checkout (develop's en.json) and failed 1/6 on the PR head, and a stray `git checkout pr-4933 --` in the shared checkout was a near miss (refused, tree unchanged).
- Good outcome kept: a stale assertion on a reworded en.json key found by grepping the old text in frontend/src as well as frontend/playwright; an offline Liquibase parse proved changeset identity unchanged across the layout move without a stack.

## 2026-11-04 retro of dcdd0799 (headless review-pr #4929 self-review)
- Skipped per §1: headless reviewer run with no later correction; its walk errors (Lab Unit combobox, header Search strict mode, report PDF error page) are covered by existing walk-gotcha memories. No changes.

## 2026-11-04 retro of e523f672 (resolve-issue OGC-1577 module system, Phases 0 to 4, #4919 #4921 #4924 #4926 #4927 #4928 #4930, openelis-docker #72)
- resolve-issue §5: a green verdict needs the whole check set (count of the last green PR or every required check by name); evidence: a watcher said ALL_GREEN on #4927 before Build + Test and E2E registered.
- resolve-issue §5: watch runs with `gh run list --workflow <file>`, never a name filter under a small `--limit`; evidence: the `:modula` publish watch expired with no events while both runs had completed (a push starts a dozen runs).
- resolve-issue §0: release every tool the moment it is idle (MCP browser, Vite, isolated containers, JVMs; stop an isolated stack before spotless-docker); evidence: "my chrome has refused to start", "whenever you no longer use a tool ie playwright, clear the memory unless using it".
- resolve-issue §0: status updates in plain words, naming the next pipeline step; evidence: "are also going to run a reviewer ??", "i dnt understand when you mentioned note the Phase 5 and 6 scope ...".
- resolve-issue §3: new namespaces are the project's, never the user's handle; evidence: "why did you make a class structure as io.github.mozzy11... you dont have to do anything personalized to mozzy11".
- resolve-issue §4: one PR per child item, a PR maps to a listed child; evidence: "please make sure you work on a single PR per child issue", "was the pr you merged part of the child items ??".
- memory: dev-image-in-openelis-docker (dev image shipped the stock server.xml, #4930; Vite websocket upgrade at nginx server level; light-stack recipe), playwright-mcp-tool-facts (`nav` strict mode, Vite cold-page waits), local-tooling-gaps (compose lacks `--no-env-resolution`), proactive-status-updates (plain words), module-system-design (implementation status).
- Good outcomes kept: the review of #4921 requested real changes (default-role grants never happened); the #4927 review caught gitignored kit fixtures; a derived image (`FROM <published> + one COPY`) proved the Dockerfile fix live in minutes instead of a full image build.
- Needs the user: the headless reviewer prints "Ignoring 39 permissions.allow entries ... workspace has not been trusted" for the main checkout; it runs with bypassPermissions so nothing fails, but accepting the trust dialog once in that directory would silence it.

## 2026-11-04 retro of fd213867 (review-pr #4930 self-review, Decision: Approve)
- memory project_light_isolated_stack: booting a PR-built image like openelis-docker needs `oe.ssl.keystorepath` and writable copies of `/etc/openelis-global` and `configuration`; evidence: the first run with read-only mounts exited 1 on the entrypoint's chgrp/chown. No skill change.
- Good outcome kept: a control run of today's published image (no `/api/OpenELIS-Global` context) made the fix's live check discriminating.

## 2026-11-04 retro of fc5a0e0f, 2271dab1, f417851a (review-pr #4925 self-review, #4926, #4927)
- review-pr §3 Playwright: never await a save's response inside `browser_run_code_unsafe`; click Save with `browser_click` and read the row by SQL/GET. Evidence: fc5a0e0f lines 339-343, the Dictionary Add `waitForResponse` call hung the MCP twice for 1800 s although memory already held the trap.
- review-pr §3 Playwright: a `browser_run_code_unsafe` `filename` must live under `<repo>/.playwright-mcp`; delete it afterwards (may hold credentials). Evidence: 2271dab1 line 253, "File access denied ... outside allowed roots" for a scratchpad login.js.
- memory playwright-mcp-tool-facts: the same allowed-root fact.
- f417851a: short headless run, no correction. 686878ee dropped (already had its entry). Permission log empty.

## 2026-11-03 retro of 686878ee (review-pr #4924 self-review, Decision: Request changes)
- review-pr §3 light stack: `light-stack-up.sh` takes `EXTRA_MOUNTS` (module JAR dir and cache); evidence: the walk needed a sed copy of the helper to mount `volume/modules`.
- review-pr §3 light stack: wait for a `docker restart` by counting "Server startup in" lines; evidence: `docker logs --since 1m` matched the previous boot and the disabled-marker probes all hit a dead webapp (connection 000, JSON decode errors).
- memory war-deployed-twice: the dev-stack image now runs one context (autoDeploy off, only /api/OpenELIS-Global); the old two-context claim misled the module review.
- Good outcome kept: driving the shipped admin editor over a new in-memory contribution (Global Menu Management toggle, then restart) found the Required item; the PR's tests never touched it.
- Queue: c6bdd491 dropped at session start (already had its entry). Permission log empty.

## 2026-11-03 retro of c6bdd491 (review-pr #4921 self-review, Approve)
- No user correction. memory zsh trap: a word starting with `=` is a command lookup (`echo ======` -> "not found"), and `G="git -C ..."; $G` fails; use a shell function. No skill change.
- Good outcome kept: the ArchUnit inversion (one injected controller->DAO dependency failed both frozen rules) and range probes found the `x.x.x` lower-bound gap that the PR's tests missed.

## 2026-11-03 retro of d302004f (review-pr #4922, self-review, Request changes)
- Headless reviewer run, no user correction; its errors (strict-mode locator misses, a zsh `--include=*.jsx` glob, waitForResponse timeouts) are already covered by memory. No skill change.
- Permission log: e523f672 wrote a Vite config into the main checkout and appended it to `.git/info/exclude` (protected path). Memory project-light-isolated-stack now says the config lives in the copy or scratchpad, passed with `--config`. Log cleared.

## 2026-11-03 retro of a94fa4e7, 7d59dfcf (review-pr #4915 re-review, #4917 self-review)
- review-pr §0: "never a foreground `sleep`" promoted from the Playwright step to a ground rule. Evidence: 7d59dfcf line 225, `sleep 30; docker logs ... psql ...` blocked while waiting for the #4917 Liquibase backfill, although §3 already said it for Playwright waits.
- Permission log: one entry (a94fa4e7, bypassPermissions, a `docker cp`/`unzip` chain in the scratchpad) was auto-approved by the hook; no allow rule can match a chain that starts with a variable assignment, so nothing to add. Log cleared.
- Queue: 8bb23efe dropped (already had its entry); both remaining sessions were headless reviewer runs, neither review was corrected (#4915 merged, #4917 approved and still open).

## 2026-11-03 retro of 8bb23efe (review-pr #4915, self-review, Request changes)
- review-pr §3: the CI waiter is a retrying poll loop that exits only on `completed`. Evidence: `gh pr checks --watch` exited 0 on "read tcp ...: connection reset by peer" with Build + Test pending; a `gh run view` loop re-armed it.
- Good outcome kept: comparing the no-Bridge panel with develop's behaviour (`getFromOpenElisServer` drops a 502 body) correctly framed the finding as a false all-clear rather than a lost message.
- Queue: 96e0c6ed dropped (already had its entry). Permission log empty.

## 2026-11-03 retro of 96e0c6ed (review-pr #4913 delta, self-review, Approve)
- review-pr §3: CI waiters get the 2 h background timeout. Evidence: the 70-minute `gh pr checks --watch` was killed with Build + Test at minute 80; recent green runs took 80 to 85 minutes.
- Good outcome kept: a window-level toast recorder (polling `.cds--toast-notification` every 50 ms, logging text, page, start, end) measured transient toasts across `history.push`; no change needed.

## 2026-11-03 retro of 146460df, 89bd0b78, 2238e9ef (review-pr #4912 twice, #4913)
- review-pr §3 API: oe-sql.sh is run, not sourced. Evidence: `source oe-sql.sh && oe_sql ...` failed twice with "oe-sql.sh:7: 1: sql" (89bd0b78).
- memory playwright-mcp-tool-facts: `target` takes a bare ref or a selector, never a snapshot string. Evidence: `textbox "Username"`, `button "Login" [ref=f1e87]`, `ref=f2e585` failed 7 of 7 times across 2238e9ef and 89bd0b78.
- No user corrections in any of the three headless reviews. Queue cleared, permission log empty.

## 2026-11-03 retro of d7267e1b and fc1fda0b (review-pr #4908, #4909)
- Both sessions were headless PR reviews with no user corrections. Errors (Playwright MCP selector misses, file size limits, jar command missing) were handled during execution. No skill changes needed. Queue cleared, permission log empty.

## 2026-11-02 retro of 99cea15a (OGC-1577 module system design, #4865/#4867/#4876/#4878)
- resolve-issue §5: a docs-only PR merges without waiting for CI. Evidence: "please be srious , you cant wait for ci for a doc pr please" (#4867).
- resolve-issue §8: URLs in Jira are link marks, long designs live in a repo Markdown file linked from Jira. Evidence: "make the link clicakbe ... shoulb be clickable from the jira", "put the detailed acture in some md file ... and just regerece it in the issue".
- Memory already written in-session (no OpenMRS references, docs PRs merge immediately, openelis-docker deployment target, module system design). Queue: df629033 tail (3 lines after its 2026-10-29 retro) dropped. Permission log empty.

## 2026-10-29 retro of df629033 (OGC-1546: installer, light stack, 3.3.0 package)
- resolve-issue §3b: an installer, compose or install-script change is accepted on both paths of the published artifact, fresh install and upgrade of an older site with UI-entered data. Evidence: `upgrade.sh` changed in #67, #69 and #70 while only the fresh install was tested; the ticket's note asked for "fresh-install plus existing-site upgrade acceptance"; the upgrade run came last and passed.
- resolve-issue §3b: a deployment stays lean, no helper container for a one-off chore. Evidence: "we cant run two containers just because of a directory", "this is a deployment setup, we dont need unnecessary stuff" (the `analyzer-imports-owner` service from #61, removed by #67).
- resolve-issue §3b: operator instructions are one shipped switch plus the usual command. Evidence: "instead of telling the implementer to run many commands ... it should be there already commented" (the commented COMPOSE_FILE line, #69).
- resolve-issue final summary: every documentation change is reported with its page and heading, and a new section goes near the top of its page. Evidence: "did you update all the other docs", "where exactly was it??" (the light-install section sat fifth in a checklist on the Configure page).
- resolve-issue teardown: `docker compose --project-directory <dir> down -v` and absolute paths; the one permission prompt of the session was a `cd <dir> && docker compose down ... ; rm -rf` chain. Permission log cleared.
- Memory: feedback_deployment_lean_no_helper_containers, feedback_operator_docs_one_switch_and_named_locations, project_playwright_mcp_tool_facts (the `target` parameter, `browser_find`, snapshot files, Carbon label clicks, routes), zsh memory (`pipestatus`, empty globs, psql per statement), package facts and light-stack memories updated with the upgrade recipe and the 3.3.0 light behaviour.
- Queue: 6e728500 dropped without re-reading (already heads a CHANGELOG entry).

## 2026-10-28 retro of 4193a377 (review-pr #4865, self-review, Comment)
- review-pr: new "Design-document pull requests" rule: a citation reader plus a live probe of each premise a phase depends on. Evidence: the SameSite-less JSESSIONID showed META-INF/context.xml is unread (the Phase 2 mount target), and PERMISSION_MODULE_PREFIXES showed module keys never reach /session; both were inline findings. The reader's "200 properties" re-counted as 153 and was dropped.
- Memory: zsh `echo =====` fails (`=` expansion), added to the zsh trap memory. Permission log empty.

## 2026-10-28 retro of dc87450d tail (after its in-session retro)
- resolve-by-criteria §3f and resolve-issue §8: the merge-sha CI watch is bounded. Once one E2E run on the merge sha passed, a later red is reported in one line, never rerun, and a red in another live session's area is left to it. Evidence: after two green E2E runs on 5f2808b02d, the session reran a pathology layout red (run 40721066296) while session 0c93cc54 reviewed pathology PR #4859; user: "no no another seeion is reviewing a PR", then "your work is done and actually stop".
- Memory feedback_watch_merge_ci_fix_in_current_pr updated with the bound. Permission log empty.

## 2026-10-28 retro of dc87450d (resolve-issue OGC-427, PR #4858)
- resolve-issue §3: a spec retires its own records by id, never through clear-all/archive-all. Evidence: the OGC-427 spec's archive-all archived the walk's batches mid-walk.
- resolve-issue §3b: a status read from another module uses that module's own finder and the walk drives every state its screens set. Evidence: the independent review found ACKNOWLEDGED violations held batches forever (Request changes on #4858).
- Kept: the independent review found a real defect; the integration test caught a MAX(timestamp) TypedQuery failure before any live walk.
- Memory: MCP confirm-dialog hang variant (30 min on Clear all), method @PreAuthorize not widening a class guard, dev-stack playwright DB_CONTAINER + analyzer-types 500. Queue: dropped 890a8da5 (headless reviewer, retro done in 3a84fe2). Permission log empty. Note: resolve-issue SKILL.md is 841 lines, over the ~700 target; compress in a later retro.

## 2026-10-28 retro of 890a8da5 (review-pr #4858, self-review, Request changes)
- review-pr §3 discriminating checks: for a status derived from another module's records, drive every state that module's screens can set and grep which states any UI writes. Evidence: Acknowledge (the only QC dashboard action) left batch 11 at VIOLATION; only the API-only resolve cleared it, the review's Required item.
- review-pr §3 UI walk: scoped snapshot after each navigation, click by refs. Evidence: four Batches-tab misses right after browser_navigate; a full 93-row table snapshot per step.
- review-pr §3 API: claude-work/bin/oe-sql.sh for one-statement psql. Evidence: `P="docker exec ... psql"; $P` failed with exit 127 in zsh.
- Memory project_qc_violation_resolution_states. Kept: both reader subagents' leads checked live (the priority-sort lead was wrong, STAT sorts first descending). Queue and permission log empty.

## 2026-10-28 queue check (before OGC-427)
- Dropped d620dac4 (retro in session) and cc50c492 (retro in session at 21:31; the tail after it was the merge report, "thanks" and container removal, no friction). Dropped 1033a43b (independent reviewer run for #4844, not corrected later). Permission log empty.

## 2026-10-27 retro of d620dac4 (review-pr #4842, self-review, Approve)
- review-pr §3 CI evidence: how to find and attribute the workflow_run "E2E / Tests" run behind a 0 s "03 Checkpoint - E2E" row. Evidence: the PR's 03 - E2E run held only Detect Changes and Shared Build; the shards were in run 40489084756 (headSha develop, log names run 40487747116 and pr_number 4842).
- Memory project_translation_nce_walk_recipe: /rest/localizations is plural (the singular is a 404), #locale-select, #nce-category/#nce-type, Reset's inline confirm, restoring by deleting the created fr row, picking an English-only row (type 9 carried a fr row left by an earlier walk). Each one cost a retry this session.
- Kept: inverting the fallback in the isolated copy (4 PR assertions failed) and restoring the shared DB row by row (2294 rows before and after). Queue and permission log empty.

## 2026-10-27 queue check (review of #4842)
- Queue line 6ee5a318 dropped (retro already in its session). Permission log empty.

## 2026-10-27 retro of 6ee5a318 (review-pr #4841, self-review, Request changes)
- review-pr: the gateway-per-style rule now covers OE2 forwarded-header PRs, and adds a curl of the proxy's HTTP port. Evidence: `http://localhost:55019/some/page` went to `https://localhost/some/page`; with OE_HTTPS_PORT=8443 that is refused, the Required item.
- Memory project_openelis_docker_review_recipe: three-style gateway recipe for OE2, single-file bind mount + `sed -i` gave nginx a cut file, Vite 403 on a rewritten Host, zsh `path` loop variable wiped PATH. All hit this session.

## 2026-10-27 queue check (review of #4841)
- Queue line 6d036bc8 dropped (retro already in its session). Permission log: one approved compound scratchpad command (session 6d036bc8, a one-off nginx upgrade-function test harness); no reusable prefix, no rule needed.

## 2026-10-27 retro of 6d036bc8 (review-pr openelis-docker #62, self-review, Request changes)
- review-pr openelis-docker: for proxy/forwarded-header changes, a gateway nginx per documented style in front of the PR conf in small containers. Evidence: the Apache-style gateway (Host rewritten, X-Forwarded-Host) redirected to the upstream name, the Required item; the other three styles passed.
- Memory project_openelis_docker_review_recipe: proxy-only container recipe on the dev-stack network, zsh `$t:path` and `set --` traps hit this session.

## 2026-10-27 queue check (session 6d036bc8)
- Queue line dcbd9657 dropped (retro already in its session). Permission log: one approved compound scratchpad command (session cc50c492, extracting update_nginx_conf from upgrade.sh into a scratch test); a one-off script with no reusable prefix, no rule needed.

## 2026-10-27 retro of dcbd9657 (review-pr #4836, self-review, Request changes)
- review-pr §3 changed strings: the playwright grep now covers raw keys/codes a PR shows under a name, and runs at read time. Evidence: two specs keyed on `pathology.stage.*.enabled` cells failed E2E shards 3 and 4; found from CI after the walk and teardown.
- Memory project_carbon_admin_table_walk_gotchas: config list vs edit-form description sources, MCP ref picked the neighbouring table row, SampleEntryConfigurationMenu route.
- Kept: comparing the edit form's GET body with what the screen rendered found the Required item (guidance paragraph replaced); reusing the shared WAR for a frontend-only PR skipped a build. Light stack torn down, 8.2 GB free. Queue and permission log empty.

## 2026-10-27 queue check (session dcbd9657)
- Queue line 71ffb6d0 dropped (retro already in its session). Permission log empty.

## 2026-10-27 retro of 71ffb6d0 (review-pr #4833, self-review, Request changes)
- review-pr §3 API/UI probes: type one character past each text column into the form, and double-click Save on a create form keyed by a unique value, then count rows. Evidence: both probes found the two Required items (31-character login gave "Oops, Server error"; a double-click made two rows with one login that could not sign in or be opened); every happy path passed.
- Memory project_light_isolated_stack: the cloned DB keeps the shared DB's French default locale, so API-fetched role names come back French and admin-user-lab-unit-roles fails on the dialog text; judge it by CI.
- Kept: waiting for CI's Build + Test before posting settled an open question (the PR test's digit login vs the seeded charset) without a local suite run. Queue and permission log empty.

## 2026-10-26 queue check (session 71ffb6d0)
- Queue line 8e457bae dropped (retro already in its session). Permission log: one hook-approved `rm -f` loop over .playwright-mcp files under bypass mode, from the §3 MCP file cleanup; no rule needed.

## 2026-10-26 retro of 8e457bae (review-pr #4831, self-review, Request changes)
- review-pr §3 light stack: boot one webapp per review under ~5 GB free and drive property variants with a unit test in the copy; `docker rm` the container right after the walk. Evidence: one env-variant reboot took free disk 3.2 GB to 385 MB and the guard stopped the run; `docker rm` gave 2.6 GB back. The scratch unit test then found the Required item (empty Bridge URL with a stored pin answers 500).
- review-pr §3 MCP files: the MCP root follows the session cwd, so screenshots and page/console files land in the product checkout; move or delete them before posting. Evidence: pr4831-unreachable.png in the repo root, 10 files in its .playwright-mcp.
- Kept: probing the JDK HttpClient exceptions directly (refused, unknown host, timeout, empty URL) pointed at the uncovered empty-URL path before any stack time was spent. Queue line af358344 dropped (own entry). Permission log empty.

## 2026-10-26 retro of af358344 (review-pr #4824, self-review, Request changes)
- review-pr §3 light stack: the helper now copies the shared webapp's env, mounts and networks; specs seeding through db-container.ts hit `clinlims`, judge them by CI. Evidence: light-stack-up.sh failed twice (keystore password, encryption key, no DB network); critical-callback seeded the shared DB.
- review-pr attribution: compare a red E2E spec with another PR's run on the same base before calling it a race. Evidence: the harness shard looked like the known gate race; #4721's run passed the same spec, so "<40.00" was the PR's (author fixed it in 273e82b before the post).
- resolve-issue live-test data: walk-created configuration (calculations, reflex rules, ranges) is removed in the cleanup. Evidence: an "OGC1544 calc walk" calculation left on the shared DB blanked released Creatinine results.
- Helpers: claude-work/bin/light-stack-up.sh and teardown-light-stack.sh find the dev-stack DB/webapp containers. Kept: headRefOid re-read before posting caught the amend; the review was rebased on 273e82b.

## 2026-10-26 retro of f46b9b94 (review-pr openelis-docker #61 round two, self-review, Request changes)
- review-pr openelis-docker: run a release workflow's steps against the inputs it meets after merge (the existing tag's old files), not only the PR head. Evidence: running the step on the real 3.3.0 tag showed pin-versions.sh stopping, the Required finding of the round.
- Kept: stubbing pull/save in build.sh checked pinning without the disk cost; only small test containers, shared stack untouched. Queue line 23d7154d dropped (own entry). Permission log: 3 hook-approved compound scratchpad commands under bypass mode, no rule needed.

## 2026-10-26 retro of 23d7154d (review-pr openelis-docker #61, self-review, Request changes)
- review-pr openelis-docker: drive each documented recovery step on the shipped image, and probe bind mounts written by non-root containers with a root-owned volume. Evidence: the README re-pair (new code + up -d) did nothing on 3.3.0; the Bridge (uid 9257) got Permission denied creating an import folder, hidden by Docker Desktop.
- Memory project_openelis_docker_review_recipe: runs beside the analyzer-harness dev stack with a subnet/IP override (172.20.0.0/16 overlap), package staging without pulls, Bridge walk recipe (BC-5380 to Connect, MLLP sender, Pair again).
- Kept: the HL7 send from the host port proved the Bridge publication end to end (MSA|AA, 2 analyzer_results rows). Queue line 3feabbb2 dropped (own entry). Permission log empty.

## 2026-10-26 retro of 3feabbb2 (review-pr #4822, self-review, Request changes)
- review-pr §3 MCP: state does not survive between run_code calls, so a held page.route is held, checked and released in one call. Evidence: `globalThis.__release is not a function` left the order load hung and the walk was redone in one call.
- Memory: legacy Add Order and Modify Order Current Tests selectors (v4 walk recipe); purge-rows misses sample_requester (no FK), seed it explicitly.
- Kept: the held-load walk found the loading screen showing "Female" for a male patient (Required); the stale-requester probe ran through the UI by rewriting the POST, so the on-screen message was checked too. Queue and permission log empty. The skills push needs the literal path after `git -C` (the pre-push gate reads the command text; `$R` sent it to the OpenELIS tree).

## 2026-10-26 retro of 7289cc13 (part after its 2026-10-22 retro: cleanup thread)
- resolve-by-criteria §3 and resolve-issue live-test data: walk data on the shared dev DB is purged in full with purge-rows.sql (backup, dry run, commit), never left with a question or a volume-reset offer. Evidence: the first "clean the seesion artifatcs" pass asked about 51 test orders; the user repeated "clear the session artifacts".
- Kept: the purge (pg_dump first, ROLLBACK dry run, dangling-FK check) removed 51 orders, 49 patients, 30 providers and a site with the stack still healthy. Memory project_dev_db_purge_helper already records it. Second queue line was a duplicate of the same session. Permission log empty.

## 2026-10-22 retro of 7289cc13 (resolve-by-criteria OGC-1529 + OGC-1507, both merged; queue: ac549c03 reviewer run, retro already done)
- resolve-issue 3b: a change to which stored value wins drives every writer, every reader and each reset on the weakest data (no upstream translation, a regional locale); a changed shared component is submitted from every host. Evidence: #4800 review rounds 1 and 2 found dropped editor renames, a fr-HT lockout and Reset storing English; InlineNceForm 400 from five order steps.
- resolve-issue 3: inversion runs must have really executed (stale report, compile error, zsh `$F`); run each new unit test class alone once. Evidence: two non-runs of the inversion, ShippedLabelsTest passing only after Spring had started.
- resolve-by-criteria 3e: a required check red from an external outage gets a general fallback in the current PR after about two hours. Evidence: download.eclipse.org down 16 hours, eclipse-p2-mirror fallback in #4800.
- Memory: project_ci_formatting_eclipse_outage (fallback recipe), project_dev_stack_config_flip_and_fixture_ids (DB_CONTAINER and local fixture ids for spec runs). Settings: allow mcp__claude_ai_Atlassian__* (two getJiraIssue prompts).

## 2026-10-21 (session ac549c03 review-pr #4800 round two)

- review-pr §3 discriminating checks: drive every step of a fallback chain on a record where the sources above it are absent, and Reset after an override replaced the stored value. Evidence: round one checked Reset on a Transifex-translated label; round two found Reset stores English as the shipped French (Required).
- review-pr §3 specs: full basename plus `--list` before a run. Evidence: filter `ogc-1507` also ran a manual-only seeding spec that wrote NCE 24 to the shared DB (removed in cleanup).
- Kept: cmp of the 15 interdiff classes proved the shared stack served the head, no redeploy. Queue: df445497 dropped (own entry). Permission log empty.

## 2026-10-21 (session df445497 review-pr #4800 self-review)

- review-pr §3 shared stack: prove the served WAR matches the head by `cmp` of every changed class and resource against the isolated copy's build when the WAR predates the commit. Evidence: WAR 12:30 vs commit 13:39, 53 classes identical, walk ran on the shared stack without a redeploy.
- review-pr §3 regression matrix: a PR that changes how rows are read gets every writer of those rows driven through save and reload. Evidence: Sample Acceptance rename answered 200 but the new SYSTEM-origin read order hid it (reader lead, confirmed live, Required).
- Kept: two reader subagents as leads only; of their leads, 2 became Required after live proof, 1 (dictionary rename) was refuted by reading the update path. Queue: 5b2a48b1 dropped (own entry). Permission log empty.

## 2026-10-21 (session 5b2a48b1 review-pr #4799 self-review)

- review-pr §3 UI walk: never two browser calls in one tool block; seed setup data with a scratch-dir spec (symlinked node_modules, absolute helper imports, explicit login). Evidence: a parallel Print click and an Edit/fill/Save batch on #4799 all raced page loads and had to be redone; the saved storageState returned HTML to page.request.
- review-pr §3 API: oe-probe `call` truncates at 220 characters; parse JSON from plain curl. Evidence: three JSONDecodeErrors on /rest/reportQueue responses.
- Kept: inversion run (base main code + PR tests, 3 failures) and three hand-walked scenarios (ticket flow, single test, new release while a correction waits); the full-suite CI wait gated Approve.

## 2026-10-21 (queue: sessions fe696b4e release notes 3.3.0, 8a67dc7d part after its 2026-10-20 retro)

- resolve-by-criteria §3e: PRs with no app code (workflows, deploy scripts, docs) merge once Formatting and their own checks pass; deploy-only fixes are proven on the merge's deploy. Evidence: "the just merge the PR since no app code changes", "then just merge because the PR wont catch it"; #4783 with en.json still waited ("wait for ci to run and then youll merge").
- resolve-by-criteria final report: answer the asked question first in plain words. Evidence: "you talked too much i ddnt get your point, be direct", "you ddint answer my question".
- Kept: the testing deploy analyzer smoke went green at 4909f67 after the seed and smoke fixes (#4773, #4774, #4783).
- Memory: be-direct, no-app-code-merge-without-full-ci, release-cut-sequence (pom bump -> develop to main -> next SNAPSHOT; Confluence Past Releases parent edited as html after a markdown 422). Permission log empty.

## 2026-10-20 (session 9cb5c857 prepare-for-next-release summarized re-check, run 2026-10-19-1732 attempt 3)

- prepare-for-next-release Phase 0: summarized re-check recipe (reuse the finished run's verified backup, restore-run, baseline and upgraded walks, short Tier 1 pass on pre-migration records, report under a recheck name); the user asked for a short migration-focused pass after #4766.
- Phase 0: shared dev stack owned by a live session is lent through SendMessage; stopped names go to a file in an existing directory (the list file was never written, claude-work/logs did not exist) and only those names are restarted (docker start of every exited container reran the one-shot inits).
- Phase 0: network clash with the dev stack's analyzer-net needs both a subnet and the webapp ipv4_address override (two failed starts); zsh glob in grep --include hid the pinned address; pruned release images made `up 3.2.3.0` pull silently for 10+ minutes.
- Final message: read RELEASES.md before bringing main up to date (release/<X.Y>.x route, three-part versions from 3.3.0); a develop -> main PR puts -SNAPSHOT on main (#4772, merged by the user).
- rt.sh: `local-fix clear` recreates services only when the stack runs (it would have started the stack on the migrated directory); `restore-run` without backup/properties moves the boot-written Total/ChangedSystemConfiguration files aside (done by hand this run).
- ui-regression-checklist: run_code `filename` only under the app checkout, no fs import; #local_search, #unitType (3.2.3.0) vs #validationLabUnit + Load results (develop), report PDF via popup URL + page.request.
- Queue: fc5d90d4 dropped (already has its own entry).

## 2026-10-20 (session fc5d90d4 review-pr #4773 self-review)

- review-pr §3: deploy and seed scripts are run against a stub API from every starting state, old script included, from a copy outside the repo (no stack: the shared one was lent to a migration test); `.github/scripts` tests need pyyaml in a scratchpad venv.
- review-pr §3: a green CI job counts only for the steps it ran (the PR's E2E run ran the shared build only; the draft's "E2E ran the seed" was caught before posting).
- Observation: the user merged the PR while the review waited on that E2E run; the review was posted after the merge with its points framed as follow-ups. No rule change.

## 2026-10-20 (queue: session 033ce28e, part after its 06:08 retro)

- prepare-for-next-release Final message: a PR comment on the run is the report summary only, about 15 lines, no retro content (the first post on #4766 carried the full closing message; user: "i mean onky the review comments, not the retro thing. i mean just give a report summary").
- The publish watch after the merge (Dev Images vs deployment images, analyzer smoke red on testing) was recorded in memory during the session; no further change. Permission log empty.

## 2026-10-20 (session 5e073d11 review-pr #4771 self-review)

- review-pr §3: start the isolated suite in the background and wait on its completion notice (four 10-minute Monitors re-armed over one 50-minute suite).
- review-pr §3 served WAR: after a rebase the commit times prove nothing; grep the WAR's classes for PR-only symbols (09:18 WAR vs an 11:12 head, all code present).
- review-pr §3 API: `require`/`URL` are undefined in `browser_run_code_unsafe`, and a print clicked before the failing line still ran; fetch PDFs by version id with curl.
- session-retro §1: drop queued sessions already reviewed in-session (e12ccec5).
- Good outcome kept: discriminating probes (requester with 49 duplicate records, mixed-width range) found both Required items; happy paths all passed.

## 2026-10-20 (queue: session e12ccec5)

- e12ccec5 was already reviewed in-session (70f3117); no further skill changes.
- Permission log: two `mcp__claude-vscode__getDiagnostics` requests from session 8a67dc7d; allow rules added for the claude-vscode MCP tools in `~/.claude/settings.json`, log cleared.

## 2026-10-20 (session e12ccec5 review-pr #4769 self-review)

- review-pr §2: grep every removed symbol at the head and run each hit's tests (`OrderPossibleTestsHeaders` was still imported by `sortableHeaders.test.js`, the only red file in CI's Static job; caught by a grep during the review).
- review-pr §5: re-read `headRefOid` in the call that posts and diff against the reviewed sha (an amend landed seconds before the post; a Required item was already fixed and a correction review was needed).
- review-pr §3 regression matrix: export `DB_CONTAINER`/`HARNESS_DB_CONTAINER` for the dev-stack DB (`participant-setup` failed on `openelisglobal-database` and skipped all specs). Memory `project_local_e2e_ci_parity` item 5.
- review-pr §3 UI walk: never pass `filename` to `browser_snapshot` (it wrote `s168.yml` into the product repo root).
- Permission log: one entry from session 8a67dc7d (`rm -rf ...; cd <repo> && git ...` chain); the absolute-path rule already covers it, log cleared.

## 2026-10-20 (sessions 033ce28e release-readiness run 2026-10-19-1732, 3b339755 resolve-by-criteria OGC-431/1452/439, 18731779 skill update)

- prepare-for-next-release Phase 9 and 10.1: a FAIL is verified before it becomes a defect (fresh-page reproduction, every modal answered, two-step controls re-read, the site_information setting and the handler code read); two findings were withdrawn and two reclassified as configuration defaults after the user asked "please carefully test so that you don't incorrectly assume a bug" (2026-10-19; the 2026-10-18 session carried the same instruction). Memory `feedback_verify_before_registering_defect`.
- prepare-for-next-release Phase 9: status block at every phase end and after ten minutes of any background wait (user asked for status three times in 033ce28e and three times in 3b339755). Memory `feedback_proactive_status_updates`.
- prepare-for-next-release Phase 9 / 10.3 step 6: no main-session browser steps while the reviewer agent runs; it shares the Playwright MCP browser (the environmental walk landed on the reviewer's reflex page, a stray click opened a new order). Optional review findings that are real defects go into the response commit (five on 2026-10-20).
- prepare-for-next-release Phase 0 and 10.3 step 3: Docker.raw growth and the 15 GB headroom rule before suite runs and WAR builds, one full suite per push, targeted classes for follow-ups, isolated copy never excludes `projects/` (two false failures), scoped spotless helper; Docker Desktop hang recipe (a restart script waited 4 hours on `docker info`). Memory `docker-disk-hygiene` updated.
- prepare-for-next-release "Where things live": edit the skill only through the skills repository path (two permission prompts through the `~/.claude/skills` symlink).
- rt.sh: `backup` saves the run configuration and properties directories and `restore-run` restores them (attempt 1's properties leaked into the retry); `pull` no longer writes "NOT PRESENT" for present images; `creds` prints `password=<value>` on one line; `teardown` restores the two tracked log placeholders and `preflight` lists them as stack-written and prints Docker.raw's size; `liquibase_expected.py` raises the DATEEXECUTED-before-start note only for a subset of rows (JVM vs database zones made it fire on all 200 rows).
- ui-regression-checklist: hang pattern for modal closes (`page.on('response')` collector, `noWaitAfter`, bounded polling), `#password` instead of the label, 30 min idle logout, API login recipe (form-encoded + CSRF), the selectors that cost retries (dd/mm/yyyy dates, validation card list, Results searchbox, result alert modal, lab-number generation on load, `[id="0_name"]`, toggle labels, logout menu), environmental and vector routes (dashboard Continue, never deep links; program, site and standard needed; evaluation after release), name charsets.
- configuration-metadata: roles need a `groupingParent`, names respect the charset, seed an environmental program, header-only example CSVs shadow bundled files, properties overwrite site_information at boot.
- Queue: 18731779 (skill update session) had its corrections applied at the time (skills moved to this repository, live-only testing, core emphasis); 3b339755 contributed the status and careful-testing patterns and a second Docker Desktop hang (user: "can I restart the PC??").
- Memory `project_release_readiness_run_2026_10_19` records the run outcome, PR #4766 (merged 2026-10-20 as ee5d92c4cb on the user's instruction) and the open items for the next run; `project_playwright_second_context_hang` gained the modal-close pattern and the shared-browser note.

## 2026-10-15 (session c0b0f7ee, review and merge of #4410/#4412)

- review-pr §3, resolve-issue §3b, resolve-by-criteria: every function row and regression cell is clicked by hand through the Playwright MCP; spec runs are extra evidence, never a substitute (user: "next time please ensure you manually click through the screen by mcp playwright as i always say. no chances for a regression"; the #4410 review left add cassette, add slide, the Deactivate dialog, the Show deactivated switch and the counts to the PR's CLI specs).
- review-pr, resolve-issue, resolve-by-criteria "Docker teardown": register every created stack, container, cloned DB, dir, branch and process with `claude-work/bin/session-track.sh`, run `claude-work/bin/session-cleanup.sh` when the work is done; a new SessionEnd hook (`claude-work/hooks/session-cleanup-hook.sh`) runs the same cleanup as a safety net (user: "as soon as a session completes its work, it cleans up the containers and volumes, data inserted"). `light-stack-up.sh` now finds the dev-stack (`oe2-*`) database and network and registers what it creates. Tested on a throwaway session: registered items removed, an out-of-bounds path refused, a stopped container's volume kept.
- review-pr §3: an old PR whose re-run E2E shows "webapp is unhealthy" on every shard ran its stale original merge ref; update the branch instead of re-running failed jobs (#4412; memory `project_ci_rerun_stale_merge_ref`).

## 2026-10-12 (session faefde06, review of #4657/#4661/#4663 and merge of analyzer stack #4588)

- review-pr, resolve-issue, resolve-by-criteria: new "Docker teardown" step using `claude-work/bin/teardown-stack.sh` (user: "after every session finished, clear all related docker containers and volumes so that we dont eat up docker memory"; two stacks plus another session's stack filled Docker and the disk twice).
- review-pr: "merge" on a native GitHub stack goes through `claude-work/bin/merge-stack-rebase.sh` (stack PRs refuse single merges, bypass is allowed only on the bottom PR, and squashing the bottom PR leaves the next one in add/add conflict until its branch is moved onto develop).
- New helper `claude-work/bin/pw-stack.sh` runs Playwright against a dev-stack copy without `eval` compound commands (the likely source of the permission prompt the user saw).

## 2026-10-12 (session 85f2099a, resolve-by-criteria run 2: OGC-1396 to 1449, IG #21/#22)

- Skills moved to `claude-work/skills`, symlinked from `~/.claude/skills`, so edits never prompt; added `session-retro` and the SessionEnd/SessionStart retro hooks (user asked for continuous learning and no permission waits).
- resolve-issue §8: a Jira step skipped because the tool is down is reported in the first line of the next message, with `/mcp` (user: "did you forget to move OGC-1399", "why didn't you report").
- resolve-issue + review-pr: docs/IG PRs are judged by the IG Publisher QA counts, not the job colour (#21 had 1 error, 1 broken link, 1252 warnings behind a green job).
- resolve-issue: a walk-found defect noted as "for a separate pass" counts as an out-of-scope list (OGC-1448 h1 pages; user asked for the fix).
- resolve-issue: Spotless covers XML fixtures (push blocked); Playwright lint before pushing specs (#4685 Static failure); frontend tools via `npm --prefix`; disk check before long runs (disk filled mid-run).
- All three skills end with a Retro step.

## 2026-10-12 (retro of queued 85f2099a and faefde06, plus permission log)

- Both sessions were already audited by the two entries above; their remaining tails ("great", "thanks", stack merge and teardown) needed no new change.
- Permission log: one prompt from a `cd <iso copy> && mvn ... ; docker run ... spotless` chain (session ae493b76). Memory `project_isolated_backend_test_runs` now says to run the copy with `mvn -f <copy>/pom.xml` and absolute report paths.

## 2026-10-12 (session 7dfd6dd7, self-review of #4694)

- review-pr §3 API: snapshot rows before probes, give success-capable probes harmless payloads, and probe omitted keys as well as `null` (an omitted `ranges` returned 200 and wiped two tests' ranges, the review's one Required finding; a whitespace-id probe also wrote one test's set onto another and had to be restored).
- review-pr §3: frontend unit tests through `npm --prefix frontend run test -- --run <file>` (`npm exec vitest` from the repo root failed every file on config).
- review-pr §3: walk the shared stack when it already serves the PR head and no later change touches its paths (another session was running testcontainers on 5 GB of free disk); quote `git show "<ref>:<path>"` because zsh treats `$P:path` as a modifier.

## 2026-10-13 (retro of queued 7dfd6dd7, plus permission log)

- Session 7dfd6dd7 was already audited (entry above); no new change.
- Permission log: five prompts in session ae493b76, all hand-built `docker run ... spotless` one-liners with `$(git diff ...)`, `R=$PWD &&` and a `cd ../../claude-work` chain. New helper `claude-work/bin/spotless-docker.sh` (cold, container, scoped to changed Java/XML); resolve-issue's formatting rule and memory `project_spotless_macos_ci_skew` now point at it.

## 2026-10-13 (headless review of #4700)

- review-pr §3: low-disk isolated walk via memory `project_light_isolated_stack` (full dev-stack did not fit in 3.9 GB free; the shared stack served later commits on the same paths).

## 2026-10-13 (session ce3a837c, review of #4700)
- review-pr: clone-and-deploy block uses absolute paths, `mvn -f` and `--project-directory` instead of `cd` (permission log: two cd-chain prompts from session ae493b76 on 2026-10-13).
- memory dev-stack-login: fill `#password`, since `getByLabel(/password/i)` hits two elements (strict-mode error in #4700 walk).
- No change for createdb denial: already in project_light_isolated_stack (superuser createdb); spotless one-liner prompts already covered by resolve-issue's spotless-docker.sh rule.

## 2026-10-13 (this session, self-review of #4702)
- memory light-isolated-stack: Vite `root` must point at the copy when started via `npm --prefix exec`; MCP `page.request` needs absolute URLs; letters-only disposable usernames; manual teardown for the plain `docker run` webapp (each cost a retry in the #4702 walk).

## 2026-10-13 retro (session 5fe0795b)
- No skill change: review of #4702 had no user corrections; its in-session retro already added the page.request absolute-URL and letters-only login-name notes to project_light_isolated_stack.md. Header `selectLocale` strict-mode collision was a one-off.

## 2026-10-13 (self-review of #4704)
- memory light-isolated-stack: start Vite with a 2 h background timeout (default 10 min killed it, costing a failed setup run); seed orders via a throwaway createSampleOrder spec; activate = save lab unit, then POST /activate.

## 2026-10-13 retro (session 4396b832)
- review-pr §3 regression: rerun a failing Playwright spec alone with `--workers=1` before judging it (#4704 walk: a site-config-flipping spec failed only beside a parallel worker). No user corrections; the session's own retro already covered the Vite timeout.

## 2026-10-13 (session 51934e99, self-review of #4709)
- New `claude-work/bin/teardown-light-stack.sh <N>`; review-pr low-disk rule and memory light-isolated-stack point at it (the hand-written rm -rf/branch -D teardown chain was the session's one permission prompt).
- memory light-isolated-stack: wait on notification text (a cold-stack Basic Info save took ~6 s and two fixed-sleep checks read as "no response"); MCP page listeners persist across calls; one statement per `psql -c`; claude_ai_Atlassian fallback when the atlassian MCP is down.

## 2026-10-13 retro (queued 51934e99)
- No change: the session audited itself (entry above); its MCP screenshot path error is already covered by the dev-stack-login memory (files under repo/.playwright-mcp). Permission log empty.

## 2026-10-13 (headless self-review of #4712)
- memory light-isolated-stack: microbiology-whonet-export specs 404 on that stack (uat.scenarios off in the copied env); Carbon toggle needs its label clicked. Full retro skipped (headless run).

## 2026-10-13 retro (queued 3f8a1b77)
- No change: the #4712 headless review had no user corrections and already added its memory notes. Permission log empty.

## 2026-10-13 (self-review of #4713)
- New `claude-work/bin/light-stack-up.sh <N>` (DB clone, webapp container, Vite config); review-pr low-disk rule and memory light-isolated-stack point at it (hand-built setup cost ~10 tool calls each review).
- memory live-probe-recipe: a real expired session is a redirect loop through the proxy (ERR_TOO_MANY_REDIRECTS), not a 200 login page; probe it via https://localhost, not host Vite.

## 2026-10-13 retro (queued 105f4a1c)
- memory local-tooling-gaps: zsh does not word-split `$D` holding a command (a psql probe in the #4713 review failed "command not found: docker exec ..."); use a function or `${=D}`. No user corrections; the session already added light-stack-up.sh. Permission log empty.

## 2026-10-13 (self-review of #4715)
- review-pr §3 low-disk rule: `--workers=1` for regression specs under ~4 GB free (two workers beside two stacks hung the Docker daemon and the shared stack); read DB rows before teardown in their own call (a `;`-chained psql typo let teardown drop the DB first).
- memory docker-vm-readonly: hang variant needs `kill -9` on com.docker.backend; a mid-boot webapp restart leaves a stale databasechangeloglock (clear it after checking pg_stat_activity).

## 2026-10-14 retro (queued c5176a8b)
- No change: the #4715 self-review already added the --workers=1 low-disk rule and the Docker hang / stale Liquibase lock recovery to memory; no user corrections. Permission log empty.

## 2026-10-14 (self-review of #4717)
- review-pr §3 regression specs: build the list with find; a zsh glob inside $(...) emptied it and started all 484 specs.
- memory light-isolated-stack: page.request needs the /api/OpenELIS-Global prefix (an unprefixed /rest call replaced the session cookie); Docker VM disk does not shrink after teardown (5.4 -> 2.7 GB).
- Network drop after CI went green kept the review unposted until the user nudged; nothing to change in the skill (a watcher cannot outlive the network). Permission log empty.

## 2026-10-14 retro (queued 61967c4e, listed twice)
- No change: the #4717 self-review already recorded the find-built spec list, the /api/OpenELIS-Global prefix and the network-drop note. Permission log empty.

## 2026-10-14 (self-review of #4720)
- review-pr §3: wait for spec runs with an unanchored passed/failed grep (ANSI prefix kept an anchored waiter running to its 10 min timeout).
- review-pr §3 attribution: CI E2E logs list failures only; diff `--list --shard=k/4` with and without the PR for a red spec outside the diff; a repeat on rerun is not a flake (ogc-1423 depended on ogc-1420 sharing shard 3).
- memory: new project_e2e_shard_order_dependency; light-isolated-stack gets MCP no-Buffer upload and the Methods DatePicker recipe. Permission log empty.

## 2026-10-14 retro (queued f664f544)
- No change: the #4720 self-review already recorded the waiter grep, shard attribution and MCP no-Buffer upload; the localization.english SQL slip was one-off. Permission log empty.

## 2026-10-14 (self-review of #4722)
- review-pr §2 Liquibase: data changesets rewriting a uniquely-indexed column are tested with a pair that collides only after the rewrite (138 trim would stop an upgrade).
- review-pr §3 API: probe each length limit with the maximum plus surrounding spaces (trim().length() checks over untrimmed stores answered 500 on Storage and reagent unit).
- review-pr §3 light stack: arm a <400 MB disk guard during spec runs (4.4 GB -> 719 MB).
- light-stack-up.sh copies .env into the copy (specs failed on missing TEST_PASS); memory light-isolated-stack notes the ogc-1457 host-Vite limit. Permission log empty.

## 2026-10-14 retro (queued 5c37dcd3)
- No change: the #4722 self-review already recorded the Liquibase collision pair, the trimmed length probes, the disk guard and the .env copy. Permission log empty.

## 2026-10-14 (self-review of #4723)
- resolve-issue §3b: find the existing specs to run by grepping the changed routes, test ids and REST paths; OGC-1466 ran only its own spec and the review caught ogc-1194 failing on the same screen (preview stopped recording names).
- memory dev-compose-redeploy-gotcha: `docker restart` can refuse a vanished WAR mount after `mvn clean`; `docker start` served the new WAR in both contexts.
- Review found 2 Required on own PR by running the screen's existing specs and repeated-row probes across loaders; keep. Permission log empty.

## 2026-10-14 retro (queued 4b9ac228)
- No change: the #4723 self-review already ran its own retro (spec discovery by route grep, docker start after mvn clean). Permission log empty.

## 2026-10-14 (review of #4724, kanazawahere)
- review-pr §2 Workflow files: actionlint via docker (`-no-color -oneline -`; `-color=never` rejected) and `buildx imagetools inspect` for platform and name-collision claims. No user corrections. Permission log empty.

## 2026-10-14 retro (queued 4a840152, review of #4728)
- review-pr §live test: `browser_take_screenshot` takes a bare filename (scratchpad path refused: "outside allowed roots").
- review-pr §regression matrix: run Playwright specs via the absolute `node_modules/.bin/playwright -c <config>` and absolute `rm -rf test-results`, no `cd frontend &&` chain (2 permission requests logged); wait with Monitor, not `sleep` (blocked once). No user corrections.

## 2026-10-14 (self-review of #4731)
- review-pr §regression matrix: Playwright filters by spec basename (absolute paths gave "No tests found" from another cwd); grep the old text of every changed user-visible string across frontend/playwright and run the hits (found the vector toast break in CI demo specs). No user corrections. Permission log empty.

## 2026-10-15 (sessions ae493b76, afd8ae88, a59a08bb)
- resolve-issue §3: review-response and CI-fix pushes go out after targeted tests, inversion and the live check; the full suite runs in parallel and gates the merge (user: "where is the fix pushed ??", "all checks are green ... can you respond to the review", #4723, #4728).
- resolve-issue §3: new specs seed every precondition through the API and clean up; user-visible text changes grep playwright/cypress for the old text (CI failures on #4731: ogc-1488 without a checklist, three vector specs on the old toast).
- resolve-issue §3b step 0: order save path changes need a re-save walk at every later step for each specimen state (reviewer found duplicate rejection notes and an unsavable resampled order on #4731).
- resolve-issue §5: CI watcher and reviewer run with run_in_background or a Monitor, never a detached `&`; report red checks and posted reviews first (user reported both before the session did).
- resolve-issue §7: trimmed history passages (file back near 700 lines).
- resolve-by-criteria §3e: one merge call, then poll the PR state; a retry after a 504 added an empty duplicate commit to develop (#4728).
- resolve-by-criteria §3f: run session-retro after every issue (user: "so did the skill improve after the previous session").
- Memory: suite-before-push feedback updated with the review-response exception; new project memories for test-persistence unlisted entities and CreatePatientForm's form-level onChange.
- Reviewer sessions afd8ae88 and a59a08bb: their own retros found nothing new; afd8ae88's live walk is the evidence for the re-save rule.

## 2026-10-15 retro (queued ae493b76, c0b0f7ee, plus permission log)
- Both sessions were already audited by their own retros (entries above); no new user corrections after them.
- Permission log: a `cd <repo> && git archive ... ; cd $ISO && mvn -o test` chain (be1c5bd2) repeated despite the memory rule; new helper `claude-work/bin/iso-suite.sh`, referenced from resolve-issue, review-pr §3 and memory `project_isolated_backend_test_runs`.
- Permission log: two Edit prompts on `~/.claude/skills/review-pr/SKILL.md` (c0b0f7ee); all three skills' Retro step now says to edit `claude-work/skills/<name>/SKILL.md`.
- Permission log: a hand-built cleanup chain (`rm -rf $SP/*; docker volume prune`) is now covered by `session-cleanup.sh`; no change.

## 2026-10-15 (self-review of #4748, this session)
- `claude-work/bin/session-cleanup.sh`: the `dock` watchdog left an orphan `sleep 180` that held the caller's output open, so a 10 s cleanup blocked the Bash call for 3 min and printed "Terminated: 15" lines; the watchdog now kills its own sleep (tested: cleanup returns in 1 s, no sleep left).
- Memory `project_light_isolated_stack`: full-UI variant (own network, aliases, proxy needs `LETSENCRYPT_DOMAIN=localhost`) for walking published images next to the shared stack.
- Memory `project_i18n_regional_override`: en_US overlay hides en.json edits in HMR checks.
- No user corrections. Permission log empty for this session.

## 2026-10-15 (session a59a08bb: #4724 review+merge, #4748 dev-stack published images)
- claude-work/bin/spotless-docker.sh now includes changed Markdown (Prettier via npm in the container); #4748 failed CI Formatting on two .md files the script skipped. resolve-issue formatting line updated.
- New helper claude-work/bin/compare-images.py: config + per-file checksum diff of two images (jars by entry CRC); used to prove published dev images equal local builds.
- Memory: feedback dev-stack-published-images (user directive: no implicit image builds); dev-compose-file-removed updated. Separate-branch PR was a one-off; develop-only rule unchanged.

## 2026-10-15 retro (queued 151c7a5a, a59a08bb)
- Both sessions had already run their own retros (entries above). One uncaught correction: the #4724 post-merge report suggested pointing `docker-compose.yml` (deployment compose) at the `-dev` images; user: "is docker-compose.yml the dev compose file ??". review-pr §4 now requires checking a file's role before suggesting changes to a file outside the diff. The fact itself was already in memory `project_dev_compose_file_removed`.
- Permission log empty.

## 2026-10-15 (self-review of #4747, session 98373204)
- New helper claude-work/bin/pdftext.sh: pypdf was installed nowhere (the jasper memory said "scratchpad venv"); it keeps a reused claude-work/.pdfvenv. Memory `project_jasper_precompiled_reports` points to it.
- review-pr §3: printed-report recipe (popup URL + curl with the session cookie, `Home?lang=fr` for the French print) and the stopped-FHIR trap (referral save 500 with UnknownHostException fhir.openelis.org on the shared dev stack; the container had exited 2 h earlier).
- Good outcome kept: the read-only subagent's report-code findings were each checked live before filing; one (false corrected banner) reproduced and became Required, two (claim without daggers, aliquot crash) did not and were downgraded.
- No user corrections. Permission log empty.

## 2026-10-16 (sessions be1c5bd2, 98373204)
- resolve-issue §3b matrix: added "lab data shapes" (multi-component incl. hidden/empty components, multi-sample + aliquot without its own test, no results, partial/completed, normal/critical/valid-range limits, "<" text results) for any results/validation/report change. Evidence: user asked twice on OGC-932; the walk then found three defects.
- resolve-issue §3b matrix: dates are walked on month-first and day-first sites and tested with settings arriving after the first render. Evidence: CI-only failure of the Test date picker on #4747.
- resolve-issue §3: devstack-compose.py for recreating the dev-stack webapp (new helper in claude-work/bin).
- memory: wedged Playwright MCP recovery (kill only own Chrome child); analyzer-harness seed deactivates test 15.
- 98373204 (headless reviewer): already added pdftext.sh and report-fetch steps to review-pr itself; nothing further.

## 2026-10-16 (session be1c5bd2, user instruction)
- resolve-issue teardown: when the PR waits for the user's manual validation and merge, keep the stack (URL + login in the final summary) and session artifacts until the user confirms and the PR is MERGED; tear down straight after merging only when the pipeline merges itself. Final summary gains a Stack line. Evidence: OGC-932, stack torn down after review, then rebuilt for the user's manual test.

## 2026-10-16 retro (queued be1c5bd2, third pass)
- resolve-issue §3: wait for a recreated webapp with the Monitor tool on `docker inspect ... Health.Status`; `sleep N; until ...` chains are blocked by the Bash hook (be1c5bd2: twenty blocked retries of the same health wait).
- resolve-issue trimmed from 782 to about 730 lines: §0 live-test bullet now points at §3b instead of restating it, §0 Authorship and §7 Identity compressed, §6 merge recipe delegated to resolve-by-criteria §3e (which holds it). No rule removed.
- Analyzer suite errors (106) in that session were the git-archive copy missing submodules; iso-suite.sh and memory `isolated-backend-test-runs` already cover it. Permission log empty.

## 2026-10-16 retro (queued 3b339755, OGC-1452 openelis-docker)
- resolve-issue §3: bound Docker Desktop restart waits to about 5 minutes, then the hang recipe and an immediate report (session idled 4 h on a hung restart until the user asked "can i restart the PC").
- Memory `project-docker-vm-readonly-kills-postgres`: restart-wait variant, and a macOS reboot does not auto-start Docker Desktop. Permission log empty.

## 2026-10-16 retro (e8cce585, openelis-docker #60 self-review)
- review-pr §3: openelis-docker subsection; its webapp has no healthcheck, so wait on the startup log line (a `.State.Health.Status` wait ran 10 minutes to its timeout).
- Memory `project-openelis-docker-review-recipe`: fixed container names, encryption round-trip probe, package manifest check.
- bin/teardown-stack.sh: ported session-cleanup's watchdog to `dock()`; the old one left `sleep 180` holding each `$(dock ...)` open, so one teardown ran past the 10 minute cap (now 4 s).

## 2026-10-16 retro (e8cce585 requeued after its own in-session retro)
- Nothing new: the healthcheck wait, the teardown watchdog and the openelis-docker recipe were already applied in the entry above. The `import yaml` failure was a one-off (use `docker compose config --format json` instead of PyYAML). Permission log empty.

## 2026-10-16 (session 929277f6, user request)
- New skill `prepare-for-next-release` in openelis-docker/.claude/skills (symlinked into ~/.claude/skills and claude-work/skills): release-readiness pipeline (versions discovery, release stack on a run db dir, demo data, baseline, verified backup, same-db switch to develop, Liquibase verdict from the images' changelog trees vs DATABASECHANGELOG, manifest diff, Playwright MCP regression, timestamped report, retro). Scripts dry-tested read-only (preflight, init, versions, config, comparator on 3.2.3.0 vs develop trees, snapshot on the dev DB); no release test executed (user: create only).
- session-retro: covers prepare-for-next-release and names its real path (git-tracked in the docker repo).
- prepare-for-next-release Phase 10 (user: "fix any issues in the source code, test again, deploy the actual war file into the openelis docker ... or build local images"): fix loop with resolve-issue gates, `rt.sh local-fix war|frontend|image|show|clear` (local artefacts mounted into the same stack, recorded with sha and commit), `rt.sh restore-run` (migration retry from the verified backup on a new directory, previous evidence archived), liquibase-verify reads the expected set from the local WAR, report section 7 "Fixes applied"; status stays about the published images until merged and republished.

## 2026-10-16 retro (1b483006, PR #4753 self-review)
- review-pr §1: subagent findings are leads, verified before they enter a review (3 of 13 reader leads were wrong, one contradicted memory `project_transifex_plural_shape`).
- review-pr §3 API: concurrent identical requests for numbered/versioned writes, and in-between states for derived states; these three probes found all three Required items on #4753 while every happy path passed. `page.request` needs absolute URLs in run_code.
- Memory `project-result-correction-walk-recipe`: Results Edit -> Validation round trip with working selectors (four selector retries this session).
- Permission log: 44 entries, all from session 929277f6 editing prepare-for-next-release, whose real path is under openelis-docker/.claude (protected; allow rules cannot silence it). Needs the user: keep the skill outside a `.claude` directory (for example openelis-docker/skills/prepare-for-next-release) and point the `.claude/skills` entry at it as a symlink. Log cleared.

## 2026-10-16 retro (1b483006 + 929277f6 requeued after their in-session retros)
- Nothing new: both sessions' changes are in the entries above; 929277f6 ended with "continue", an interrupt and "no" (no correction). Permission log empty. Still open for the user: prepare-for-next-release lives under openelis-docker/.claude (protected path), so edits to it prompt.

## 2026-10-16 retro (3ed9b6b6, PR #4755 self-review)
- review-pr §3: before walking, check the served WAR is newer than the head's last amend (the stack served a WAR from before two amends); the redeploy recipe is in the new memory `project-dev-stack-redeploy-without-mkcert` (mkcert missing: `DEV_STACK_TLS=self-signed dev-stack up --skip-build`; `mvn clean` breaks the single-file WAR mount; specs need BASE_URL + DB_CONTAINER).
- review-pr §3 API: a queue/worker probe (more items than one batch against an unroutable host, then look for two attempts inside the retry delay). It found the duplicate-send Required item on #4755.
- Subagent leads: 1 of about 24 was wrong (prettier on SentMessages.jsx; CI Formatting passed), and about 10 were confirmed live or in code. The existing rule held. Permission log empty.

## 2026-10-17 retro (3b339755, resolve-by-criteria batch OGC-1452, OGC-431, OGC-439; 3ed9b6b6 requeued)
- resolve-issue §3: a suite-only failure usually means a sibling fixture replaced a table the test reads (three suite-only failures on #4755: site_information rows, the test catalogue, the delivery channels); create own rows with ensure* helpers. Launch iso-suite.sh with run_in_background and move on: the transcript shows 211 hand grep polls of suite logs although every suite already ran in the background.
- resolve-issue §3 live-test: read BASE_URL from `scripts/dev-stack env` after each rebuild (five ports in one session: 55032, 55181, 55247, 55320, 55486); restart the Vite container for a new directory (memory `project-vite-watcher-misses-new-directories`).
- resolve-issue §3b step 4: exact-name locators scoped to the mounted panel, `.last()` for stacked dialogs (five locator retries on ogc-439-result-delivery.spec.ts).
- resolve-by-criteria "Strictly serial": parked-commit flow for a next issue started during a review wait, and status updates name the staged work (user: "so what are these changes for ie the staged changes ??").
- Kept: two review rounds each found real defects (#4753: preliminary print, lookup fallback, print lock; #4755: duplicate send, lease, channel gate); status updates during background waits were answered with "great". Memories added during the session: configuration-properties-file-wins, parked-commit, pg-advisory-lock native query, vite watcher. 3ed9b6b6 (reviewer run of #4755) already has its own entry above; nothing new. Permission log empty.

## 2026-10-17 retro (3b339755 requeued after a pause)
- Nothing new: the session continued the six-issue task after the entry above; the user paused mid-turn ("can you pose here") and was given a stand-alone status. Permission log empty.

## 2026-10-17 retro (3b339755, six-issue task, PR #4757)
- Memory `project-local-e2e-ci-parity`: on a dev-stack stack the order-creating specs fail on CI referring site 9000100, then on provider person 9000002 after loading only e2e-foundational-data.sql (17 local failures, all before the changed code; CI green).
- Kept: inverting every fix at once in the isolated copy proved each new test guards its defect in one run; a harness spec whose caption stated the old design ("releasing the viral load releases every part") was updated with the intended behaviour, then verified by CI.

## 2026-10-18
- 5f86b0c8: aborted 40-line start of the PR #4757 review, no signals; no changes.
- resolve-issue: applies to every coding task, ticket or not; §7 independent review is never skipped without the user saying so (2026-10-18, PR #4757 reported done without a review; user correction). Memory `resolve-issue-for-every-task`.
- db3d95d3 (review of #4757): memory project_live_probe_recipe: catalog-import Apply now lands in the configuration named volume inside the webapp, not the checkout (found by find in the container). The review-pr rule "drive the in-between states (released result sent back for correction)" found the Required item again (correction after component validation); kept.

## 2026-10-19 retro (db3d95d3 PR #4757 review + 3b339755 requeued)
- Nothing new beyond the 2026-10-18 entries: the reviewer ran its own retro (catalog import CSV is persisted in the webapp container and reloaded on restart); this session's correction (resolve-issue for every task) is already applied. Permission log empty.
- resolve-issue §3b: access/scope changes inventory every list, count, open and write endpoint of the entity via an Explore sweep and check them as two scoped users plus admin (PR #4757: nine unscoped lists found only after the user asked about vector/environmental dashboards).

## 2026-10-19 (session 0dab5640, review-pr #4757 round 2)
- review-pr: spec runs write to `--output <scratchpad>/pw-out`; never `rm -rf frontend/test-results/*` (it deleted another session's harness failure artifacts in the shared checkout).
- review-pr: before a spec run, rule out the known local blockers: createSampleOrder specs 500 on fixture `Person#9000002` (memory item already existed, and the run was still spent: 9/12 failed at the precondition); harness specs need the author's last log read and mock port 8085 checked (a `beforeAll` burned 600 s repeating the author's failure).
- memory: new project_ci_e2e_ubuntu2604_playwright (E2E red at browser install on ubuntu 26.04 runners); v4 order-entry recipe gets the mm/dd/yyyy collection-date trap.
- kept: verifying subagent leads live before filing them. 1 of 9 reader leads became the review's only Required item (aliquot scope bypass, reproduced as six_hema).
- memory: MEMORY.md compacted from 20.9 KB to 16.5 KB (index hooks trimmed to one short clause, title dates dropped; topic files unchanged; backup in the session scratchpad).

## 2026-10-19 retro (0dab5640 requeued)
- Nothing new: the session ran its own retro (entry above) as its last step. Permission log empty.

## 2026-10-19 (session 3b45f18b, review-pr #4757 round 3)
- review-pr §3: typed numbers in a Carbon NumberInput are checked against the stored row (aliquot typed 2, stored 0; the round-3 Required item came from this).
- review-pr §3 API: one statement per `psql -tAc` (several print only the last result; a referral row nearly read as missing); new helper `claude-work/bin/oe-probe.sh` (login/call with CSRF) replaces the per-session probe script (a `${3:+--data "$3"}` quoting slip cost one probe round).
- Kept: the mixed own+foreign tube probe confirmed the aliquot refusal is all-or-nothing. Permission log empty.

## 2026-10-19 (session 3b339755, PR #4757 merged; queue: 3b45f18b reviewer run, retro already done)
- resolve-issue §3b: a change adding a partial state walks every surface reading the whole record's status in the mixed state (user found Results showing all parts "Accepted by technician" and the report only "Awaiting validation" after per-part validation shipped).
- resolve-issue §5: runner-image Playwright install failure is fixed by a separate workflow PR merged to develop first, since E2E is a workflow_run reading develop's file (#4764).
- memory: ubuntu 26.04 note resolved (pin, workflow_run rule); MCP save-hang note generalized to the main page (30-min hang on the Aliquot save; waitForRequest + psql worked for every later save).
- Kept: independent review rounds 2 and 3 each found a real bug (aliquot bypass, aliquot quantity saved as 0); the walk found a stale sibling status in the fix itself before push.

## 2026-10-20 retro (18731779 skill-update session, 3b339755 requeued)
- Nothing new in the skills: 18731779's two corrections are already applied (skills live in `mozzy11/claude-dev-skills`, never in a product repo: session-retro §0 and memory `feedback-skills-repo-commit-every-change`; "just update the skills" means text edits only, no new tooling: memory `feedback-prepare-for-next-release-skill`). 3b339755 ended with "put down the dev containers" and "Thanks" after its own retro.
- Permission log: 31 prompts from 18731779 editing the release skill under `openelis-docker/.claude` (resolved by the move), 2 from 033ce28e editing `rt.sh` through the `~/.claude/skills` symlink (rule already in prepare-for-next-release "Where things live", added by 4563287). Log cleared.

## 2026-10-20 retro of 8a67dc7d (resolve-by-criteria OGC-1514 + OGC-431, both merged)

- resolve-by-criteria §3f: watch the merge sha's push-triggered E2E / Tests and Publish images runs right after the merge, triage reds at once (fix + rerun failed jobs), CI fixes go into the in-flight PR, and ignore pull_request runs that share the sha. Evidence: user asked "can you see the ci failed on merge of 1514" an hour after the merge, then "push the fix if any as part of the current PR".
- resolve-by-criteria §0 parked commits: fold review fixes with fixup + autosquash, never copy-aside + reset --hard. Evidence: zsh did not split `$FILES`, the copy failed and a reset dropped five edited files (recovered from the isolated copy and the reflog).
- resolve-issue pre-push: grep a removed export across frontend/src and run the whole vitest suite before the first push; pass refs to spotless-docker apply. Evidence: Static failed on sortableHeaders.test.js importing the removed OrderPossibleTestsHeaders; the pre-push gate blocked an unformatted committed fixture.
- resolve-issue: spec waits registered before the triggering action, role-based locators. Evidence: the OGC-431 tile test passed locally and failed in CI (strict-mode match on a column header, listener after navigation).
- Kept: the independent review found a real bug on both PRs (duplicate revive on Modify Order; provider search truncating at 21 rows), both fixed in the PR.
- Memory: zsh-no-word-split-reset-trap, watch-merge-ci-fix-in-current-pr, testing-deploy-analyzer-smoke-red, provider search marked fixed, CI triage memory extended (Microsoft apt 403, Cypress service-worker crash). Queue: dropped 5e073d11 (headless #4771 review, already retro'd in 8dc9495).

## 2026-10-27 (cc50c492)
- resolve-issue: ensureSystemRole for every role a test grants, including saveUserLabUnitRoles/getRoleByName grants; write it in up front when the local full suite is skipped for disk. Evidence: #4844 CI red on role_fk (role -1) for an unguarded Results grant after the targeted run was green.

## 2026-10-29 retro of 0c93cc54 (review-pr #4859 + #4864, fixes pushed, both merged)
- review-pr §3: iso-suite `<repo>` is the main checkout with the PR fetched as a ref, never the fork clone used for pushing. Evidence: #4864's full suite showed 1 failure + 150 errors in 12 analyzer/harness classes from empty submodules; the same classes were 162/162 green from the main checkout (memory written in-session).
- review-pr: relaying an author's comment starts with what they said and what the reply says. Evidence: user asked "can you explain what his concern was and what your reply is about" after a terse relay on #4859.
- Kept: the review found and fixed a real gap on #4859 (decalcification flag cleared on move-out); the author thanked it.
- settings: allow mcp__claude_ai_Claude_Docs__* (three Docs read permission requests from session 99cea15a). Queue: dropped 4193a377 (retro done in-session). Permission log cleared.

## 2026-10-29 retro of 6e728500 (review-pr #4880, self-review, Request changes)
- review-pr §3: config variants run through claude-work/bin/dev-stack-webapp-override.py. Evidence: the no-store walk needed the webapp recreated with an empty ORG_OPENELISGLOBAL_FHIRSTORE_URI; plain docker compose on the harness files failed on LETSENCRYPT_DOMAIN, the shim reused dev-stack's environment.
- Kept: reading every caller of the changed return value found the Required item (EQA Distribute scores now reports success with no store), and re-reading headRefOid before posting caught a docs commit pushed mid-review.
- Memory project_dev_stack_webapp_config_variant. Queue and permission log empty.

## 2026-11-16 (session 04fd3047)
- resolve-issue §7 + resolve-by-criteria §3e: resolve every acted-on review thread before merging; `--admin` skips the conversation-resolution rule. Evidence: #5098 merged with three fixed threads open; user asked why the PR was "still unresolved".

## 2026-11-17 retro after OGC-1637 (session 5e8586eb, PR #5103)

- resolve-issue §3b: a module-system change is walked with a real module on both stacks through the manifest's whole inventory (menu, routes, slots, filters, create/edit/transitions/cancel/delete, second locale, role gating, JAR upgrade), seeding the deployment's data through the UI. Evidence: the user asked twice ("ensure all is well tested on the module itself", "carefully test everything live with the module") after a walk that stopped at create/start/complete and a list page.
- resolve-issue §6: a batch of tickets handed over with one go-ahead authorizes merging every PR in it once green and reviewed. Evidence: #5101 sat ready for two hours; "i told you to merge all Prs from the child items".
- claude-work/bin/wait-runs.py: takes run ids only and calls `gh api` itself. Evidence: launched with the gh binary as its first argument, every poll of the #5101 merge-commit runs was an error for an hour.
- Memory: Playwright MCP facts (Carbon "danger" button names, modal close X is cds--btn--primary, 304 revalidations read as 200 in page.on("response"), read request bodies before ctx.close, session loss after a webapp restart, no digits in login names); the dev-stack proxy "connection reset" after a light rebuild and the readiness probe; AccessionValidationSequentialSignOffTest order dependency; the module follow-up campaign status and the module checkout path.
- Queue: session 8554aa2c (the #5103 reviewer's own skills-repo retro, 757 lines, no corrections) dropped. Permission log empty.

## 2026-11-17 retro after OGC-1640 (session 5e8586eb, PRs #5104, #5105, openelis-module-specimen-followup #1)

- resolve-issue §3b: a module frontend change is installed with the plugin's own npm (`<module>/target/node/npm ci`) before the stack build. Evidence: the host install passed on a user-level `legacy-peer-deps`, Maven's `npm ci` failed on react-intl's TypeScript peer range and the light `up --build` died.
- resolve-issue §3: after moving a constant into a package, re-read assertions that compared the two copies. Evidence: the #5105 reviewer found `expect(sharedSingletons).toEqual(SHARED_SINGLETONS)` comparing an object with itself.
- Memory: module SDK build traps (TS `types` deep path, `resolve.dedupe` for the doubles, vitest missing-import guard reads the source, `gh run list --commit` empty, local `scripts/tests` env failures, lockfile npm 11); the module follow-up campaign status and the unhosted schema `$id`.
- Queue: sessions 75813b03 and 43e00cc5 (the #5105 and module PR reviewers, no corrections) dropped. Permission log empty. No user corrections in this run.

## 2026-11-17 retro after the #5108 self-review (session 3a3f72f5)

- review-pr §3 "Module pages from the JAR": Tomcat's dev-stack context is `/api/OpenELIS-Global`; any Playwright route disables the HTTP cache, so cache/warm-load checks drop the route and remove the proxy's 307 location instead (backed up, restored), with an enlarged resource timing buffer; a JAR swap goes in the host's `volume/modules` (read-only in the container). Evidence: the routed warm load showed full transfers (false negative), `/OpenELIS-Global/...` 404s cost four probes, `docker cp` refused the read-only mount.
- Memory: zsh `${3:+-H "$3"}` passes one word, dropping optional curl headers. Evidence: a 304 probe and a no-session probe both read 200 until rerun with plain curl.
- Queue empty, permission log empty, no user corrections.

## 2026-11-17 retro after OGC-1638 (#5108), session 5e8586eb

- claude-work/ci-watch.py: with --fail-fast, a failed check whose workflow run still has a pending check counts as pending (a `gh run rerun --failed` leaves the gate job's old failure in place until the shards finish). Evidence: two watchers exited on the stale "03 Checkpoint - E2E" while the rerun of shard 3/4 was in progress; the session fell back to `gh run watch`.
- Memory: Tomcat's authenticator adds `Cache-Control: private` to every response (spec assertion on the whole header failed against the deployment; `public` dropped on review); zsh unmatched-glob abort; direct Tomcat prefix on the dev stack; ci-watch.py lives at the claude-work root, iso-suite.sh under claude-work/bin (a wrong path in the notes cost one watcher launch).
- Queue: session 3a3f72f5 (the #5108 reviewer) had its own retro entry; line dropped. Permission log empty. No user corrections in this run.

## 2026-11-17 session 45c4131d (review-pr #5109)
- review-pr: `setTimeout` is undefined inside `browser_run_code_unsafe` too; delay routes with `page.waitForTimeout` (the handler threw and its route outlived the call).
- review-pr: the ogc-1637 warm-reload spec reads 0 module entries on a Vite dev stack without `--module` (timing buffer); attribute by rerunning with develop's sources.
- review-pr: quote grep `--include` globs (zsh "no matches found"; third session with this trap, already in memory).

## 2026-11-17 retro after OGC-1639 (#5109), session 5e8586eb

- resolve-issue §3b step 4: dev-stack spec runs go through `scripts/dev-stack playwright` with `DB_CONTAINER=<project>-db.openelis.org-1` (two runs failed in the participant setup before the override was found); a case that skips on the default stack is run once in the configuration where it runs before the push; resource-timing specs raise the 250-entry buffer first. Evidence: the review of #5109 found the 1637 warm-reload case failing on a Vite stack with the JAR serving the pages, which no run of mine had covered.
- Memory: the timing-buffer fact in the Playwright facts; OGC-1639 progress in the follow-up tickets memory.
- Queue: session 45c4131d (the #5109 reviewer) had its own entry; line dropped. Permission log empty. No user corrections in this run.

## 2026-11-17 (session 74756190, review-pr #5110)
- review-pr §3: run a parser of generated output against a real artifact with the target removed; the #5110 fixture shape hid that the contract check inspected a loadRemote helper instead of the page chunk (the review's only finding).
- review-pr §0: key waiters on the process id, not a task output file; a waiter fired early on unrelated output during a long `dev-stack up` pull.

## 2026-11-17 retro after OGC-1641 (#5110 + module PR #2), session 5e8586eb

- resolve-issue §3 inversion: a check that reads a build artifact is inverted against the real artifact, not only its fixture (the expose check passed its fixture while a real entry's first import was a loader helper; the #5110 review caught a deleted page chunk going unnoticed).
- Memory: a replaced module JAR needs a webapp restart (half-new serving otherwise); the module dev server needs `--force` after a config change; `kill $(lsof -ti:PORT)` with two pids needs xargs; the federation plugin registers nothing under Vitest; sharing `react/jsx-runtime` drops the module's JSX runtime chunk.
- No user corrections in this run; permission log empty.

## 2026-11-17 retro after OGC-1642 (#5114 + module PR #3), session 5e8586eb

- Memory only this round: the dev frontend image bakes `module-federation.config.js` (`up --build` needed; `--build` and `--skip-build` exclude each other); `provideExternalRuntime` is a runtime plugin that applies in dev and build alike, so a missing `_FEDERATION_RUNTIME_CORE` means the config is not in the running shell; the oed proxy fails to bind 443 until the dev proxy has really released it; dev-stack spec runs and the resource-timing buffer are already in the skill. Evidence: one wasted walk and two stack restarts before `docker exec grep` showed the config was absent from the container.
- No user corrections in this run; permission log empty.

## 2026-11-17 retro after OGC-1644 (#5116), session 5e8586eb

- Nothing to change: the run followed the skill (draft patch inverted, nginx -t, installer template checked, production image built from the branch and walked on openelis-docker, warm reload measured by transfer size); review approved with no findings. A dev stack whose backend and database carry `restart: always` can come back after `compose stop`; stopped again before the review.
- No user corrections; permission log empty.
