"""Static technical documentation components and per-page width."""
from pathlib import Path
import tempfile
import unittest

import scriptobello


class TechnicalTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.source = Path(directory.name) / "site.py"

    def render(self, text, paths=()):
        self.source.write_text(text, encoding="utf-8")
        return scriptobello.render_pages(self.source, namespace={"paths": paths})

    def test_file_tree_is_escaped_nested_and_does_not_read_files(self):
        html = self.render("@runtime static\n@language es\n@file-tree paths | <Structure>\n",
                           ["README.md", "src/package/__init__.py", "src/<file>.py", "docs/"])["index.html"]
        self.assertIn("<figcaption>&lt;Structure&gt;</figcaption>", html)
        self.assertIn("Carpeta: ", html)
        self.assertIn("Archivo: ", html)
        self.assertIn("&lt;file&gt;.py", html)
        self.assertIn("docs/", html)
        self.assertIn("__init__.py", html)
        self.assertNotIn("<script>", html)

    def test_tree_rejects_traversal_conflicts_and_duplicate_paths(self):
        for paths in (["../secret"], ["/root"], ["C:/absolute"], ["a\\b"], ["a//b"], ["a/./b"],
                      ["src", "src/file.py"], ["file.py", "file.py"], ["a/b/c/d/e/f/g/h/i"]):
            with self.subTest(paths=paths), self.assertRaises(ValueError):
                self.render("@file-tree paths | Tree\n", paths)

    def test_http_endpoint_heading_and_markdown(self):
        html = self.render("""@runtime static
@endpoint get | /v1/projects/{id} | A **project**
JSON payload.
@section Parameters
@badge success | 200 OK
@end

[Endpoint](#get-v1-projects-id)
""")["index.html"]
        self.assertIn('id="get-v1-projects-id"', html)
        self.assertIn('data-method="GET"', html)
        self.assertIn('<code>/v1/projects/{id}</code>', html)
        self.assertIn("A <strong>project</strong>", html)
        self.assertIn("200 OK", html)
        self.assertEqual(scriptobello.validate(self.source), [])
        self.assertNotIn("<script>", html)

    def test_endpoint_validation_and_nested_layout(self):
        for macro in ("@endpoint UNKNOWN | /v1/x", "@endpoint GET | https://x.com", "@endpoint GET | //x",
                      "@endpoint POST | /path with spaces", "@endpoint GET"):
            with self.subTest(macro=macro), self.assertRaises(ValueError):
                self.render(macro + "\n@end")
        html = self.render("@card API\n@endpoint DELETE | /v1/x\nDelete it.\n@end\n@end")["index.html"]
        self.assertIn('data-method="DELETE"', html)

    def test_shortcut_labels_and_validation(self):
        html = self.render("@shortcut Ctrl+Shift+K | **Search**")["index.html"]
        self.assertIn("<kbd>Ctrl</kbd>", html)
        self.assertIn("<kbd>Shift</kbd>", html)
        self.assertIn("<strong>Search</strong>", html)
        for macro in ("@shortcut Ctrl+ | Search", "@shortcut K", "@shortcut K | "):
            with self.subTest(macro=macro), self.assertRaises(ValueError):
                self.render(macro)

    def test_wide_layout_is_per_page_and_optional(self):
        pages = self.render("@page Home | /\n@width wide\n@hero Home\n@page Guide | /guide/\n@hero Guide\n")
        self.assertIn('class="layout is-wide"', pages["index.html"])
        self.assertNotIn('class="layout is-wide"', pages["guide/index.html"])
        for macro in ("@width gigantic", "@card Card\n@width wide\n@end"):
            with self.subTest(macro=macro), self.assertRaises(ValueError):
                self.render(macro)

    def test_native_python_comments(self):
        html = self.render("# @file-tree paths | Tree\n# @endpoint GET | /project\n# Read\n# @end\n# @shortcut Ctrl+K | Search\n", ["src/"])["index.html"]
        self.assertIn('class="file-tree"', html)
        self.assertIn('data-method="GET"', html)
        self.assertIn("<kbd>Ctrl</kbd>", html)
