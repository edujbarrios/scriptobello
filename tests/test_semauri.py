from html import unescape
from pathlib import Path
import re
import tempfile
import unittest

import scriptobello
from scriptobello.highlight import highlight_code, language_label
from scriptobello.source import read_document, _CODE_SHORTCUTS


class SemauriTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "sample.py"

    def test_round_trip(self):
        sample = ('# note\nlet value be 1_000.25. // units\n/* two\nlines */\n'
                  'print """Hello\n<script>""".\nprint r#"a # b"#.\nend.')
        for name in ("semauri", "SURI"):
            html = highlight_code(sample, name)
            self.assertEqual(language_label(name), "Semauri")
            self.assertEqual(unescape(re.sub(r"</?span[^>]*>", "", html)), sample)
            self.assertIn('syntax-keyword">let</span>', html)
            self.assertIn('syntax-number">1_000.25</span>', html)
            self.assertEqual(html.count('syntax-comment'), 3)
            self.assertEqual(html.count('syntax-string'), 2)
            self.assertNotIn("<script>", html)

    def test_shortcuts_are_inert(self):
        macros = {m["name"]: m for m in scriptobello.get_schema()["macros"]}
        for name in _CODE_SHORTCUTS:
            with self.subTest(name=name):
                self.assertEqual(macros[name]["formats"], ["dsl"])
                body = macros[name]["example"].replace("@end", "@title Literal\n<script>bad()</script>\n@end")
                self.path.write_text(body, encoding="utf-8")
                doc, program = read_document(self.path)
                self.assertFalse(program.strip())
                self.assertEqual(doc.pages[0].blocks[0].kind, "code")
                html = scriptobello.render_pages(self.path)["index.html"]
                self.assertIn(f'code-language">{language_label(name)}</span>', html)
                self.assertNotIn("<script>bad()", html)
                self.assertIn("Literal", html)

    def test_files_fences_and_errors(self):
        (self.path.parent / "hello.suri").write_text('print "Hola".', encoding="utf-8")
        self.path.write_text('@runtime static\n@code-file hello.suri\n@semauri | test.suri\nlet x be 2.\n@end\n@code semauri\nprint 1.\n@end', encoding="utf-8")
        html = scriptobello.render_pages(self.path)["index.html"]
        self.assertEqual(html.count('code-language">Semauri</span>'), 3)
        self.assertIn("test.suri", html)
        self.assertNotIn("<script", html)
        fence = chr(96) * 3
        self.path.write_text(f"# @title Example\n# {fence}@semauri\n# print 3.\n# {fence}", encoding="utf-8")
        self.assertIn('syntax-keyword">print</span>', scriptobello.render_pages(self.path)["index.html"])
        for source in ("@semauri\n@end", "@semauri\nprint 3."):
            self.path.write_text(source, encoding="utf-8")
            self.assertFalse(scriptobello.diagnose_document(self.path)["ok"])
