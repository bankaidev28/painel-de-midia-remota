from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class RepositoryHygieneTests(unittest.TestCase):
    def test_source_does_not_embed_machine_specific_device_settings(self):
        source = (ROOT / "src" / "painel_midia_remota.py").read_text(encoding="utf-8")
        forbidden_assignments = (
            r"(?m)^\s*PHONE\s*=",
            r"(?m)^\s*KDE_DEVICE\s*=",
            r"(?m)^\s*ANDROID_SERIAL\s*=\s*['\"][^'\"]+['\"]",
        )
        for pattern in forbidden_assignments:
            with self.subTest(pattern=pattern):
                self.assertIsNone(re.search(pattern, source))

    def test_example_config_is_generic(self):
        config = (ROOT / "config.example.json").read_text(encoding="utf-8")
        self.assertIn('"android_device": ""', config)
        self.assertNotRegex(config, r"\b\d{1,3}(?:\.\d{1,3}){3}\b")


if __name__ == "__main__":
    unittest.main()
