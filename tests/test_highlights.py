"""Portable highlight lists and authoring diagnostics."""
from pathlib import Path
import tempfile
import unittest

import scriptobello


class HighlightTests(unittest.TestCase):
    def render(self, source, **options):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "web.py"
            path.write_text(source, encoding="utf-8")
            return scriptobello.render_pages(path, **options)["index.html"]

    def test_static_markup(self):
        html = self.render("""@runtime static
@highlights A & B
@highlight **Format** | Portable `HTML`
@highlight <script> | A | B
@end""")
        self.assertIn('class="highlights"><h2 id="a-b">A &amp; B</h2><ul>', html)
        self.assertIn('<strong>Format</strong>', html)
        self.assertIn('Portable <code>HTML</code>', html)
        self.assertIn('&lt;script&gt;</strong><div>A | B</div>', html)
        self.assertNotIn('<script', html)

    def test_native_and_schema(self):
        html = self.render("# @highlights Summary\n# @highlight Speed | Fast\n# @end", source_format="python")
        self.assertIn("<li><strong>Speed</strong><div>Fast</div></li>", html)
        macros = {m["name"]: m for m in scriptobello.get_schema()["macros"]}
        for name in ("highlights", "highlight"):
            self.assertTrue(macros[name]["native_example"].startswith("# @" + name))

    def test_invalid_lists(self):
        for text in ("@highlight Outside | Invalid", "@highlights Test\n@end",
                     "@highlights Test\nPlain text\n@end", "@highlights Test\n@highlight No detail\n@end",
                     "@highlights Test\n@highlight | No label\n@end"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                self.render(text)
