"""Language-aware highlighting preserves original source and escapes markup."""
from html import unescape
import re
import unittest

from scriptobello.controls import code_block
from scriptobello.highlight import highlight_code, language_label
from scriptobello.markup import markdown
from scriptobello.navigation import Navigation


class HighlightTests(unittest.TestCase):
    def test_language_specific_tokens_and_round_trip(self):
        cases = [
            ("py", 'def greet():\n    return "Hello" # comment\n', "keyword", "def"),
            ("js", 'const greeting = "Hello"; // comment', "keyword", "const"),
            ("ts", 'interface User { name: string }', "keyword", "interface"),
            ("bash", 'echo "$HOME"\nexport PATH=$PATH', "variable", "$PATH"),
            ("json", '{"count": 42, "ok": true}', "property", '"count"'),
            ("html", '<div title="a > b"><script>alert(1)</script></div>', "tag", '<div title="a > b">'),
            ("xml", '<item value="x"/>', "tag", '<item value="x"/>'),
            ("css", '.box { color: #40e0d0; } /* comment */', "property", "color"),
            ("sql", "SeLeCt 'hello' FROM users WHERE id=2", "keyword", "SeLeCt"),
            ("yml", "enabled: true\nname: 'Example'", "property", "enabled"),
            ("toml", '[project]\nname = "hello"', "property", "name"),
            ("r", "if (TRUE) print(42) # demo", "keyword", "TRUE"),
        ]
        for language, code, style, value in cases:
            with self.subTest(language=language):
                html = highlight_code(code, language)
                matches = re.findall(f'<span class="syntax-{style}">(.*?)</span>', html, re.DOTALL)
                self.assertIn(value, [unescape(item) for item in matches])
                self.assertEqual(unescape(re.sub(r'</?span(?: class="syntax-\w+")?>', '', html)), code)
                self.assertNotIn("<script>", html)

    def test_scrollable_code_region_is_focusable_and_localized(self):
        html = code_block("source", "python", "en", 'demo"<.py')
        self.assertIn('tabindex="0" role="region" aria-label="Python code: demo&quot;&lt;.py"', html)
        static = code_block("source", "python", "es", interactive=False)
        self.assertIn('tabindex="0" role="region" aria-label="Código en Python"', static)
        self.assertNotIn("copy-code", static)
        self.assertNotIn("wrap-code", static)
        self.assertIn('class="wrap-code" aria-pressed="false" hidden>Wrap lines</button>', html)
        self.assertIn("Ajustar líneas", code_block("source", "python", "es"))
        self.assertIn("<code class=", static)

    def test_unknown_language_and_incomplete_snippets(self):
        for language in ("", "text", "brainfuck", 'x" onclick="bad'):
            self.assertEqual(highlight_code("<b>&", language), "&lt;b&gt;&amp;")
        self.assertEqual(highlight_code('print("broken', "python"), 'print(&quot;broken')
        self.assertEqual(language_label("js"), "JavaScript")
        self.assertEqual(language_label("YML"), "YAML")

    def test_fenced_language_toolbar_escaped_and_localized(self):
        fence = chr(96) * 3
        nav = Navigation("/", {"/"}, language="es")
        html = markdown(f'{fence}javascript\nconst name = "Edu";\n{fence}\n{fence}\ntext\n{fence}', nav)
        self.assertIn('class="code-language">JavaScript</span>', html)
        self.assertIn('class="code-language">Texto</span>', html)
        self.assertIn('class="syntax-keyword">const</span>', html)
        self.assertIn("Copiar código", html)
        unsafe = markdown(f'{fence}bad" onclick="x\n<script>\n{fence}')
        self.assertNotIn(' onclick=', unsafe)
        self.assertIn('&quot;', code_block('safe', 'bad" onclick="x', 'en'))
        self.assertNotIn('<script>', unsafe)


if __name__ == "__main__":
    unittest.main()
