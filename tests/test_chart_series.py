"""Regression coverage for charts, numeric scales and report data options."""
from pathlib import Path
import tempfile
import unittest
from decimal import Decimal
import json
import csv

import scriptobello
from scriptobello.charts import _scale, _tick


class ChartSeriesTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.source = self.root / "report.py"

    def render(self, body, rows):
        self.source.write_text(body, encoding="utf-8")
        return scriptobello.render_pages(self.source, namespace={"rows": rows})["index.html"]

    def test_native_area_horizontal_and_zero_baselines(self):
        rows = [{"Category": "More than enough space <x>", "Actual": -3},
                {"Category": "Other", "Actual": 7}]
        html = self.render("""@runtime static
@chart area | rows | Category | Actual | Area
@chart horizontal | rows | Category | Actual | Horizontal
""", rows)
        self.assertIn('data-kind="area"', html)
        self.assertIn('<polygon class="chart-area"', html)
        self.assertIn('data-kind="horizontal"', html)
        self.assertEqual(html.count('<rect class="chart-bar"'), 2)
        self.assertIn("More than enough space &lt;x&gt;", html)
        self.assertNotIn("<script>", html)
        self.assertEqual(scriptobello.validate(self.source, namespace={"rows": rows}), [])

    def test_multi_series_bar_line_and_escaped_legend(self):
        rows = [{"X": "Jan", "A <b>": 5, "B": -2}, {"X": "Feb", "A <b>": 9, "B": 4}]
        html = self.render("""@chart-series bar | rows | X | A <b>, B | Comparison
@chart-series line | rows | X | A <b>, B | Trend
""", rows)
        self.assertEqual(html.count('<rect class="chart-series-bar"'), 4)
        self.assertEqual(html.count('<polyline class="chart-series-line"'), 2)
        self.assertEqual(html.count('<circle class="chart-series-point"'), 4)
        self.assertIn('stroke-dasharray="8 4"', html)
        self.assertEqual(html.count('<th scope="col">A &lt;b&gt;</th>'), 2)
        self.assertEqual(html.count('<td>Jan</td><td>5</td><td>-2</td>'), 2)
        self.assertNotIn("<b>", html)

    def test_multi_series_validation(self):
        good = [{"X": "A", "A": 1, "B": 2}]
        for macro, rows in (
            ("@chart-series scatter | rows | X | A, B | Invalid", good),
            ("@chart-series line | rows | X | A | Invalid", good),
            ("@chart-series line | rows | X | A, A | Invalid", good),
            ("@chart-series line | rows | X | A, X | Invalid", good),
            ("@chart-series line | rows | X | A, B | Invalid", [{"X": "A", "A": 1}]),
            ("@chart-series line | rows | X | A, B | Invalid", [{"X": "A", "A": 1, "B": float("inf")}]),
            ("@chart-series bar | rows | X | A, B | Invalid", good * 21),
        ):
            with self.subTest(macro=macro, length=len(rows)), self.assertRaises(ValueError):
                self.render(macro, rows)

    def test_nice_axis_ticks_and_integer_scale(self):
        scale = _scale([18., 26., 34., 29.], zero=True)
        self.assertEqual(scale.ticks, tuple(map(Decimal, (0, 10, 20, 30, 40))))
        for values in ([1., 2.], [1., 11.], [-3., -2.], [0., 0.]):
            with self.subTest(values=values):
                axis = _scale(values, zero=True)
                self.assertTrue(all(t == t.to_integral_value() for t in axis.ticks))
                self.assertLessEqual(axis.low, min(values))
                self.assertGreaterEqual(axis.high, max(values))
                self.assertEqual(len(set(map(_tick, axis.ticks))), len(axis.ticks))

    def test_subnormal_close_large_and_constant_values(self):
        for values in ([5e-324, 1e-323], [1e-100, 1.000000000000001e-100], [1e99, 1.000000000000001e99],
                       [0.00000001, 0.00000001], [-1e100, 1e100]):
            with self.subTest(values=values):
                axis = _scale(values)
                self.assertLess(axis.low, axis.high)
                self.assertTrue(all(0 <= axis.fraction(v) <= 1 for v in values))
                self.assertEqual(len(set(map(_tick, axis.ticks))), len(axis.ticks))
                rows = [{"X": v, "Y": v} for v in values]
                html = self.render("@chart scatter | rows | X | Y | Extreme", rows)
                self.assertNotIn('="nan', html)
                self.assertNotIn('="inf', html)

    def test_captioned_selected_tables(self):
        rows = [{"A": "first", "B": "second", "Private": "omit"}]
        html = self.render("@table rows | <Monthly> | B, A", rows)
        self.assertIn("<caption>&lt;Monthly&gt;</caption>", html)
        self.assertIn('<th scope="col">B</th><th scope="col">A</th>', html)
        self.assertIn("<td>second</td><td>first</td>", html)
        self.assertNotIn("<td>omit</td>", html)
        for macro in ("@table rows | Caption | B, B", "@table rows | Caption | Missing", "@table rows | Caption |"):
            with self.subTest(macro=macro), self.assertRaises(ValueError):
                self.render(macro, rows)

    def test_dataframe_exports_and_formula_prefix(self):
        rows = [{"Month": "Jan", "Sales": 18}, {"Month": "\ufeff =1", "Sales": 26}]
        class PolarsCompatible:
            def to_dicts(self):
                return rows
        class PandasCompatible:
            def to_dict(self, *, orient):
                assert orient == "records"
                return rows
        for frame in (PolarsCompatible(), PandasCompatible()):
            self.source.write_text("@download-data data.csv | rows | CSV\n@download-data data.json | rows | JSON\n")
            output = scriptobello.build(self.source, self.root / "out", namespace={"rows": frame}, strict=True)
            self.assertEqual(json.loads((output / "data.json").read_text(encoding="utf-8")), rows)
            with (output / "data.csv").open(newline="", encoding="utf-8") as file:
                self.assertEqual(list(csv.DictReader(file))[1]["Month"], "'\ufeff =1")
