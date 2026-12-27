"""The .py extension is the normal document format in both authoring modes."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from scriptobello.source import detect_format, read_document


class DocumentFormatTests(unittest.TestCase):
    def test_primary_py_direct_document(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "web.py"
            path.write_text("import scriptobello\n@title Direct document\n@hero A Python file\n@python\nrows = [{'value': 42}]\n@end\n@table rows\n")
            self.assertEqual(detect_format(path), "dsl")
            doc, code = read_document(path)
            self.assertEqual(doc.title, "Direct document")
            namespace = {}
            exec(compile(code, str(path), "exec"), namespace)
            self.assertEqual(namespace["rows"][0]["value"], 42)
            output = Path(directory) / "site"
            subprocess.run([sys.executable, "-m", "scriptobello", str(path),
                            "--build", "--output", str(output)], check=True, capture_output=True)
            self.assertIn("<td>42</td>", (output / "index.html").read_text())

    def test_native_py_with_ordinary_decorator(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "native.py"
            path.write_text("# @title Native\n@hero\ndef example():\n    pass\n")
            self.assertEqual(detect_format(path), "python")
            doc, code = read_document(path)
            self.assertEqual(doc.title, "Native")
            self.assertIsNone(code)

    def test_legacy_sbd_is_supported(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "legacy.sbd"
            path.write_text("@title Legacy document\n@hero Still supported\n")
            self.assertEqual(detect_format(path), "dsl")
            output = Path(directory) / "site"
            subprocess.run([sys.executable, "-m", "scriptobello", str(path),
                            "--build", "--output", str(output)], check=True, capture_output=True)
            self.assertIn("Still supported", (output / "index.html").read_text())

    def test_invalid_native_code_is_not_silently_rendered(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "broken.py"
            path.write_text("def fn(\n")
            with self.assertRaises(SyntaxError):
                detect_format(path)


if __name__ == "__main__":
    unittest.main()
