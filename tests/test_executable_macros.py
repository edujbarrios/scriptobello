"""Python-only tests for execution, rich authoring, escaping and static output."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import scriptobello
from scriptobello.markup import markdown
from scriptobello.execution import CellOutput, OUTPUT_LIMIT


class ExecutableMacroTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.source = self.root / "report.py"

    def write(self, text):
        self.source.write_text(text, encoding="utf-8")

    def cli(self, *args):
        return subprocess.run([sys.executable, "-m", "scriptobello", str(self.source), *map(str, args)],
                              cwd=self.root, capture_output=True, text=True, timeout=30)

    def test_cells_share_state_execute_once_and_escape_output(self):
        marker = self.root / "calls"
        self.write(f"""@runtime static
@hero Report
@python
from pathlib import Path
total = 2
@end
@exec first | First result
with Path({str(marker)!r}).open("a") as log:
    log.write("x")
total += 3
print("<script>alert(1)</script>")
print(total)
@end
@exec second
print(total * 2)
@end
@result total | Total
""")
        self.assertEqual(self.cli("--check-source").returncode, 0)
        self.assertFalse(marker.exists())
        output = self.root / "site"
        result = self.cli("--build", "--strict", "--output", output)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(marker.read_text(), "x")
        html = (output / "index.html").read_text(encoding="utf-8")
        self.assertIn("First result", html)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;\n5", html)
        self.assertIn("<pre>10\n</pre>", html)
        self.assertIn("<pre>5</pre>", html)
        self.assertNotIn("<script>", html)

    def test_programmatic_render_and_source_check_never_execute(self):
        marker = self.root / "executed"
        self.write(f"@exec id\nfrom pathlib import Path\nPath({str(marker)!r}).touch()\n@end\n")
        result = scriptobello.render_pages(self.source)["index.html"]
        self.assertIn("Not executed", result)
        self.assertFalse(marker.exists())
        self.assertEqual(scriptobello.validate(self.source), [])
        self.assertFalse(marker.exists())

    def test_compile_before_execution_and_error_line(self):
        marker = self.root / "executed"
        self.write(f"@python\nfrom pathlib import Path\nPath({str(marker)!r}).touch()\n@end\n@exec broken\nif :\n@end")
        result = self.cli("--check-source")
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(marker.exists())
        self.assertIn("line 6", result.stderr)
        result = self.cli("--build", "--output", self.root / "site")
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(marker.exists())
        self.assertFalse((self.root / "site").exists())

    def test_invalid_cells_and_failed_execution(self):
        for content in ("@exec one\nprint(1)", "@exec one\n@end",
                        "@exec same\nprint(1)\n@end\n@exec same\nprint(2)\n@end",
                        "@exec bad id\nprint(1)\n@end",
                        "# @exec native\n# print(1)\n# @end"):
            with self.subTest(content=content):
                self.write(content)
                self.assertNotEqual(self.cli("--check-source").returncode, 0)
        self.write("@exec failure\nraise RuntimeError('failure')\n@end")
        result = self.cli("--build", "--output", self.root / "site")
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.root / "site").exists())

    def test_output_limits_and_empty_output(self):
        output = CellOutput()
        self.assertEqual(output.write("a" * (OUTPUT_LIMIT + 10)), OUTPUT_LIMIT + 10)
        output.write("b")
        self.assertEqual(output.value(), ("a" * OUTPUT_LIMIT, True))
        self.write("@exec empty\nanswer = 42\n@end\n@exec long\nprint('x' * 70000)\n@end")
        result = self.cli("--build")
        self.assertEqual(result.returncode, 0, result.stderr)
        html = (self.root / "_site/index.html").read_text()
        self.assertIn("No output", html)
        self.assertIn("Output truncated", html)
        self.assertNotIn("x" * (OUTPUT_LIMIT + 1), html)

    def test_generated_markdown_and_components(self):
        self.write("""@hero Title | A subtitle
@lead Lead **text**
@badge success | Ready
@admonition warning | Check this
@markdown body
@end
@quote A quote | Someone
@definition Term | Definition
@button Example | https://example.com | secondary
@result data | Data
""")
        values = {"body": "# Generated\n<script>bad</script>\n@exec not-a-cell", "data": {"a": "<tag>"}}
        html = scriptobello.render_pages(self.source, namespace=values)["index.html"]
        for marker in ('class="hero-subtitle">A subtitle', 'class="lead">Lead <strong>text',
                       'class="status-badge" data-kind="success"', 'data-kind="warning"',
                       'id="generated"', '&lt;script&gt;bad&lt;/script&gt;', '@exec not-a-cell',
                       'class="quote"', '<dt>Term</dt>', 'button-secondary', '&lt;tag&gt;'):
            self.assertIn(marker, html)
        self.assertNotIn('<script>bad</script>', html)
        with self.assertRaises(ValueError):
            scriptobello.render_pages(self.source, namespace={"body": 123, "data": ""})

    def test_code_and_cell_metadata_never_replace_site_settings(self):
        self.write("@title My report\n@language es\n@exec cell | Cell title\nprint(123)\n@end\n"
                   "@code python | snippet.py\nprint(456)\n@end")
        result = self.cli("--build")
        self.assertEqual(result.returncode, 0, result.stderr)
        html = (self.root / "_site/index.html").read_text()
        self.assertIn('lang="es"', html)
        self.assertIn('data-theme-key="My report"', html)
        self.assertIn("Inicio · My report", html)
        self.assertIn("Cell title", html)
        self.assertIn("Resultado", html)
        self.assertIn("snippet.py", html)

    def test_native_python_values_and_generated_markdown(self):
        self.write("# @hero Native report\n# @result total | Total\n# @markdown summary\n"
                   "total = 15\nsummary = '**Generated** Markdown'\n")
        result = self.cli("--build")
        self.assertEqual(result.returncode, 0, result.stderr)
        html = (self.root / "_site/index.html").read_text()
        self.assertIn("<pre>15</pre>", html)
        self.assertIn("<strong>Generated</strong> Markdown", html)

    def test_inert_code_macro_even_with_python_or_directives(self):
        self.write("@hero Code\n@code python | example.py\nraise RuntimeError('not executed')\n@end\n"
                   "@code text\n@exec this-is-literal\n<script>unsafe</script>\n@end")
        result = self.cli("--build")
        self.assertEqual(result.returncode, 0, result.stderr)
        html = (self.root / "_site/index.html").read_text()
        self.assertIn("example.py", html)
        self.assertIn("@exec this-is-literal", html)
        self.assertIn("&lt;script&gt;unsafe&lt;/script&gt;", html)

    def test_nested_markdown_alerts_and_fence_names(self):
        html = markdown("""- Parent
  3. Child
     - [x] Done
  4. Next
- Other

> [!IMPORTANT]
> Use **trusted** documents.
>
> Second paragraph.

```python | demo.py
print("Hello")
```""")
        self.assertIn('<ul><li>Parent<ol start="3"><li>Child<ul>', html)
        self.assertIn('aria-label="Completed"', html)
        self.assertIn('</ol></li><li>Other</li></ul>', html)
        self.assertIn('data-kind="important"', html)
        self.assertIn('Use <strong>trusted</strong> documents.</p><p>Second paragraph.', html)
        self.assertIn('class="code-filename">demo.py', html)
        self.assertIn('<blockquote><p>One Two</p></blockquote>', markdown("> One\n> Two"))
