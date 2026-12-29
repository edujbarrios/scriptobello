"""Non-executing document inspection through the Python API and CLI."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import scriptobello


class InspectionTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.source = self.root / "web.py"

    def test_api_and_cli_inspect_without_executing_or_rendering(self):
        marker = self.root / "executed"
        self.source.write_text(f"""import scriptobello
@title Inspection
@color #40E0D0
@navigation sidebar
@pagination on
@download-source source.py
@page Home | /
@width wide
@python
from pathlib import Path
Path({str(marker)!r}).touch()
@end
@grid
@profile Alex | Designer
@metric missing | A value
@end
@link-card Guide | /docs/
@end
@page Guide | /docs/ | hidden
@nav-group Guides
@toc off
@search off
@download-data report.json | unavailable | Download
""", encoding="utf-8")
        info = scriptobello.inspect_document(self.source)
        self.assertEqual(info["title"], "Inspection")
        self.assertEqual(info["navigation"], "sidebar")
        self.assertTrue(info["pagination"])
        self.assertEqual(info["pages"][0]["width"], "wide")
        self.assertEqual(info["pages"][0]["components"], {"grid": 1, "link-card": 1, "metric": 1, "profile": 1})
        self.assertEqual(info["pages"][1]["output"], "docs/index.html")
        self.assertFalse(info["pages"][1]["visible_in_navigation"])
        self.assertFalse(info["pages"][1]["toc"])
        self.assertTrue(info["pages"][0]["searchable"])
        self.assertFalse(info["pages"][1]["searchable"])
        self.assertEqual(info["publication_assets"], ["report.json", "source.py"])
        result = subprocess.run([sys.executable, "-m", "scriptobello", str(self.source), "--inspect"],
                                capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(result.stdout), info)
        self.assertFalse(marker.exists())
        self.assertEqual(list(self.root.iterdir()), [self.source])

    def test_native_comment_inspection_and_invalid_source(self):
        self.source.write_text("# @title Native\nraise RuntimeError('not executed')\n# @hero Home\n", encoding="utf-8")
        info = scriptobello.inspect_document(self.source, source_format="python")
        self.assertEqual(info["title"], "Native")
        self.assertEqual(info["pages"][0]["components"], {"hero": 1})
        self.source.write_text("@grid\n@card Unclosed\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            scriptobello.inspect_document(self.source)
