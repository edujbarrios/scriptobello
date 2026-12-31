"""Keep the concise README and dashboard examples in sync with their runnable files."""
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
        # Keep the prose concise while demonstrating a realistic Python report.
        self.assertLessEqual(len(source.splitlines()), 40)
        self.assertLessEqual(len(readme.splitlines()), 150)
        for macro in ("@copyright", "@metric", "@chart bar", "@chart donut",
                      "@chart-series line", "@download-data", "@footer"):
            self.assertIn(macro, source)
        for marker in ("img.shields.io/pypi/v/scriptobello", "pypi/pyversions/scriptobello",
                       "actions/workflows/ci.yml/badge.svg", "docs-Vercel",
                       "## Why ScriptoBello?", "## How it is built", "## Join the community"):
            self.assertIn(marker, readme)
        self.assertTrue((ROOT / "CONTRIBUTING.md").is_file())
        website = (ROOT / "website/scriptobello_web.py").read_text(encoding="utf-8")
        self.assertIn("@hero Hello, Python!", website)
        dashboard = ROOT / "examples/dashboard_quickstart.py"
        self.assertIn("examples/dashboard_quickstart.py", readme)
        self.assertIn(dashboard.read_text(encoding="utf-8").rstrip(), website)

    def test_install_create_run_order_matches_website(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertLess(readme.index("pip install scriptobello"), readme.index("**2. Create"))
        self.assertLess(readme.index("**2. Create"), readme.index("**3. Run"))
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
        self.assertEqual(set(images), {"docs/images/readme-quickstart-desktop.png"})
        self.assertIn("## See it in action with an example", readme)
        source = (ROOT / "examples/readme_quickstart.py").read_text(encoding="utf-8").rstrip()
        code = f"```python\n{source}\n```\n\n"
        self.assertRegex(readme.split(code, 1)[1],
                         r"^!\[[^\]]+\]\(https://raw\.githubusercontent\.com/"
                         r"edujbarrios/scriptobello/main/docs/images/readme-quickstart-desktop\.png\)"
                         r"\n\n\*\*3\. Run it yourself\*\*")
        for image in ("docs/images/readme-quickstart-desktop.png", "docs/images/quickstart-dark.png", "docs/images/quickstart-light.png",
                      "docs/images/quickstart-mobile.png"):
            with self.subTest(image=image):
                data = (ROOT / image).read_bytes()
                self.assertTrue(data.startswith(b"\x89PNG\r\n\x1a\n"))
                self.assertGreater(len(data), 1000)
