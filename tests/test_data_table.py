"""Explorable tables share the safe table rendering and degrade to native HTML."""
from pathlib import Path
import tempfile
import unittest

import scriptobello


class DataTableTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.source = Path(directory.name) / "report.py"
        self.rows = [{"Service": '<script>alert(1)</script>', "Value": 10, "Other": "private omitted"},
                     {"Service": "Café", "Value": -2.5}]

    def render(self, body, rows=None, mode="dsl"):
        self.source.write_text(body, encoding="utf-8")
        return scriptobello.render_pages(self.source, namespace={"rows": self.rows if rows is None else rows},
                                         source_format=mode)["index.html"]

    def test_interactive_safe_semantics_and_columns(self):
        html = self.render('@data-table rows | <Sales & "values"> | Value, Service')
        self.assertIn('class="data-table"', html)
        self.assertIn('class="data-table-toolbar" hidden', html)
        self.assertIn('type="search" class="data-table-filter"', html)
        self.assertIn('aria-label="Filter rows: &lt;Sales &amp; &quot;values&quot;&gt;"', html)
        self.assertIn('role="status" data-template="Showing {shown} of {total} rows"', html)
        self.assertIn('<caption>&lt;Sales &amp; "values"&gt;</caption>', html.replace("&quot;", '"'))
        self.assertIn('<th scope="col">Value</th><th scope="col">Service</th>', html)
        self.assertIn('<td>10</td><td>&lt;script&gt;alert(1)&lt;/script&gt;</td>', html)
        self.assertNotIn('private omitted', html)
        self.assertNotIn('<script>alert(1)</script>', html)
        self.assertIn('id="data-table-runtime"', html)

    def test_static_native_and_localization(self):
        html = self.render("# @runtime static\n# @language es\n# @data-table rows | Servicios", mode="python")
        self.assertNotIn("<script", html)
        self.assertNotIn('class="data-table-toolbar"', html)
        self.assertIn("<caption>Servicios</caption>", html)
        self.assertIn("<td>Café</td>", html)
        html = self.render("@language es\n@data-table rows | Servicios")
        self.assertIn('aria-label="Filtrar filas: Servicios"', html)
        self.assertIn('data-sort-label="Ordenar por {column}"', html)
        self.assertIn('Mostrando {shown} de {total} filas', html)
        self.assertIn('Restablecer tabla', html)

    def test_plain_tables_and_empty_records_do_not_load_runtime(self):
        for body, rows in (("@table rows", self.rows), ("@data-table rows", []), ("@data-table rows", [{}])):
            with self.subTest(body=body, rows=rows):
                html = self.render(body, rows)
                self.assertNotIn('id="data-table-runtime"', html)
                self.assertNotIn('class="data-table-toolbar"', html)
                if not rows or rows == [{}]:
                    self.assertIn("<p>No data.</p>", html)

    def test_source_diagnostics_and_schema(self):
        for macro in ("@table", "@data-table"):
            for value in ("rows + 1", "rows | Caption | A, A", "rows | Caption | ", "rows | A | B | C"):
                self.source.write_text(f"{macro} {value}", encoding="utf-8")
                with self.subTest(macro=macro, value=value):
                    result = scriptobello.diagnose_document(self.source)
                    self.assertFalse(result["ok"])
                    self.assertFalse(result["executed"])
                    self.assertEqual(result["diagnostics"][0]["line"], 1)
        with self.assertRaisesRegex(ValueError, "Selected table columns"):
            self.render("@data-table rows | Sales | Missing")
        with self.assertRaisesRegex(ValueError, "Unknown Python name"):
            self.render("@data-table absent")
        macro = next(m for m in scriptobello.get_schema()["macros"] if m["name"] == "data-table")
        self.assertEqual(macro["native_example"], "# " + macro["example"])

    def test_dataframe_compatibility_and_independent_tables(self):
        class PolarsCompatible:
            def to_dicts(self):
                return [{"Service": "Café", "Value": 3}]
        html = self.render("@data-table rows | One\n@data-table rows | Two", PolarsCompatible())
        self.assertEqual(html.count('class="data-table-toolbar" hidden'), 2)
        self.assertEqual(html.count('id="data-table-runtime"'), 1)
        self.assertIn('<td>Café</td><td>3</td>', html)

    def test_exact_decimal_ranks_and_missing_cells(self):
        from decimal import Decimal
        values = [9007199254740993, 9007199254740992, None, "  ", Decimal("1.00000000000000001"),
                  "1.0", "1e0", "-1e400", "1e-500", "-0", "0.0"]
        html = self.render("@data-table rows", [{"A": x} for x in values])
        self.assertIn('data-ranks="[[6,5,null,null,4,3,3,0,2,1,1]]"', html)
        self.assertIn("<td>9007199254740993</td>", html)
        self.assertIn("<td></td>", html)
        self.assertNotIn("<td>None</td>", html)

    def test_mixed_text_and_static_fallback(self):
        rows = [{"A": "10", "B": None}, {"A": "N/A", "B": -1}, {"A": "2", "B": 4}]
        html = self.render("@language es\n@data-table rows", rows)
        self.assertIn('data-ranks="[null,[null,0,1]]"', html)
        self.assertIn("No hay filas que coincidan", html)
        static = self.render("@runtime static\n@data-table rows", rows)
        self.assertNotIn("data-ranks=", static)
        self.assertIn("<td>10</td><td></td>", static)
        self.assertIn("<td>None</td>", self.render("@table rows", rows))

    def test_column_picker_respects_projection_order_and_locale(self):
        rows = [{"A": "Paris", "<B>": "France", "Hidden": "Secret"}]
        html = self.render("@language es\n@data-table rows | Cities | <B>, A", rows)
        self.assertIn('aria-label="Buscar en: Cities"', html)
        self.assertIn('<option value="">Todas las columnas</option>'
                      '<option value="0">&lt;B&gt;</option><option value="1">A</option>', html)
        self.assertNotIn(">Hidden</option>", html)
        self.assertNotIn("Secret", html)
        for body in ("@runtime static\n@data-table rows", "@table rows", "@data-table rows | Cities | A"):
            with self.subTest(body=body):
                self.assertNotIn('<select class="data-table-column"', self.render(body, rows))
