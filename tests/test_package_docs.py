"""Recursive documentation is opt-in and skips private submodules."""
import subprocess
import sys
from pathlib import Path
import tempfile
import unittest


class PackageDocsTests(unittest.TestCase):
    def test_public_package_discovery(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            package = root / "sample"
            package.mkdir()
            (package / "__init__.py").write_text('"""A sample package."""\n')
            (package / "core.py").write_text('def calculate(value: int) -> int:\n    """Calculate results."""\n    return value * 2\n')
            (package / "_private.py").write_text('raise RuntimeError("Private module must not be imported")\n')
            (package / "optional.py").write_text("import unavailable_dependency_for_test\n")
            nested = package / "tools"
            nested.mkdir()
            (nested / "__init__.py").write_text('"""Tools for users."""\n')
            (nested / "formatting.py").write_text('def format_result(value):\n    """Format a result."""\n    return str(value)\n')
            source = root / "docs.py"
            source.write_text("import sample\n@title Reference\n@autodoc-package sample\n")
            output = root / "_site"
            subprocess.run([sys.executable, "-m", "scriptobello", str(source), "--build",
                            "--output", str(output)], check=True, capture_output=True)
            html = (output / "index.html").read_text()
            for item in ("sample.core", "calculate", "sample.tools.formatting", "format_result",
                         "sample.optional", "Module unavailable"):
                self.assertIn(item, html)
            self.assertNotIn("sample._private", html)


if __name__ == "__main__":
    unittest.main()
