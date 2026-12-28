import tempfile
import unittest
from pathlib import Path

from scriptobello.source import read_document
from scriptobello.render import render_site


class LegalFooterTests(unittest.TestCase):
    def render(self, source, native=False):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "site.py"
            path.write_text(source, encoding="utf-8")
            doc, _ = read_document(path, "python" if native else "dsl")
            return dict(render_site(doc, {}))

    def test_localized_portable_links_and_escaping(self):
        pages = self.render("""@language es
@copyright 2026 | A & B
@rights Reserved
@license MIT
@terms /terms/
@privacy https://example.com/privacy
@cookies /terms/
@legal /terms/
@contact hello@example.com
@footer Existing footer
@page Home | /
Hello
@page Terms | /terms/
Terms
""")
        for html in pages.values():
            self.assertIn("© 2026 A &amp; B", html)
            self.assertIn("Términos y condiciones", html)
            self.assertIn("mailto:hello@example.com", html)
            self.assertIn("Existing footer", html)
            self.assertIn("Licencia: MIT", html)
        self.assertIn('href="terms/index.html"', pages[""])
        self.assertIn('href="index.html"', pages["terms"])

    def test_native_comments(self):
        html = self.render("# @copyright 2026 | Owner\n# Hello\n", native=True)[""]
        self.assertIn("© 2026 Owner", html)

    def test_unsafe_link(self):
        with self.assertRaises(ValueError):
            self.render("@terms javascript:alert(1)\nHello")

    def test_invalid_and_duplicate_macros(self):
        for source in ("@copyright Owner", "@rights A\n@rights B",
                       "@card Card\n@terms /terms/\n@end"):
            with self.subTest(source=source), self.assertRaises(ValueError):
                self.render(source)

    def test_existing_footer(self):
        html = self.render("@footer Original\nHello")[""]
        self.assertIn("<footer>Original</footer>", html)
