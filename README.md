# claude-dev-skills

Claude Code skills used for OpenELIS Global development, organised by the
project they work on.

| Project | Skill | What it does | Trigger |
|---|---|---|---|
| [OpenELIS-Global-2](https://github.com/DIGI-UW/OpenELIS-Global-2) | [resolve-issue](openelis-global/resolve-issue/SKILL.md) | Jira issue end to end: implement with tests, live UI and API test on the dev stack, draft PR, CI, independent review | `resolve issue <key or link>` |
| OpenELIS-Global-2 | [review-pr](openelis-global/review-pr/SKILL.md) | Maintainer-style PR review, deployed and tested through the UI and the API | `review PR <link>` |
| OpenELIS-Global-2 | [review-all-prs](openelis-global/review-all-prs/SKILL.md) | Sweeps every open PR: leaves the core team's PRs alone, merges clean low-risk maintenance on the first run (past branch-protection rules if needed) and previously approved regular PRs, approves major PRs for a manual merge, closes verified obsolete ones, reports A to H | `review all PRs` |
| OpenELIS-Global-2 | [resolve-by-criteria](openelis-global/resolve-by-criteria/SKILL.md) | Batch Jira resolution from a filter, one issue at a time, merged after review | `resolve by criteria <criteria>` |
| OpenELIS-Global-2 | [reply-openelis-talk](openelis-global/reply-openelis-talk/SKILL.md) | Reads an OpenELIS Talk thread, checks its technical claims against the code, and drafts a short, high-level reply in Discourse markdown, ready to copy and paste | `reply to openelis talk <thread link>` |
| [openelis-docker](https://github.com/DIGI-UW/openelis-docker) | [prepare-for-next-release](openelis-docker/prepare-for-next-release/SKILL.md) | Release readiness: last release upgraded to develop on the same database, Liquibase and metadata migration evidence, Playwright MCP regression, fixes, detailed report | `prepare for next release` |
| all | [session-retro](shared/session-retro/SKILL.md) | Audits finished sessions and improves the skills and memory | `retro` |
| all | [dev-updates](shared/dev-updates/SKILL.md) | Last week's work from GitHub, Jira and Confluence as a short Slack update, links wrapped in text, ready to paste | `dev updates` |

`CHANGELOG.md` records every change the retro or a skill update made.

## Layout

```
openelis-global/   skills for the OpenELIS-Global-2 application repository
openelis-docker/   skills for the openelis-docker deployment repository
shared/            skills used across projects
```

Skills are kept here, not inside the product repositories.

## Install

```bash
git clone https://github.com/mozzy11/claude-dev-skills.git
cd claude-dev-skills
./install.sh
```

`install.sh` links every `<project>/<skill>` folder into `~/.claude/skills/<skill>`,
so Claude Code finds the skills from any directory and edits made here take
effect at once. It replaces existing links and leaves real folders alone.

### Your folders

No skill carries a fixed path. `shared/paths.py` finds your OpenELIS-Global-2
and openelis-docker clones by their git remote, wherever they are in your home
folder, and `install.sh` prints what it found. Nothing is asked: with several
clones it takes the one on the default branch with the newest commit. To use
another one:

```bash
python3 shared/paths.py save app=~/code/OpenELIS-Global-2 docker=~/code/openelis-docker
```

The choice goes in `paths.local.json`, which git ignores. `OE_APP_REPO`,
`OE_DOCKER_REPO` and `OE_WORK_DIR` override it. Run state and logs go in a
`claude-work` folder beside your OpenELIS-Global-2 clone (`work=` changes it).

### Before you use them as someone else

- The skills write as the GitHub user `mozzy11`. Change that name in the skill
  files and in `self_login` of `review-all-prs/config.json`, and
  `screenshots.host_repo` there to a public repository of yours.
- Some steps name helper scripts under `claude-work/bin` that are not in this
  repository yet. Claude does those steps with plain commands instead.
- `resolve-by-criteria` and `review-all-prs` merge pull requests on their own.
  Read them first.
