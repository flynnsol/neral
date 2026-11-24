import unittest
from pathlib import Path

from test_challenge_skill import split_skill
from test_designer import section

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "campaign" / "SKILL.md"

SKILL_PHRASES = {
    "gather": "gather the product",
    "schema": "docs/campaign-schema.md",
    "adjust_segments": "let the user adjust `target_first`",
    "pass_brief": "run `marketing` with the audience brief",
    "show_draft": "show the campaign draft and its copy",
    "explicit_yes": "only on the user's explicit yes",
    "never_without_yes": "never file, publish or send anything without a yes",
    "engram_plan": "file it with `engram:plan`",
    "map_done_when": "`done_when` becomes its acceptance",
    "map_owner": "`owner` its role",
    "map_deliverable": "`deliverable` goes into its body",
    "no_touches": "no `touches`",
    "fallback": "if engram is not installed, save the draft as a markdown file at a path the user names",
}

DESIGN_PHRASES = {
    "check_imagery": "check each ticket with `imagery`",
    "no_standard": "if any ticket has `imagery` and `.neral/design.md` is missing",
    "step_2": "run `neral:design` (`skills/design/skill.md`) step 2 first to set the standard",
    "step_3": "then run its step 3 for each `imagery` ticket",
    "carries_checks": "it carries the question loops and the token and safety checks",
    "no_step_4": "do not run its step 4; campaigns do not publish",
    "only_passed": "attach only output that passed those checks with `mode` `assets`",
    "visual": "append it to that ticket's `deliverable` as a `visual` section",
    "visual_format": "each asset's `name` and `kind`, its `tokens`, svg or css in fenced code blocks, and a bannerbay recipe as a step list",
    "skip": "if the user declines the standard, or a ticket's imagery stays unresolved, skip the designer for it",
    "leave": "leave `imagery` in place with nothing attached",
    "say_so": "say so plainly when showing the draft",
    "parallel": "runs for different tickets are independent and may run in parallel",
    "rerun": "you can run step 3 again at any later point when a ticket needs imagery",
}

FILING_PHRASES = {
    "map_imagery": "`imagery` and its `visual` section go into its body",
    "no_false_claim": "never file a ticket that claims an asset that is not attached",
    "fallback_imagery": "the markdown file keeps each ticket's `imagery` and `visual` section",
}


def norm(text):
    return " ".join(text.lower().split())


def step(steps, n):
    start = steps.index(f"{n}. **")
    end = steps.find(f"{n + 1}. **", start)
    return steps[start:] if end == -1 else steps[start:end]


class CampaignSkillTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fm, cls.body = split_skill(SKILL.read_text(encoding="utf-8"))
        cls.body_lower = " ".join(cls.body.lower().split())

    def test_name(self):
        self.assertEqual(self.fm.get("name"), "campaign")

    def test_description(self):
        desc = self.fm.get("description", "").lower()
        for word in ("campaign", "marketing", "sales", "pitch", "copy"):
            with self.subTest(word=word):
                self.assertIn(word, desc)

    def test_phrases(self):
        for key, phrase in SKILL_PHRASES.items():
            with self.subTest(key=key):
                self.assertIn(phrase, self.body_lower)

    def test_sales_before_marketing(self):
        sales = self.body_lower.find("run `sales`")
        marketing = self.body_lower.find("run `marketing`")
        self.assertNotEqual(sales, -1)
        self.assertNotEqual(marketing, -1)
        self.assertLess(sales, marketing)

    def test_yes_before_filing(self):
        yes = self.body_lower.find("only on the user's explicit yes")
        plan = self.body_lower.find("file it with `engram:plan`")
        self.assertNotEqual(yes, -1)
        self.assertLess(yes, plan)

    def test_design_phrases_in_step_5(self):
        design = step(norm(section(self.body, "## Steps")), 5)
        for key, phrase in DESIGN_PHRASES.items():
            with self.subTest(key=key):
                self.assertIn(phrase, design)

    def test_filing_keeps_imagery(self):
        filing = step(norm(section(self.body, "## Steps")), 7)
        for key, phrase in FILING_PHRASES.items():
            with self.subTest(key=key):
                self.assertIn(phrase, filing)

    def test_designer_between_marketing_and_show(self):
        steps = norm(section(self.body, "## Steps"))
        marketing = steps.find("run `marketing`")
        check = steps.find("check each ticket with `imagery`")
        rounds = steps.find("step 2 first")
        assets = steps.find("its step 3 for each `imagery` ticket")
        show = steps.find("show the campaign draft")
        self.assertTrue(-1 < marketing < check < rounds < assets < show)

    def test_references_designer(self):
        refs = norm(section(self.body, "## References"))
        self.assertIn("`agents/designer.md`", refs)
        self.assertIn("`docs/design-schema.md`", refs)


if __name__ == "__main__":
    unittest.main()
