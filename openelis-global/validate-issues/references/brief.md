# Issue validation brief (DIGI-UW/OpenELIS-Global-2)

You validate a batch of open GitHub issues against the current code. You
decide, for each issue, whether it is still valid. You never post, comment,
close, label or edit anything on GitHub, and you never change any file in the
product checkout. Read only.

## Where things are

- Product checkout (read only, has a local WIP commit, so never read its
  working tree as "develop"):
  `R=/Users/mosesmutesasira/Desktop/DEV/Projects/OpenELIS/develop/OpenELIS-Global-2`
- The code to judge against is `upstream/develop` (fetched by the run; its
  head sha is in your prompt). Read it only through git:
  - `git -C $R grep -n -F '<text>' upstream/develop -- '<pathspec>'`
    (use `-P` for regex with `\b`; quote pathspecs, the shell is zsh)
  - `git -C $R show upstream/develop:<path>`
  - `git -C $R log --oneline upstream/develop -- <path>` and
    `git -C $R log --oneline -S'<text>' upstream/develop`
- GitHub reads through `gh` are fine: `gh pr view <n> -R DIGI-UW/OpenELIS-Global-2 --json title,state,mergedAt,files,body`,
  `gh issue view`, `gh search issues --repo DIGI-UW/OpenELIS-Global-2 "<words>" --state all`.
  No `jq` on this machine: use `--json ... --jq '...'` or python3.
- Your batch file holds each issue's body (first 4000 chars), last comments
  and cross-referenced PRs/issues (`merged: true` means that PR landed).
  For the full thread: `gh issue view <n> -R DIGI-UW/OpenELIS-Global-2 --comments`.

## Verdicts

Close an issue only on positive evidence you checked yourself. When in doubt,
the issue stays open.

- `VALID`: the defect or request still applies to upstream/develop. Evidence:
  the file:line where the defect still is, or the absence of the feature.
- `FIXED`: already resolved on develop. Evidence: the merged PR or commit AND
  the code at file:line that shows the fix. A merged PR that only mentions
  the issue is not enough: confirm it does what the issue asks. For an epic or
  tracking issue, FIXED only when every deliverable it lists has landed.
- `DUPLICATE`: another issue (open or closed) covers the same thing. Name it.
  Keep the older or better-specified one open; the duplicate is closed.
- `OBSOLETE`: the page, component, class or flow it is about no longer exists
  or was replaced so the report no longer applies (evidence: the commit or PR
  that removed or replaced it, and where the new code lives).
- `INVALID`: not a real problem (works as designed and the code shows why,
  the claimed behaviour is impossible in the code, spam, empty, or a question
  with no actionable request that the code answers).
- `UNSURE`: code reading cannot settle it (pure layout/responsiveness claims,
  data-dependent behaviour). Say exactly what live check would settle it. An
  UNSURE issue stays open.

Notes on specific kinds:
- Responsiveness/mobile layout reports: check whether the component and the
  CSS named still exist and whether a later change touched that layout. If the
  page was rewritten (for example the Vite/React 18/Carbon v11 migration) and
  the specific markup or style the report blames is gone, that is OBSOLETE with
  the commit. Otherwise UNSURE.
- An issue with an open PR: judge the issue on develop (the fix is not merged).
  Note the open PR number.
- Test-infrastructure issues (a failing/flaky test, a test class): check the
  test class on develop; if it was rewritten or removed, or the failing
  assertion is gone, it is FIXED or OBSOLETE with the commit.
- GSoC weekly/planning issues: check whether the deliverables landed (PRs by
  the assignee, files in the repo). All landed: FIXED. Partly: VALID with what
  remains.
- A security claim: check the exact code path; do not repeat exploit details
  in your comment text.

## Output

Write `verdicts-<BATCH>.json` in the run folder named in your prompt,
a JSON array with one object per issue, in the batch order:

```
{"number": 1234,
 "verdict": "VALID|FIXED|DUPLICATE|OBSOLETE|INVALID|UNSURE",
 "confidence": "high|medium|low",
 "evidence": "file:line / PR / commit facts you checked, 1-3 sentences",
 "duplicate_of": 1200,            // only for DUPLICATE
 "remaining": "what is still to do", // VALID partial / epic, optional
 "close_comment": "...",          // only for FIXED, DUPLICATE, OBSOLETE, INVALID
 "kind": "bug|improvement|feature|chore|test|docs|epic",
 "simple": true,                  // VALID/UNSURE only: good first issue candidate
 "valid_comment": "...",          // VALID only, optional, see below
 "core_approved": false           // contributor feature only, see below
}
```

kind: `bug` = something that exists behaves wrongly; `improvement` = makes an
existing function better (UX, performance, validation, refactor of existing
code, i18n of an existing screen); `feature` = adds a capability, page,
endpoint, integration or workflow that does not exist yet; `chore` = CI,
build, tooling, dependencies; `test` = tests only; `docs`; `epic` = a parent
or tracking issue.

simple: true only when a newcomer could fix it in one small PR without
domain knowledge: one or two files, the fix is clear from the issue, no schema
change, no cross-module design. Never true for an epic, a feature, a security
issue, or anything needing a product decision.

valid_comment: only when a VALID issue needs a note for its reader: part of it
is already done (say what landed and what remains), its scope changed (a page
was replaced, a file moved), or it overlaps another issue. 1-3 sentences, same
rules as close_comment. Leave it out otherwise.

close_comment rules: 1-3 short sentences a maintainer would post, plain and
friendly, written as the maintainer (no mention of AI, no signature). Each
sentence must rest on evidence you checked. Name the PR or commit and, for
FIXED, what now happens. End with "Please reopen if you still see this on a
current develop build." for FIXED/OBSOLETE. Never use em dashes (use commas,
colons or periods). No markdown headers.

When done, reply with only: the counts per verdict and the numbers of the
issues you propose to close. Keep the reply under 15 lines; the details are in
the file.

core_approved: only for a VALID `feature` whose author is not core
(`core_author: false`). True when a core team member approved it: assigned it
to someone, applied an approval label, or commented to go ahead
(`core_signals` lists these, with comment links; read a comment before
counting it: "please use the template" is not approval). A contributor's
feature without core approval stays open but off the project; that is the
user's rule, so do not soften it by calling a feature an improvement. A
feature adds a capability (screen, page, field, button, report, workflow,
setting, endpoint); an improvement makes something that exists work better.
