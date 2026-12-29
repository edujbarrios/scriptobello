"""Calendar dates, per-page metadata, and accessible breadcrumb links."""
from datetime import date
from pathlib import Path
import tempfile
import unittest
from xml.etree import ElementTree

import scriptobello
from scriptobello.document_meta import formatted_date, iso_date


class DocumentMetadataTests(unittest.TestCase):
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

    def test_section_dates_are_independent_and_localized(self):
        html = self.render("""@language es-ES
@section Instalación
@updated 2026-12-29
@published 2026-12-01
@section Uso
@updated 2024-02-29
@reviewed 2026-12-15 | Revisión <técnica>
""")["index.html"]
        self.assertIn('<time datetime="2026-12-29">29 de diciembre de 2026</time>', html)
        self.assertIn('<time datetime="2024-02-29">29 de febrero de 2024</time>', html)
        self.assertIn("Última modificación:", html)
        self.assertIn("Publicado:", html)
        self.assertIn("Revisión &lt;técnica&gt;:", html)
        first = html.index('<h2 id="instalacion">')
        second = html.index('<h2 id="uso">')
        self.assertIn('datetime="2026-12-29"', html[first:second])
        self.assertNotIn('datetime="2024-02-29"', html[first:second])
        self.assertIsNone(scriptobello.inspect_document(self.source)["pages"][0]["updated"])
        self.assertEqual(formatted_date(date(2026, 12, 29), "en-US"), "29 December 2026")
        self.assertEqual(iso_date("2024-02-29"), date(2024, 2, 29))

    def test_page_updated_sitemap_is_explicit_and_scoped(self):
        self.write("""@base-url https://example.com/docs
@page Home | /
@page-updated 2026-12-29
@hero Welcome
@hero Other header
@page Guide | /guide/
@page-updated 2026-12-20
@updated 2026-12-29
@page Notes | /notes/
@updated 2026-12-28
""")
        out = scriptobello.build(self.source, self.root / "site", strict=True)
        home = (out / "index.html").read_text(encoding="utf-8")
        guide = (out / "guide/index.html").read_text(encoding="utf-8")
        notes = (out / "notes/index.html").read_text(encoding="utf-8")
        self.assertEqual(home.count('data-kind="page-updated"'), 1)
        self.assertIn('datetime="2026-12-29"', home[home.index('<section class="hero">'):home.index('</section>')])
        self.assertIn('data-kind="page-updated"', guide)
        self.assertNotIn('data-kind="page-updated"', notes)
        self.assertEqual([p["updated"] for p in scriptobello.inspect_document(self.source)["pages"]],
                         ["2026-12-29", "2026-12-20", None])
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        entries = ElementTree.parse(out / "sitemap.xml").findall("s:url", ns)
        self.assertEqual({e.findtext("s:loc", namespaces=ns): e.findtext("s:lastmod", namespaces=ns)
                          for e in entries}, {"https://example.com/docs/": "2026-12-29",
                                             "https://example.com/docs/guide/": "2026-12-20",
                                             "https://example.com/docs/notes/": None})

    def test_breadcrumbs_portable_native_static_and_page_date_without_hero(self):
        pages = self.render("""# @runtime static
# @language es
# @page Home | /
# @hero Home
# @page Guide | /docs/guide/
# @page-updated 2026-12-29
# @breadcrumbs
# @crumb Inicio | /
# @crumb Guía <actual>
# @end
# @section Guía
# @updated 2026-12-29
""", source_format="python")
        html = pages["docs/guide/index.html"]
        self.assertIn('<nav class="breadcrumbs" aria-label="Ruta de navegación">', html)
        self.assertIn('<a href="../../index.html">Inicio</a>', html)
        self.assertIn('<span aria-current="page">Guía &lt;actual&gt;</span>', html)
        self.assertIn('aria-hidden="true">/</span>', html)
        self.assertLess(html.index('<nav class="breadcrumbs"'), html.index('data-kind="page-updated"'))
        self.assertLess(html.index('data-kind="page-updated"'), html.index('<h2 id="guia">'))
        self.assertNotIn("<script", html)
        self.assertEqual(scriptobello.validate(self.source, source_format="python"), [])
        self.assertNotIn('<nav class="breadcrumbs"', pages["index.html"])

    def test_invalid_macros_fail_before_execution(self):
        invalids = (
            "@updated 29/12/2026", "@published 2025-02-29", "@reviewed 2026-13-01",
            "@updated 2026-1-01", "@updated 2026-12-29 |",
            "@page-updated 2026-12-29 | Label",
            "@page-updated 2026-12-29\n@page-updated 2026-12-28",
            "@page-updated 2026-12-29\n@page Home | /",
            "@card Box\n@page-updated 2026-12-29\n@end",
            "@crumb Home | /", "@breadcrumbs\n@crumb Home | /\n@end",
            "@breadcrumbs\n@crumb Home\n@crumb Guide\n@end",
            "@breadcrumbs\n@crumb Home | /\n@crumb Guide | /guide/\n@end",
            "@breadcrumbs\n@crumb Home | javascript:alert(1)\n@crumb Guide\n@end",
            "@breadcrumbs\n@crumb Home | /\n@crumb Guide |\n@end",
            "@card Box\n@breadcrumbs\n@crumb Home | /\n@crumb Guide\n@end\n@end",
            "@breadcrumbs\n@crumb Home | /\n@crumb Guide\n@end\n@breadcrumbs\n@crumb Home | /\n@crumb Guide\n@end",
        )
        for invalid in invalids:
            with self.subTest(invalid=invalid):
                self.write(invalid)
                with self.assertRaisesRegex(ValueError, r"web.py:\d+:"):
                    scriptobello.inspect_document(self.source)

    def test_breadcrumb_link_audit_and_noindex(self):
        self.write("""@base-url https://example.com/
@robots noindex
@page-updated 2026-12-29
@breadcrumbs
@crumb Missing | /missing/
@crumb Current
@end
""")
        issues = scriptobello.validate(self.source)
        self.assertTrue(any("missing" in issue for issue in issues))
        self.assertNotIn("sitemap.xml", scriptobello.inspect_document(self.source)["publication_assets"])


if __name__ == "__main__":
    unittest.main()
