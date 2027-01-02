"""Keep the product README, concise quickstart and real screenshots in sync."""
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]


class ReadmeTests(unittest.TestCase):
    def test_examples_are_highlighted_python_and_match_sources(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn('align="right"', readme)
        self.assertIn("for humans and AI agents", readme)
        self.assertIn("pip install scriptobello", readme)
        self.assertIn("## Contribute", readme)
        self.assertIn("CC BY 4.0", readme)
        blocks = [match[1] for match in re.findall(r"^(`{3,})python\n(.*?)\n\1$", readme, re.M | re.S)]
        source = (ROOT / "examples/hello.py").read_text(encoding="utf-8").rstrip()
        self.assertEqual(blocks, [source])
        self.assertLessEqual(len(source.splitlines()), 20, "Keep the first example approachable")
        for macro in ("@python", "@metric", "@chart bar"):
            self.assertIn(macro, source)
        dashboard = (ROOT / "examples/dashboard_quickstart.py").read_text(encoding="utf-8")
        self.assertIn("examples/dashboard_quickstart.py", readme)
        for macro in ("@metric", "@chart donut", "@chart-series bar", "@footer", "@section Analysis and conclusions"):
            self.assertIn(macro, dashboard)
        self.assertIn("## Stable release and ongoing development", readme)
        self.assertIn("Unreleased", readme)

    def test_install_create_run_order_matches_website(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertLess(readme.index("pip install scriptobello"), readme.index("Create `report.py`"))
        self.assertLess(readme.index("Create `report.py`"), readme.index("Run it:"))
        homepage = (ROOT / "website/site.template").read_text(encoding="utf-8")
        guide = (ROOT / "website/content/start.md").read_text(encoding="utf-8")
        for text, create, run in ((homepage, "2. Create hello.py", "3. Run your website"),
                                  (guide, "2. Create your first document", "3. Run your website")):
            self.assertLess(text.index("pip install scriptobello"), text.index(create))
            self.assertLess(text.index(create), text.index(run))
            self.assertIn("python -m scriptobello hello.py", text)

    def test_all_readme_screenshots_are_present(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        images = re.findall(r"docs/images/[\w-]+\.png", readme)
        self.assertEqual(set(images), {"docs/images/project-atlas.png"})
        self.assertIn("## Quickstart", readme)
        self.assertIn("docs/images/architecture.svg", readme)
        for image in ("docs/images/project-atlas.png", "docs/images/quickstart-dark.png", "docs/images/quickstart-light.png",
                      "docs/images/quickstart-mobile.png"):
            with self.subTest(image=image):
                data = (ROOT / image).read_bytes()
                self.assertTrue(data.startswith(b"\x89PNG\r\n\x1a\n"))
                self.assertGreater(len(data), 1000)
