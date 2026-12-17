---
name: validate-issues
description: Triage the open GitHub issues of DIGI-UW/OpenELIS-Global-2 that are on no project yet, core team issues first. Checks each against upstream/develop (a bug must still be there, an improvement must still be needed), closes the fixed, obsolete, duplicate and invalid ones with an evidence comment, adds every validated bug or improvement (tests, CI and docs included) to the OpenELIS issues project (DIGI-UW org project 6) with status Todo, labels the simple ones "good first issue", comments on a valid issue only when needed, and leaves every new-feature issue, whoever opened it, open but off the project. Resumable through a ledger. Trigger: "validate issues", "triage issues", "validate the new issues".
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

## 0. Setup

- Config: `config.json` next to this file (repo, project 6, status name,
  label, core team, batch size, state home, checkout).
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
- `git -C <checkout> fetch -q upstream develop` and note the head sha. The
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
`references/brief.md`, the batch file, the run folder, the develop head sha,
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
- UNSURE: settle it live on the dev stack when a short check can (memory hub
  `hub_walks`; one browser call per block), then change the verdict.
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
  no open PR), and its valid_comment posted if any.
- VALID `feature`, anyone's: left open, off the project, no label, no
  comment. An epic is classified by what it delivers (features or
  improvements); an unclassified `epic` or a low-confidence VALID is held.
- UNSURE: nothing.
- Re-running apply on a run is safe: what was applied is skipped, and an
  issue this skill put on the project that no longer qualifies is taken off
  (an issue someone else put there is never touched).
Apply a batch as soon as it is reviewed; do not wait for the whole run.

## 5. Report

First run `scripts/todo_audit.py`: every Todo item must be an open, validated
bug or improvement; it must print 0 flagged before you report.

Lead with any blocked step. Then, in a few lines: issues checked (core,
contributor), closed by reason with numbers, added to the project, labelled
good first issue, features left off the project (numbers), held ones, UNSURE
left open with the live check that would settle each. Then run the
`session-retro` skill.
