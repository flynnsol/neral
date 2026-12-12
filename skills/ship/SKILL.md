---
name: ship
description: Ship a finished ticket as a pull request and hand it to review. Use when the user asks to ship a ticket, open a PR for a ticket, or hand a finished ticket to review. Checks the commit message, pushes the branch, opens the PR and tags the configured reviewer to run neral:review on it.
---

# ship

Turn a ticket branch into a pull request tagged for review. Commit and PR text follow `docs/message-format.md`.

## Rules

- Never force-push.
- Never merge, never approve and never close the PR.
- Push only after the user confirms.

## Input

| Field | Required | Notes |
|-------|----------|-------|
| Branch | yes | Holds the ticket's commit |
| Ticket id and title | yes | e.g. `NER-12 Retry failed webhook deliveries` |
| Ticket link | no | Used in the `Ticket:` line when given |

## Steps

1. **Check the commit message** against `docs/message-format.md`. If it does not conform, propose a reworded message. Amend only on the user's yes, and only if the branch is not yet pushed.
2. **Push**: before the first push in a session, confirm with the user. Then run `git push -u origin <branch>`.
3. **Open the PR** with `gh pr create --base <default branch> --head <branch>`.
   - Title: the commit subject.
   - Body: `## Outcome`, `## Changes` and `Ticket:`, as in `docs/message-format.md`, written from the diff and the ticket. Use the ticket link if there is one, else the ticket id.
   - If the user's instructions give a PR footer or attribution line, append it.
4. **Resolve `pr.reviewer`**, first match wins:

   | Order | Source |
   |-------|--------|
   | 1 | Repo `.neral/config.yml` |
   | 2 | User-level `$XDG_CONFIG_HOME/neral/config.yml` when `XDG_CONFIG_HOME` is set, else `~/.config/neral/config.yml` |

5. **Tag the reviewer**: if one is set, post one comment with `gh pr comment <n>`: `<reviewer> please review with neral:review pr <n>`. If none is set, skip the comment and tell the user how to set one: `/neral:config reviewer @handle`, or with `--global` for all repos.
6. **Report the PR URL**. A ticket workflow (for example Engram's work skill) records it and moves the ticket to review.

## References

- `docs/message-format.md`: commit and PR format.
- `docs/config-schema.md`: `pr.reviewer` and config precedence.
- `skills/review/SKILL.md`: the review the tagged reviewer runs.
