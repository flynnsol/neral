---
name: campaign
description: Plan a marketing or sales campaign for a product. Use when the user asks who to sell to, for pitches, for campaign copy or to plan a campaign. Runs the sales agent, then the marketing agent, and files the campaign only on the user's yes.
---

# campaign

Plan a campaign from a product. The agents report in the format of `docs/campaign-schema.md`.

## Rules

- Never file, publish or send anything without a yes.
- Run this skill in the main session, so you (not a subagent) launch both agents.

## Steps

1. **Gather the product** (repo path, README or description) and the goal.
2. **Run `sales`** (`agents/sales.md`) with the product and goal. It returns the audience brief.
3. **Show the audience brief** and let the user adjust `target_first`.
4. **Run `marketing` with the audience brief** (`agents/marketing.md`), as adjusted. It returns the campaign draft and an Ideas list.
5. **Design the imagery**: check each ticket with `imagery`.
   - If any ticket has `imagery` and `.neral/design.md` is missing, run `neral:design` (`skills/design/SKILL.md`) step 2 first to set the standard.
   - Then run its step 3 for each `imagery` ticket. It carries the question loops and the token and safety checks. Do not run its step 4; campaigns do not publish.
   - Runs for different tickets are independent and may run in parallel.
   - Attach only output that passed those checks with `mode` `assets`: append it to that ticket's `deliverable` as a `Visual` section, in the format of `docs/campaign-schema.md`: each asset's `name` and `kind`, its `tokens`, SVG or CSS in fenced code blocks, and a BannerBay recipe as a step list.
   - If the user declines the standard, or a ticket's imagery stays unresolved, skip the designer for it. Leave `imagery` in place with nothing attached, and say so plainly when showing the draft.
   - You can run step 3 again at any later point when a ticket needs imagery.
6. **Show the campaign draft and its copy**, plus the Ideas list.
7. **File**: only on the user's explicit yes, file it with `engram:plan`. The draft epic becomes an epic and each ticket a ticket: `done_when` becomes its Acceptance, `owner` its role, `deliverable` goes into its body, `imagery` and its `Visual` section go into its body, and no `touches` (campaign tickets change no code). Never file a ticket that claims an asset that is not attached. If Engram is not installed, save the draft as a Markdown file at a path the user names; the Markdown file keeps each ticket's `imagery` and `Visual` section.

## References

- `docs/campaign-schema.md`: audience brief and campaign draft formats.
- `agents/sales.md` and `agents/marketing.md`: the two campaign agents.
- `agents/designer.md` and `docs/design-schema.md`: the designer and its imagery request, standard and asset formats.
