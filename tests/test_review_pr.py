import unittest
from pathlib import Path

from test_challenge_skill import split_skill
from test_designer import section

ROOT = Path(__file__).resolve().parent.parent
REVIEW = ROOT / "skills" / "review"


def flat(text):
    return " ".join(text.lower().split())


PR_PHRASES = {
    "fetch": "`git fetch origin pull/<n>/head`",
    "worktree": "`git worktree add --detach <path> fetch_head`",
    "worktree_remove": "`git worktree remove <path>`",
    "pr_view": "`gh pr view <n> --json baserefname,headrefoid,body,author,url`",
    "diff": "`gh pr diff <n>`",
    "names": "`gh pr diff <n> --name-only`",
    "ticket_line": "`ticket:` line",
    "independent": "never the `## outcome` or `## changes` prose",
    "orca_fallback": "when the orca reply fails",
    "review_marker": "<!-- neral-review -->",
    "orca_note": "`orca bot reply --text <summary> --note <path>:<line>:<text>",
    "orca_limit": "up to 30 notes",
    "gh_review": "`gh api repos/{owner}/{repo}/pulls/<n>/reviews`",
    "commit_id": "`commit_id`",
    "comments": '`comments` = `[{path, line, side: "right", body}]`',
    "request_changes": "`request_changes` only when the verdict is `changes needed` and the reviewing account is not the pr author",
    "comment_event": "otherwise `comment`",
    "outside_diff": "not in the diff goes into the summary",
    "re_review": "since the last neral review's `commit_id`",
    "fallback": "fall back to the full diff",
    "never": "never pushes commits, approves, merges or closes the pr",
    "no_fix_loop": "never runs the fix loop",
}


class ReviewPrModeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fm, cls.skill = split_skill((REVIEW / "SKILL.md").read_text(encoding="utf-8"))
        cls.pr = flat((REVIEW / "pr.md").read_text(encoding="utf-8"))
        cls.pack = (REVIEW / "context-pack.md").read_text(encoding="utf-8")

    def test_description_mentions_pr_by_number(self):
        desc = self.fm.get("description", "").lower()
        self.assertIn("pr <n>", desc)
        self.assertIn("review pr 12", desc)

    def test_skill_pr_section(self):
        pr = flat(section(self.skill, "## PR mode"))
        for phrase in ("`neral:review pr <n>`", "[pr.md](pr.md)", "`gh pr diff <n>`", "no fix loop"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, pr)

    def test_pipeline_skips_fix_loop_in_pr_mode(self):
        pipeline = flat(section(self.skill, "## Pipeline"))
        self.assertIn("skipped in staged mode and pr mode", pipeline)

    def test_pr_phrases(self):
        for key, phrase in PR_PHRASES.items():
            with self.subTest(key=key):
                self.assertIn(phrase, self.pr)

    def test_context_pack_pr_mode(self):
        pr = flat(section(self.pack, "## PR mode"))
        for phrase in ("`gh pr diff <n>`", "`git worktree add`", "`ticket:` line", "[pr.md](pr.md)"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, pr)


if __name__ == "__main__":
    unittest.main()
