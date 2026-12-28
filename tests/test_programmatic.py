"""Public Python API tests; no execution or file-writing surprises."""
from pathlib import Path
import tempfile
import unittest

import scriptobello
from scriptobello.theme import contrast


class ProgrammaticTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.source = self.root / "web.py"

    def test_in_memory_render_and_validation_never_execute(self):
        marker = self.root / "executed"
        self.source.write_text(f"""@page Home | /
@hero Hello
@python
from pathlib import Path
Path({str(marker)!r}).touch()
@end
@metric count | Count
@button Guide | /docs/
@page Guide | /docs/
@hero Guide
""", encoding="utf-8")
        pages = scriptobello.render_pages(self.source, namespace={"count": 42})
        self.assertEqual(list(pages), ["index.html", "docs/index.html"])
        self.assertIn('class="metric-value">42', pages["index.html"])
        self.assertEqual(scriptobello.validate(self.source, namespace={"count": 42}), [])
        self.assertFalse(marker.exists())
        self.assertEqual(list(self.root.iterdir()), [self.source])

    def test_link_issues_and_syntax_errors(self):
        self.source.write_text("@hero Home\n@button Missing | /missing/", encoding="utf-8")
        self.assertTrue(scriptobello.validate(self.source))
        self.assertEqual(scriptobello.validate(self.source, links=False), [])
        self.source.write_text("@hero Home\n@python\ninvalid !!!\n@end", encoding="utf-8")
        with self.assertRaises(SyntaxError):
            scriptobello.render_pages(self.source)

    def test_init_and_palette(self):
        path = scriptobello.init_document(self.source, template="docs", color="#40e0d0", source_format="python")
        self.assertEqual(path, self.source.resolve())
        self.assertIn("#40E0D0", path.read_text(encoding="utf-8"))
        with self.assertRaises(FileExistsError):
            scriptobello.init_document(path)
        for dark in (True, False):
            colors = scriptobello.generate_palette("#40e0d0", dark=dark)
            self.assertEqual(colors["seed"], "#40E0D0")
            self.assertGreaterEqual(contrast(colors["accent"], colors["surface"]), 4.5)
            self.assertIn("syntax-property", colors)


if __name__ == "__main__":
    unittest.main()
