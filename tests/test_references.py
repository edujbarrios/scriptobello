"""Stable fragment IDs, depth-limited contents, and page-scoped footnotes."""
from pathlib import Path
import json
import re
import tempfile
import unittest

import scriptobello


class ReferencesTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.source = self.root / "web.py"

    def write(self, source):
        self.source.write_text(source, encoding="utf-8")

    def render(self, source, **kwargs):
        self.write(source)
        return scriptobello.render_pages(self.source, **kwargs)

    def test_runtime_ids_yield_to_headings_and_explicit_fragments(self):
        source = """@section FAQ runtime
@faq Questions
@question One
First.
@end
@question Two
Second.
@end
@end
@anchor data-table-runtime
@anchor data-table-runtime-2
@data-table records
@button FAQ | #faq-runtime
@button Data | #data-table-runtime
"""
        data = {"records": [{"x": 1}]}
        html = self.render(source, namespace=data)["index.html"]
        self.assertIn('<h2 id="faq-runtime">FAQ runtime</h2>', html)
        self.assertIn('<script id="faq-runtime-2">', html)
        self.assertIn('<script id="data-table-runtime-3">', html)
        self.assertEqual(scriptobello.validate(self.source, namespace=data), [])

    def test_explicit_ids_reserve_before_automatic_ids_and_are_portable(self):
        pages = self.render("""@title Library
@page Home | /
@button Guide | /guide/#install
@page Guide | /guide/
@heading-links on
@section Install
@heading-id 2 | install | New title | A description
@heading-id 3 | options | Options
@anchor contact
@button Local destination | #contact
""")
        guide = pages["guide/index.html"]
        self.assertIn('href="guide/index.html#install"', pages["index.html"])
        self.assertIn('<h2 id="install-2">Install</h2>', guide)
        self.assertIn('<h2 id="install">New title</h2>', guide)
        self.assertIn('<h3 id="options">Options</h3>', guide)
        self.assertIn('class="document-anchor" id="contact"', guide)
        self.assertIn('href="#install" aria-label="Link to section: New title"', guide)
        self.assertEqual(scriptobello.validate(self.source), [])
        info = scriptobello.inspect_document(self.source)["pages"][1]
        self.assertEqual(info["explicit_anchors"], ["contact", "install", "options"])

    def test_notes_first_reference_order_repeated_backlinks_and_escaping(self):
        html = self.render("""@language es
@section Notas
@footnote second | Second <unsafe>
@footnote first | **First** [guide](https://example.com/)
A reference[^first] and another[^second].
Again[^first].
""")["index.html"]
        self.assertIn('<a id="fnref-first" href="#fn-first" aria-label="Nota al pie 1">1</a>', html)
        self.assertIn('<a id="fnref-second" href="#fn-second" aria-label="Nota al pie 2">2</a>', html)
        self.assertIn('id="fnref-first-2" href="#fn-first"', html)
        self.assertLess(html.index('<li id="fn-first"'), html.index('<li id="fn-second"'))
        self.assertIn('href="#fnref-first-2" aria-label="Volver a la referencia 2 de la nota 1"', html)
        self.assertIn('<strong>First</strong> <a href="https://example.com/">guide</a>', html)
        self.assertIn("Second &lt;unsafe&gt;", html)
        self.assertIn('<h2 id="notas-al-pie">Notas al pie</h2>', html)
        self.assertEqual(scriptobello.validate(self.source), [])

    def test_footnotes_are_page_scoped_and_script_free(self):
        pages = self.render("""# @runtime static
# @page Home | /
# @footnote info | First note
# Reference[^info].
# @page Other | /other/
# @footnote info | Second note
# Reference[^info].
""", source_format="python")
        for html in pages.values():
            self.assertNotIn("<script", html)
            self.assertIn('aria-label="Footnote 1">1</a>', html)
        self.assertIn("First note", pages["index.html"])
        self.assertNotIn("Second note", pages["index.html"])
        self.assertIn("Second note", pages["other/index.html"])
        self.assertEqual(scriptobello.validate(self.source, source_format="python"), [])

    def test_markdown_references_in_body_only_and_id_collisions(self):
        html = self.render("""@anchor fn-info
@section Example
A paragraph[^info] and literal `[^unknown]`.
- Item[^info]
> Quote[^info]

| Column |
| --- |
| Cell[^info] |

```python
# [^unknown]
```
@footnote info | Information
""")["index.html"]
        self.assertEqual(html.count('class="footnote-ref"'), 4)
        self.assertIn('<li id="fn-info-2"', html)
        self.assertIn('<code>[^unknown]</code>', html)
        self.assertIn('href="#fnref-info-4"', html)
        self.assertEqual(scriptobello.validate(self.source), [])

    def test_toc_depth_does_not_change_ids_or_search(self):
        pages = self.render("""@page Home | /
@toc-depth 2
@section Top level
@subsection Lower level
@heading-id 4 | details | Details
@page Guide | /guide/
@heading 2 | Title
@heading 4 | Last
""")
        home = pages["index.html"]
        toc = home[home.index('<aside class="toc"'):home.index('</aside>')]
        self.assertIn('href="#top-level"', toc)
        self.assertNotIn('href="#lower-level"', toc)
        self.assertNotIn('href="#details"', toc)
        self.assertIn('<h3 id="lower-level">Lower level</h3>', home)
        self.assertIn('<h4 id="details">Details</h4>', home)
        entries = json.loads(re.search(r'<script id="site-search-data" type="application/json">(.*?)</script>', home).group(1))
        self.assertTrue(any(row["url"].endswith("#details") and row["title"] == "Details" for row in entries))
        self.assertIn('href="#last"', pages["guide/index.html"])
        self.assertEqual([p["toc_depth"] for p in scriptobello.inspect_document(self.source)["pages"]], [2, 4])

    def test_source_checks_and_render_errors(self):
        invalids = [
            "@anchor Main", "@anchor main-content", "@anchor 2bad", "@anchor a b",
            "@heading-id 1 | x | Title", "@heading-id 2 | x | ",
            "@anchor x\n@heading-id 2 | x | Title", "@footnote bad key | Text",
            "@footnote x | Text\n@footnote x | Other",
            "@card Box\n@footnote x | Text\n@end",
            "@toc-depth 5", "@toc-depth 2\n@page Home | /",
            "@card Box\n@toc-depth 2\n@end",
        ]
        for value in invalids:
            with self.subTest(value=value):
                self.write(value)
                with self.assertRaisesRegex(ValueError, r"web.py:\d+:"):
                    scriptobello.inspect_document(self.source)
        for value, error in [
            ("@section References\nReference[^missing].", "Unknown footnote"),
            ("@footnote unused | Text\nNo reference.", "unused footnote"),
            ("@page Home | /\n@footnote info | Text\nReference[^info].\n@page Other | /other/\nReference[^info].", "Unknown footnote"),
        ]:
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, error):
                    self.render(value)


if __name__ == "__main__":
    unittest.main()
