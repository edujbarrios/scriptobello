"""Static, responsive content components and their validation rules."""
from importlib.resources import files
from pathlib import Path
import tempfile
import unittest

import scriptobello


class UIComponentTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.source = self.root / "site.py"

    def render(self, text):
        self.source.write_text(text, encoding="utf-8")
        return scriptobello.render_pages(self.source)

    def test_grid_size_and_full_card_links(self):
        pages = self.render("""@runtime static
@page Home | /
@grid compact
@link-card <Guide> | /docs/ | Read & learn.
@link-card External | https://example.com
@end
@page Guide | /docs/
@hero Guide
@grid
@link-card Home | /
@end
""")
        home = pages["index.html"]
        guide = pages["docs/index.html"]
        self.assertIn('class="auto-grid" data-size="compact"', home)
        self.assertIn('class="auto-grid" data-size="balanced"', guide)
        self.assertIn('class="link-card" href="docs/index.html"', home)
        self.assertIn('href="../index.html"', guide)
        self.assertIn("&lt;Guide&gt;", home)
        self.assertIn("Read &amp; learn.", home)
        self.assertNotIn("<script>", home)
        self.assertEqual(scriptobello.validate(self.source), [])

    def test_link_card_can_download_opted_in_asset(self):
        html = self.render("""@download-source source.py
@page Home | /
@hero Home
@page Docs | /docs/
@link-card Source | /source.py | Download it
""")["docs/index.html"]
        self.assertIn('href="../source.py" download', html)

    def test_links_and_grid_validation(self):
        for text in ("@link-card Missing URL", "@link-card Bad | javascript:alert(1)",
                     "@grid huge\n@card Card\n@end\n@end", "@grid\n@end"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                self.render(text)

    def test_profile_initials_and_nested_body(self):
        html = self.render("""@runtime static
@profile Alex Rivera | Research & design
**Hello!**
@button Website | https://example.com
@end
""")["index.html"]
        self.assertIn('<span class="profile-avatar profile-initials" aria-hidden="true">AR</span>', html)
        self.assertIn('id="alex-rivera"', html)
        self.assertIn("Research &amp; design", html)
        self.assertIn("<strong>Hello!</strong>", html)
        self.assertIn('href="https://example.com"', html)

    def test_profile_portrait_and_image_safety(self):
        (self.root / "avatar.png").write_bytes(files("scriptobello").joinpath("assets", "logo.png").read_bytes())
        html = self.render("@profile <Alex> | Designer | avatar.png\n@end")["index.html"]
        self.assertIn('class="profile-avatar" src="data:image/png;base64,', html)
        self.assertIn("&lt;Alex&gt;", html)
        self.assertIn('alt="" width="80" height="80"', html)
        for text in ("@profile | Role", "@profile Name | Role | ../outside.png",
                     "@profile Name | Role | javascript:alert(1)", "@profile Name | Role | image.png | Extra"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                self.render(text + "\n@end")

    def test_timeline_order_anchors_and_escaping(self):
        html = self.render("""@timeline Project roadmap
@event Later & future | **Review**
Check the final result.
@end
@event Earlier | Build
Build the product.
@end
@end

[Review](#review)
""")["index.html"]
        self.assertIn('id="project-roadmap"', html)
        self.assertIn('<ol class="timeline-list">', html)
        self.assertIn("Later &amp; future", html)
        self.assertLess(html.index("Later &amp; future"), html.index("Earlier"))
        self.assertIn('<h3 id="review"><strong>Review</strong></h3>', html)
        self.assertEqual(scriptobello.validate(self.source), [])

    def test_faq_native_disclosure(self):
        html = self.render("""@runtime static
@faq Common questions
@question First <question> | open
The **answer**.
@end
@question Second question
More details.
@end
@end
""")["index.html"]
        self.assertIn('id="common-questions"', html)
        self.assertIn('<details class="faq-question" open><summary>First &lt;question&gt;</summary>', html)
        self.assertIn('<details class="faq-question"><summary>Second question</summary>', html)
        self.assertIn("<strong>answer</strong>", html)
        self.assertNotIn("<script>", html)

    def test_bulk_faq_controls_are_localized_and_scoped(self):
        one = "@question Why?\nBecause.\n@end\n"
        group = "@faq Questions\n" + one * 2 + "@end\n"
        html = self.render("@language es\n" + group * 2)["index.html"]
        self.assertEqual(html.count('<button class="faq-toggle"'), 2)
        self.assertEqual(html.count('id="faq-runtime"'), 1)
        self.assertIn('data-expand="Abrir todas las respuestas"', html)
        self.assertIn('data-collapse="Cerrar todas las respuestas"', html)
        self.assertIn('aria-controls="faq-answers"', html)
        self.assertIn('id="faq-answers"', html)
        for source in ("@runtime static\n" + group, "@faq Questions\n" + one + "@end"):
            html = self.render(source)["index.html"]
            self.assertNotIn('class="faq-toggle"', html)
            self.assertNotIn('id="faq-runtime"', html)

    def test_accordion_names_are_unique_and_static(self):
        html = self.render("""# @runtime static
# @accordion Setup
# @panel First <step> | open
# @heading 3 | Install
# **Content**
# @end
# @panel Second
# More detail.
# @end
# @end
# @accordion Other
# @panel One
# Other detail.
# @end
# @end
""")["index.html"]
        self.assertIn('<details class="accordion-panel" name="accordion-group" open>', html)
        self.assertIn('<details class="accordion-panel" name="accordion-group">', html)
        self.assertIn('<details class="accordion-panel" name="accordion-group-2">', html)
        self.assertIn("First &lt;step&gt;", html)
        self.assertIn('id="install"', html)
        self.assertNotIn("<script", html)
        for text in ("@accordion Empty\n@end", "@panel Orphan\nText\n@end",
                     "@accordion Bad\nText\n@end",
                     "@accordion Bad\n@panel Empty\n@end\n@end",
                     "@accordion Bad\n@panel Wrong | closed\nText\n@end\n@end",
                     "@accordion Bad\n@panel A | open\nText\n@end\n@panel B | open\nText\n@end\n@end"):
            with self.subTest(text=text):
                self.source.write_text(text, encoding="utf-8")
                with self.assertRaises(ValueError):
                    scriptobello.inspect_document(self.source)

    def test_structural_validation(self):
        for text in ("@event Today | Event\n@end", "@timeline Roadmap\nNot an event\n@end",
                     "@timeline Roadmap\n@end", "@timeline Test\n@event Date only\n@end\n@end",
                     "@question Orphan\nAnswer\n@end", "@faq FAQ\n@question Empty\n@end\n@end",
                     "@faq FAQ\n@question Wrong | closed\nAnswer\n@end\n@end", "@faq FAQ\n@end"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                self.render(text)

    def test_native_comment_mode(self):
        html = self.render("""# @grid
# @link-card Home | /
# @profile Alex | Designer
# About.
# @end
# @end
# @faq Questions
# @question First
# Answer.
# @end
# @end
""")["index.html"]
        self.assertIn('class="auto-grid"', html)
        self.assertIn('class="profile"', html)
        self.assertIn('class="faq-question"', html)
