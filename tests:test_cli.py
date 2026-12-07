import tempfile
import unittest
from pathlib import Path

from devflow_cli.cli import main


class TestDevflowCLI(unittest.TestCase):
    def test_doctor_command(self):
        exit_code = main(["doctor"])
        self.assertEqual(exit_code, 0)

    def test_env_check_passes_when_keys_match(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            example = tmp / ".env.example"
            env = tmp / ".env"
            example.write_text("API_KEY=\nDATABASE_URL=\n", encoding="utf-8")
            env.write_text("API_KEY=secret\nDATABASE_URL=postgres://localhost/db\n", encoding="utf-8")

            exit_code = main(["env-check", "--example", str(example), "--env", str(env)])
            self.assertEqual(exit_code, 0)

    def test_env_check_fails_when_key_missing(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            example = tmp / ".env.example"
            env = tmp / ".env"
            example.write_text("API_KEY=\nSECRET_TOKEN=\n", encoding="utf-8")
            env.write_text("API_KEY=secret\n", encoding="utf-8")

            exit_code = main(["env-check", "--example", str(example), "--env", str(env)])
            self.assertEqual(exit_code, 1)


if __name__ == "__main__":
    unittest.main()