"""Regression tests for portable code spans and safe Markdown autolinks."""
import unittest

from scriptobello.markup import inline, markdown
from scriptobello.navigation import Navigation
from scriptobello.references import Footnotes


class InlineMarkdownTests(unittest.TestCase):
    def test_longer_code_spans_keep_literal_backticks_and_escape(self):
        value = "`` `x & y` <tag> `` and `plain`"
        self.assertEqual(inline(value), "<code>`x &amp; y` &lt;tag&gt;</code> and <code>plain</code>")
        self.assertEqual(inline("``unmatched`"), "``unmatched`")
        self.assertEqual(inline("``x`y``"), "<code>x`y</code>")
        self.assertEqual(inline("```x``y```"), "<code>x``y</code>")
        self.assertEqual(inline("`` `a` ``"), "<code>`a`</code>")

    def test_code_spans_keep_footnotes_and_autolinks_literal(self):
        nav = Navigation("/", {"/"}, notes=Footnotes({}))
        self.assertEqual(inline("`` [^missing] <https://example.com> ``", nav, notes=True),
                         "<code>[^missing] &lt;https://example.com&gt;</code>")

    def test_autolinks_are_explicit_and_escaped(self):
        self.assertEqual(inline("<https://example.com/a?x=1&y=2>"),
                         '<a href="https://example.com/a?x=1&amp;y=2">https://example.com/a?x=1&amp;y=2</a>')
        self.assertEqual(inline("<mailto:hello@example.com>"),
                         '<a href="mailto:hello@example.com">mailto:hello@example.com</a>')
        for value in ("<javascript:alert(1)>", "<data:text/html,test>", "<script>", "<https:///missing>"):
            with self.subTest(value=value):
                self.assertNotIn("<a ", inline(value))
                self.assertIn("&lt;", inline(value))

    def test_markdown_table_accepts_longer_code_span_with_pipe(self):
        html = markdown("| Item | Value |\n| --- | --- |\n| `` `x|y` `` | <https://example.com> |")
        self.assertIn("<code>`x|y`</code>", html)
        self.assertIn('<a href="https://example.com">https://example.com</a>', html)
        self.assertEqual(html.count("<td "), 2)
