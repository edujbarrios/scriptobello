"""Hero presentation, portability and source validation."""
from pathlib import Path
import tempfile
import unittest

import scriptobello


class HeroTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.source = Path(directory.name) / "web.py"

    def render(self, text, **kwargs):
        self.source.write_text(text, encoding="utf-8")
        return scriptobello.render_pages(self.source, **kwargs)

    def test_composed_hero_safe_and_portable(self):
        pages = self.render("""@runtime static
@page Home | /
@hero-style spotlight
@hero-align center
@hero-kicker Build <things>
@hero-action Read & learn | /guide/#intro | primary
@hero-action <script> | https://example.com/ | ghost
@hero-image https://example.com/cover.png?a=1&b=2 | A "cover"
@hero Welcome | A **short** description
@hero Another hero
@page Guide | /guide/
@section Intro
""")
        html = pages["index.html"]
        self.assertIn('class="hero hero-with-image" data-style="spotlight" data-align="center"', html)
        self.assertEqual(html.count('<p class="hero-kicker">Build &lt;things&gt;</p>'), 1)
        self.assertIn('href="guide/index.html#intro"', html)
        self.assertIn('class="button button-ghost" href="https://example.com/">&lt;script&gt;</a>', html)
        self.assertIn('src="https://example.com/cover.png?a=1&amp;b=2" alt="A &quot;cover&quot;"', html)
        self.assertIn('fetchpriority="high"', html)
        self.assertNotIn("<script", html)
        self.assertNotIn('class="hero-kicker"', pages["guide/index.html"])
        self.assertEqual(scriptobello.validate(self.source), [])
        info = scriptobello.inspect_document(self.source)["pages"][0]
        self.assertEqual(info["hero_align"], "center")
        self.assertEqual(info["hero_actions"], 2)
        self.assertTrue(info["hero_image"])

    def test_native_image_and_ghost_button(self):
        (self.source.parent / "cover.png").write_bytes(b"\x89PNG\r\n\x1a\n")
        html = self.render("# @hero-image cover.png | Cover\n# @hero Home\n# @button Website | https://example.com | ghost",
                           source_format="python")["index.html"]
        self.assertIn('src="data:image/png;base64,', html)
        self.assertIn('class="button button-ghost"', html)

    def test_invalid_hero_settings(self):
        for text in ("@hero-align right\n@hero H", "@hero-kicker A\n@hero-kicker B\n@hero H",
                     "@hero-action Go | javascript:alert(1)\n@hero H",
                     "@hero-action Go | / | invalid\n@hero H",
                     "@hero-image cover.png\n@hero H", "@hero-image ../cover.png | Cover\n@hero H",
                     "@hero-action Go | /\nNo hero", "@hero-kicker A\n@page Home | /\n@hero H",
                     "@card C\n@hero-align center\n@end\n@hero H",
                     ("@hero-action Go | /\n" * 5) + "@hero H"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                self.render(text)

    def test_command_is_literal_localized_and_scoped(self):
        pages = self.render("""@language es
@page Inicio | /
@hero-command echo "<sample>" | cat
@hero Primer paso
@hero Otro
@page Docs | /docs/
@hero Guía
""")
        home = pages["index.html"]
        self.assertEqual(home.count('<div class="hero-command">'), 1)
        self.assertIn('echo &quot;&lt;sample&gt;&quot; | cat</code>', home)
        self.assertIn('>Copiar comando</button>', home)
        self.assertNotIn('<div class="hero-command">', pages["docs/index.html"])
        self.assertTrue(scriptobello.inspect_document(self.source)["pages"][0]["hero_command"])

    def test_command_static_and_invalid(self):
        html = self.render("# @runtime static\n# @hero-command pip install scriptobello\n# @hero Hello",
                           source_format="python")["index.html"]
        self.assertIn('pip install scriptobello</code>', html)
        self.assertNotIn('class="copy-code"', html)
        for text in ("@hero-command a", "@hero-command a\n@hero-command b\n@hero H",
                     "@card C\n@hero-command a\n@end\n@hero H", "@hero-command a\n@page Home | /\n@hero H"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                self.render(text)

    def test_size_is_scoped(self):
        pages = self.render("@page Home | /\n@hero-size compact\n@hero First\n@hero Second\n@page Guide | /guide/\n@hero Guide")
        self.assertEqual(pages["index.html"].count('<section class="hero" data-size="compact">'), 1)
        self.assertNotIn('data-size="compact"', pages["guide/index.html"])
        metadata = scriptobello.inspect_document(self.source)["pages"]
        self.assertEqual([p["hero_size"] for p in metadata], ["compact", "standard"])
        for text in ("@hero-size small\n@hero H", "@hero-size compact\n@hero-size standard\n@hero H",
                     "@hero-size compact\nNo hero", "@hero-size compact\n@page Home | /\n@hero H",
                     "@card C\n@hero-size compact\n@end\n@hero H"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                self.render(text)

    def test_schema(self):
        entries = {item["name"]: item for item in scriptobello.get_schema()["macros"]}
        for name in ("hero-size", "hero-command", "hero-align", "hero-kicker", "hero-image", "hero-action"):
            self.assertTrue(entries[name]["native_example"].startswith("# @" + name))


if __name__ == "__main__":
    unittest.main()
