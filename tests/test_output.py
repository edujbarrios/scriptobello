"""Generated-file ownership, safe rebuild and validation tests."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import scriptobello
from scriptobello.output import _atomic_write


class OutputTests(unittest.TestCase):
    def test_remove_stale_generated_pages_but_preserve_other_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "site.py"
            output = root / "public"
            source.write_text("@page Home | /\n@hero Home\n@page Old | /old/\n@hero Old\n")
            scriptobello.build(source, output)
            unrelated = output / "notes.txt"
            unrelated.write_text("keep")
            source.write_text("@title New\n@hero New")
            scriptobello.build(source, output)
            self.assertFalse((output / "old" / "index.html").exists())
            self.assertEqual(unrelated.read_text(), "keep")
            self.assertTrue((output / ".scriptobello-manifest.json").exists())

    def test_rebuild_writes_only_changed_pages_and_manifest(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "site.py"
            output = root / "public"
            original = ("@runtime static\n@page Home | /\n@hero Home\n"
                        "@page Guide | /guide/\n@section Guide\nOriginal guide.\n"
                        "@download-data data.json | records | Download\n")
            source.write_text(original, encoding="utf-8")
            namespace = {"records": [{"count": 42}]}
            scriptobello.build(source, output, namespace=namespace)
            paths = [output / name for name in ("index.html", "guide/index.html",
                                                 "data.json", ".scriptobello-manifest.json")]
            before = {path: path.stat().st_mtime_ns for path in paths}
            with patch("scriptobello.output._atomic_write", wraps=_atomic_write) as write:
                scriptobello.build(source, output, namespace=namespace)
                write.assert_not_called()
            self.assertEqual({path: path.stat().st_mtime_ns for path in paths}, before)
            source.write_text(original.replace("Original guide.", "Updated guide."), encoding="utf-8")
            with patch("scriptobello.output._atomic_write", wraps=_atomic_write) as write:
                scriptobello.build(source, output, namespace=namespace)
                self.assertEqual({call.args[0] for call in write.call_args_list}, {paths[1].resolve(), paths[3].resolve()})
            self.assertIn("Updated guide.", paths[1].read_text(encoding="utf-8"))
            self.assertEqual(paths[0].stat().st_mtime_ns, before[paths[0]])
            self.assertEqual(paths[2].stat().st_mtime_ns, before[paths[2]])

    def test_unrelated_and_modified_files_are_preserved(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "site.py"
            output = root / "public"
            output.mkdir()
            target = output / "index.html"
            target.write_text("owned by the author")
            source.write_text("@hero Site")
            with self.assertRaisesRegex(ValueError, "unrelated"):
                scriptobello.build(source, output)
            self.assertEqual(target.read_text(), "owned by the author")
            target.unlink()
            scriptobello.build(source, output)
            target.write_text("manual edit")
            with self.assertRaisesRegex(ValueError, "was modified"):
                scriptobello.build(source, output)
            self.assertEqual(target.read_text(), "manual edit")

    def test_stale_page_with_manual_edit_is_not_deleted(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "site.py"
            output = root / "public"
            source.write_text("@page Home | /\n@hero Home\n@page Old | /old/\n@hero Old")
            scriptobello.build(source, output)
            stale = output / "old" / "index.html"
            stale.write_text("manual edit")
            source.write_text("@hero New")
            scriptobello.build(source, output)
            self.assertEqual(stale.read_text(), "manual edit")

    def test_malformed_manifest_never_changes_existing_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "site.py"
            source.write_text("@hero Site")
            output = root / "public"
            output.mkdir()
            (output / ".scriptobello-manifest.json").write_text('{"version": 1, "files": {"../index.html": "bad"}}')
            with self.assertRaisesRegex(ValueError, "Invalid output manifest"):
                scriptobello.build(source, output)
            self.assertFalse((output / "index.html").exists())

    def test_check_does_not_write_output(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "site.py"
            source.write_text("@hero Working")
            output = root / "_site"
            result = subprocess.run([sys.executable, "-m", "scriptobello", str(source),
                                     "--check", "--output", str(output)], capture_output=True, text=True, check=True)
            self.assertIn("Validated 1 page", result.stdout)
            self.assertFalse(output.exists())

    def test_version(self):
        result = subprocess.run([sys.executable, "-m", "scriptobello", "--version"],
                                check=True, capture_output=True, text=True)
        self.assertIn(scriptobello.__version__, result.stdout)


if __name__ == "__main__":
    unittest.main()
