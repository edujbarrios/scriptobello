import tempfile
import unittest
from pathlib import Path
from scriptobello.source import read_document
from scriptobello.render import render_site


class SEOTests(unittest.TestCase):
    def render(self, source):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "site.py"
            path.write_text(source, encoding="utf-8")
            doc, _ = read_document(path, "dsl")
            return dict(render_site(doc, {}))[""]

    def test_metadata(self):
        html = self.render('@seo-title A & B\n@seo-description A "quote"\n@seo-image https://example.com/image.png\nHello')
        self.assertIn('property="og:title" content="A &amp; B"', html)
        self.assertIn('name="description" content="A &quot;quote&quot;"', html)
        self.assertIn('property="og:image" content="https://example.com/image.png"', html)

    def test_invalid_image(self):
        for url in ("javascript:alert(1)", "/image.png"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                self.render("@seo-image " + url + "\nHello")

    def test_opt_in(self):
        self.assertNotIn('property="og:title"', self.render("Hello"))
