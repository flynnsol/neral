# Message format

How Neral writes commits and pull requests. Both keep the outcome (what is now true) apart from what changed, and both are extremely concise.

## Commit

- **Subject:** imperative, naming the outcome, at most ~60 chars. End with the ticket id in parentheses when there is one.
- **Body (optional):** at most a few lines giving the outcome and the reason for the change. No file-by-file account; the diff shows that.
- **Trailers** (e.g. `Co-Authored-By`) go last.

```
Retry failed webhook deliveries (NER-12)

Deliveries dropped on a single timeout, so customers missed events.
They now retry three times with backoff.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
```

## Pull request

- **`## Outcome`:** what is now true for the user, and why.
- **`## Changes`:** what changed, one line per item.
- **`Ticket:`** line linking or naming the ticket.

Both sections are extremely concise. Use a list only where there is more than one item. Nothing else: no testing essays, no restating the title.

```
## Outcome

Webhook deliveries survive brief outages, so customers stop missing events.

## Changes

- Retry failed deliveries three times with exponential backoff.
- Log each final failure with the delivery id.

Ticket: NER-12
```
