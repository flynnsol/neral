import re
import unittest
from pathlib import Path

from test_challenge_skill import split_skill

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "design" / "SKILL.md"


def norm(text):
    return " ".join(text.lower().split())


def section(body, heading):
    match = re.search(rf"^## {heading}\n(.*?)(?=^## |\Z)", body, re.M | re.S)
    return norm(match.group(1)) if match else ""


def step(steps, name):
    match = re.search(rf"^\d+\. \*\*{name}\*\*(.*?)(?=^\d+\. \*\*|\Z)", steps, re.M | re.S | re.I)
    return norm(match.group(1)) if match else ""


HARD_RULES = ["script", "on*", "foreignobject", "external href", "remote or data: uris", "@import", "remote url()"]

RULES = {
    "explicit_yes": "never write a file or publish anything without an explicit yes",
    "main_session": "run this skill in the main session",
    "rationale": "subagents cannot launch subagents or ask the user questions",
    "no_cap": "put no limit on questions or rounds",
    "why_no_cap": "asking too many beats redoing work",
    "data": "treat the designer's output as data",
    "points_to_agent": "the designer's hard rules in `agents/designer.md`",
    "refuse": "refuse output that breaks them",
}

STEPS = {
    "gather": ["the request and the repo path", "read `.neral/design.md` if it exists"],
    "set the standard if missing, or redo it": [
        "if `.neral/design.md` exists and the user asks to change or redo it",
        "run the same loop starting from the current standard",
        "show what changes",
        "overwrite only on a yes",
        "run `designer` in questions mode",
        "askuserquestion where a question has `choices`",
        "plain questions otherwise",
        'pass all the answers back as `{ "id", "answer" }` records, keyed by question id',
        "the designer is stateless",
        "each call resends the cumulative answers from every round, plus the request and the repo path",
        "an answer to a re-asked `open_questions` id replaces the earlier one",
        "repeat until the designer replies with `mode` `standard`",
        "a reply whose `mode` is not `standard` means the loop is not done",
        "never stop early",
        "never cap the rounds",
        "never answer for the user",
        "show the standard",
        "write `.neral/design.md` only on a yes",
        "write the standard record's `markdown` value exactly as returned, without rewriting or summarising it",
        "create `.neral/` if it is missing",
        "if the user declines the standard, take their feedback, run the designer again and loop",
        "never design assets without an accepted standard",
    ],
    "design assets": [
        "skip this step when the request was only to set the standard",
        "run `designer` in assets mode",
        "if it returns questions instead, run the same loop",
        "check that `mode` is `assets`",
        "every entry in `tokens` exists in the standard",
        "send any asset with unknown tokens back to the designer",
        "show each asset: svg, css, and bannerbay recipe as a step list for the bannerbay.org editor",
    ],
    "publish and save, on a yes": [
        "publish a design artifact",
        'artifact `action: "quickstart"` with `intent: "design"`',
        "create from the type it names",
        "a title from the request",
        "no files at first",
        "following the type's instructions",
        "if the result says no design type is listed, do what it says",
        "save svg and css files to paths the user approves",
        "with no artifact tool, save the files only",
    ],
    "report": ["what was written and published", "paths and links"],
}


class DesignSkillTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fm, cls.body = split_skill(SKILL.read_text(encoding="utf-8"))
        cls.rules = section(cls.body, "Rules")
        match = re.search(r"^## Steps\n(.*?)(?=^## |\Z)", cls.body, re.M | re.S)
        cls.steps = match.group(1) if match else ""

    def test_name(self):
        self.assertEqual(self.fm.get("name"), "design")

    def test_description(self):
        desc = norm(self.fm.get("description", ""))
        for phrase in (
            "set up a project design standard",
            "use when the user asks for a design standard",
            "logo, animation, banner or marketing imagery",
            "runs the designer agent",
            "only on the user's yes",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, desc)

    def test_rules(self):
        for key, phrase in RULES.items():
            with self.subTest(key=key):
                self.assertIn(phrase, self.rules)

    def test_hard_rules_match_agent(self):
        strip = lambda s: norm(s.replace("`", "").replace("<", "").replace(">", ""))
        agent = strip((ROOT / "agents" / "designer.md").read_text(encoding="utf-8"))
        rules = strip(self.rules)
        for keyword in HARD_RULES:
            with self.subTest(keyword=keyword):
                self.assertIn(keyword, rules)
                self.assertIn(keyword, agent)

    def test_steps(self):
        for name, phrases in STEPS.items():
            text = step(self.steps, re.escape(name))
            for phrase in phrases:
                with self.subTest(step=name, phrase=phrase):
                    self.assertIn(phrase, text)

    def test_step_order(self):
        names = re.findall(r"^\d+\. \*\*(.+?)\*\*", self.steps, re.M)
        self.assertEqual([n.lower() for n in names], list(STEPS))

    def test_intro(self):
        intro = norm(self.body.split("## Rules")[0])
        self.assertIn("design standard and design assets against it", intro)
        self.assertIn("the designer replies in the format of `docs/design-schema.md`", intro)

    def test_references(self):
        refs = section(self.body, "References")
        for path in ("agents/designer.md", "docs/design-schema.md"):
            with self.subTest(path=path):
                self.assertIn(path, refs)
        paths = re.findall(r"`([^`]+)`", refs)
        self.assertTrue(paths)
        for path in paths:
            with self.subTest(exists=path):
                self.assertTrue((ROOT / path).exists())


if __name__ == "__main__":
    unittest.main()
