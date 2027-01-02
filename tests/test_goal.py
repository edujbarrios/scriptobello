from decimal import Decimal
from pathlib import Path
import tempfile
import unittest

import scriptobello


class GoalTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "report.py"

    def render(self, x, y, body="@metric-goal x | y | Visits", mode="dsl"):
        self.path.write_text(body, encoding="utf-8")
        return scriptobello.render_pages(self.path, namespace={"x": x, "y": y}, source_format=mode)["index.html"]

    def test_states(self):
        for x, text in [(0, "100 remaining"), (76, "24 remaining"), (100, "Target reached"), (125, "25 above target")]:
            html = self.render(x, 100)
            self.assertIn(f'aria-valuetext="{x} of 100 ({x}%), {text}"', html)
            self.assertIn(f'value="{min(x,100)}" max="100"', html)
        self.assertIn("&lt;100%", self.render(Decimal("99.99999"), 100))

    def test_static_native_and_translation(self):
        html = self.render(Decimal("0.75"), 1, "# @runtime static\n# @language es\n# @metric-goal x | y | <Meta>", "python")
        self.assertIn("0.75 de 1 (75%), Faltan 0.25", html)
        self.assertIn("&lt;Meta&gt;", html)
        self.assertNotIn("<script", html)

    def test_bad_values_and_source(self):
        for x, y in [(True, 1), (-1, 5), (1, 0), (1, float("inf"))]:
            with self.assertRaisesRegex(ValueError, "Line 1: Metric goal"):
                self.render(x, y)
        for text in ("x | y", "x + 1 | y | Sales", "x | y | "):
            self.path.write_text("@metric-goal " + text, encoding="utf-8")
            self.assertFalse(scriptobello.diagnose_document(self.path)["ok"])
