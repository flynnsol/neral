import json
import re
import unittest
from pathlib import Path

from test_designer import section

ROOT = Path(__file__).resolve().parent.parent
MARKETING = ROOT / "agents" / "marketing.md"
CAMPAIGN_SCHEMA = ROOT / "docs" / "campaign-schema.md"
DESIGN_SCHEMA = ROOT / "docs" / "design-schema.md"
IMAGERY_KINDS = {"logo", "animation", "banner"}
EXPECTED_TOOLS = {"Read", "Grep", "Glob", "WebSearch", "WebFetch"}
FORBIDDEN_TOOLS = {"Edit", "Write", "NotebookEdit", "Bash"}
COPY_KINDS = ("headlines", "posts", "emails", "landing")


def split_agent(text):
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("missing leading '---'")
    fields = {}
    for i, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            return fields, "\n".join(lines[i + 1:])
        if ":" in line and not line.startswith((" ", "\t", "#")):
            key, _, value = line.partition(":")
            fields[key.strip()] = value.strip()
    raise ValueError("missing closing '---'")


class MarketingContractTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fm, cls.body = split_agent(MARKETING.read_text(encoding="utf-8"))
        cls.body_lower = cls.body.lower()
        cls.tools = [t.strip() for t in cls.fm["tools"].split(",") if t.strip()]

    def test_name(self):
        self.assertEqual(self.fm.get("name"), "marketing")

    def test_description(self):
        self.assertTrue(self.fm.get("description"))

    def test_model_opus(self):
        self.assertEqual(self.fm.get("model"), "opus")

    def test_color(self):
        self.assertTrue(self.fm.get("color"))

    def test_tools_exact(self):
        self.assertEqual(len(self.tools), len(set(self.tools)), "duplicate tools")
        self.assertEqual(set(self.tools), EXPECTED_TOOLS)

    def test_no_write_tools(self):
        self.assertFalse(FORBIDDEN_TOOLS & set(self.tools))

    def test_references_campaign_schema(self):
        self.assertIn("docs/campaign-schema.md", self.body)

    def test_returns_epic_with_tickets(self):
        self.assertIn("campaign draft", self.body_lower)
        self.assertIn("epic", self.body_lower)
        self.assertIn("tickets", self.body_lower)

    def test_copy_and_ideas(self):
        for kind in COPY_KINDS:
            with self.subTest(kind=kind):
                self.assertIn(kind, self.body_lower)
        self.assertIn("ideas", self.body_lower)

    def test_plain_language(self):
        self.assertIn("plain, non-technical language", self.body_lower)

    def test_follows_sales_segments(self):
        self.assertIn("`target_first`", self.body)
        self.assertIn("segments sales picked", self.body_lower)

    def test_never_edits_files(self):
        self.assertIn("never edit, create or delete files", self.body_lower)

    def test_never_touches_vault(self):
        self.assertIn("never read or write any notes vault", self.body_lower)

    def test_never_publishes(self):
        self.assertIn("never publish, post or send anything", self.body_lower)

    def test_no_unbacked_claims(self):
        self.assertIn("no claims the product cannot back", self.body_lower)

    def test_fills_imagery_when_visual_needed(self):
        method = " ".join(section(self.body, "## Method").lower().split())
        self.assertIn("whenever a ticket needs a visual, fill its `imagery` field", method)
        self.assertIn("`docs/design-schema.md`", method)

    def test_designer_designs_the_image(self):
        method = " ".join(section(self.body, "## Method").lower().split())
        self.assertIn("you do not design the image yourself; the `designer` does", method)


class CampaignSchemaImageryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = CAMPAIGN_SCHEMA.read_text(encoding="utf-8")

    def test_ticket_table_has_imagery_row(self):
        draft = section(self.text, "## Campaign draft (from `marketing`)")
        ticket_table = draft[draft.index("Ticket record:"):]
        row = re.search(r"^\| `imagery` \|(.*)$", ticket_table, re.M)
        self.assertIsNotNone(row)
        self.assertIn("optional", row.group(1).lower())
        self.assertIn("design-schema.md", row.group(1))

    def test_rule_imagery_only_when_visual(self):
        rules = " ".join(section(self.text, "## Rules").lower().split())
        self.assertIn("`imagery` is set only on tickets that need a visual", rules)
        self.assertIn("it has no `channel`", rules)

    def test_deliverable_row_names_visual_section(self):
        draft = section(self.text, "## Campaign draft (from `marketing`)")
        row = re.search(r"^\| `deliverable` \|(.*)$", draft, re.M)
        self.assertIn("`Visual` section", row.group(1))

    def test_rule_visual_format(self):
        rules = " ".join(section(self.text, "## Rules").lower().split())
        self.assertIn(
            "a `## visual` markdown section: each asset's `name` and `kind`, its `tokens`, "
            "svg or css in fenced code blocks, and a bannerbay recipe as a step list",
            rules,
        )

    def test_example_ticket_has_imagery_without_channel(self):
        table = section(DESIGN_SCHEMA.read_text(encoding="utf-8"), "## Imagery request (from `marketing`)")
        fields = set(re.findall(r"^\| `(\w+)` \|", table, re.M))
        self.assertTrue(fields)
        example = section(self.text, "## Example: campaign draft")
        draft = json.loads(example.split("```json\n", 1)[1].split("```", 1)[0])
        tickets = [t for t in draft["tickets"] if "imagery" in t]
        self.assertEqual(len(tickets), 1)
        self.assertEqual(set(tickets[0]["imagery"]), fields)
        self.assertIn(tickets[0]["imagery"]["kind"], IMAGERY_KINDS)
        self.assertIn("\n## Visual\n", tickets[0]["deliverable"])


if __name__ == "__main__":
    unittest.main()
