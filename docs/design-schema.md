# Design schema

Shared contract for the `designer` agent, the `neral:design` skill and the `marketing` agent. `designer` asks questions, sets a per-project design standard, and designs assets against it. It cannot ask the user directly, so it returns a question set; `neral:design` runs in the main session, asks the user, and passes the answers back. The skill writes the standard to `.neral/design.md` and writes asset files only after the user says yes. `marketing` can add an imagery request to a campaign ticket so `neral:campaign` runs `designer` for it. Agents emit and consume the records below exactly as written.

## Question set (from `designer`, questions mode)

| Field | Type | Contents |
|---|---|---|
| `mode` | enum | `questions` |
| `round` | integer | 1 for the first set, then 2, 3 and so on |
| `questions` | list | Question records (below). Never empty; when nothing is open, `designer` returns the standard instead |
| `open_questions` | list of strings | `id`s of earlier questions still unclear, re-asked in `questions`. `[]` when none |

Question record:

| Field | Type | Contents |
|---|---|---|
| `id` | string | Unique across all rounds, `Q-<n>` (e.g. `Q-1`) |
| `group` | enum | `brand`, `audience`, `mood`, `palette`, `typography`, `spacing`, `logo`, `imagery`, `motion` or `references` |
| `question` | string | The question to put to the user |
| `choices` | list of strings | Optional. Suggested answers; the user may answer freely |
| `why` | string | One line: what in the standard this answer decides |
| `evidence` | string | Optional. A repo path (and line) that prompted the question, e.g. `assets/logo.svg` or `README.md:3`. Present wherever repo evidence exists |

Answers go back to `designer` as `{ "id": string, "answer": string }` records.

## Design standard (`.neral/design.md`)

The standard lives in the repo at `.neral/design.md`. `designer` returns it in a standard record; `neral:design` writes `markdown` to the file after the user's yes.

| Field | Type | Contents |
|---|---|---|
| `mode` | enum | `standard` |
| `markdown` | string | The whole file: the sections below as `##` headings. Brand may sit under the title, adjacent sections may share a heading, and References is optional |

| Section | Contents |
|---|---|
| Brand | Name, one-line description, audience, mood words |
| Colour | Colour roles (`background`, `surface`, `text`, `muted`, `primary`, `accent`, ...) with a hex value for light and for dark |
| Type | Font families (with fallbacks) and a type scale: role, size, weight, line height |
| Spacing | Spacing scale as named steps in px |
| Radius | Named radius steps in px |
| Logo | Forms (mark, wordmark, lockups), clear space, minimum size, do and don't |
| Imagery | Style, subjects, what to avoid |
| Motion | Named durations in ms, easing curves, reduced-motion behaviour |
| References | Optional. Links or repo paths the user pointed to |

Token names are `<group>.<name>` (e.g. `color.primary`, `space.4`, `motion.fast`). Assets cite tokens by these names.

## Asset output (from `designer`, asset mode)

| Field | Type | Contents |
|---|---|---|
| `mode` | enum | `assets` |
| `assets` | list | Asset records (below) |

Asset record:

| Field | Type | Contents |
|---|---|---|
| `kind` | enum | `logo`, `animation` or `banner` |
| `name` | string | Short label, also the suggested file name stem |
| `tokens` | list of strings | Every standard token the asset uses |
| `svg` | string | `logo` only. Inline SVG for the mark, wordmark or lockup |
| `css` | string | `animation` only. CSS `@keyframes` plus the rules that apply them, including a `prefers-reduced-motion: reduce` block |
| `applies_to` | string | `animation` only. The selector or element it is for |
| `bannerbay` | object | `banner` only. BannerBay recipe (below) |

BannerBay recipe: the settings to enter by hand in the bannerbay.org editor. There is no link or JSON import.

| Field | Type | Contents |
|---|---|---|
| `size` | string | Template or size, e.g. `README banner 1280x320`, `Social card 1200x630` |
| `background` | string | Fill, gradient or pattern, with hex values |
| `colors` | object | Role to hex, e.g. `{ "text": "#0F172A" }` |
| `fonts` | object | `{ "header": string, "body": string }` |
| `header` | string | Header text |
| `body` | string | Body text |
| `layout` | string | Alignment and placement, e.g. `left aligned, logo right` |
| `features` | list of strings | Extra editor features to turn on (e.g. badges, border) |

## Imagery request (from `marketing`)

Optional `imagery` object on a campaign ticket (see [campaign-schema.md](campaign-schema.md)).

| Field | Type | Contents |
|---|---|---|
| `what` | string | One sentence: what the image shows or does |
| `size` | string | Size or format, e.g. `1200x630 PNG` |
| `copy` | string | Text to include in the image. Empty string if none |
| `kind` | enum | `logo`, `animation` or `banner` |

## Rules

- There is no limit on the number of questions or rounds. `designer` keeps asking until the standard is unambiguous, and returns questions instead of guessing.
- `neral:design` loops: ask the user and pass every answer back. The loop ends only when `designer` replies with `mode` `standard`.
- No standard at `.neral/design.md` means questions mode first. `designer` does not design assets without a standard.
- Assets use only tokens from the standard, and list them in `tokens`. A colour, font or duration not in the standard is a new question, not an asset.
- `designer` never writes files. `neral:design` writes `.neral/design.md` and asset files only after the user's yes.

## Example: question set

```json
{
  "mode": "questions",
  "round": 1,
  "questions": [
    {
      "id": "Q-1",
      "group": "palette",
      "question": "Keep the teal in the current logo as the primary colour?",
      "choices": ["Yes, keep it", "No, pick a new primary"],
      "why": "Sets color.primary for light and dark.",
      "evidence": "assets/logo.svg"
    }
  ],
  "open_questions": []
}
```

## Example: design standard

Record: `{ "mode": "standard", "markdown": "# Design standard: Neral\n..." }`. The `markdown` value:

```markdown
# Design standard: Neral

Neral, a Claude Code plugin that plans and builds tickets. For small dev teams. Mood: calm, precise, quick.

## Colour
| Role | Light | Dark |
|---|---|---|
| color.background | #FFFFFF | #0B1120 |
| color.text | #0F172A | #E2E8F0 |
| color.primary | #0D9488 | #2DD4BF |

## Type
font.heading "Inter, system-ui, sans-serif". type.h1 40px/700/1.2; type.body 16px/400/1.5.

## Spacing and radius
space.1 4px, space.2 8px, space.4 16px, space.8 32px. radius.sm 4px, radius.md 8px.

## Logo and imagery
Logo forms: mark, wordmark, horizontal lockup. Clear space: the mark's height on all sides. Minimum size: 24px mark, 96px lockup. Do: color.primary on color.background. Don't: stretch, rotate, add shadows.
Imagery: flat shapes, no stock photos, no people.

## Motion
motion.fast 150ms, motion.base 300ms. ease.out cubic-bezier(0.16, 1, 0.3, 1). Reduced motion: fades only, at motion.fast.
```

## Example: asset output

```json
{
  "mode": "assets",
  "assets": [
    {
      "kind": "logo",
      "name": "neral-mark",
      "tokens": ["color.primary"],
      "svg": "<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 24 24\"><circle cx=\"12\" cy=\"12\" r=\"10\" fill=\"#0D9488\"/></svg>"
    },
    {
      "kind": "animation",
      "name": "fade-up",
      "tokens": ["motion.base", "ease.out", "motion.fast"],
      "applies_to": ".hero",
      "css": "@keyframes fade-up { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }\n.hero { animation: fade-up 300ms cubic-bezier(0.16, 1, 0.3, 1) both; }\n@media (prefers-reduced-motion: reduce) { .hero { animation: fade 150ms cubic-bezier(0.16, 1, 0.3, 1) both; } }\n@keyframes fade { from { opacity: 0; } to { opacity: 1; } }"
    },
    {
      "kind": "banner",
      "name": "readme-banner",
      "tokens": ["color.background", "color.text", "color.primary", "font.heading"],
      "bannerbay": {
        "size": "README banner 1280x320",
        "background": "Solid #FFFFFF",
        "colors": { "text": "#0F172A", "primary": "#0D9488" },
        "fonts": { "header": "Inter", "body": "Inter" },
        "header": "Neral",
        "body": "Plan once. Ship tickets.",
        "layout": "Left aligned, logo right",
        "features": ["border"]
      }
    }
  ]
}
```

## Example: imagery request

```json
{
  "what": "Social card announcing the solo founder launch post.",
  "size": "1200x630 PNG",
  "copy": "I shipped a week of tickets without writing them.",
  "kind": "banner"
}
```
