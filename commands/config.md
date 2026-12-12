---
description: Show or change Neral review settings in .neral/config.yml and manage learned rules
argument-hint: [profile <quiet|standard|strict> | rule "<glob>: <text>" | check "<rule>" | ignore <glob> | lenses <list> | test <cmd> | rounds <n> | reviewer <@handle> | reviewer --global <@handle> | learnings | init | free-form request]
allowed-tools: Read, Edit, Write, Glob, Grep, Bash(mkdir:*), Bash(diff:*), Bash(git ls-files:*)
---

# /neral:config

Show or change Neral settings. Arguments: `$ARGUMENTS`

Reference: `docs/config-schema.md` (keys, allowed values, defaults), `templates/config.yml` (starting file), `skills/review/learnings.md` (learning entry format and approval flow).

## Parse the arguments

Match the first word. If nothing matches and there are arguments, treat them as free-form English (see the last section).

| Arguments | Action |
|-----------|--------|
| none | Show the effective config |
| `profile <quiet\|standard\|strict>` | Set `profile` |
| `rule "<glob>: <instructions>"` | Append to `path_instructions` (split at the first `: `) |
| `check "<rule>"` | Append to `custom_checks` with a generated short kebab-case `name` (max 4 words, unique) |
| `ignore <glob>` | Set `ignore`. Replaces the default list, so ask first whether to replace or add to the current list |
| `lenses <list>` | Set `lenses` (comma or space separated) |
| `test <command>` | Set `test_command` |
| `rounds <n>` | Set `fix_loop.max_rounds` |
| `reviewer <@handle>` | Set `pr.reviewer` in `.neral/config.yml`; the value may be several words, e.g. `@orca-bots Neral` |
| `reviewer --global <@handle>` | Set `pr.reviewer` in the user-level config file (see `docs/config-schema.md`), creating its directory and file if missing |
| `learnings` | Review pending proposals |
| `init` | Create `.neral/config.yml` |

## No arguments: show the effective config

Read `.neral/config.yml`, the user-level config file and `.neral/learnings.md` if present. Print a short table with one row per key (`profile`, `path_instructions`, `custom_checks`, `ignore`, `test_command`, `lenses`, `fix_loop.max_rounds`, `pr.reviewer`):

| Key | Value | Source |
|-----|-------|--------|

Source is `default` (key absent, default from the schema), `user config` (set in the user-level file and not in `.neral/config.yml`), `.neral/config.yml`, or `learned from .neral/learnings.md` (a learned rule applies to that key and the config does not override it). Summarize long lists by count. End with the number of approved learnings (entries in `learnings.md`) and pending proposals (entries in `.neral/proposed.md`). A missing file counts as 0.

## Rules for every write

1. Validate against `docs/config-schema.md`. Reject an invalid value and list the allowed options, for example: `profile must be one of: quiet, standard, strict`. Checks: `profile` enum; `lenses` each one of `correctness`, `security`, `data-integrity`, `tests`, `performance`, `maintainability`; `rounds` an integer >= 1; `reviewer` matches `^@[A-Za-z0-9-]+(/[A-Za-z0-9-]+)?( [A-Za-z0-9 _.-]+)?$` (`reviewer` must be `@` followed by a GitHub handle: letters, digits and hyphens, optionally `org/team`, optionally followed by a name, e.g. `@orca-bots Neral`); `rule` needs a glob and non-empty instructions; `check` names are unique; `ignore` entries are globs. Write nothing on failure.
2. Edit the YAML in place. Preserve every existing comment and the key order. Change only the targeted key. For `reviewer`, change only `reviewer` inside the `pr:` block; if the block is missing, add it with only that key. Do not reformat or regenerate the file. A commented-out example (such as `# test_command:`) stays; add the real key beside it.
3. Show a unified diff of the change and ask for a yes. Write only after an explicit yes.
4. Create `.neral/` if it is missing. If `config.yml` is missing, create it from `templates/config.yml` as part of the same diff. For `reviewer --global`, leave `.neral/` alone; create the user-level file's directory and an empty file if missing, shown in the same diff.
5. Never touch anything outside `.neral/`, except that `reviewer --global` writes the user-level config file.

## Retired git hook

The old pre-commit gate is gone. If `.git/hooks/pre-commit` contains the line `# neral-git-hook`, it is the retired Neral stub: it warns and allows every commit, and it can be deleted.

## `learnings`

1. Read `.neral/proposed.md`. If it is missing or empty, say there are no pending proposals and stop.
2. List the entries. For each one, show it as a diff of `.neral/learnings.md` (the entry as an added block with `status: approved`) and ask: approve, edit or reject.
3. Approve: append the entry to `.neral/learnings.md` with `status: approved` and remove it from `proposed.md`. Create `learnings.md` if missing.
4. Edit: apply the user's wording, show the diff again, ask again.
5. Reject: remove it from `proposed.md`. Write nothing to `learnings.md`.
6. Delete `proposed.md` when no entries are left. Never write `learnings.md` without approval; follow `skills/review/learnings.md` for the entry format.

## `init`

1. If `.neral/config.yml` already exists, say so, do not create it again, and suggest the other subcommands.
2. Ask four questions: the profile (`quiet`, `standard` or `strict`; default `standard`), the test command (optional), paths to ignore (optional globs, added to the default ignore list), and the PR reviewer (optional `@handle`; offer the user-level value as the default when one is set). If the answer equals the user-level value, write no `pr.reviewer` to `.neral/config.yml`, so the repo keeps inheriting the user default when it changes; only a different handle is written.
3. Validate the answers. Create `.neral/` and `.neral/config.yml` from `templates/config.yml`, applying the answers in place. Show the resulting file as a diff against the template and get a yes before writing.

## Free-form English

For input like "be stricter on the payments folder":

1. Interpret it into the matching change (here: a `path_instructions` entry for `payments/**`, or `profile: strict` if it is repo-wide). If it is ambiguous, ask one short question.
2. Restate the interpretation in one sentence, then show the unified diff.
3. Validate, then ask for a yes. Write only after the yes. If the user says no, ask what to change; never write a guess.
