"""Responsive prose alignment, document defaults and accessible page navigation."""
from pathlib import Path
import tempfile
import unittest

import scriptobello


class ReadingLayoutTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.source = Path(directory.name) / "web.py"

    def write(self, text):
        self.source.write_text(text, encoding="utf-8")

    def test_global_and_page_override(self):
        self.write("""@text-align justify
@back-to-top on
@page Home | /
@hero A report
Longer text for the report.
@page Reference | /reference/
@page-text-align start
@hero Reference
Text.
@page Inherited | /inherited/
Text.
""")
        pages = scriptobello.render_pages(self.source)
        self.assertIn('data-text-align="justify"', pages["index.html"])
        self.assertIn('data-text-align="start"', pages["reference/index.html"])
        self.assertIn('data-text-align="justify"', pages["inherited/index.html"])
        self.assertIn('<a href="#main-content"><span aria-hidden="true">↑</span>Back to top</a>', pages["index.html"])
        self.assertEqual(scriptobello.validate(self.source), [])
        info = scriptobello.inspect_document(self.source)
        self.assertEqual(info["text_align"], "justify")
        self.assertTrue(info["back_to_top"])
        self.assertEqual([page["text_align"] for page in info["pages"]], ["justify", "start", "justify"])

    def test_default_and_script_free_spanish(self):
        self.write("@hero Home\nSome text")
        html = scriptobello.render_pages(self.source)["index.html"]
        self.assertIn('data-text-align="start"', html)
        self.assertNotIn('<div class="back-to-top">', html)
        self.write("""# @language es
# @runtime static
# @page-text-align justify
# @back-to-top on
# @hero Bienvenido
# Un párrafo.
""")
        html = scriptobello.render_pages(self.source, source_format="python")["index.html"]
        self.assertIn('data-text-align="justify"', html)
        self.assertIn('<a href="#main-content"><span aria-hidden="true">↑</span>Volver arriba</a>', html)
        self.assertNotIn("<script", html)
        self.assertEqual(scriptobello.validate(self.source), [])

    def test_reading_location_runtime_is_optional_and_reserves_id(self):
        for directive, present in (("", True), ("@runtime static\n", False), ("@toc off\n", False)):
            with self.subTest(directive=directive):
                self.write(directive + "@section Toc runtime\nText.\n@section Overview\nMore text.")
                html = scriptobello.render_pages(self.source)["index.html"]
                self.assertEqual('id="toc-runtime"' in html, present)
                self.assertIn('id="toc-runtime-2"', html)
                self.assertEqual(scriptobello.validate(self.source), [])
        self.write("@hero Home")
        self.assertNotIn('id="toc-runtime"', scriptobello.render_pages(self.source)["index.html"])

    def test_invalid_layout_settings(self):
        for text in ("@text-align center", "@page-text-align right", "@back-to-top maybe",
                     "@card Card\n@text-align justify\n@end",
                     "@card Card\n@back-to-top on\n@end",
                     "@page-text-align justify\n@page Home | /"):
            with self.subTest(text=text):
                self.write(text)
                report = scriptobello.diagnose_document(self.source)
                self.assertFalse(report["ok"], report)
                self.assertFalse(report["executed"])

    def test_schema_examples(self):
        macros = {entry["name"]: entry for entry in scriptobello.get_schema()["macros"]}
        for name in ("text-align", "page-text-align", "back-to-top"):
            self.assertIn("@" + name, macros[name]["example"])


if __name__ == "__main__":
    unittest.main()
