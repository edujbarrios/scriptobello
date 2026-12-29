"""Checklist source validation, accessibility and script-free rendering."""
from pathlib import Path
import tempfile
import unittest

import scriptobello


class ChecklistTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.source = Path(directory.name) / "check.py"

    def write(self, text):
        self.source.write_text(text, encoding="utf-8")

    def render(self, text):
        self.write(text)
        return scriptobello.render_pages(self.source)["index.html"]

    def test_completion_and_semantic_states(self):
        html = self.render("""@runtime static
@checklist Release readiness
@check done | **Write** | <Completed> & ready
@check pending | Review
@check blocked | Deploy | Waiting | approval
@end
@checklist Release readiness
@check done | Tested
@end
""")
        self.assertIn('aria-valuetext="1 of 3 completed" value="1" max="3"', html)
        self.assertIn('aria-valuetext="1 of 1 completed" value="1" max="1"', html)
        self.assertIn('id="checklist-release-readiness-2"', html)
        self.assertIn('<span class="check-label"><strong>Write</strong></span>', html)
        self.assertIn('&lt;Completed&gt; &amp; ready', html)
        self.assertIn('Waiting | approval', html)
        self.assertIn('data-state="blocked"', html)
        self.assertIn('class="check-state">Blocked</span>', html)
        self.assertNotIn("<script>", html)
        self.assertEqual(scriptobello.validate(self.source), [])

    def test_zero_completion_and_spanish_native_format(self):
        html = self.render("""import scriptobello
# @language es
# @checklist Tareas
# @check pending | Revisar
# @check blocked | Publicar
# @end
""")
        self.assertIn('aria-valuetext="0 de 2 completados" value="0" max="2"', html)
        self.assertIn('class="check-state">Pendiente</span>', html)
        self.assertIn('class="check-state">Bloqueado</span>', html)

    def test_invalid_macros_fail_source_diagnostics(self):
        for text in ("@check done | Missing parent", "@checklist Empty\n@end",
                     "@checklist Invalid\n@check unknown | Label\n@end",
                     "@checklist Invalid\n@check done |\n@end",
                     "@checklist Invalid\nUnexpected Markdown\n@end",
                     "@checklist Missing end\n@check done | Label"):
            with self.subTest(text=text):
                self.write(text)
                report = scriptobello.diagnose_document(self.source)
                self.assertFalse(report["ok"], report)
                self.assertFalse(report["executed"])

    def test_schema_contains_examples(self):
        macros = {entry["name"]: entry for entry in scriptobello.get_schema()["macros"]}
        self.assertIn("@checklist", macros["checklist"]["example"])
        self.assertIn("@check blocked", macros["check"]["example"])


if __name__ == "__main__":
    unittest.main()
