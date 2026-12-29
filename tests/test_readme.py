"""Keep the visual README examples in sync with their runnable files."""
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]


class ReadmeTests(unittest.TestCase):
    def test_examples_are_highlighted_python_and_match_sources(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn('align="right"', readme)
        self.assertIn("For humans and AI agents", readme)
        self.assertIn("pip install scriptobello", readme)
        self.assertIn("Contributions are welcome", readme)
        self.assertIn("CC BY 4.0", readme)
        blocks = [match[1] for match in re.findall(r"^(`{3,})python\n(.*?)\n\1$", readme, re.M | re.S)]
        example = ROOT / "examples/readme_quickstart.py"
        self.assertEqual(len(blocks), 1)
        source = example.read_text(encoding="utf-8").rstrip()
        self.assertEqual(blocks[0], source)
        for macro in ("@section Overview", "@section Monthly activity", "@metric", "@chart bar"):
            self.assertIn(macro, source)
        self.assertIn(source, (ROOT / "website/scriptobello_web.py").read_text(encoding="utf-8"))

    def test_all_readme_screenshots_are_present(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        images = re.findall(r"docs/images/[\w-]+\.png", readme)
        self.assertEqual(set(images), {"docs/images/quickstart-dark.png",
                                       "docs/images/quickstart-light.png",
                                       "docs/images/quickstart-mobile.png"})
        for image in images:
            with self.subTest(image=image):
                data = (ROOT / image).read_bytes()
                self.assertTrue(data.startswith(b"\x89PNG\r\n\x1a\n"))
                self.assertGreater(len(data), 1000)
