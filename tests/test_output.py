"""Generated-file ownership, safe rebuild and validation tests."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import scriptobello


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
