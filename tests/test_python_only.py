"""Regression tests for the Python authoring and script-free publishing path."""
import ast
from html.parser import HTMLParser
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

import scriptobello

ROOT = Path(__file__).resolve().parents[1]


class Tags(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.tags = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))


class PythonOnlyTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.source = self.root / "web.py"

    def write(self, source):
        self.source.write_text(source, encoding="utf-8")

    def test_quality_checks_use_python_only(self):
        for folder in ("tests", "scripts"):
            for path in (ROOT / folder).rglob("*"):
                self.assertNotIn(path.suffix, {".js", ".mjs", ".cjs", ".ts", ".tsx"})
                if path.suffix == ".py":
                    tree = ast.parse(path.read_text(encoding="utf-8"))
                    for node in ast.walk(tree):
                        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                            self.assertNotIn(node.func.attr,
                                             {"evaluate", "evaluate_handle", "add_init_script", "exec_js"},
                                             f"{path}:{node.lineno}")
        workflow = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        for marker in ("setup-node", "npm install", "npm test", "node scripts/"):
            self.assertNotIn(marker, workflow)

    def test_static_pages_without_scripts_or_runtime_controls(self):
        self.write("""@title Static
@runtime static
@theme light
@page Home | /
@hero Hello
@button Docs | /docs/
@details Example
```python
print("Hello")
```
@end
@tabs Languages
@tab Python
First panel.
@end
@tab R
Second panel.
@end
@end
@progress 1 | 2 | Status
@page Docs | /docs/
# Documentation
""")
        pages = scriptobello.render_pages(self.source)
        self.assertEqual(scriptobello.validate(self.source), [])
        for html in pages.values():
            tags = Tags(html).tags
            self.assertNotIn("script", [tag for tag, _ in tags])
            self.assertEqual(tags[0][1]["data-theme"], "light")
            self.assertEqual(tags[0][1]["data-runtime"], "static")
            self.assertIn("script-src 'none'", html)
            self.assertFalse(any(attrs.get("id") in {"theme-toggle", "site-search-input"}
                                 or attrs.get("class") in {"copy-code", "tab-list"} for _, attrs in tags))
        home = pages["index.html"]
        self.assertIn("First panel.", home)
        self.assertIn("Second panel.", home)
        self.assertIn("<progress", home)
        self.assertIn("<details", home)
        self.assertIn("syntax-", home)

    def test_runtime_defaults_and_native_mode(self):
        self.write("# @title Native\n# @runtime static\n# @theme light\n# @hero Home\n")
        self.assertNotIn("<script>", scriptobello.render_pages(self.source)["index.html"])
        self.write("@hero Home")
        default = scriptobello.render_pages(self.source)["index.html"]
        self.assertIn('data-theme="dark"', default)
        self.assertIn('id="theme-toggle"', default)
        self.write("@theme light\n@hero Home")
        self.assertIn('data-theme="light"', scriptobello.render_pages(self.source)["index.html"])
        for invalid in ("@runtime unknown", "@theme red", "@details Nested\n@runtime static\n@end"):
            self.write(invalid)
            with self.assertRaises(ValueError):
                scriptobello.render_pages(self.source)

    def test_archive_reproducibility_and_explicit_source_export(self):
        self.write("@base-url https://example.com/\n@runtime static\n@page Home | /\n@button Docs | /docs/\n@page Docs | /docs/\n# Guide")
        first = scriptobello.export_zip(self.source, self.root / "first.zip")
        second = scriptobello.export_zip(self.source, self.root / "second.zip")
        self.assertEqual(first.read_bytes(), second.read_bytes())
        with ZipFile(first) as archive:
            self.assertEqual(archive.namelist(), ["docs/index.html", "index.html", "sitemap.xml"])
            self.assertIsNone(archive.testzip())
            self.assertNotIn(b"<script>", archive.read("index.html"))
        with self.assertRaises(FileExistsError):
            scriptobello.export_zip(self.source, first)
        self.write("@download-source document.py\n@hero Home")
        with ZipFile(scriptobello.export_zip(self.source, self.root / "source.zip")) as archive:
            self.assertEqual(archive.read("document.py"), self.source.read_bytes())

    def test_archive_validates_before_writing_and_never_executes(self):
        self.write("@hero Home\n@button Missing | /missing/")
        destination = self.root / "bad.zip"
        with self.assertRaises(ValueError):
            scriptobello.export_zip(self.source, destination)
        self.assertFalse(destination.exists())
        self.write("@hero Home\n@python\nraise RuntimeError('not executed')\n@end")
        scriptobello.export_zip(self.source, destination)
        self.assertTrue(destination.exists())

    def test_archive_cli_executes_python_once(self):
        self.write("@hero Home\n@python\ncount = 7\n@end\n@metric count | Count")
        destination = self.root / "cli.zip"
        result = subprocess.run([sys.executable, "-m", "scriptobello", str(self.source),
                                 "--archive", str(destination)], cwd=self.root, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        with ZipFile(destination) as archive:
            self.assertIn(b'class="metric-value">7', archive.read("index.html"))
        self.assertFalse((self.root / "_site").exists())
