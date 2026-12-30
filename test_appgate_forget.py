"""Conception Zodiac's Remove button must not delete another app's key.

    python3 -m unittest test_appgate_forget -v

Loads the real assets/appgate.js and clicks Remove. Set APPGATE_JS to point
the same checks at an older copy of the script.
"""
import os
import pathlib
import subprocess
import unittest

HERE = pathlib.Path(__file__).resolve().parent


class AppgateForget(unittest.TestCase):
    def test_conception_zodiac_forget_leaves_other_keys(self):
        env = os.environ.copy()
        script = HERE / "test_appgate_forget.js"
        proc = subprocess.run(
            ["node", str(script)],
            cwd=HERE,
            env=env,
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("Access key survives Conception Zodiac forget", proc.stdout)
        self.assertIn("another app saved key survives", proc.stdout)
        self.assertIn("saved people survive", proc.stdout)
        self.assertIn("Canceled forget still removes the shared record", proc.stdout)


if __name__ == "__main__":
    unittest.main()
