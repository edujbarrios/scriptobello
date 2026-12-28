"""Regression coverage for split layouts, property lists and source comparisons."""
from pathlib import Path
import tempfile
import unittest

import scriptobello
from scriptobello.source import read_document
from scriptobello.execution import execute_document


class TechnicalCompositionTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.source = Path(directory.name) / "site.py"

    def render(self, text):
        self.source.write_text(text, encoding="utf-8")
        document, program = read_document(self.source)
        namespace = {}
        execute_document(document, program if program is not None else text, namespace, str(self.source))
        return scriptobello.render_pages(self.source, namespace=namespace)["index.html"]

    def test_split_layout_content_and_anchors(self):
        html = self.render("""@runtime static
@split left
@pane Example
@code python
print("safe")
@end
@end
@pane Explanation
**Useful** text.
@end
@end
[Go to explanation](#explanation)
""")
        self.assertIn('class="split-layout" data-ratio="left"', html)
        self.assertEqual(html.count('<div class="split-pane">'), 2)
        self.assertIn('id="explanation"', html)
        self.assertIn('<strong>Useful</strong>', html)
        self.assertNotIn("<script>", html)
        self.assertEqual(scriptobello.validate(self.source), [])

    def test_equal_split_and_optional_titles(self):
        html = self.render("@split\n@pane\nOne\n@end\n@pane\nTwo\n@end\n@end")
        self.assertIn('data-ratio="equal"', html)
        self.assertNotIn('<h3 id="section">', html)

    def test_split_invalid_structure(self):
        for text in ("@split huge\n@end", "@split\n@pane One\nText\n@end\n@end",
                     "@split\n@pane One\nText\n@end\n@pane Two\nText\n@end\n@pane Three\nText\n@end\n@end",
                     "@split\n@pane One\n@end\n@pane Two\nText\n@end\n@end",
                     "@pane Outside\nText\n@end", "@split\nText\n@end"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                self.render(text)

    def test_properties_semantics_and_escaping(self):
        html = self.render("""@properties Configuration
@property **Timeout** | `30` seconds
@property Link | [Configuration](#configuration)
@property <tag> | A & B | C
@end
""")
        self.assertIn('<dl class="property-list">', html)
        self.assertEqual(html.count('<div class="property-row">'), 3)
        self.assertIn('<dt><strong>Timeout</strong></dt><dd><code>30</code> seconds</dd>', html)
        self.assertIn('href="#configuration"', html)
        self.assertIn('&lt;tag&gt;', html)
        self.assertIn('A &amp; B | C', html)
        self.assertEqual(scriptobello.validate(self.source), [])

    def test_property_validation(self):
        for text in ("@property Key | Value", "@properties\n@end",
                     "@properties\nText\n@end", "@properties\n@property Key\n@end",
                     "@properties\n@property | Value\n@end"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                self.render(text)

    def test_property_link_safety(self):
        html = self.render("@properties\n@property Link | [Bad](javascript:alert(1))\n@end")
        self.assertNotIn('href="javascript:', html)

    def test_diff_added_removed_context_and_escaping(self):
        html = self.render("""@runtime static
@python
before = "same\\n<old>\\n"
after = "same\\n<new>\\nextra\\n"
@end
@diff before | after | **Update**
""")
        self.assertIn('<figure class="code-diff">', html)
        self.assertIn('<strong>Update</strong>', html)
        self.assertIn('data-kind="context"> same', html)
        self.assertIn('data-kind="removed">-&lt;old&gt;', html)
        self.assertIn('data-kind="added">+&lt;new&gt;', html)
        self.assertIn('>+2</span>', html)
        self.assertIn('>−1</span>', html)
        self.assertNotIn('<script>', html)

    def test_no_changes_and_localization(self):
        html = self.render("""@language es
@python
before = "a\\r\\nb\\r\\n"
after = "a\\nb\\n"
@end
@diff before | after
""")
        self.assertIn("Cambios en el código", html)
        self.assertIn("Sin cambios", html)
        self.assertNotIn('class="diff-line"', html)

    def test_final_newline_is_a_real_change(self):
        html = self.render("""@python
before = "last"
after = "last\\n"
@end
@diff before | after
""")
        self.assertIn('data-kind="removed">-last', html)
        self.assertIn('data-kind="added">+last', html)
        self.assertEqual(html.count('data-kind="note"'), 1)
        self.assertIn("No newline at end of file", html)

    def test_diff_invalid_values(self):
        for code, macro in (("before = 1\nafter = 'x'", "@diff before | after"),
                            ("before = 'x' * 128001\nafter = ''", "@diff before | after"),
                            ("before = 'x\\n' * 501\nafter = ''", "@diff before | after"),
                            ("before = 'x'", "@diff before | missing"),
                            ("before = 'x'", "@diff before")):
            with self.subTest(code=code, macro=macro), self.assertRaises(ValueError):
                self.render(f"@python\n{code}\n@end\n{macro}")

    def test_native_comment_mode(self):
        html = self.render("""before = "a"
after = "b"
# @split right
# @pane A
# @properties
# @property Key | Value
# @end
# @end
# @pane B
# @diff before | after
# @end
# @end
""")
        self.assertIn('data-ratio="right"', html)
        self.assertIn('class="property-row"', html)
        self.assertIn('class="code-diff"', html)
