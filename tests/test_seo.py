"""Social preview regression tests from PR #2, adapted to current metadata."""
from pathlib import Path
import tempfile
import unittest

import scriptobello


class SEOTests(unittest.TestCase):
    def render(self, source, **kwargs):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "site.py"
            path.write_text(source, encoding="utf-8")
            return scriptobello.render_pages(path, **kwargs)

    def test_metadata(self):
        pages = self.render('@title Site\n@seo-title A & B\n@seo-description A "quote"\n'
                            '@seo-image https://example.com/image.png?a=1&b=2\n'
                            '@page Home | /\nHello\n@page Guide | /guide/\n'
                            '@page-description Local description\nGuide')
        for html in pages.values():
            self.assertIn('property="og:title" content="A &amp; B"', html)
            self.assertIn('name="description" content="A &quot;quote&quot;"', html)
            self.assertIn('property="og:image" content="https://example.com/image.png?a=1&amp;b=2"', html)
        self.assertIn('<title>Guide · Site</title>', pages["guide/index.html"])

    def test_canonical_and_page_description(self):
        html = self.render('@base-url https://example.com/docs/\n@seo-image https://example.com/social.png\n'
                           '@robots noindex\n@page Home | /\n@page-description Specific\nHello')["index.html"]
        self.assertEqual(html.count('property="og:title"'), 1)
        self.assertIn('href="https://example.com/docs/"', html)
        self.assertIn('property="og:description" content="Specific"', html)
        self.assertIn('name="robots" content="noindex, nofollow"', html)

    def test_page_social_overrides_and_fallbacks(self):
        pages = self.render("""@title Library
@seo-title Site preview
@seo-description Default description
@seo-image https://example.com/default.png
@page Home | /
@page-seo-title First & best
@page-seo-description First "description"
@page-seo-image https://example.com/first.png?a=1&b=2
Hello
@page Guide | /guide/
Guide
""")
        home, guide = pages["index.html"], pages["guide/index.html"]
        self.assertIn('property="og:title" content="First &amp; best"', home)
        self.assertIn('name="description" content="First &quot;description&quot;"', home)
        self.assertIn('property="og:image" content="https://example.com/first.png?a=1&amp;b=2"', home)
        self.assertIn('<title>Home · Library</title>', home)
        self.assertIn('property="og:title" content="Site preview"', guide)
        self.assertIn('name="description" content="Default description"', guide)
        self.assertIn('property="og:image" content="https://example.com/default.png"', guide)
        native = self.render("# @page-seo-title Native\n# Hello", source_format="python")["index.html"]
        self.assertIn('property="og:title" content="Native"', native)

    def test_browser_titles_and_indexing_are_independent(self):
        pages = self.render("""@title Library
@base-url https://example.com/
@page Home | /
@page-browser-title Start & learn
Home
@page Draft | /draft/
@page-robots noindex
@page-browser-title A "draft"
@page-seo-title Social draft
Draft
""")
        home, draft = pages["index.html"], pages["draft/index.html"]
        self.assertIn("<title>Start &amp; learn</title>", home)
        self.assertIn('property="og:title" content="Start &amp; learn"', home)
        self.assertNotIn('name="robots"', home)
        self.assertIn('<title>A "draft"</title>', draft.replace("&quot;", '"'))
        self.assertIn('property="og:title" content="Social draft"', draft)
        self.assertIn('name="robots" content="noindex, nofollow"', draft)
        self.assertIn('>Draft</a>', home)
        native = self.render("# @robots noindex\n# @page-robots index\n# Hi",
                             source_format="python")["index.html"]
        self.assertIn('name="robots" content="noindex, nofollow"', native)

    def test_invalid_image_and_duplicate(self):
        for directive in ("@seo-image javascript:alert(1)", "@seo-image /image.png",
                          "@seo-image https://user@example.com/a", "@seo-image https://example.com:bad/a",
                          "@seo-image https://example.com/a b",
                          "@seo-title A\n@seo-title B", "@card A\n@seo-title B\n@end",
                          "@page-seo-image /relative.png", "@page-seo-title A\n@page-seo-title B",
                          "@card A\n@page-seo-title B\n@end", "@page-seo-title A\n@page Home | /",
                          "@page-robots maybe", "@page-robots index\n@page-robots noindex",
                          "@page-browser-title A\n@page-browser-title B",
                          "@card A\n@page-robots noindex\n@end", "@page-browser-title A\n@page Home | /"):
            with self.subTest(directive=directive), self.assertRaises(ValueError):
                self.render(directive + "\nHello")

    def test_opt_in_and_native_comments(self):
        self.assertNotIn('property="og:title"', self.render("Hello")["index.html"])
        html = self.render("# @seo-title Native\n# Hello\n", source_format="python")["index.html"]
        self.assertIn('property="og:title" content="Native"', html)


if __name__ == "__main__":
    unittest.main()
