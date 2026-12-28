"""Keep the visual README examples in sync with their runnable files."""
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]


class ReadmeTests(unittest.TestCase):
    def test_examples_are_highlighted_python_and_match_sources(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        blocks = [match[1] for match in re.findall(r"^(`{3,})python\n(.*?)\n\1$", readme, re.M | re.S)]
        examples = sorted((ROOT / "examples").glob("readme_*.py"))
        examples.append(ROOT / "examples/components.py")
        examples.append(ROOT / "examples/executed_report.py")
        self.assertEqual(len(examples), 6)
        self.assertEqual(len(blocks), len(examples))
        for source in examples:
            with self.subTest(source=source.name):
                self.assertIn(source.read_text(encoding="utf-8").rstrip(), blocks)

    def test_all_readme_screenshots_are_present(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        images = re.findall(r"docs/images/[\w-]+\.png", readme)
        self.assertEqual(len(set(images)), 8)
        for image in images:
            with self.subTest(image=image):
                data = (ROOT / image).read_bytes()
                self.assertTrue(data.startswith(b"\x89PNG\r\n\x1a\n"))
                self.assertGreater(len(data), 1000)
