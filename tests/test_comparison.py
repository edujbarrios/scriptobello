"""Semantic comparison tables, glossary lists and source-only diagnostics."""
from pathlib import Path
import tempfile
import unittest

import scriptobello


class ComparisonTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.source = Path(directory.name) / "web.py"

    def write(self, source):
        self.source.write_text(source, encoding="utf-8")

    def test_comparison_static_and_portable_links(self):
        self.write("""@runtime static
@page Home | /
@comparison **Choices** & results | Feature | A | B
@compare Runtime | [Guide](/guide/) | <script>
@compare Cost | `0` | **Free**
@end
@page Guide | /guide/
@section Setup
""")
        html = scriptobello.render_pages(self.source)["index.html"]
        self.assertIn('<h2 id="choices-results"><strong>Choices</strong> &amp; results</h2>', html)
        self.assertIn('role="region" aria-label="Choices &amp; results" tabindex="0"', html)
        self.assertIn('<th scope="col">Feature</th><th scope="col">A</th>', html)
        self.assertIn('<th scope="row">Runtime</th><td><a href="guide/index.html">Guide</a></td><td>&lt;script&gt;</td>', html)
        self.assertIn('<td><code>0</code></td><td><strong>Free</strong></td>', html)
        self.assertNotIn("<script", html)
        self.assertEqual(scriptobello.validate(self.source), [])

    def test_glossary_native_and_standalone_definition(self):
        self.write("""# @runtime static
# @glossary Key terms
# @definition **Macro** | Declarative syntax
# @definition Pipe | A | B
# @end
# @definition HTML | A portable format
""")
        html = scriptobello.render_pages(self.source, source_format="python")["index.html"]
        self.assertIn('<section class="glossary"><h2 id="key-terms">Key terms</h2><dl>', html)
        self.assertIn('<dt><strong>Macro</strong></dt><dd>Declarative syntax</dd>', html)
        self.assertIn('<dt>Pipe</dt><dd>A | B</dd>', html)
        self.assertIn('<dl class="definition"><dt>HTML</dt><dd>A portable format</dd></dl>', html)

    def test_invalid_source_reports_line_without_execution(self):
        sources = (
            "@comparison Title | Feature | One\n@end",
            "@comparison Title | Feature | A | B\n@end",
            "@comparison Title | Feature | A | B\n@compare Row | Missing\n@end",
            "@comparison Title | Feature | A | B\n@compare Row | A | \n@end",
            "@comparison Title | Feature | A | B\n@compare Row | A | B | Extra\n@end",
            "@compare Row | A | B",
            "@glossary Terms\n@end",
            "@glossary Terms\nPlain text\n@end",
            "@glossary Terms\n@definition Missing\n@end",
            "@definition | Missing term",
        )
        for source in sources:
            with self.subTest(source=source):
                self.write(source)
                report = scriptobello.diagnose_document(self.source)
                self.assertFalse(report["ok"])
                self.assertFalse(report["executed"])
                self.assertIsNotNone(report["diagnostics"][0]["line"])

    def test_native_examples_in_schema(self):
        macros = {m["name"]: m for m in scriptobello.get_schema()["macros"]}
        for name in ("comparison", "compare", "glossary", "definition"):
            self.assertTrue(macros[name]["native_example"].startswith("# @" + name))
