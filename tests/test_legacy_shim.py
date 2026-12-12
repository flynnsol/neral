import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHIM = ROOT / "hooks" / "precommit_gate.py"


class LegacyShimTest(unittest.TestCase):
    def test_shim_exits_zero_silently(self):
        result = subprocess.run(["python3", str(SHIM)], input="", capture_output=True, text=True,
                                timeout=10)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertEqual(result.stderr, "")

    def test_hooks_json_does_not_reference_shim(self):
        text = (ROOT / "hooks" / "hooks.json").read_text(encoding="utf-8")
        self.assertNotIn("precommit_gate", text)


if __name__ == "__main__":
    unittest.main()
