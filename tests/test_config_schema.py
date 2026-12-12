import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = ROOT / "docs" / "config-schema.md"
TEMPLATE = ROOT / "templates" / "config.yml"


class ConfigSchemaTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = SCHEMA.read_text(encoding="utf-8")
        cls.template = TEMPLATE.read_text(encoding="utf-8")

    def test_pr_reviewer_row(self):
        row = next(
            (l for l in self.schema.splitlines() if l.startswith("| `pr.reviewer`")),
            None,
        )
        self.assertIsNotNone(row, "missing `pr.reviewer` row")
        cells = [c.strip() for c in row.strip("|").split("|")]
        self.assertEqual(cells[1], "string")
        self.assertIn("@<handle>", cells[2])
        self.assertEqual(cells[3], "unset")

    def test_pr_reviewer_allows_bot_name(self):
        self.assertIn('"@orca-bots Neral"', self.schema)

    def test_user_level_config(self):
        self.assertIn("~/.config/neral/config.yml", self.schema)
        self.assertIn("$XDG_CONFIG_HOME/neral/config.yml", self.schema)

    def test_precedence_order(self):
        rule = next(
            (l for l in self.schema.splitlines() if l.startswith("| Config precedence")),
            None,
        )
        self.assertIsNotNone(rule, "missing Config precedence rule")
        repo = rule.index(".neral/config.yml")
        user = rule.index("~/.config/neral/config.yml")
        defaults = rule.index("built-in defaults")
        self.assertLess(repo, user)
        self.assertLess(user, defaults)

    def test_template_has_pr_reviewer_example(self):
        self.assertIn('#   reviewer: "@your-reviewer"', self.template)

    def test_no_precommit_key(self):
        for name, text in (("schema", self.schema), ("template", self.template)):
            with self.subTest(file=name):
                self.assertIsNone(re.search(r"precommit", text))


if __name__ == "__main__":
    unittest.main()
