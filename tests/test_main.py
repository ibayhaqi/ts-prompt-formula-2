import os
import stat
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import main


class TestFormula(unittest.TestCase):
    def test_length_bounds(self):
        self.assertGreaterEqual(len(main.FORMULA), 1)
        self.assertLessEqual(len(main.FORMULA), 1000)

    def test_not_only_whitespace(self):
        self.assertTrue(main.FORMULA.strip())

    def test_placeholders_present(self):
        self.assertIn("{{APP}}", main.FORMULA)
        self.assertIn("{{STACK}}", main.FORMULA)
        self.assertIn("{{COMMANDS}}", main.FORMULA)

    def test_v2_key_phrases_present(self):
        for phrase in (
            "acceptance checks",
            "failure table",
            "proof table",
            "Hostile reread",
            "noUncheckedIndexedAccess",
            "Never fake green",
        ):
            self.assertIn(phrase, main.FORMULA)

    def test_self_check_rejects_missing_beats(self):
        for phrase in ("failure table", "proof table", "Hostile reread"):
            broken = main.FORMULA.replace(phrase, "removed")
            with self.assertRaises(AssertionError):
                main.self_check(broken)
        broken = main.FORMULA.replace("{{COMMANDS}}", "commands")
        with self.assertRaises(ValueError):
            main.self_check(broken)

    def test_validate_accepts_formula(self):
        main.validate(main.FORMULA)  # must not raise

    def test_validate_rejects_bad_text(self):
        with self.assertRaises(ValueError):
            main.validate("")
        with self.assertRaises(ValueError):
            main.validate("   ")
        with self.assertRaises(ValueError):
            main.validate("x" * 1001)


class TestOutput(unittest.TestCase):
    def _run(self, out_dir):
        env = dict(os.environ, MAKEFUN_OUTPUT_DIR=out_dir)
        result = subprocess.run(
            [sys.executable, os.path.join(os.path.dirname(__file__), "..", "main.py")],
            env=env,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        path = os.path.join(out_dir, "entry.txt")
        with open(path, "rb") as fh:
            return path, fh.read()

    def test_deterministic_0644_output(self):
        with tempfile.TemporaryDirectory() as d1, tempfile.TemporaryDirectory() as d2:
            path1, data1 = self._run(os.path.join(d1, "out"))
            path2, data2 = self._run(os.path.join(d2, "out"))
            self.assertEqual(data1, data2)
            self.assertEqual(data1, (main.FORMULA + "\n").encode("utf-8"))
            mode = stat.S_IMODE(os.stat(path1).st_mode)
            self.assertEqual(mode, 0o644)


if __name__ == "__main__":
    unittest.main()
