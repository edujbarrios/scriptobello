"""Accessible resource lists, content banners and page spacing."""
from pathlib import Path
import tempfile
import unittest

import scriptobello


class ResourceLayoutTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.source = Path(directory.name) / "web.py"

    def render(self, source, **kwargs):
        self.source.write_text(source, encoding="utf-8")
        return scriptobello.render_pages(self.source, **kwargs)

    def test_resource_links_safe_and_portable(self):
        pages = self.render("""@runtime static
@download-source source.py
@page Home | /
@link-list Resources & examples
@link-item <Guide> | /docs/#intro | Read & learn.
@link-item Download source | /source.py
@end
@page Docs | /docs/
@section Intro
@link-list More
@link-item Home | / | Return to start.
@end
""")
        html = pages["index.html"]
        self.assertIn('<nav class="resource-nav" aria-label="Resources &amp; examples"><ul>', html)
        self.assertIn('href="docs/index.html#intro"', html)
        self.assertIn('&lt;Guide&gt;', html)
        self.assertIn('Read &amp; learn.', html)
        self.assertIn('href="source.py" download', html)
        self.assertIn('aria-hidden="true">→', html)
        self.assertIn('href="../index.html"', pages["docs/index.html"])
        self.assertNotIn("<script", html)
        self.assertEqual(scriptobello.validate(self.source), [])

    def test_banner_content_and_page_density(self):
        pages = self.render("""@page Home | /
@page-density compact
@banner Learn <Python> | accent
A **quick** introduction.
@actions
@button Guide | /docs/
@end
@end
@page Docs | /docs/
@banner Note
A regular banner.
@end
""")
        home, docs = pages["index.html"], pages["docs/index.html"]
        self.assertIn('data-density="compact"', home)
        self.assertIn('class="content-banner" data-tone="accent"', home)
        self.assertIn('Learn &lt;Python&gt;', home)
        self.assertIn('<strong>quick</strong>', home)
        self.assertIn('href="docs/index.html"', home)
        self.assertIn('data-density="comfortable"', docs)
        self.assertIn('class="content-banner" data-tone="neutral"', docs)
        self.assertEqual([p["density"] for p in scriptobello.inspect_document(self.source)["pages"]], ["compact", "comfortable"])

    def test_component_titles_never_override_document_title(self):
        pages = self.render("""@title My site
@page Home | /
@banner Banner label
Text.
@end
@page Guide | /guide/
@accordion Settings
@panel Panel label
Text.
@end
@end
""")
        self.assertEqual(scriptobello.inspect_document(self.source)["title"], "My site")
        for html in pages.values():
            self.assertIn("· My site</title>", html)
            self.assertIn('>My site</a>', html)

    def test_native_comment_mode_and_schema(self):
        html = self.render("# @page-density compact\n# @banner Notice\n# Details.\n# @end\n# @link-list Links\n# @link-item Example | https://example.com\n# @end",
                           source_format="python")["index.html"]
        self.assertIn('class="resource-link"', html)
        self.assertIn('class="content-banner"', html)
        schema = {entry["name"]: entry for entry in scriptobello.get_schema()["macros"]}
        for name in ("banner", "link-list", "link-item", "page-density"):
            self.assertTrue(schema[name]["native_example"].startswith("# @" + name))

    def test_validation(self):
        for text in ("@link-item Orphan | /", "@link-list Resources\n@end",
                     "@link-list Resources\nParagraph.\n@end",
                     "@link-list Resources\n@link-item Missing\n@end",
                     "@link-list Resources\n@link-item Bad | javascript:alert(1)\n@end",
                     "@banner Title | unknown\nText.\n@end", "@banner Title\n@end",
                     "@page-density tiny", "@page-density compact\n@page Home | /\nText.",
                     "@card Card\n@page-density compact\n@end"):
            with self.subTest(text=text):
                self.source.write_text(text, encoding="utf-8")
                report = scriptobello.diagnose_document(self.source)
                self.assertFalse(report["ok"], report)
                self.assertFalse(report["executed"])


if __name__ == "__main__":
    unittest.main()
