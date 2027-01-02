from html.parser import HTMLParser
import json
from pathlib import Path
import tempfile
import types
import unittest

import scriptobello


class _Document(HTMLParser):
    def __init__(self, value):
        super().__init__()
        self.ids = []
        self.hrefs = []
        self.search = ""
        self._search = False
        self.feed(value)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if "href" in attrs:
            self.hrefs.append(attrs["href"])
        if attrs.get("id") == "site-search-data":
            self._search = True

    def handle_data(self, data):
        if self._search:
            self.search += data

    def handle_endtag(self, tag):
        if tag == "script":
            self._search = False


class PublishingTests(unittest.TestCase):
    def test_toc_search_unique_anchors_and_portable_links(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "site.py"
            source.write_text("""@title Site
@page Home | /
@section Café
Here is a [guide](/docs/intro/#start).
@section Café
Another section.
@page Guide | /docs/intro/
@section Start
Unique keyword and </script> literal.
@button Home | /
""")
            output = scriptobello.build(source, Path(directory) / "public")
            home_html = (output / "index.html").read_text()
            self.assertIn('<details class="toc-disclosure" open><summary>On this page</summary>', home_html)
            home = _Document(home_html)
            guide = _Document((output / "docs" / "intro" / "index.html").read_text())
            self.assertIn("cafe", home.ids)
            self.assertIn("cafe-2", home.ids)
            self.assertIn("#cafe-2", home.hrefs)
            self.assertIn("docs/intro/index.html#start", home.hrefs)
            self.assertIn("../../index.html", guide.hrefs)
            self.assertIn("docs/intro/index.html#start", [r["url"] for r in json.loads(home.search)])
            self.assertIn("Unique keyword and </script> literal.", home.search.replace("\\u003c", "<"))
            self.assertNotIn("</script>", home.search)

    def test_search_opt_out_is_per_page_not_access_control(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "site.py"
            source.write_text("""@title Example
@page Home | /
@hero Welcome
@button Terms | /terms/
@page Terms | /terms/ | hidden
@search off
@hero Distinct legal text
@page Notes | /notes/ | hidden
@hero Searchable notes
@page Guide | /guide/
@hero Find me
""", encoding="utf-8")
            pages = scriptobello.render_pages(source)
            for path, html in pages.items():
                with self.subTest(path=path):
                    index = _Document(html).search
                    records = json.loads(index)
                    self.assertFalse(any("terms/" in row["url"] or row["title"] == "Distinct legal text" for row in records))
                    self.assertTrue(any(row["title"] == "Searchable notes" for row in records))
                    self.assertTrue(any(row["title"] == "Find me" for row in records))
            self.assertIn("Distinct legal text", pages["terms/index.html"])
            self.assertEqual(scriptobello.validate(source), [])

    def test_more_results_is_localized_and_optional(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "site.py"
            for mode in ("interactive", "static"):
                source.write_text(f"@language es\n@runtime {mode}\n@hero Inicio", encoding="utf-8")
                html = scriptobello.render_pages(source)["index.html"]
                self.assertEqual('class="search-more"' in html, mode == "interactive")
                if mode == "interactive":
                    self.assertIn('aria-controls="site-search-list" hidden>Mostrar más resultados', html)

    def test_no_search_controls_when_all_pages_opt_out(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "site.py"
            source.write_text("@search off\n@hero Home", encoding="utf-8")
            html = scriptobello.render_pages(source)["index.html"]
            self.assertNotIn('id="site-search-input"', html)
            self.assertNotIn('id="site-search-data"', html)
            self.assertNotIn('id="site-search-runtime"', html)
            self.assertIn('id="theme-toggle"', html)
            self.assertFalse(scriptobello.inspect_document(source)["pages"][0]["searchable"])

    def test_directive_typo_uses_line_number_and_suggestion(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "site.py"
            source.write_text("@title Example\n@secton Typo", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, r":2: invalid directive @secton; did you mean @section"):
                scriptobello.inspect_document(source)
            source.write_text("@title Example\n@xyzzy Unknown", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, r":2: invalid directive @xyzzy"):
                scriptobello.inspect_document(source)

    def test_rich_autodoc_without_descriptor_execution(self):
        class Widget:
            """A useful widget."""
            def method(self, count: int = 3) -> str:
                """Create a summary."""
            @property
            def size(self):
                """Widget size."""
                raise AssertionError("documentation must not execute properties")
            @staticmethod
            def make(label: str) -> str:
                """Create a label."""
            @classmethod
            def load(cls, name: str):
                """Load an item."""
        module = types.ModuleType("example")
        module.__all__ = ["Widget"]
        module.Widget = Widget
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "docs.py"
            source.write_text("@autodoc example.Widget\n")
            output = scriptobello.build(source, Path(directory) / "public", namespace={"example": module})
            html = (output / "index.html").read_text()
            for value in ("Widget.method", "Widget.size", "Widget.make", "Widget.load", "Signature parameters",
                          "Class method", "Static method", "Return type", "count: int = 3", "Widget.load(name: str)"):
                self.assertIn(value, html)
            self.assertNotIn("Widget.method(self", html)

    def test_markup_callout_and_plot(self):
        class Figure:
            def savefig(self, file, **kwargs):
                file.write(b"\x89PNG\r\n\x1a\n" + b"test")
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "site.py"
            source.write_text("""# A heading
- First
- Second
*Emphasis* and [unsafe](javascript:alert)
> Quote
@callout tip | Make **progress**.
@plot fig | A chart
""")
            output = scriptobello.build(source, Path(directory) / "public", namespace={"fig": Figure()})
            html = (output / "index.html").read_text()
            for value in ("<li>First</li>", "<em>Emphasis</em>", "<blockquote><p>Quote</p></blockquote>",
                          'class="callout"', 'data:image/png;base64,', 'alt="A chart"'):
                self.assertIn(value, html)
            self.assertNotIn('href="javascript:', html)


if __name__ == "__main__":
    unittest.main()
