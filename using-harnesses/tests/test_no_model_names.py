"""The skills run with the models of the machine they are installed on, so no file may name one."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NAME = re.compile(r"\bgpt-\d|\bgemini[- ]\d|\bclaude-(?:opus|sonnet|haiku|fable)-"
                  r"|\b(?:Opus|Sonnet|Haiku|Fable|Astra|Luna|Terra|Sol)\b", re.I)


class NoModelNames(unittest.TestCase):
    def test_no_file_names_a_model(self):
        files = [path for skill in ("using-harnesses", "peer-debate", "call-doctor")
                 for path in sorted((ROOT / skill).rglob("*"))
                 if path.is_file() and path.suffix != ".pyc" and path != Path(__file__).resolve()]
        self.assertTrue(files)
        files += [path for path in [ROOT / "README.md"] if path.is_file()]
        found = [f"{path.relative_to(ROOT)}:{n}: {line.strip()[:100]}"
                 for path in files
                 for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
                 if NAME.search(line)]
        self.assertEqual(found, [], "models belong in this machine's models.conf")


if __name__ == "__main__":
    unittest.main()
