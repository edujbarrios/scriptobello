"""Python-native WSGI publishing, without an HTML output directory."""
from io import BytesIO
import json
import re
import subprocess
import sys
from urllib.request import urlopen
from pathlib import Path
import tempfile
import unittest
from wsgiref.util import setup_testing_defaults
from wsgiref.validate import validator

import scriptobello

ROOT = Path(__file__).resolve().parents[1]


def request(app, path="/", method="GET", query="", **extra):
    environ = {}
    setup_testing_defaults(environ)
    environ.update(PATH_INFO=path, REQUEST_METHOD=method, QUERY_STRING=query,
                   **{"wsgi.input": BytesIO()})
    environ.update(extra)
    result = {}
    iterable = validator(app)(environ, lambda status, headers: result.update(
        status=int(status.split()[0]), headers=dict(headers)))
    try:
        result["body"] = b"".join(iterable)
    finally:
        iterable.close()
    return result


class ServerTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.source = self.root / "web.py"

    def write(self, text):
        self.source.write_text(text, encoding="utf-8")

    def test_routes_without_writing_files(self):
        self.write("""@title Hello
@page Home | /
@hero Hello
@button Guide | /docs/
@page Guide | /docs/
@hero Guide
@button Home | /
""")
        app = scriptobello.create_app(self.source)
        home = request(app)
        self.assertEqual(home["status"], 200)
        self.assertEqual(home["headers"]["Content-Type"], "text/html; charset=utf-8")
        self.assertEqual(home["headers"]["X-ScriptoBello-Runtime"], "python")
        self.assertIn(b'href="docs/index.html"', home["body"])
        self.assertIn(b'id="guide"', request(app, "/docs/")["body"])
        self.assertEqual(request(app, "/docs/index.html")["body"], request(app, "/docs/")["body"])
        self.assertEqual(request(app, "/index.html")["body"], home["body"])
        redirect = request(app, "/docs", query="q=test")
        self.assertEqual(redirect["status"], 308)
        self.assertEqual(redirect["headers"]["Location"], "/docs/?q=test")
        self.assertEqual(list(self.root.iterdir()), [self.source])

    def test_head_methods_and_no_arbitrary_file_access(self):
        self.write("@hero Home")
        (self.root / "secret.txt").write_text("private", encoding="utf-8")
        app = scriptobello.create_app(self.source)
        head = request(app, method="HEAD")
        self.assertEqual(head["status"], 200)
        self.assertEqual(head["body"], b"")
        self.assertEqual(int(head["headers"]["Content-Length"]), len(request(app)["body"]))
        post = request(app, method="POST")
        self.assertEqual(post["status"], 405)
        self.assertEqual(post["headers"]["Allow"], "GET, HEAD")
        for path in ("/secret.txt", "/web.py", "/../web.py", "/%2e%2e/web.py",
                     "/.git/config", "/docs/../web.py", "//example.com", "/missing/"):
            with self.subTest(path=path):
                self.assertEqual(request(app, path)["status"], 404)

    def test_downloads_and_seo(self):
        self.write("""@base-url https://example.com/
@download-source document.py
@hero Report
@download-data rows.csv | records | Download CSV
@download-data rows.json | records | Download JSON
""")
        app = scriptobello.create_app(self.source, namespace={"records": [{"name": "A"}]})
        download = request(app, "/document.py")
        self.assertEqual(download["body"], self.source.read_bytes())
        self.assertEqual(download["headers"]["Content-Disposition"], 'attachment; filename="document.py"')
        self.assertEqual(download["headers"]["X-Robots-Tag"], "noindex, nofollow")
        self.assertIn(b"name", request(app, "/rows.csv")["body"])
        self.assertEqual(json.loads(request(app, "/rows.json")["body"]), [{"name": "A"}])
        self.assertIn(b"https://example.com/", request(app, "/sitemap.xml")["body"])
        self.assertEqual(list(self.root.iterdir()), [self.source])

    def test_noindex_and_script_free_mode(self):
        self.write("@runtime static\n@robots noindex\n@base-url https://example.com/\n@hero Home")
        app = scriptobello.create_app(self.source)
        result = request(app)
        self.assertEqual(result["headers"]["X-Robots-Tag"], "noindex, nofollow")
        self.assertNotIn(b"<script>", result["body"])
        self.assertEqual(request(app, "/sitemap.xml")["status"], 404)

    def test_page_noindex_sitemap_headers_and_cache(self):
        self.write("""@base-url https://example.com/
@page Home | /
@hero Home
@page Notes | /notes/
@page-robots noindex
@hero Notes
@page Guide | /guide/
@page-robots index
@hero Guide
""")
        app = scriptobello.create_app(self.source, cache=True)
        self.assertNotIn("X-Robots-Tag", request(app)["headers"])
        for path in ("/notes/", "/notes/index.html", "/notes"):
            for method in ("GET", "HEAD"):
                response = request(app, path, method)
                self.assertEqual(response["headers"]["X-Robots-Tag"], "noindex, nofollow")
        result = request(app, "/notes/", HTTP_IF_NONE_MATCH="*")
        self.assertEqual(result["status"], 304)
        self.assertEqual(result["headers"]["X-Robots-Tag"], "noindex, nofollow")
        sitemap = request(app, "/sitemap.xml")["body"]
        self.assertIn(b"https://example.com/guide/", sitemap)
        self.assertNotIn(b"https://example.com/notes/", sitemap)
        info = scriptobello.inspect_document(self.source)
        self.assertEqual([page["robots"] for page in info["pages"]], ["index", "noindex", "index"])
        self.write("@base-url https://example.com/\n@page-robots noindex\n@hero Home")
        self.assertEqual(request(scriptobello.create_app(self.source), "/sitemap.xml")["status"], 404)
        self.write("@robots noindex\n@page-robots index\n@hero Home")
        self.assertEqual(request(scriptobello.create_app(self.source))["headers"]["X-Robots-Tag"],
                         "noindex, nofollow")

    def test_trusted_execution_once_and_explicit_namespace(self):
        marker = self.root / "marker.txt"
        self.write(f"""@hero Home
@python
from pathlib import Path
with Path({str(marker)!r}).open("a", encoding="utf-8") as file:
    file.write("run")
count = 7
@end
@metric count | Count
""")
        app = scriptobello.create_app(self.source, namespace={"count": 42})
        self.assertIn(b">42<", request(app)["body"])
        self.assertFalse(marker.exists())
        with self.assertRaises(ValueError):
            scriptobello.create_app(self.source, namespace={}, execute=True)
        app = scriptobello.create_app(self.source, execute=True)
        for _ in range(3):
            self.assertIn(b">7<", request(app)["body"])
        self.assertEqual(marker.read_text(), "run")

    def test_native_comment_mode(self):
        self.write('value = 8\n# @hero Home\n# @metric value | Count\n')
        app = scriptobello.create_app(self.source, execute=True)
        self.assertIn(b">8<", request(app)["body"])

    def test_link_audit_and_no_partial_app(self):
        self.write("@hero Home\n@button Missing | /missing/")
        with self.assertRaisesRegex(ValueError, "Link validation failed"):
            scriptobello.create_app(self.source)
        self.assertEqual(request(scriptobello.create_app(self.source, strict=False))["status"], 200)

    def test_cli_serve_reaches_real_http_without_files(self):
        self.write("@hero Native server\n@python\nvalue = 12\n@end\n@metric value | Count")
        process = subprocess.Popen(
            [sys.executable, "-m", "scriptobello", str(self.source), "--serve", "--port", "0"],
            cwd=self.root, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            match = re.search(r"http://127\.0\.0\.1:(\d+)", process.stdout.readline())
            self.assertIsNotNone(match)
            with urlopen(match[0] + "/", timeout=10) as response:
                self.assertEqual(response.headers["X-ScriptoBello-Runtime"], "python")
                self.assertIn(b">12<", response.read())
            self.assertEqual(list(self.root.iterdir()), [self.source])
        finally:
            process.terminate()
            process.communicate(timeout=10)

    def test_themed_localized_errors_and_mounted_redirect(self):
        self.write("@title <Example>\n@language es\n@theme light\n@color #40E0D0\n@page Home | /\n@hero Home\n@page Docs | /docs/\n# Guide")
        app = scriptobello.create_app(self.source)
        error = request(app, "/<script>alert(1)</script>", SCRIPT_NAME="/sub folder")
        self.assertEqual(error["status"], 404)
        html = error["body"].decode("utf-8")
        for value in ("Página no encontrada", "Volver al inicio", "&lt;Example&gt;",
                      'data-theme="light"', "--seed:#40E0D0;", 'href="/sub%20folder/"'):
            self.assertIn(value, html)
        self.assertNotIn("<script>", html)
        self.assertEqual(error["headers"]["X-Robots-Tag"], "noindex, nofollow")
        self.assertEqual(request(app, "/docs", SCRIPT_NAME="/sub folder")["headers"]["Location"], "/sub%20folder/docs/")
        self.assertEqual(request(app, "/docs", SCRIPT_NAME="//evil.example")["headers"]["Location"], "/docs/")
        self.assertIn("Método no permitido", request(app, method="POST")["body"].decode("utf-8"))
        self.assertEqual(request(app, "/missing/", method="HEAD")["body"], b"")

    def test_opt_in_private_cache_and_conditional_requests(self):
        self.write("@download-source document.py\n@hero Home")
        default = request(scriptobello.create_app(self.source))
        self.assertEqual(default["headers"]["Cache-Control"], "no-store")
        self.assertNotIn("ETag", default["headers"])
        app = scriptobello.create_app(self.source, cache=True)
        first = request(app)
        etag = first["headers"]["ETag"]
        self.assertRegex(etag, r'^"[0-9a-f]{64}"$')
        self.assertEqual(first["headers"]["Cache-Control"], "private, no-cache")
        self.assertEqual(request(app, "/index.html")["headers"]["ETag"], etag)
        for tag in (etag, "W/" + etag, '"old", W/' + etag, "*"):
            for method in ("GET", "HEAD"):
                with self.subTest(tag=tag, method=method):
                    result = request(app, method=method, HTTP_IF_NONE_MATCH=tag)
                    self.assertEqual(result["status"], 304)
                    self.assertEqual(result["body"], b"")
                    self.assertEqual(result["headers"]["ETag"], etag)
                    self.assertNotIn("Content-Length", result["headers"])
        self.assertEqual(request(app, HTTP_IF_NONE_MATCH='"different"')["status"], 200)
        self.assertEqual(request(app, "/missing", HTTP_IF_NONE_MATCH="*")["status"], 404)
        self.assertEqual(request(app, method="POST", HTTP_IF_NONE_MATCH="*")["status"], 405)
        cached_download = request(app, "/document.py", HTTP_IF_NONE_MATCH="*")
        self.assertEqual(cached_download["status"], 304)
        self.assertEqual(cached_download["headers"]["X-Robots-Tag"], "noindex, nofollow")
        self.write("@hero Updated")
        updated = request(scriptobello.create_app(self.source, cache=True), HTTP_IF_NONE_MATCH=etag)
        self.assertEqual(updated["status"], 200)
        self.assertNotEqual(updated["headers"]["ETag"], etag)
        with self.assertRaises(ValueError):
            scriptobello.create_app(self.source, cache="public")

    def test_official_application_and_vercel_config(self):
        from website.runtime import create_official_app
        app = create_official_app()
        for path in ("/", "/authoring/", "/api/", "/publishing/", "/terms/", "/privacy/", "/sales.csv", "/sales.json"):
            with self.subTest(path=path):
                self.assertEqual(request(app, path)["status"], 200)
        self.assertEqual(request(app, "/scriptobello_web.py")["body"],
                         (ROOT / "website/scriptobello_web.py").read_bytes())
        for path in ("/src/scriptobello/__init__.py", "/website/release.json", "/pyproject.toml"):
            self.assertEqual(request(app, path)["status"], 404)
        config = json.loads((ROOT / "vercel.json").read_text())
        self.assertIn("api/index.py", config["functions"])
        self.assertEqual(config["buildCommand"], "python3 -m website.runtime --check --deployment")
        self.assertEqual(config["outputDirectory"], "public")


if __name__ == "__main__":
    unittest.main()
