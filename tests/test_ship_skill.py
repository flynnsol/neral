import unittest
from pathlib import Path

from test_challenge_skill import split_skill
from test_designer import section

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "ship" / "SKILL.md"

SKILL_PHRASES = {
    "message_format": "docs/message-format.md",
    "amend_on_yes": "amend only on the user's yes, and only if the branch is not yet pushed",
    "confirm_push": "before the first push in a session, confirm with the user",
    "push": "`git push -u origin <branch>`",
    "no_force": "never force-push",
    "pr_create": "`gh pr create --base <default branch> --head <branch>`",
    "pr_sections": "`## outcome`, `## changes` and `ticket:`",
    "footer": "if the user's instructions give a pr footer or attribution line, append it",
    "repo_config": "repo `.neral/config.yml`",
    "xdg": "`$xdg_config_home/neral/config.yml`",
    "home": "`~/.config/neral/config.yml`",
    "pr_comment": "`gh pr comment <n>`",
    "comment_text": "`<reviewer> please review with neral:review pr <n>`",
    "no_reviewer": "if none is set, skip the comment",
    "how_to_set": "`/neral:config reviewer @handle`",
    "global": "`--global`",
    "report_url": "report the pr url",
    "never_merge": "never merge, never approve and never close the pr",
}


class ShipSkillTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fm, cls.body = split_skill(SKILL.read_text(encoding="utf-8"))
        cls.body_lower = " ".join(cls.body.lower().split())

    def test_name(self):
        self.assertEqual(self.fm.get("name"), "ship")

    def test_description(self):
        desc = self.fm.get("description", "").lower()
        for word in ("ship", "pr", "ticket", "review"):
            with self.subTest(word=word):
                self.assertIn(word, desc)

    def test_phrases(self):
        for key, phrase in SKILL_PHRASES.items():
            with self.subTest(key=key):
                self.assertIn(phrase, self.body_lower)

    def test_reviewer_lookup_order(self):
        repo = self.body_lower.find("repo `.neral/config.yml`")
        xdg = self.body_lower.find("`$xdg_config_home/neral/config.yml`")
        home = self.body_lower.find("`~/.config/neral/config.yml`")
        self.assertTrue(-1 < repo < xdg < home)

    def test_order_of_steps(self):
        steps = " ".join(section(self.body, "## Steps").lower().split())
        order = [
            steps.find("docs/message-format.md"),
            steps.find("git push -u origin"),
            steps.find("gh pr create"),
            steps.find("gh pr comment"),
            steps.find("report the pr url"),
        ]
        self.assertNotIn(-1, order)
        self.assertEqual(order, sorted(order))

    def test_references(self):
        refs = section(self.body, "## References")
        self.assertIn("`docs/message-format.md`", refs)
        self.assertIn("`docs/config-schema.md`", refs)


if __name__ == "__main__":
    unittest.main()
