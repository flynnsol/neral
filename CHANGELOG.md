# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.5.0] - 2026-12-12

### Added

- `neral:ship` skill: pushes a ticket branch, opens a PR in the message format and tags `pr.reviewer` to review it. Never force-pushes or merges.
- `neral:review pr <n>` (PR mode): reviews a PR head in a detached worktree and posts confirmed findings as inline notes via `orca bot reply` or a GitHub review. Re-reviews cover only commits since the last Neral review. Never pushes, approves or merges.
- `pr.reviewer` setting, in `.neral/config.yml` or the user-level `~/.config/neral/config.yml`, set with `/neral:config reviewer [--global] @handle`.
- Message format (`docs/message-format.md`) for commits and PRs; the `engineer` follows it.

### Changed

- Staged mode uses the top-level `profile` and `lenses` and writes no review stamp.
- `/neral:config init` asks for a PR reviewer and no longer offers a git hook.

### Removed

- **BREAKING:** the pre-commit gate. Review now happens on pull requests. Gone: the Claude Code commit hook (`hooks/precommit_gate.py` is now a no-op shim), the git hook (`hooks/git_pre_commit.py`) and its installer (`hooks/install_git_hook.py`), the review stamp (`docs/review-stamp.md`), the `precommit` config block and the `/neral:config precommit ...` subcommands.

### Upgrading

- Restart Claude Code sessions after updating. Sessions that loaded the old `hooks.json` still call `hooks/precommit_gate.py`; a no-op shim keeps them working for this release.
- Delete any old `.git/hooks/pre-commit` stub that contains `# neral-git-hook`.
- Replace any `precommit:` block in `.neral/config.yml` with `pr.reviewer`.

## [0.4.0] - 2026-11-23

### Added

- `designer` agent (opus, read-only): sets a per-project design standard and designs against it, in three modes: `questions`, `standard` and `assets`. Never edits files or publishes anything.
- `neral:design` skill:
  - Runs uncapped question rounds that set a project design standard in `.neral/design.md`, written only on the user's yes.
  - Designs SVG logos, CSS animations and BannerBay recipes for the bannerbay.org editor, where settings are entered by hand.
  - Publishes a claude.ai Design artifact with the Artifact tool on the user's yes, and saves files only when no Artifact tool is available.
- Design schema (`docs/design-schema.md`) for the question set, standard and asset records shared by the designer, the skill and `marketing`.

### Changed

- Campaign drafts have an optional `imagery` field on tickets that need a visual, filled by `marketing` (`docs/campaign-schema.md`).
- `neral:campaign` runs `neral:design` steps 2 and 3 for each `imagery` ticket and attaches the design to its `deliverable` as a `Visual` section. A declined standard leaves the ticket with nothing attached.
- Filing a campaign keeps each ticket's `imagery` and `Visual` section, with `engram:plan` or in the Markdown file.

## [0.3.0] - 2026-11-17

### Added

- Two read-only campaign agents:
  - `sales` (opus): researches who is likely to buy a product and returns an audience brief with segments, pitch angles, objections, sales campaigns and `target_first`. Never contacts anyone.
  - `marketing` (opus): turns an audience brief into a campaign draft (an epic with small tickets) with ready-to-use copy and a short Ideas list. Never publishes or sends anything.
- `neral:campaign` skill: runs `sales`, then `marketing`, shows the brief and draft, and files the campaign with `engram:plan` (or saves it as Markdown) only on the user's yes.
- Campaign schema (`docs/campaign-schema.md`) for the audience brief and campaign draft shared by the agents and the skill.

### Changed

- `engineer` follows *Lean code* rules: take the first option that fully works, add no speculative abstraction or config, and never cut validation, error handling, security or accessibility.
- The `maintainability` lens flags over-built code.
- `architect` and `product-manager` challenge over-built plans.
- The fix loop removes each engineer's worktree after its branch merges cleanly, then deletes the branch with `git branch -d`, so an unmerged branch is never deleted.

## [0.2.0] - 2026-11-12

### Added

- Two read-only planning agents:
  - `architect` (opus): challenges a draft plan on its model, database and view architecture, grounded in the repo.
  - `product-manager` (opus): pushes back on unrealistic requirements and timelines and checks the plan is fit for sub-agent engineers.
- `neral:challenge` skill: runs both agents in parallel on a draft plan passed as text, merges their evidenced challenges into one ranked list and puts them to the user as questions. It never rewrites the plan.
- Pushback report schema (`docs/pushback-schema.md`) shared by the planning agents and the skill. Agents challenge only when something warrants it; `no_concerns` is a valid verdict.

## [0.1.2] - 2026-11-11

### Added

- A `PreToolUse` hook for `Edit|Write` (`hooks/worktree_allow.py`): Edit and Write on files inside the repo's linked worktrees under `.claude/worktrees/` or `.worktrees/` no longer prompt. Only acts in repos that opted in to Neral (`.neral/config.yml` in the main checkout, or the Neral git hook). Config, git and agent-instruction files are excluded, and anything that fails a check gets the normal prompt. `NERAL_DEBUG=1` prints the reason for a fall-through to stderr.

## [0.1.1] - 2026-11-10

### Changed

- The pre-commit gate is opt-in per repo: the Claude Code hook no longer gates repos that have neither `.neral/config.yml` nor the Neral git hook.

### Added

- `/neral:config init` offers to install the git hook, and reports the hook status on an existing config.

### Known limits

- The Claude Code hook's opt-in check can miss a target opted in only by its own `.neral/config.yml` when the commit uses `--git-dir` without `--work-tree`.
- Inline `GIT_DIR=` and `GIT_WORK_TREE=` assignments in the commit command are not followed by the Claude Code hook.
- The opt-in probe needs git 2.31 or newer; on older git the Claude Code hook treats every repo as opted in.
- The git hook is the enforcing layer wherever it is installed.

## [0.1.0] - 2026-11-10

### Added

- Four subagents:
  - `engineer` (opus): implements one ticket test-first inside its `touches`, in one commit; runs git as plain separate commands.
  - `reviewer` (sonnet, read-only): reviews a diff through one lens and returns findings as JSON.
  - `verifier` (sonnet, read-only): tries to refute one finding and returns `CONFIRMED`, `REFUTED` or `INCONCLUSIVE` with evidence.
  - `tester` (sonnet): writes failing repro tests or tests for a diff; test files only.
- `neral:review` pipeline skill:
  - Steps: context pack, deterministic gate (tests, linters, type checks and `claude plugin validate` output as hints), parallel lens passes, verification, ranked P0 to P3 report with merge-risk score and verdict, capped fix loop.
  - Lens briefs for `correctness`, `security`, `data-integrity`, `tests`, `performance` and `maintainability`; lens set scaled down for docs-only and tiny diffs, recorded in the report's Lenses line.
  - Staged mode: reviews `git diff --cached` with the `precommit` settings, skips the fix loop and writes a review stamp.
  - Fix loop: fix briefs to `engineer` agents, incremental rescan, stop and escalation rules, capped by `fix_loop.max_rounds`.
  - Learnings approval flow: proposals go to `.neral/proposed.md` and reach `.neral/learnings.md` only after human approval.
  - Ticket workflow support: ticket text, `touches` and Acceptance checks feed the report's checks.
- `.neral/config.yml` (profile, lenses, path instructions, custom checks, ignore, test command, fix loop, `precommit` block) and `.neral/learnings.md`, with `templates/config.yml` and the schema in `docs/config-schema.md`.
- `/neral:config` command: show the effective config, `init`, setting subcommands, `precommit` on/off/profile/lenses/block, `precommit install` and `precommit uninstall` for the git hook, `learnings` review, and free-form requests. Every write shows a diff and waits for approval.
- Pre-commit gate:
  - Git pre-commit hook (`hooks/git_pre_commit.py`, installer `hooks/install_git_hook.py`) that enforces the review stamp for every commit form; never overwrites a foreign hook or follows a symlink.
  - Claude Code `PreToolUse` hook (`hooks/precommit_gate.py`) as an early deny for Claude's commits.
  - Review stamp (`docs/review-stamp.md`) tied to the sha256 of the staged diff, stored at `git rev-parse --git-path neral/review-stamp.json`.
  - Bypasses: `NERAL_REVIEW=off`, `precommit.enabled: false`, agent worktrees under `.claude/worktrees/`, history replays, nothing staged; fails open on hook errors.
- Shared finding schema and report format (`docs/finding-schema.md`) and an example ticket brief.
- Contract tests for the agents, hooks, installer and version agreement (`python3 -m unittest discover -s tests -t tests`).

### Known limits

- `git commit --no-verify` skips the git pre-commit hook; a terminal commit with it is not checked.
- The Claude Code hook parses shell text best-effort and can miss exotic command forms.
- The review stamp is advisory and not tamper-proof: anyone with write access to the git directory can forge it.
- Only commits are gated, not pushes.
