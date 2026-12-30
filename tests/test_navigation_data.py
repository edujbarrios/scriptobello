"""Regression tests for documentation navigation and publication data."""
import csv
import io
import json
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

import scriptobello


class NavigationDataTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "document.py"
        self.output = self.root / "public"

    def write(self, text):
        self.source.write_text(text, encoding="utf-8")
        return self.source

    def test_sidebar_groups_and_pagination_skip_hidden(self):
        self.write("""@title <Docs>
@navigation sidebar
@pagination on
@language es
@page Home | /
@section Home
@page Guide | /docs/guide/
@nav-group Guides & examples
@toc off
@section Anchor
@page Legal | /legal/ | hidden
@section Legal
@page Next guide | /next/
@nav-group Guides & examples
@section Next
@page Reference | /api/
@nav-group Reference
@section API
""")
        pages = scriptobello.render_pages(self.source)
        guide = pages["docs/guide/index.html"]
        self.assertIn('aria-label="Guides &amp; examples"', guide)
        self.assertIn('aria-label="Reference"', guide)
        self.assertIn('href="../../index.html" rel="prev"', guide)
        self.assertIn('href="../../next/index.html" rel="next"', guide)
        self.assertIn("Anterior", guide)
        self.assertIn("Siguiente", guide)
        self.assertNotIn('<aside class="toc"', guide)
        self.assertIn('id="anchor"', guide)
        self.assertNotIn('<nav class="page-pagination"', pages["legal/index.html"])
        self.assertNotIn('rel="prev"', pages["index.html"])
        self.assertNotIn('rel="next"', pages["api/index.html"])
        self.assertEqual(scriptobello.validate(self.source), [])

    def test_explicit_index_paths_are_portable_from_nested_pages(self):
        self.write("""@page Home | /
@section Homepage
[Guide](/docs/guide/index.html#chapter)
@page Guide | /docs/guide/
@section Chapter
[Home](/index.html?view=full&mode=read#homepage)
[Same](/docs/guide/index.html#chapter)
""")
        pages = scriptobello.render_pages(self.source)
        self.assertIn('href="docs/guide/index.html#chapter"', pages["index.html"])
        guide = pages["docs/guide/index.html"]
        self.assertIn('href="../../index.html?view=full&amp;mode=read#homepage"', guide)
        self.assertIn('href="index.html#chapter"', guide)
        self.assertEqual(scriptobello.validate(self.source), [])
        self.write("@hero Home\n[Missing](/unpublished/index.html)")
        self.assertTrue(scriptobello.validate(self.source))

    def test_mobile_navigation_is_native_and_has_current_page(self):
        self.write("""@title <Docs>
@runtime static
@navigation sidebar
@language es
@page Inicio | /
@section Home
@page Guía & ejemplos | /guide/
@section Guide
@page Hidden | /legal/ | hidden
@section Legal
""")
        guide = scriptobello.render_pages(self.source)["guide/index.html"]
        mobile = guide.split('<details class="mobile-nav">', 1)[1].split('</details>', 1)[0]
        self.assertIn("Explorar páginas", mobile)
        self.assertIn("Guía &amp; ejemplos", mobile)
        self.assertIn('aria-current="page"', mobile)
        self.assertNotIn("Hidden", mobile)
        self.assertNotIn("<script", guide)
        self.assertEqual(scriptobello.validate(self.source), [])

    def test_table_regions_preserve_semantics_and_escape_labels(self):
        self.write("""@language es
@table rows | A & B
| Item | Count |
| --- | ---: |
| A | 2 |
@chart bar | rows | Item | Count | A & B
""")
        page = scriptobello.render_pages(self.source, namespace={"rows": [{"Item": "A", "Count": 2}]})["index.html"]
        self.assertIn('class="table-scroll" role="region" aria-label="A &amp; B" tabindex="0"', page)
        self.assertIn('aria-label="Tabla desplazable" tabindex="0"', page)
        self.assertIn('aria-label="Datos del gráfico: A &amp; B" tabindex="0"', page)
        self.assertIn('<caption>A &amp; B</caption>', page)
        self.assertIn('<th scope="col">Item</th>', page)
        self.assertEqual(page.count('class="table-scroll"'), 3)

    def test_opt_in_and_top_navigation_compatibility(self):
        self.write("@page Home | /\n@section Main\n@page Guide | /guide/\n@nav-group Guides\n@section Guide\n")
        page = scriptobello.render_pages(self.source)["index.html"]
        self.assertNotIn('<nav class="page-pagination"', page)
        self.assertNotIn('class="side-nav-group"', page)
        self.assertIn('href="guide/index.html"', page)

    def test_static_data_files_relative_downloads_and_zip(self):
        self.write("""@runtime static
@page Home | /
[Download](/report.csv)
@page Report | /docs/report/
@actions
@download-data report.csv | records | Spreadsheet
@download-data report.json | records | Machine-readable
@end
""")
        records = [{"City": "Tenerife", "Count": 4}, {"City": "Ávila", "Count": -2}]
        namespace = {"records": records}
        self.assertEqual(scriptobello.validate(self.source, namespace=namespace), [])
        scriptobello.build(self.source, self.output, namespace=namespace, strict=True)
        page = (self.output / "docs/report/index.html").read_text()
        self.assertIn('href="../../report.csv" download', page)
        self.assertIn('href="../../report.json" download', page)
        self.assertIn('href="report.csv" download', (self.output / "index.html").read_text())
        self.assertEqual(json.loads((self.output / "report.json").read_text()), records)
        self.assertEqual(list(csv.DictReader(io.StringIO((self.output / "report.csv").read_text()))),
                         [{"City": "Tenerife", "Count": "4"}, {"City": "Ávila", "Count": "-2"}])
        archive = scriptobello.export_zip(self.source, self.root / "report.zip", namespace=namespace)
        with ZipFile(archive) as zipped:
            for filename in ("report.csv", "report.json"):
                self.assertEqual(zipped.read(filename), (self.output / filename).read_bytes())

    def test_csv_formula_strings_and_headers_are_neutralized(self):
        self.write("@download-data data.csv | rows | Test\n")
        rows = [{"=Header": value, "Numeric": -2, "Literal": "ordinary"}
                for value in ("=1+1", " +1", "-1", "@test", "\ttext", "\rtext", "\ntext", " \ufeff \ufeff=1+1", " \ttext", "\ufeff\rtext", "Hello, world")]
        scriptobello.build(self.source, self.output, namespace={"rows": rows})
        with (self.output / "data.csv").open(newline="", encoding="utf-8") as file:
            data = list(csv.reader(file))
        self.assertEqual(data[0], ["'=Header", "Numeric", "Literal"])
        self.assertEqual([row[0] for row in data[1:]], ["'" + row["=Header"] for row in rows[:-1]] + ["Hello, world"])
        self.assertTrue(all(row[1] == "-2" for row in data[1:]))

    def test_bad_values_fail_validation_before_writing(self):
        for extension, value in (("csv", []), ("csv", [{"a": 1}, {"b": 2}]),
                                 ("csv", [{"a": float("inf")}]), ("csv", [{"a": []}]),
                                 ("json", object()), ("json", {"a": float("nan")}),
                                 ("json", "é" * (1024 * 1024))):
            with self.subTest(extension=extension, value_type=type(value)):
                self.write(f"@download-data data.{extension} | data | Export\n")
                with self.assertRaisesRegex(ValueError, "cannot export"):
                    scriptobello.validate(self.source, namespace={"data": value})
                with self.assertRaisesRegex(ValueError, "cannot export"):
                    scriptobello.build(self.source, self.output, namespace={"data": value})
                self.assertFalse(self.output.exists())
        with self.assertRaisesRegex(ValueError, "Unknown Python name"):
            scriptobello.render_pages(self.source)

    def test_invalid_filenames_and_duplicate_exports(self):
        for macro in ("@download-data ../x.csv | data | Export",
                      "@download-data CON.json | data | Export",
                      "@download-data x.py | data | Export",
                      "@download-data x.csv | data.value | Export",
                      "@download-data x.csv | data | Download\n@download-data X.csv | data | Repeat",
                      "@pagination yes", "@toc false", "@search yes", "@card Demo\n@search off\n@end"):
            with self.subTest(macro=macro):
                self.write(macro + "\n")
                with self.assertRaises(ValueError):
                    scriptobello.validate(self.source, namespace={"data": [{"a": 1}]})

    def test_unrelated_exports_protected_and_stale_exports_cleaned(self):
        self.write("@download-data data.json | data | Export\n")
        self.output.mkdir()
        target = self.output / "data.json"
        target.write_text("unowned")
        with self.assertRaisesRegex(ValueError, "unrelated file"):
            scriptobello.build(self.source, self.output, namespace={"data": [1]})
        self.assertEqual(target.read_text(), "unowned")
        target.unlink()
        scriptobello.build(self.source, self.output, namespace={"data": [1]})
        scriptobello.build(self.source, self.output, namespace={"data": [2]})
        self.assertEqual(json.loads(target.read_text()), [2])
        self.write("@hero Home\n")
        scriptobello.build(self.source, self.output)
        self.assertFalse(target.exists())

    def test_native_comment_mode_export(self):
        self.write("import scriptobello\n# @download-data data.json | numbers | Values\nnumbers = [1, 2]\n")
        scriptobello.build(self.source, self.output, namespace={"numbers": [1, 2]})
        self.assertEqual(json.loads((self.output / "data.json").read_text()), [1, 2])
