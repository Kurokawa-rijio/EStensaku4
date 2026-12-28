import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tools.charcount import count_chars, check


class CharcountTests(unittest.TestCase):
    def test_count_newlines_and_spaces(self):
        self.assertEqual(count_chars("研究\r\n A　。"), 6)

    def test_boundaries(self):
        for limit, minimum in ((100, 90), (120, 108), (400, 360), (13, 12), (1, 1)):
            with self.subTest(limit=limit):
                self.assertEqual(check("", limit).minimum, minimum)
                self.assertFalse(check("あ" * (minimum - 1), limit).ok)
                self.assertTrue(check("あ" * minimum, limit).ok)
                self.assertTrue(check("あ" * limit, limit).ok)
                self.assertFalse(check("あ" * (limit + 1), limit).ok)

    def test_invalid_limit(self):
        for limit in (0, -1, 2.5, True):
            with self.subTest(limit=limit):
                with self.assertRaises(ValueError):
                    check("研究", limit)

    def test_cli_stdin_success(self):
        result = subprocess.run(
            [sys.executable, "-m", "tools.charcount", "10"],
            input="あ" * 9, text=True, capture_output=True,
        )
        self.assertEqual(result.returncode, 0)
        self.assertIn("9/10字 合格", result.stdout)

    def test_cli_stdin_failure(self):
        result = subprocess.run(
            [sys.executable, "-m", "tools.charcount", "10"],
            input="あ" * 11, text=True, capture_output=True,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("超過", result.stdout)

    def test_cli_file(self):
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "answer.txt"
            file.write_text("あ" * 9 + "\n", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, "-m", "tools.charcount", "10", str(file)],
                text=True, capture_output=True,
            )
        self.assertEqual(result.returncode, 0)
        self.assertIn("9/10字 合格", result.stdout)

    def test_cli_invalid_limit(self):
        result = subprocess.run(
            [sys.executable, "-m", "tools.charcount", "0"],
            input="あ", text=True, capture_output=True,
        )
        self.assertEqual(result.returncode, 2)


if __name__ == "__main__":
    unittest.main()
