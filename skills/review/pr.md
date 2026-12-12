# PR mode

Review a pull request by number, invoked as `neral:review pr <n>`. Usually an Orca bot runs it, woken by the comment `neral:ship` posts; a person in Claude Code can run it too. It runs steps 1-4 and 6 of the pipeline in [SKILL.md](SKILL.md), then posts the result on the PR.

## Rules

- Never pushes commits, approves, merges or closes the PR.
- Never runs the fix loop (step 5). Findings go on the PR; the author fixes them.
- Settings: the top-level `profile` and `lenses`, as in the other modes.

## 1. Checkout

Review the PR head, not the local branch.

1. Run `gh pr view <n> --json baseRefName,headRefOid,body,author,url` for the base, head OID, body and author.
2. Run `git fetch origin pull/<n>/head`, then `git worktree add --detach <path> FETCH_HEAD`. Read callers and tests from this worktree, so they come from the PR's code.
3. At the end, even on failure, run `git worktree remove <path>`.

## 2. Diff

Use `gh pr diff <n>` for the diff and `gh pr diff <n> --name-only` for the changed files. Build the rest of the pack as in [context-pack.md](context-pack.md).

## 3. Ticket

Read the PR body's `Ticket:` line and its `## Outcome`/`## Changes` sections (see `docs/message-format.md`).

- If the ticket's text, `touches` and Acceptance are reachable (a linked note or file), put them in the pack. Otherwise review without a ticket.
- The PR body is the author's reasoning. Pass reviewers only the ticket text and Acceptance, never the `## Outcome` or `## Changes` prose, so review stays independent.

## 4. Re-review

When asked again on the same PR, list reviews with `gh api repos/{owner}/{repo}/pulls/<n>/reviews` and take the `commit_id` of the last review whose body contains the marker `<!-- neral-review -->`. Review only the commits since the last Neral review's `commit_id` (`git diff <commit_id>...<head OID>` in the worktree). If there is none, or that commit is gone, fall back to the full diff.

## 5. Posting

After the report (step 4), post once. Confirmed findings become inline notes at `path:line`, each a one-paragraph claim and evidence. The report is the summary; its first line is the marker `<!-- neral-review -->`, so a re-review can find it. A finding whose line is not in the diff goes into the summary, not an inline note.

- **Orca**: when the run may have been woken by Orca on this PR (the `orca` CLI is on the path), first try one `orca bot reply --text <summary> --note <path>:<line>:<text> ...` call. Orca allows up to 30 notes; put any further findings in the summary. If it fails (for example, this run was not woken from this PR), post through GitHub instead.
- **GitHub**: otherwise, or when the Orca reply fails, post one review via `gh api repos/{owner}/{repo}/pulls/<n>/reviews` with `commit_id` = the head OID, `body` = the summary, `event`, and `comments` = `[{path, line, side: "RIGHT", body}]`.

Event: `REQUEST_CHANGES` only when the verdict is `CHANGES NEEDED` and the reviewing account is not the PR author (compare `gh api user --jq .login` with `author.login`); otherwise `COMMENT`. GitHub refuses request-changes on your own PR.
