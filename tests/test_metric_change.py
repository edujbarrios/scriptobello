"""Comparison KPIs remain semantic, localized and safe in both source formats."""
from decimal import Decimal, Inexact, ROUND_DOWN, Rounded, localcontext
from pathlib import Path
import tempfile
import unittest

import scriptobello


class MetricChangeTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.source = Path(directory.name) / "report.py"

    def render(self, current, previous, body="@metric-change current | previous | Sales", mode="dsl"):
        self.source.write_text(body, encoding="utf-8")
        return scriptobello.render_pages(self.source, namespace={"current": current, "previous": previous},
                                        source_format=mode)["index.html"]

    def test_up_down_and_equal(self):
        for current, previous, direction, difference, percentage in (
            (1250, 1000, "up", "+250", "+25%"),
            (16, 20, "down", "-4", "-20%"),
            (50, 50, "flat", "0", "0%"),
        ):
            with self.subTest(direction=direction):
                html = self.render(current, previous)
                self.assertIn(f'class="metric metric-change" data-direction="{direction}"', html)
                self.assertIn(f'class="metric-value">{current}</div>', html)
                self.assertIn(f'</span>{difference} <span class="metric-change-percent">({percentage})</span>', html)
                self.assertIn(f'class="metric-baseline">Baseline: {previous}</div>', html)

    def test_nonpositive_baseline_has_no_percentage(self):
        for current, baseline in ((4, 0), (-4, -5)):
            with self.subTest(baseline=baseline):
                html = self.render(current, baseline)
                self.assertIn('data-direction="up"', html)
                self.assertNotIn('<span class="metric-change-percent">', html)
                self.assertIn(f'Baseline: {baseline}', html)

    def test_static_native_and_escaping(self):
        html = self.render(Decimal("1.2"), Decimal("1.0"),
                           "# @runtime static\n# @language es\n# @metric-change current | previous | **Ventas** | <mes>",
                           mode="python")
        self.assertIn('<strong>Ventas</strong>', html)
        self.assertIn('&lt;mes&gt;: 1', html)
        self.assertIn('Aumento:', html)
        self.assertIn('+0.2', html)
        self.assertIn('(+20%)', html)
        self.assertNotIn('<script', html)
        html = self.render(0, 0, "@language es\n@metric-change current | previous | Ventas")
        self.assertIn('Referencia: 0', html)
        self.assertIn('Sin variación:', html)

    def test_validation_without_executing_code(self):
        for body in ("@metric-change current | previous", "@metric-change current + 1 | previous | Sales",
                     "@metric-change current | previous | ", "@metric-change current | previous | Sales |"):
            with self.subTest(body=body):
                self.source.write_text(body, encoding="utf-8")
                report = scriptobello.diagnose_document(self.source)
                self.assertFalse(report["ok"])
                self.assertFalse(report["executed"])
        for bad in (True, "12", None, float("nan"), float("inf"), Decimal("1e301")):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "Metric change requires finite"):
                self.render(bad, 1)
        with self.assertRaisesRegex(ValueError, "Unknown Python name"):
            self.render(3, 1, "@metric-change missing | previous | Sales")

    def test_schema_has_native_example(self):
        macro = next(m for m in scriptobello.get_schema()["macros"] if m["name"] == "metric-change")
        self.assertEqual(macro["example"], "@metric-change current | previous | Sales | Previous month")
        self.assertTrue(macro["native_example"].startswith("# @metric-change"))

    def test_strict_document_decimal_settings_do_not_change_rendering(self):
        normal = self.render(5, 3)
        with localcontext() as ctx:
            ctx.prec = 2
            ctx.rounding = ROUND_DOWN
            ctx.traps[Inexact] = ctx.traps[Rounded] = True
            ctx.clear_flags()
            self.assertEqual(self.render(5, 3), normal)
            self.assertFalse(any(ctx.flags.values()))
            self.assertEqual(ctx.prec, 2)
            self.assertTrue(ctx.traps[Inexact])
        self.assertIn("(+66.67%)", normal)

    def test_document_exponent_limits_do_not_overflow_ratios(self):
        with localcontext() as ctx:
            ctx.Emax, ctx.Emin = 9, -9
            html = self.render(Decimal("1e300"), Decimal("1e-300"))
            self.assertIn("(+1e+602%)", html)
            self.assertNotIn("Infinity", html)
