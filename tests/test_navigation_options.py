"""Page-scoped navigation labels and native disclosure defaults."""
from pathlib import Path
import tempfile
import unittest

import scriptobello


class NavigationOptionsTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.source = Path(directory.name) / "web.py"

    def write(self, source):
        self.source.write_text(source, encoding="utf-8")

    def test_sidebar_labels_and_toc_state_are_page_scoped(self):
        self.write("""@title Library
@navigation sidebar
@pagination on
@page Home | /
@section Overview
@page Full developer reference | /reference/
@nav-label API & examples
@toc-state closed
@section Installation
@page Guides | /guides/
@section Overview
""")
        pages = scriptobello.render_pages(self.source)
        home = pages["index.html"]
        reference = pages["reference/index.html"]
        guide = pages["guides/index.html"]
        self.assertIn('href="reference/index.html">API &amp; examples</a>', home)
        self.assertIn('aria-current="page">API &amp; examples</a>', reference)
        self.assertIn('<strong>API &amp; examples</strong></span>', reference)
        self.assertIn('<strong>Full developer reference</strong></a>', home)
        self.assertIn('<title>Full developer reference · Library</title>', reference)
        self.assertIn('<details class="toc-disclosure"><summary>On this page</summary>', reference)
        self.assertIn('href="#installation">Installation</a>', reference)
        self.assertIn('<details class="toc-disclosure" open>', guide)
        self.assertEqual(scriptobello.validate(self.source), [])
        info = scriptobello.inspect_document(self.source)["pages"]
        self.assertEqual([p["navigation_label"] for p in info], ["Home", "API & examples", "Guides"])
        self.assertEqual([p["toc_state"] for p in info], ["open", "closed", "open"])

    def test_native_static_top_navigation_and_open_details(self):
        self.write("""# @runtime static
# @page Home | /
# @nav-label Start <here>
# @toc-state closed
# @section Overview
# @details-open **Prerequisites**
# Python 3.11+
# @end
# @details More
# Additional text
# @end
# @page Hidden | /hidden/ | hidden
# @nav-label Hidden menu
# @toc off
# @toc-state closed
# @section Private layout
""")
        pages = scriptobello.render_pages(self.source, source_format="python")
        html = pages["index.html"]
        self.assertIn('aria-current="page">Start &lt;here&gt;</a>', html)
        self.assertNotIn(">Hidden menu</a>", html)
        self.assertIn('<details class="details" open><summary><strong>Prerequisites</strong></summary>', html)
        self.assertIn('<details class="details"><summary>More</summary>', html)
        self.assertIn('<details class="toc-disclosure">', html)
        self.assertNotIn('<script', html)
        self.assertNotIn('<aside class="toc"', pages["hidden/index.html"])

    def test_invalid_page_settings(self):
        for source in (
            "@toc-state maybe", "@toc-state open\n@toc-state closed",
            "@nav-label A\n@nav-label B", "@nav-label",
            "@toc-state open\n@page Home | /", "@nav-label A\n@page Home | /",
            "@card Card\n@toc-state closed\n@end", "@card Card\n@nav-label A\n@end",
            "@details-open Missing end",
        ):
            with self.subTest(source=source):
                self.write(source)
                report = scriptobello.diagnose_document(self.source)
                self.assertFalse(report["ok"], report)
                self.assertFalse(report["executed"])
                self.assertIsNotNone(report["diagnostics"][0]["line"])

    def test_macros_available_in_schema(self):
        macros = {entry["name"]: entry for entry in scriptobello.get_schema()["macros"]}
        for name in ("nav-label", "toc-state", "details-open"):
            self.assertTrue(macros[name]["native_example"].startswith("# @" + name))
