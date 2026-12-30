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

    def test_schema(self):
        entries = {item["name"]: item for item in scriptobello.get_schema()["macros"]}
        for name in ("hero-align", "hero-kicker", "hero-image", "hero-action"):
            self.assertTrue(entries[name]["native_example"].startswith("# @" + name))


if __name__ == "__main__":
    unittest.main()
