"""Tool discovery, diagnostics and the official agent resources."""
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest

import scriptobello
from scriptobello.source import _DIRECTIVES


class AgentTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.source = self.root / "web.py"

    def cli(self, *args):
        return subprocess.run([sys.executable, "-m", "scriptobello", *map(str, args)],
                              capture_output=True, text=True, encoding="utf-8")

    def test_schema_inventory_and_public_signatures(self):
        schema = scriptobello.get_schema()
        self.assertEqual(schema["schema_version"], 1)
        self.assertEqual(schema["package_version"], scriptobello.__version__)
        self.assertEqual({m["name"] for m in schema["macros"]}, _DIRECTIVES | {"python"})
        self.assertEqual({f["name"] for f in schema["api"]}, set(scriptobello.__all__))
        self.assertEqual(schema["starter_templates"], ["website", "docs", "report", "portfolio", "dashboard"])
        self.assertFalse(schema["execution"]["diagnose"])
        self.assertTrue(schema["execution"]["check_links_cli"])
        result = self.cli("--schema")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), schema)
        self.assertNotEqual(self.cli().returncode, 0)

    def test_macro_lookup(self):
        catalog = scriptobello.get_schema()
        for query in ("@METRIC", "metric*", "*", "chart-series"):
            with self.subTest(query=query):
                result = self.cli("--macro", query)
                self.assertEqual(result.returncode, 0, result.stderr)
                output = json.loads(result.stdout)
                name = query.lower().lstrip("@").rstrip("*")
                self.assertEqual(output["macros"], [item for item in catalog["macros"]
                                 if (item["name"].startswith(name) if query.endswith("*") else item["name"] == name)])
                self.assertEqual(output["package_version"], scriptobello.__version__)

    def test_macro_errors_never_run_a_document(self):
        self.source.write_text("raise RuntimeError('executed')", encoding="utf-8")
        typo = self.cli("--macro", "metirc")
        self.assertIn("@metric", typo.stderr)
        for args in ((self.source, "--macro", "metric"), ("--macro", "metric", "--build"),
                     ("--macro", ""), ("--macro", "absent*")):
            result = self.cli(*args)
            self.assertEqual(result.returncode, 2)
            self.assertNotIn("RuntimeError", result.stderr)
            self.assertEqual(result.stdout, "")

    def test_native_examples_and_legal_macro_discovery(self):
        macros = {item["name"]: item for item in scriptobello.get_schema()["macros"]}
        legal_names = ("copyright", "rights", "license", "terms", "privacy",
                       "cookies", "legal", "contact", "footer-link")
        for name in legal_names:
            self.assertIn("example", macros[name])
            self.assertIn("native_example", macros[name])
        for item in macros.values():
            if "example" in item and "python" in item["formats"]:
                self.assertEqual(item["native_example"],
                                 "\n".join("# " + line for line in item["example"].splitlines()))
            else:
                self.assertNotIn("native_example", item)
        self.source.write_text("\n".join(macros[name]["native_example"] for name in legal_names)
                               + "\n# @hero Native site\n", encoding="utf-8")
        self.assertTrue(scriptobello.diagnose_document(self.source, source_format="python")["ok"])

    def test_diagnose_valid_does_not_execute(self):
        source = """@title Agent report
@python
raise RuntimeError('must never execute')
@end
@section Results
Text
"""
        self.source.write_text(source, encoding="utf-8")
        report = scriptobello.diagnose_document(self.source)
        self.assertTrue(report["ok"])
        self.assertFalse(report["executed"])
        self.assertEqual(report["document"]["title"], "Agent report")
        result = self.cli(self.source, "--diagnose")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), report)
        self.assertEqual(list(self.root.iterdir()), [self.source])

    def test_diagnose_errors_are_json_and_nonzero(self):
        self.source.write_text("@title Testing\n@secton Invalid\n", encoding="utf-8")
        result = self.cli(self.source, "--diagnose")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stderr, "")
        report = json.loads(result.stdout)
        self.assertFalse(report["ok"])
        self.assertEqual(report["diagnostics"][0]["code"], "invalid_source")
        self.assertEqual(report["diagnostics"][0]["line"], 2)
        self.assertIn("did you mean @section", report["diagnostics"][0]["message"])
        self.source.write_text("x = (\n", encoding="utf-8")
        report = scriptobello.diagnose_document(self.source, source_format="python")
        self.assertEqual(report["diagnostics"][0]["code"], "python_syntax")
        self.assertEqual(report["diagnostics"][0]["line"], 1)
        self.source.unlink()
        self.assertEqual(scriptobello.diagnose_document(self.source)["diagnostics"][0]["code"], "source_io")

    def test_official_read_only_resources(self):
        from website.runtime import _agent_resources

        def fallback(environ, start_response):
            start_response("404 Not Found", [])
            return [b"fallback"]

        app = _agent_resources(fallback, scriptobello, preview=True, published=False)

        def request(path, method="GET"):
            response = []
            body = b"".join(app({"PATH_INFO": path, "REQUEST_METHOD": method},
                                lambda status, headers: response.extend([status, dict(headers)])))
            return *response, body

        status, headers, body = request("/schema.json")
        self.assertEqual(status, "200 OK")
        self.assertEqual(json.loads(body), scriptobello.get_schema())
        self.assertEqual(headers["X-Robots-Tag"], "noindex, nofollow")
        self.assertEqual(int(headers["Content-Length"]), len(body))
        self.assertEqual(request("/schema.json", "HEAD")[2], b"")
        self.assertEqual(request("/schema.json", "POST")[0], "405 Method Not Allowed")
        self.assertIn(b"humans and AI agents", request("/llms.txt")[2])
        self.assertIn(b"unreleased source preview", request("/llms.txt")[2])
        self.assertEqual(request("/missing")[0], "404 Not Found")


if __name__ == "__main__":
    unittest.main()
