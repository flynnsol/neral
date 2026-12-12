import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMMAND = ROOT / "commands" / "config.md"


def section(text, heading):
    start = text.index(heading)
    nxt = text.find("\n## ", start + len(heading))
    return text[start:] if nxt == -1 else text[start:nxt]


class ConfigCommandTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = COMMAND.read_text(encoding="utf-8")

    def test_no_precommit_or_installer(self):
        self.assertIsNone(re.search(r"precommit", self.text))
        self.assertNotIn("install_git_hook.py", self.text)

    def test_reviewer_subcommands(self):
        hint = next(l for l in self.text.splitlines() if l.startswith("argument-hint:"))
        self.assertIn("reviewer <@handle>", hint)
        self.assertIn("reviewer --global <@handle>", hint)
        self.assertIn("| `reviewer <@handle>` | Set `pr.reviewer` in `.neral/config.yml`", self.text)
        self.assertRegex(self.text, r"\| `reviewer --global <@handle>` \| Set `pr.reviewer` in the user-level")

    def test_reviewer_validation(self):
        rules = section(self.text, "## Rules for every write")
        self.assertIn("`reviewer` must be `@` followed by a GitHub handle", rules)
        self.assertIn("optionally followed by a name", rules)
        self.assertIn("@orca-bots Neral", rules)
        self.assertIn("org/team", rules)

    def test_show_view_sources(self):
        view = section(self.text, "## No arguments")
        self.assertIn("`pr.reviewer`", view)
        for source in ("`default`", "`user config`", "`.neral/config.yml`"):
            self.assertIn(source, view)

    def test_rule_five_global_exception(self):
        self.assertIn(
            "5. Never touch anything outside `.neral/`, except that `reviewer --global` writes the user-level config file.",
            self.text,
        )

    def test_init_asks_reviewer(self):
        init = section(self.text, "## `init`")
        self.assertIn("Ask four questions", init)
        self.assertIn("PR reviewer", init)
        self.assertIn("user-level value", init)
        self.assertIn("keeps inheriting", init)
        self.assertNotIn("git hook", init)

    def test_retired_hook_note(self):
        self.assertIn("# neral-git-hook", self.text)
        self.assertIn(".git/hooks/pre-commit", self.text)


if __name__ == "__main__":
    unittest.main()
