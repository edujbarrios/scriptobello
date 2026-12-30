"""Section shortcuts should reuse real anchors without polluting search."""
from pathlib import Path
import tempfile
import unittest

import scriptobello
from scriptobello.render import render_content
from scriptobello.source import parse_dsl


class SectionIndexTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "site.py"

    def test_fragment_resolution_and_search(self):
        self.path.write_text("""@runtime static
@toc off
@width reading
@section A & B
@section-index list
## A & B
@subsection Hidden
@heading-id 2 | start | <Start>
""", encoding="utf-8")
        html = scriptobello.render_pages(self.path)["index.html"]
        self.assertIn('class="layout is-reading"', html)
        index = html.split('<nav class="section-index"', 1)[1].split('</nav>', 1)[0]
        self.assertIn('href="#a-b">A &amp; B', index)
        self.assertIn('href="#a-b-2"', index)
        self.assertIn('href="#start">&lt;Start&gt;', index)
        self.assertNotIn("Hidden", index)
        self.assertNotIn("<script", html)
        self.assertEqual(scriptobello.validate(self.path), [])
        doc, _ = parse_dsl(self.path)
        item = render_content(doc, doc.pages[0], {})
        self.assertNotIn('class="section-index"', item.content)
        self.assertIn('class="section-index"', item.with_index())

    def test_native_localization_and_empty_page(self):
        self.path.write_text("""# @language es
# @page Inicio | /
# @section-index inline
# @section Guía
# @page Otra | /otra/
# @section-index list
# @hero Otra
""", encoding="utf-8")
        pages = scriptobello.render_pages(self.path, source_format="python")
        self.assertIn('data-style="inline" aria-label="Ir a la sección"', pages["index.html"])
        self.assertNotIn('<nav class="section-index"', pages["otra/index.html"])
        self.assertIn('class="toc"', pages["index.html"])

    def test_validation(self):
        for text in ("@section-index bad", "@section-index inline\n@section-index list",
                     "@card Test\n@section-index inline\n@end", "@width reading\n@page Home | /"):
            with self.subTest(text=text):
                self.path.write_text(text, encoding="utf-8")
                self.assertFalse(scriptobello.diagnose_document(self.path)["ok"])
