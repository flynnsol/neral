<p align="center">
  <img src="assets/banner.png" alt="Neral" width="100%">
</p>

# Neral

A Claude Code plugin of `engineer`, `reviewer`, `verifier` and `tester` subagents, plus an evidence-first review pipeline, `architect` and `product-manager` agents that challenge a draft plan before work starts, `sales` and `marketing` agents that plan a campaign for a product, a `designer` agent that sets a design standard and designs logos, animations and banners, and a `neral:ship` skill that ships a ticket as a pull request tagged for review.

![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3-blue.svg)

See the [CHANGELOG](CHANGELOG.md) for the current version and release notes.

## Description

One agent that writes code, reviews it and approves it marks its own homework. Neral splits the work into small roles: one agent implements, others review the diff through a single lens each, and a finding only reaches the report if it survives an attempt to refute it with evidence. It works on its own and honours ticket conventions (`role`, `touches`, Acceptance) so tools such as Engram can dispatch work to it.

## Install

In Claude Code 2.1.275 or later, install in one step:

```text
/plugin install neral --marketplace flynnsol/neral
```

On older versions, add the marketplace first, then install the plugin:

```text
/plugin marketplace add flynnsol/neral
/plugin install neral@neral
```

## Set up a repo

Installing the plugin alone changes nothing in a repo: no config and no git hook. Run this once in each repo you want Neral to review:

```text
/neral:config init
```

It asks for a profile, a test command, paths to ignore and a PR reviewer, then writes `.neral/config.yml`. It installs no git hook.

First run:

1. Install the plugin.
2. Run `/neral:config init` in your repo.
3. Ask Claude to review a diff or ticket (`neral:review`).
4. Ship a finished ticket as a PR (`neral:ship`). See [Review on pull requests](#review-on-pull-requests).

## Agents

| Agent | Model | Tools | What it does |
| ----- | ----- | ----- | ------------ |
| `engineer` | opus | Read, Grep, Glob, Edit, Write, Bash | Implements one ticket test-first inside its allowed paths, in one commit. |
| `reviewer` | sonnet | Read-only (Read, Grep, Glob, Bash) | Reviews a diff through one lens and returns findings as JSON. Never edits files. |
| `verifier` | sonnet | Read-only (Read, Grep, Glob, Bash) | Tries to refute one finding from the code; returns `CONFIRMED`, `REFUTED` or `INCONCLUSIVE`. |
| `tester` | sonnet | Read, Grep, Glob, Edit, Write, Bash | Writes failing repro tests or tests for a diff. Touches test files only. |
| `architect` | opus | Read-only (Read, Grep, Glob, Bash) | Challenges a draft plan on its model, database and view architecture, grounded in the repo. Never edits files. |
| `product-manager` | opus | Read-only (Read, Grep, Glob, Bash) | Pushes back on unrealistic requirements and timelines, and checks the plan suits sub-agent engineers. Never edits files. |
| `sales` | opus | Read-only (Read, Grep, Glob, WebSearch, WebFetch) | Researches who is likely to buy a product; returns an audience brief with segments, pitches, objections and which segments to target first. Never contacts anyone. |
| `marketing` | opus | Read-only (Read, Grep, Glob, WebSearch, WebFetch) | Turns an audience brief into a campaign draft (an epic with small tickets) and ready-to-use copy. Never publishes or sends anything. |
| `designer` | opus | Read-only (Read, Grep, Glob, WebFetch) | Asks questions to set a project design standard, then designs SVG logos, CSS animations and BannerBay recipes against it. Never edits files or publishes anything. |

The `engineer` follows *Lean code* rules: it takes the first option that fully works (skip unasked features, reuse repo helpers, the standard library, installed dependencies, then minimal new code) and adds no speculative abstraction, but never cuts validation, error handling, security or accessibility.

## How the review works

Ask Claude to review a diff, a branch, a PR or a finished ticket, and the `neral:review` skill runs in the main session:

| Step | What happens |
| ---- | ------------ |
| 1. Context pack | Gathers the diff, callers of changed symbols, related tests, project rules and `.neral/` config and learnings. |
| 2. Gate | Runs tests, linters and type checks first; their output goes to reviewers as hints, not findings. |
| 3. Lens passes | One `reviewer` per lens in parallel: `correctness`, `security`, `data-integrity`, `tests`, `performance`, `maintainability`. Small and docs-only diffs run fewer lenses. |
| 4. Verify | A `verifier` (and a `tester` where a failing test is needed) tries to refute each finding. Refuted findings are dropped. |
| 5. Report | Ranked findings P0 to P3, a merge-risk score from 0 to 5 (5 = safest), checks run (Acceptance, touches, size) and a verdict: `PASS`, `PASS WITH NOTES` or `CHANGES NEEDED`. |
| 6. Fix loop | Confirmed findings go to `engineer` agents as fix briefs, then the new diff is re-checked, up to `fix_loop.max_rounds` (default 3). After each engineer branch merges cleanly, its worktree is removed and its branch deleted with `git branch -d`. |

After a review, Neral may propose durable rules from confirmed findings or your feedback. Proposals wait in `.neral/proposed.md` until you approve them.

Severity levels:

| Level | Meaning |
| ----- | ------- |
| P0 | Critical: security exploit, data loss, severe crash |
| P1 | Defect: wrong data, race, broken contract |
| P2 | Quality: missing tests, dead code, naming |
| P3 | Nit |

**Staged mode** reviews `git diff --cached` before a commit. It uses the top-level `profile` and `lenses`, skips the fix loop and writes nothing; it only reports.

**PR mode** (`neral:review pr <n>`) reviews a pull request and posts the findings on it. See [Review on pull requests](#review-on-pull-requests).

The finding and report format is in [docs/finding-schema.md](docs/finding-schema.md).

## Challenging a plan

Ask Claude to challenge a draft plan, epic or feature before it is accepted, and the `neral:challenge` skill runs in the main session:

| Step | What happens |
| ---- | ------------ |
| 1. Brief | Passes the plan as text, with the repo path and optional project rules. |
| 2. Agents | Runs `architect` and `product-manager` in parallel. Both are read-only. |
| 3. Merge | Drops challenges without evidence, dedupes overlaps and ranks the rest `blocker`, then `major`, then `minor`. |
| 4. Ask | Puts the ranked list to you as questions, with each agent's assumptions. You decide. |

The agents challenge only when something warrants it. Otherwise they return `no_concerns`, and the skill says so instead of inventing questions. The skill never rewrites the plan.

The report format is in [docs/pushback-schema.md](docs/pushback-schema.md).

## Planning a campaign

Ask Claude who to sell to, for pitches or campaign copy, or to plan a campaign, and the `neral:campaign` skill runs in the main session:

| Step | What happens |
| ---- | ------------ |
| 1. Brief | Gathers the product (repo path, README or description) and the goal. |
| 2. Sales | Runs `sales`, which returns an audience brief. You can adjust which segments to target first. |
| 3. Marketing | Runs `marketing` on the brief, which returns a campaign draft with copy and a short Ideas list. |
| 4. File | Only on your yes, files the draft with `engram:plan` as an epic and tickets, or saves it as Markdown if Engram is not installed. |

When a campaign ticket needs a visual, `marketing` fills its `imagery` field, and `neral:campaign` runs `neral:design` steps 2 and 3 to attach the design to that ticket's `deliverable` as a `Visual` section. If you decline the design standard, the ticket is left without one.

Both agents are read-only, cite sources for market claims and never invent customers, quotes or numbers. Nothing is filed, published or sent without your yes.

The brief and draft formats are in [docs/campaign-schema.md](docs/campaign-schema.md).

## Designing

Ask Claude for a design standard, a logo, a CSS animation, a banner or imagery, and the `neral:design` skill runs in the main session:

| Step | What happens |
| ---- | ------------ |
| 1. Gather | Takes the request and the repo path, and reads `.neral/design.md` if it exists. |
| 2. Standard | If there is no standard, or you ask to redo it, runs `designer` in question rounds and puts every question to you. Rounds repeat until nothing is unclear. Only on your yes, writes the standard to `.neral/design.md`. |
| 3. Assets | Runs `designer` against the standard and shows each asset. Every asset uses only tokens from the standard. |
| 4. Publish | Only on your yes, publishes a claude.ai Design artifact with the Artifact tool and saves the SVG and CSS files to paths you approve. With no Artifact tool, it saves the files only. |

The output kinds are:

- SVG logos and lockups, static and self-contained.
- CSS animations, each with a `prefers-reduced-motion: reduce` block.
- BannerBay recipes: step lists for the [bannerbay.org](https://bannerbay.org) editor, where you enter the settings by hand.

There is no limit on questions or rounds: the designer asks again rather than guess. Nothing is written or published without your yes.

The question, standard and asset formats are in [docs/design-schema.md](docs/design-schema.md).

## Configuration

All settings are optional. With no `.neral/` directory, defaults apply.

| File | Purpose |
| ---- | ------- |
| `.neral/config.yml` | Review settings: `profile` (`quiet`, `standard`, `strict`), `lenses`, `path_instructions`, `custom_checks`, `ignore`, `test_command`, `fix_loop.max_rounds`, `pr.reviewer`. |
| `~/.config/neral/config.yml` | User-level settings for all repos, such as `pr.reviewer`. A repo's `.neral/config.yml` wins key by key. |
| `.neral/learnings.md` | Learned rules. Holds only entries you approved. |
| `.neral/proposed.md` | Pending proposals. Never applied until approved. |

Change settings with `/neral:config`. Every write shows a diff and waits for a yes.

| Command | Effect |
| ------- | ------ |
| `/neral:config` | Show the effective config and where each value comes from |
| `/neral:config init` | Create `.neral/config.yml` from the template |
| `/neral:config profile <quiet\|standard\|strict>` | Set the profile |
| `/neral:config lenses <list>` | Set the enabled lenses |
| `/neral:config rule "<glob>: <text>"` | Add a path instruction |
| `/neral:config check "<rule>"` | Add a custom check |
| `/neral:config ignore <glob>` | Set ignored paths |
| `/neral:config test <cmd>` | Set the test command |
| `/neral:config rounds <n>` | Set the fix loop round cap |
| `/neral:config reviewer [--global] @handle` | Set `pr.reviewer` for this repo, or with `--global` for all repos |
| `/neral:config learnings` | Approve, edit or reject pending proposals |

Free-form requests also work, for example `/neral:config be stricter on the payments folder`. The full schema is in [docs/config-schema.md](docs/config-schema.md).

## Review on pull requests

Review happens on pull requests, not at commit time.

1. `neral:ship` pushes the ticket branch, opens a PR in the [message format](docs/message-format.md) and tags `pr.reviewer` with `please review with neral:review pr <n>`. It never force-pushes or merges.
2. The reviewer, for example an Orca bot, runs `neral:review pr <n>` on the PR head.
3. Confirmed findings land as inline notes on the PR, via `orca bot reply` or a GitHub review, with the report as the summary. The review never pushes, approves or merges.
4. A human merges.

Set the reviewer per repo with `/neral:config reviewer @handle`, or for all repos with `/neral:config reviewer --global @handle` (writes `~/.config/neral/config.yml`). With no reviewer set, `neral:ship` opens the PR and tags nobody.

Older Neral versions installed a git hook stub. If `.git/hooks/pre-commit` contains the line `# neral-git-hook`, delete it.

## Worktree edits

A second `PreToolUse` hook, for `Edit` and `Write`, auto-allows edits to files inside the repo's own linked worktrees, the ones directly under `.claude/worktrees/` or `.worktrees/`. Agents working in a worktree then do not prompt for every edit.

- It only skips the prompt. A matching `deny` or `ask` permission rule still wins.
- It never allows paths that escape the worktree (`..`, symlinks, hardlinks), worktrees of other repos, or files that can run code or steer agents, such as `.claude/`, `.git*`, `.env*`, `.envrc`, `.github/`, `.vscode/`, `CLAUDE*.md` and `AGENTS.md`. The full list is in `hooks/worktree_allow.py`.
- Anything it cannot check gets the normal prompt.
- It only acts in repos that opted in to Neral: the main checkout has `.neral/config.yml`, or an old Neral git hook stub is installed (recognised by its marker). Elsewhere it does nothing.
- To turn it off, do not opt the repo in, or remove the `Edit|Write` entry from `hooks/hooks.json`.
- Set `NERAL_DEBUG=1` to print why an edit was not auto-allowed to stderr.

If you write your own permission rules instead: in Claude Code rules `//path` is an absolute path and `/path` is relative to the settings file. So `Edit(/home/x/..)` never matches; write `Edit(//home/x/..)`.

## Using with Engram

Neral works with any ticket that carries a `role`, a `touches` list and Acceptance checks.

- `engram:work` picks the agent for each ticket by its `role` (`engineer`, `tester`, and so on).
- The `engineer` stays inside `touches`, works test-first and makes one commit.
- When a ticket is done, `neral:ship` opens its PR and tags the reviewer; the PR URL is what the ticket workflow records.
- The reviewer runs `neral:review pr <n>` (or you run `neral:review` on the diff). The ticket text, `touches` and Acceptance checks go into the context pack, so the report checks against them.

See [docs/example-ticket-brief.md](docs/example-ticket-brief.md) for a sample brief.

## Testing

The contract tests use the Python standard library only:

```bash
python3 -m unittest discover -s tests -t tests
```

## License

MIT. See [LICENSE](LICENSE).
