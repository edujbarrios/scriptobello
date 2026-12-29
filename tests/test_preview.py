"""Integration tests for the development reload endpoint."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from urllib.error import HTTPError
from urllib.request import urlopen


def read(url):
    with urlopen(url, timeout=20) as response:
        return response.read().decode("utf-8")


class PreviewTests(unittest.TestCase):
    def test_reload_and_error_recovery(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "site.py"
            helper = root / "data.py"
            helper.write_text("rows = [{'value': 'first'}]\n")
            valid = "from data import rows\n@title Preview\n@hero Example\n@table rows\n"
            source.write_text(valid)
            process = subprocess.Popen(
                [sys.executable, "-m", "scriptobello", str(source), "--port", "0"],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            try:
                # The CLI prints the listening URL after its initial build.
                match = None
                for _ in range(10):
                    line = process.stdout.readline()
                    match = re.search(r"http://127\.0\.0\.1:(\d+)", line)
                    if match or not line:
                        break
                self.assertIsNotNone(match)
                base = match[0] + "/"
                endpoint = base + "__scriptobello_reload__"
                self.assertIn("scriptobello-live-reload", read(base))
                self.assertIn("<td>first</td>", read(base))
                self.assertEqual(json.loads(read(endpoint))["revision"], 1)

                # Same-length changes to a local import must not reuse stale bytecode.
                helper.write_text("rows = [{'value': 'later'}]\n")
                state = json.loads(read(endpoint))
                self.assertEqual(state, {"revision": 2, "error": ""})
                self.assertIn("<td>later</td>", read(base))

                source.write_text("@title Preview\n@python\nsyntax !!! error\n@end\n")
                state = json.loads(read(endpoint))
                self.assertEqual(state["revision"], 2)
                self.assertTrue(state["error"])
                self.assertIn("<td>later</td>", read(base))

                source.write_text(valid.replace("Example", "Updated"))
                state = json.loads(read(endpoint))
                self.assertEqual(state, {"revision": 3, "error": ""})
                self.assertIn("Updated", read(base))

                # Removing a page or changing the build never pollutes static output.
                output = root / "_site"
                subprocess.run([sys.executable, "-m", "scriptobello", str(source),
                                "--build", "--output", str(output)], check=True, capture_output=True)
                self.assertNotIn("scriptobello-live-reload", (output / "index.html").read_text())
            finally:
                process.terminate()
                process.communicate(timeout=10)

    def test_preview_keeps_all_generated_files_in_memory(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            scratch = root / "scratch"
            scratch.mkdir()
            source = root / "site.py"
            source.write_text("@download-source document.py\n@hero Home\n@python\nprint('Author output')\nrecords = [{'value': 'café'}]\n@end\n@download-data rows.json | records | Export\n@page Docs | /docs/\n# Guide", encoding="utf-8")
            env = dict(os.environ, TMPDIR=str(scratch), TEMP=str(scratch), TMP=str(scratch), PYTHONUTF8="1")
            process = subprocess.Popen(
                [sys.executable, "-m", "scriptobello", str(source), "--port", "0"],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env)
            try:
                match = re.search(r"http://127\.0\.0\.1:(\d+)", process.stdout.readline())
                self.assertIsNotNone(match)
                base = match[0] + "/"
                with urlopen(base) as response:
                    self.assertEqual(response.headers["X-ScriptoBello-Runtime"], "python")
                    self.assertIn(b"scriptobello-live-reload", response.read())
                self.assertIn("Guide", read(base + "docs/"))
                self.assertEqual(json.loads(read(base + "rows.json")), [{"value": "café"}])
                with urlopen(base + "document.py") as response:
                    self.assertEqual(response.read(), source.read_bytes())
                    self.assertIn("attachment", response.headers["Content-Disposition"])
                self.assertEqual(list(scratch.iterdir()), [])
                source.write_text("@hero Changed", encoding="utf-8")
                self.assertIn("Changed", read(base))
                for path in ("docs/", "rows.json", "document.py", "site.py"):
                    with self.assertRaises(HTTPError) as error:
                        read(base + path)
                    self.assertEqual(error.exception.code, 404)
                    error.exception.close()
                self.assertEqual(list(scratch.iterdir()), [])
                self.assertEqual(set(root.iterdir()), {source, scratch})
            finally:
                process.terminate()
                process.communicate(timeout=10)

    def test_script_free_preview_rebuilds_on_manual_refresh(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "site.py"
            source.write_text("@runtime static\n@theme light\n@hero First version\n")
            process = subprocess.Popen(
                [sys.executable, "-m", "scriptobello", str(source), "--port", "0"],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            try:
                match = re.search(r"http://127\.0\.0\.1:(\d+)", process.stdout.readline())
                self.assertIsNotNone(match)
                base = match[0] + "/"
                html = read(base)
                self.assertIn("First version", html)
                self.assertIn('data-runtime="static"', html)
                self.assertNotIn("<script", html)
                source.write_text("@runtime static\n@theme light\n@hero Second version\n")
                html = read(base)
                self.assertIn("Second version", html)
                self.assertNotIn("<script", html)
                source.write_text("@runtime static\n@python\ninvalid !!!\n@end\n")
                self.assertIn("Second version", read(base))
                source.write_text("@hero Interactive again\n")
                self.assertIn("scriptobello-live-reload", read(base))
            finally:
                process.terminate()
                process.communicate(timeout=10)

    def test_snapshot_mode_has_no_reload_script(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "site.py"
            source.write_text("@title Snapshot\n@hero Snapshot preview\n")
            process = subprocess.Popen(
                [sys.executable, "-m", "scriptobello", str(source), "--no-reload", "--port", "0"],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            try:
                match = re.search(r"http://127\.0\.0\.1:(\d+)", process.stdout.readline())
                self.assertIsNotNone(match)
                html = read(match[0] + "/")
                self.assertIn("Snapshot preview", html)
                self.assertNotIn("scriptobello-live-reload", html)
            finally:
                process.terminate()
                process.communicate(timeout=10)

    def test_initial_failure_recovers_twice(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "site.py"
            source.write_text("@title broken\n@python\ninvalid !!!\n@end\n")
            process = subprocess.Popen([sys.executable, "-m", "scriptobello", str(source), "--port", "0"],
                                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            try:
                line = process.stdout.readline()
                match = re.search(r"http://127\.0\.0\.1:(\d+)", line)
                self.assertIsNotNone(match)
                base = match[0] + "/"
                self.assertIn("Preview build failed", read(base))
                for i in range(1, 4):
                    source.write_text(f"@title Site\n@hero Revision {i}\n")
                    state = json.loads(read(base + "__scriptobello_reload__"))
                    self.assertEqual(state, {"revision": i, "error": ""})
                    self.assertIn(f"Revision {i}", read(base))
            finally:
                process.terminate()
                process.communicate(timeout=10)


if __name__ == "__main__":
    unittest.main()
