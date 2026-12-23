"""Offline configuration regressions for neutral model selection."""
import importlib.util
import re
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/models_conf.py"
SPEC = importlib.util.spec_from_file_location("harness_models_conf", SCRIPT)
models = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(models)


class ModelConfigTests(unittest.TestCase):
    def test_valid_model_ids_are_not_blocked_by_personal_policy(self):
        with tempfile.TemporaryDirectory() as temp:
            config = Path(temp) / "models.conf"
            for model in ("gpt-x.1", "vendor/custom-model"):
                with self.subTest(model=model):
                    config.write_text(f"CODEX_MODEL={model}\n", encoding="utf-8")
                    values, sources = models.load(config)
                    self.assertEqual(values["CODEX_MODEL"], model)
                    self.assertEqual(sources["CODEX_MODEL"], "file")

    def load(self, content):
        with tempfile.TemporaryDirectory() as temp:
            config = Path(temp) / "models.conf"
            config.write_bytes(content)
            return models.load(config)[0]

    def test_no_model_is_built_in(self):
        values = self.load(b"")
        self.assertEqual(values, models.DEFAULTS)
        for key in ("CODEX_MODEL", "CLAUDE_MODEL"):
            with self.assertRaisesRegex(models.ConfigError, f"{key} is not set"):
                models.need(values, key)

    def test_unfilled_example_is_refused_and_a_filled_one_matches_the_effort_defaults(self):
        example = (SCRIPT.parents[1] / "references/models.conf.example").read_text(encoding="utf-8")
        with self.assertRaises(models.ConfigError):
            self.load(example.encode())
        filled = re.sub(r"(?m)=<.*>$", "=vendor/m", example)
        self.assertEqual(self.load(filled.encode()),
                         models.DEFAULTS | {"CODEX_MODEL": "vendor/m", "CLAUDE_MODEL": "vendor/m"})

    def test_a_key_set_twice_is_refused(self):
        with self.assertRaisesRegex(models.ConfigError, "CODEX_MODEL is set twice"):
            self.load(b"CODEX_MODEL=a\nCODEX_MODEL=b\n")

    def test_windows_byte_order_mark_is_accepted(self):
        self.assertEqual(self.load(b"\xef\xbb\xbfCODEX_MODEL=a\r\n")["CODEX_MODEL"], "a")


if __name__ == "__main__":
    unittest.main()
