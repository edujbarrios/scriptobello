"""Python-native graph, sidebar and action-group regression tests."""
from html.parser import HTMLParser
from pathlib import Path
import tempfile
import unittest

import scriptobello


class ChartTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.source = Path(folder.name) / "report.py"

    def render(self, body, rows=None):
        self.source.write_text(body, encoding="utf-8")
        return scriptobello.render_pages(self.source, namespace={"rows": rows})["index.html"]

    def test_chart_kinds_accessibility_and_no_scripts(self):
        rows = [{"X": 1, "Y": 2}, {"X": 2, "Y": 5}, {"X": 3, "Y": 3}]
        body = "@runtime static\n@title Report\n" + "\n".join(
            f"@chart {kind} | rows | X | Y | {kind.title()}" for kind in ("bar", "line", "scatter", "donut"))
        html = self.render(body, rows)
        self.assertEqual(html.count('<figure class="chart"'), 4)
        self.assertEqual(html.count('<svg xmlns='), 4)
        self.assertEqual(html.count('class="chart-data"'), 4)
        self.assertEqual(html.count('role="region" aria-labelledby="chart-'), 4)
        self.assertEqual(html.count('class="table-scroll" role="region"'), 4)
        self.assertEqual(html.count('tabindex="0"'), 8)
        self.assertEqual(html.count('<td>2</td><td>5</td>'), 4)
        self.assertIn('class="chart-bar"', html)
        self.assertIn('class="chart-line"', html)
        self.assertIn('stroke-dasharray=', html)
        self.assertNotIn("<script>", html)
        self.assertEqual(scriptobello.validate(self.source, namespace={"rows": rows}), [])

    def test_compact_chart_only_for_small_readable_bar_data(self):
        tiny = [{"X": "Jan", "Y": 18}, {"X": "Mar", "Y": 34}]
        self.assertIn('data-compact="true"', self.render("@chart bar | rows | X | Y | Report", tiny))
        for kind, rows in (("line", tiny), ("bar", [{"X": "A long label", "Y": 1}]),
                           ("bar", [{"X": "Jan", "Y": 1.5}]), ("bar", tiny * 3)):
            self.assertNotIn('data-compact="true"', self.render(f"@chart {kind} | rows | X | Y | Report", rows))

    def test_donut_viewbox_has_no_unneeded_horizontal_padding(self):
        rows = [{"X": "Jan", "Y": 18}, {"X": "Feb", "Y": 26}, {"X": "Mar", "Y": 34}]
        html = self.render("@chart donut | rows | X | Y | Share", rows)
        self.assertIn('viewBox="216 0 288 294"', html)
        self.assertIn('23.1%', html)
        self.assertIn('43.6%', html)
        self.assertIn('>78</text>', html)

    def test_numeric_domains_and_escaping(self):
        for kind, rows in (
            ("bar", [{"X": "<tag>", "Y": -5}, {"X": "Positive", "Y": 12}]),
            ("bar", [{"X": "Zero", "Y": 0}]),
            ("line", [{"X": "Same", "Y": 1}, {"X": "Other", "Y": 1}]),
            ("scatter", [{"X": -2, "Y": -4}, {"X": -2, "Y": -4}]),
            ("donut", [{"X": "<tag>", "Y": 0}, {"X": "Other", "Y": 1}]),
        ):
            with self.subTest(kind=kind, rows=rows):
                html = self.render(f"@chart {kind} | rows | X | Y | <script>Example</script>", rows)
                self.assertIn("&lt;script&gt;Example&lt;/script&gt;", html)
                self.assertNotIn("<script>Example</script>", html)
                self.assertNotIn('="nan', html)
                self.assertNotIn('="inf', html)
                if "<tag>" in str(rows):
                    self.assertIn("&lt;tag&gt;", html)

    def test_rejects_malformed_or_nonfinite_data(self):
        cases = [
            ("bar", []), ("bar", [{"X": "A", "Y": float("nan")}]),
            ("bar", [{"X": "A", "Y": True}]), ("bar", [{"X": "A"}]),
            ("scatter", [{"X": "A", "Y": 1}]), ("donut", [{"X": "A", "Y": -1}]),
            ("donut", [{"X": "A", "Y": 0}]), ("donut", [{"X": i, "Y": 1} for i in range(6)]),
            ("unknown", [{"X": "A", "Y": 1}]),
        ]
        for kind, rows in cases:
            with self.subTest(kind=kind, rows=rows), self.assertRaises(ValueError):
                self.render(f"@chart {kind} | rows | X | Y | Chart", rows)

    def test_sidebar_actions_and_hidden_pages(self):
        html = self.render("""@title Library
@navigation sidebar
@runtime static
@page Home | /
@hero Hello
@actions
@button Guide | /guide/
@button Source | https://example.com | secondary
@end
@page Documentation | /guide/
# Guide
@page Terms | /terms/ | hidden
# Terms
""")
        self.assertIn('class="layout has-sidebar"', html)
        self.assertIn('<nav class="side-nav" aria-label="Main navigation">', html)
        self.assertIn('class="actions"', html)
        self.assertIn('class="button button-secondary"', html)
        self.assertNotIn('>Terms</a>', html)
        self.assertEqual(scriptobello.validate(self.source), [])
        for bad in ("@navigation unknown", "@actions\nnot a button\n@end",
                    "@actions\n@end", "@card Card\n@navigation sidebar\n@end"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.render(bad)

    def test_dataframe_protocol(self):
        class Frame:
            def to_dicts(self):
                return [{"X": "A", "Y": 3}]
        self.assertIn("<td>A</td><td>3</td>", self.render("@chart bar | rows | X | Y | Graph", Frame()))
