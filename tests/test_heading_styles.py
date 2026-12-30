"""Page-specific hero styles, heading macros and accessible anchor links."""
from html.parser import HTMLParser
import json
from pathlib import Path
import tempfile
import unittest

import scriptobello


class _Links(HTMLParser):
    def __init__(self, value):
        super().__init__()
        self.anchors = []
        self.ids = []
        self.feed(value)

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if "id" in values:
            self.ids.append(values["id"])
        if tag == "a" and values.get("class") == "heading-anchor":
            self.anchors.append(values)


class HeadingStylesTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.source = Path(directory.name) / "web.py"

    def render(self, value, **kwargs):
        self.source.write_text(value, encoding="utf-8")
        return scriptobello.render_pages(self.source, **kwargs)

    def test_styles_are_page_specific_and_default_is_panel(self):
        pages = self.render("""@page Home | /
@hero-style banner
@hero Home headline
@page Guide | /guide/
@hero-style minimal
@hero Guide headline
@page Report | /report/
@hero Report headline
""")
        self.assertIn('<section class="hero" data-style="banner">', pages["index.html"])
        self.assertIn('<section class="hero" data-style="minimal">', pages["guide/index.html"])
        self.assertIn('<section class="hero">', pages["report/index.html"])
        info = scriptobello.inspect_document(self.source)
        self.assertEqual([page["hero_style"] for page in info["pages"]], ["banner", "minimal", "panel"])

    def test_headings_descriptions_and_unique_links(self):
        html = self.render("""@language es
@heading-links on
@hero Intro
@heading 2 | Café | **Useful** context
@subsection Café | <unsafe>
@heading 4 | Details
### Café
""")["index.html"]
        self.assertIn('<h2 id="cafe">Café</h2>', html)
        self.assertIn('<h3 id="cafe-2">Café</h3>', html)
        self.assertIn('<h3 id="cafe-3">Café</h3>', html)
        self.assertIn('<h4 id="details">Details</h4>', html)
        self.assertIn('<p class="heading-description"><strong>Useful</strong> context</p>', html)
        self.assertIn('&lt;unsafe&gt;', html)
        links = _Links(html)
        self.assertEqual([link["href"] for link in links.anchors], ["#cafe", "#cafe-2", "#details", "#cafe-3"])
        self.assertEqual(links.anchors[0]["aria-label"], "Enlace a la sección: Café")
        self.assertEqual(len(set(links.ids)), len(links.ids))
        self.assertEqual(scriptobello.validate(self.source), [])
        data = html.split('<script id="site-search-data" type="application/json">')[1].split('</script>')[0]
        self.assertIn("Useful context", " ".join(entry["excerpt"] for entry in json.loads(data)))
        self.assertTrue(scriptobello.inspect_document(self.source)["pages"][0]["heading_links"])

    def test_static_native_and_opt_out(self):
        pages = self.render("""# @runtime static
# @page Home | /
# @heading-links on
# @heading 2 | Title | Description
# @page Other | /other/
# @heading 2 | No link
""", source_format="python")
        self.assertTrue(_Links(pages["index.html"]).anchors)
        self.assertNotIn("<script", pages["index.html"])
        self.assertFalse(_Links(pages["other/index.html"]).anchors)

    def test_section_style_is_page_specific_and_native(self):
        pages = self.render("""# @runtime static
# @page Home | /
# @section-style accent
# @heading-links on
# @section One
# @page Other | /other/
# @section-style plain
# @heading 2 | Two | Context
# @page Default | /default/
# @section Three
""", source_format="python")
        for route, style, title in (("index.html", "accent", "One"),
                                    ("other/index.html", "plain", "Two"),
                                    ("default/index.html", "line", "Three")):
            html = pages[route]
            self.assertIn(f'data-section-style="{style}"', html)
            self.assertIn(f'<h2 id="{title.lower()}">{title}</h2>', html)
            self.assertNotIn("<script", html)
        self.assertEqual([page["section_style"] for page in
                          scriptobello.inspect_document(self.source)["pages"]],
                         ["accent", "plain", "line"])
        self.assertEqual(scriptobello.validate(self.source), [])

    def test_invalid_macros_have_source_line(self):
        for invalid in ("@hero-style wrong", "@heading-links maybe", "@heading 1 | No",
                        "@heading 3 | | Description", "@subsection | Description",
                        "@card Box\n@heading-links on\n@end",
                        "@hero-style banner\n@page Home | /", "@section-style unknown",
                        "@card Box\n@section-style accent\n@end",
                        "@section-style plain\n@page Home | /"):
            with self.subTest(invalid=invalid):
                self.source.write_text(invalid, encoding="utf-8")
                with self.assertRaisesRegex(ValueError, r"web.py:\d+:"):
                    scriptobello.inspect_document(self.source)


if __name__ == "__main__":
    unittest.main()
