"""Regression tests for the publication component toolkit."""
from html import unescape
from importlib.resources import files
from pathlib import Path
import tempfile
import unittest

import scriptobello
from scriptobello.source import check_source
from scriptobello.snippets import code_file
from scriptobello.preview import watch_snapshot


class AddonTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.source = self.root / "web.py"
        self.output = self.root / "public"

    def render(self, text, namespace=None):
        self.source.write_text(text, encoding="utf-8")
        scriptobello.build(self.source, self.output, namespace=namespace, strict=True)
        return (self.output / "index.html").read_text(encoding="utf-8")

    def test_components_and_nested_ids(self):
        text = """@title Components
@logo scriptobello
@tabs Setup
@tab Development
@progress completed | 4 | Ready & tested
@steps Instructions
@step Write
One.
@end
@step Publish
Two.
@end
@end
@end
@tab Validate
@section Validate
@tabs Nested
@tab One
Nested content.
@end
@end
@end
@end
"""
        html = self.render(text, {"completed": 3})
        self.assertIn('class="brand-logo"', html)
        self.assertIn('rel="icon" href="data:image/png;base64,', html)
        self.assertIn('class="tab-list" aria-label="Setup" hidden', html)
        self.assertIn('aria-controls="tabs-setup-panel-2"', html)
        self.assertIn('id="validate"', html)
        self.assertIn('class="steps" aria-label="Instructions"', html)
        self.assertIn('75.0%', html)
        self.assertIn('value="3" max="4"', html)
        self.assertIn("Ready &amp; tested", html)

    def test_invalid_layout_placement_and_progress(self):
        invalid = [
            "@tab Outside\n@end", "@step Outside\n@end",
            "@tabs Empty\n@end", "@steps Wrong\n@card Card\n@end\n@end",
            "@tabs Wrong\ntext\n@end", "@tabs Wrong\n@step Wrong\n@end\n@end",
            "@progress 4 | 3 | Invalid", "@progress -1 | 3 | Invalid",
            "@progress 1 | 0 | Invalid", "@progress 1e999 | 4 | Invalid",
            "@progress flag | 4 | Invalid",
        ]
        for text in invalid:
            with self.subTest(text=text), self.assertRaises(ValueError):
                self.render(text, {"flag": True})

    def test_code_file_selects_inert_source_and_preserves_whitespace(self):
        path = self.root / "demo.py"
        path.write_text('raise RuntimeError("never execute")\n    print("<hello>")\n# example\n', encoding="utf-8")
        self.source.write_text("@code-file demo.py | | 2:3\n", encoding="utf-8")
        code, language, label = code_file("demo.py | | 2:3", self.source)
        self.assertEqual(code, '    print("<hello>")\n# example\n')
        self.assertEqual(language, "python")
        self.assertEqual(label, "demo.py:2–3")
        check_source(self.source)
        html = self.render("@code-file demo.py | | 2:3")
        self.assertNotIn("never execute", html)
        self.assertIn("&lt;hello&gt;", html)
        self.assertIn("demo.py:2–3", html)
        self.assertIn(str(path), watch_snapshot(self.source))

    def test_code_file_safety_and_reloadable_extensions(self):
        (self.root / ".secret.txt").write_text("private")
        (self.root / "script.sql").write_text("SELECT 1;\n")
        (self.root / "bad.txt").write_bytes(b"\xff")
        for value in ("../outside.py", ".secret.txt", "/etc/passwd", "script.sql | sql | 2:3",
                      "script.sql | x y", "bad.txt", "https://example.com/a.py",
                      "script.sql | sql | 2:1"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.render("@code-file " + value)
        self.source.write_text("@code-file script.sql", encoding="utf-8")
        check_source(self.source)
        self.assertIn(str(self.root / "script.sql"), watch_snapshot(self.source))
        self.assertIn('syntax-keyword">SELECT', self.render("@code-file script.sql"))

    def test_logo_is_opt_in_portable_and_download_attr_is_local(self):
        png = files("scriptobello").joinpath("assets", "logo.png").read_bytes()
        self.assertTrue(png.startswith(b"\x89PNG\r\n\x1a\n"))
        (self.root / "logo.png").write_bytes(png)
        self.assertNotIn('<img class="brand-logo"', self.render("@hero No logo"))
        html = self.render("@logo logo.png\n@hero Branded\n@download-source original.py\n"
                           "@button Download | /original.py\n[Download](/original.py)\n"
                           "[Other](https://example.com/original.py)")
        self.assertIn('<img class="brand-logo"', html)
        self.assertIn('href="original.py" download', html)
        self.assertNotIn('href="https://example.com/original.py" download', html)
        with self.assertRaises(ValueError):
            self.render("@logo ../outside.png\n@hero Invalid")

    def test_no_standalone_javascript_tests(self):
        root = Path(__file__).resolve().parents[1]
        self.assertFalse(any(path.suffix in {".js", ".cjs", ".mjs", ".ts"} for path in (root / "tests").rglob("*")))


if __name__ == "__main__":
    unittest.main()
