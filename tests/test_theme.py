from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from scriptobello.source import detect_format, parse, parse_dsl
from scriptobello.theme import contrast, normalize_hex, palette


class ThemeTests(unittest.TestCase):
    def test_seed_normalization(self):
        self.assertEqual(normalize_hex("#aBc"), "#AABBCC")
        for value in ("red", "#rrggbb", "#abcdef00", "#12345", "#12"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                normalize_hex(value)

    def test_text_and_accent_contrast(self):
        for seed in ("#000000", "#FFFFFF", "#00FF00", "#FF0000", "#0000FF",
                     "#808080", "#40E0D0", "#8B5CF6", "#0D9488", "#FFC0CB"):
            for dark in (True, False):
                with self.subTest(seed=seed, dark=dark):
                    colors = palette(seed, dark=dark)
                    self.assertEqual(colors["seed"], seed)
                    for text in ("ink", "muted", "accent"):
                        for surface in ("bg", "surface", "hero", "code"):
                            self.assertGreaterEqual(contrast(colors[text], colors[surface]), 4.5)
                    self.assertGreaterEqual(contrast(colors["accent"], colors["on-accent"]), 4.5)
                    for style in ("string", "number", "property", "variable"):
                        self.assertGreaterEqual(contrast(colors[f"syntax-{style}"], colors["code"]), 4.5)

    def test_native_and_dsl_color(self):
        with tempfile.TemporaryDirectory() as output:
            path = Path(output) / "site.py"
            path.write_text("# @color: #abc\n# Hello\n")
            self.assertEqual(parse(path).color, "#AABBCC")
            path.write_text("import scriptobello\n@color #00ff00\n@hero\nHello\n")
            self.assertEqual(detect_format(path), "dsl")
            doc, code = parse_dsl(path)
            self.assertEqual(doc.color, "#00FF00")
            self.assertEqual(doc.pages[0].blocks[0].value, "Hello")
            self.assertIn("import scriptobello", code)

    def test_dsl_cli_generates_theme_on_every_page(self):
        source = Path(__file__).resolve().parents[1] / "examples" / "portfolio.py"
        with tempfile.TemporaryDirectory() as output:
            subprocess.run([sys.executable, "-m", "scriptobello", str(source),
                            "--build", "--output", output], check=True, capture_output=True)
            for path in (Path(output) / "index.html", Path(output) / "reference" / "index.html"):
                html = path.read_text()
                self.assertIn('data-theme="dark"', html)
                self.assertIn('id="theme-toggle"', html)
                self.assertIn("--seed:#8B5CF6", html)
                self.assertIn(":root[data-theme=light]", html)
            self.assertIn("<td>January</td>", (Path(output) / "index.html").read_text())

    def test_python_blocks_and_literal_macro_in_fence(self):
        with tempfile.TemporaryDirectory() as output:
            path = Path(output) / "site.py"
            path.write_text("@title Demo\n```text\n@color #XYZ\n```\n@python\nvalue = 1\n@end\n")
            doc, code = parse_dsl(path)
            self.assertIn("@color #XYZ", doc.pages[0].blocks[0].value)
            self.assertEqual(code.splitlines()[5], "value = 1")
            path.write_text("@python\nvalue = 1\n")
            with self.assertRaisesRegex(ValueError, "unclosed @python"):
                parse_dsl(path)


if __name__ == "__main__":
    unittest.main()
