from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import sys
import unittest

SCRIPT = Path(__file__).with_name("cargo_selection_contract.py")


def check(command, expected="core\nstore\n"):
    with TemporaryDirectory() as folder:
        names = Path(folder) / "expected.txt"
        step = Path(folder) / "command.txt"
        names.write_text(expected, encoding="utf-8")
        step.write_text(command, encoding="utf-8")
        return subprocess.run([sys.executable, str(SCRIPT), str(names), str(step)],
                              capture_output=True, text=True)


class ContractTest(unittest.TestCase):
    def test_order_and_flags_do_not_matter(self):
        self.assertEqual(check("cargo test --package=store --all-features -pcore").returncode, 0)

    def test_missing_and_unexpected(self):
        result = check("cargo test -p core -p cli")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout.splitlines(), ["missing: store", "unexpected: cli"])

    def test_ignore_harness_options(self):
        self.assertEqual(check("cargo test -p core -p store -- --package ghost").returncode, 0)

    def test_multiline(self):
        self.assertEqual(check("cargo test -p core " + chr(92) + "\n  -p store").returncode, 0)

    def test_unsupported_expressions(self):
        for command in ("cargo test --workspace", "cargo test -p $PACKAGES",
                        "cargo test -p core && cargo test -p store", "cargo test -p"):
            with self.subTest(command=command):
                self.assertEqual(check(command).returncode, 2)


if __name__ == "__main__":
    unittest.main()
