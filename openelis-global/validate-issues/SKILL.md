---
name: validate-issues
description: Triage the open GitHub issues of DIGI-UW/OpenELIS-Global-2 that are on no project yet, core team issues first. Checks each against upstream/develop (a bug must still be there, an improvement must still be needed), closes the fixed, obsolete, duplicate and invalid ones with an evidence comment, adds every validated bug or improvement (tests, CI and docs included) to the OpenELIS issues project (DIGI-UW org project 6) with status Todo, labels the simple ones "good first issue", comments on a valid issue only when needed, and leaves every new-feature issue, whoever opened it, open but off the project. Then keeps assignments honest on the project's Todo and In Progress issues: unassigns anyone with no activity on the issue for three months (with a comment inviting others, In Progress moved back to Todo) and assigns whoever asked in a comment to work on an issue. Resumable through a ledger. Trigger: "validate issues", "triage issues", "validate the new issues".
---

# Validate issues

Run **autonomously**: never ask the user anything. Every posted sentence rests
on a check already run (memory `feedback-review-claims-need-evidence`). Posts
are in mozzy11's voice, short, no AI attribution, no em dashes.

The user's rules (2026-12-17):
- "go through the new issues, for now all issues without a project ...
  validate them, add a comment where necessary and if valid, mark them TO DO."
- "ensure the bugs are valid or the improvements are relevant" and "close
  those that are invalid".
- "a non core member should not create an issue that introduces a new
  feature. dont close that issue, just dont assign it to the OpenELIS issues
  dashboard."
- "if the issue is simple, assign it the label good first issue."
- "ensure the issues marked as TO DO are valid, ie valid bugs, valid
  improvements, no new feature": a feature never goes on the project, a core
  team member's included; tests, CI chores and docs count as improvements.
- "prioritize those from core team members."
- "this works for both TO DO and IN PROGRESS. if theres no activity for three
  months un assign and move it to TO DO [with] a comment please feel free to
  assign this to yourself. if someone requests on the issue to be assigned
  the issue, assign it to him or her." Every run does both (step 4b).

## 0. Setup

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

- Config: `config.json` next to this file (repo, project 6, status name,
  label, core team, batch size, state home).
- State: `claude-work/validate-issues/` holds `ledger.json` (one entry per
  decided issue: verdict, kind, action, time, run) and one folder per run.
- The project step needs the `project` scope on the gh token. Check with
  `gh auth status`. Without it, get it yourself (user, 2026-12-17: "please
  why dont you run the commands yourself"): run `gh auth refresh -h
  github.com -s project` in the background, read the one-time code from its
  output, `open https://github.com/login/device`, and give the user only the
  code. Keep validating meanwhile; apply.py records adds as
  `project-pending`, and `apply.py --project-pending` adds them once the
  refresh exits.
- `git -C <app> fetch -q upstream develop` and note the head sha. The
  checkout's working tree may hold the user's work: read develop only through
  `git show/grep/log upstream/develop`, never stash or switch.

## 1. Worklist

`python3 scripts/worklist.py` fetches every open issue, keeps the ones on no
project, and drops the ones the ledger decided whose thread has no activity
since. It marks `core_author` (config `core_team` plus every DIGI-UW org
member) and lists `core_signals` (core assignment, approval label, core
comments), then writes core batches `K1..` before contributor batches `C1..`
into the run folder. `--all` ignores the ledger.

## 2. Validate

One subagent per batch, **at most two at a time** (memory
`max-two-parallel-agents`), core batches first. Prompt: the brief
`references/brief.md`, the `<app>` path, the batch file, the run folder, the develop head sha,
"read only, never post". Each writes `verdicts-<batch>.json`: verdict
(VALID, FIXED, DUPLICATE, OBSOLETE, INVALID, UNSURE), confidence, evidence,
kind (bug, improvement, feature, chore, test, docs), simple, close_comment,
valid_comment.

## 3. Review every verdict before applying

The agents propose; you decide. For each batch, print every non-VALID verdict
with its evidence and comment, then:
- FIXED or OBSOLETE: re-run one decisive check yourself (the file is gone on
  develop, the fixing PR is merged and does what the issue asks).
- Medium or low confidence: read the whole thread (`gh issue view --comments`)
  and check the close comment against the issue's own words. A partial fix is
  VALID with what remains, never FIXED.
- A core team issue closes only on strong evidence; an epic only when every
  deliverable landed, and a deliberate design change is named in the comment.
- Read every `valid_comment` and every kind: an improvement to something that
  exists is not a feature, and a feature is never relabelled an improvement
  to get it on the board. Classify core team issues with the same care.
  (2026-12-17: kinds guessed from titles put 15 core features on Todo; the
  user asked for "no new feature" and they were taken off.)
- UNSURE: settle it live on the light dev stack (`scripts/dev-stack up --setup
  light`; full only for a FHIR, Bridge or analyzer issue) when a short check
  can (memory hub `hub_walks`; one browser call per block), then change the verdict.
  Otherwise it stays open, off the project, and goes in the report.
Write your changes back into the verdict file; issues still in doubt go in
`--hold`.

## 4. Apply

`python3 scripts/apply.py <run-dir> --dry-run --only <batch>` prints the plan;
then the same without `--dry-run`. Per issue:
- FIXED: closed as completed; OBSOLETE, INVALID: not planned; DUPLICATE:
  duplicate. Each with its close comment.
- VALID bug, improvement, chore, test or docs, high or medium confidence:
  added to project 6 with status **Todo** (an existing status is kept),
  labelled `good first issue` when simple and nobody is on it (no assignee,
  no open PR, no request to take it in the body or comments), and its
  valid_comment posted if any (2026-12-25: 8 of 9 labels went on issues
  their authors had already claimed and came off after §4b assigned them;
  apply.py now checks the claim with assignments.py's patterns).
- VALID `feature`, anyone's: left open, off the project, no label, no
  comment. An epic is classified by what it delivers (features or
  improvements); an unclassified `epic` or a low-confidence VALID is held.
- UNSURE: nothing.
- Re-running apply on a run is safe: what was applied is skipped, and an
  issue this skill put on the project that no longer qualifies is taken off
  (an issue someone else put there is never touched).
Apply a batch as soon as it is reviewed; do not wait for the whole run.

## 4b. Assignments on Todo and In Progress

After the triage (or alone, when no issue is new), on every open issue of the
repository on the project with status Todo or In Progress:

`python3 scripts/assignments.py scan <run-dir>` writes `assignments.json` and
prints each issue with its stale and active assignees, open PRs, and requests
with the replies that followed them.
- Stale: an assignee with no activity on the issue for `assignment.stale_days`
  (90). Activity is being assigned, their comments and events, and their PRs
  or commits that reference the issue (opened, last commit, merged). It
  applies to everyone, core team included. An assignee whose assignment event
  is missing is UNKNOWN and is never unassigned.
- Request: the issue body or a comment asking to take the issue. It is
  eligible when it is younger than 90 days (an older one is as stale as an
  assignment) and its author was not unassigned since. The earliest eligible
  requester is proposed when no active assignee stays.

Review every proposed assignment against its text and the replies (2026-12-17
run):
- A question about scope, or interest on a condition ("if no one else picks
  it up"), is not a request yet.
- A request for one part of a multi-part or tracking issue (one folder, one
  endpoint, one batch) is declined with that reason: a "Part of #N" PR needs
  no assignment, and assigning the whole issue would block the rest
  (2026-12-25: #3885, #3950, #3966).
- A requester who closed their own PR for the issue has withdrawn.
- The issue author, or a requester who already agreed, keeps it when they
  claimed it in the thread.
- An open PR for the issue by someone else (the scan prints CHECK) gets its
  author the issue, because the work is already under review. GitHub only
  assigns commenters and collaborators: when it refuses the PR author, leave
  the issue unassigned and let the PR close it.
- Before assigning, re-check each issue's decisive evidence from its ledger
  verdict (the file:line or behaviour) on today's upstream/develop with one
  batch of `git grep`. One that no longer holds is closed per §4 instead of
  assigned. The report names the develop sha the assigned issues were
  re-checked on (2026-12-20: the user asked "did you validte the issues that
  the bugs exist or the imrpovement is necesary ??" after 14 assignments
  made on 2026-12-17 verdicts; the re-check took two calls and all 14 held).
Set `"assign"` (a login or null) in `assignments.json`, `"keep": true` only
to keep a stale assignee (it cancels that issue's unassignment), and
`"decision"` for a declined request; then run `scripts/assignments.py apply <run-dir> --dry-run` and the same
without `--dry-run`. apply re-reads the assignees and skips an issue that
changed since the scan. When it unassigns someone, it posts one comment that
names the new assignee, or invites anyone to take the issue ("please feel
free to assign it to yourself, or comment here and we will assign it to
you"). It moves an In Progress issue left with no active assignee to Todo. A
plain assignment gets no comment. Every action goes in
`claude-work/validate-issues/assignments-log.jsonl`. Put the reason for a
declined request in `"decision"`: apply records it in
`assignments-declined.json`, and later scans show it as declined instead of
proposing it again.

## 5. Report

First run `scripts/todo_audit.py`: every Todo item must be an open, validated
bug or improvement; it must print 0 flagged before you report.

Lead with any blocked step. Then, in a few lines: issues checked (core,
contributor), closed by reason with numbers, added to the project, labelled
good first issue, features left off the project (numbers), held ones, UNSURE
left open with the live check that would settle each. Then the assignments:
unassigned (numbers and who), assigned on request (numbers and who),
refused assignments, and requests left alone with the reason (too old, a
question, withdrawn). Then run the
`session-retro` skill.
