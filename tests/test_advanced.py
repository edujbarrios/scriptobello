"""Advanced authoring, localized interface and offline link validation."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import scriptobello
from scriptobello.audit import audit_site
from scriptobello.render import render_site
from scriptobello.source import read_document


class AdvancedTests(unittest.TestCase):
    def render(self, source, namespace=None):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "document.py"
            path.write_text(source, encoding="utf-8")
            document, _ = read_document(path)
            return render_site(document, namespace or {})

    def test_metric_details_localization_and_escaped_values(self):
        html = self.render("""@title Panel
@language es-ES
@hero Datos
@columns 2
@metric total | **Total** | Calculado en Python
@details Información
Texto visible al expandir.
@end
@end
@callout warning | Atención
@table rows
```python
print("<safe>")
```
""", {"total": '<10 & "x">', "rows": []})[0][1]
        for piece in ('lang="es-ES"', 'aria-label="Navegación principal"', ">Inicio</a>",
                      'aria-label="Cambiar a modo claro"', "Modo claro", "Buscar en este sitio",
                      "Sin resultados", "Creado con ScriptoBello", "Advertencia", "Sin datos.",
                      'class="metric-value">&lt;10 &amp; &quot;x&quot;&gt;', "<strong>Total</strong>",
                      '<details class="details"><summary>Información', "Texto visible al expandir.",
                      "Copiar código", "¡Copiado!", "&lt;safe&gt;", "Saltar al contenido"):
            self.assertIn(piece, html)
        self.assertNotIn('<10 & "x">', html)

    def test_localization_fallback_and_explicit_author_strings(self):
        html = self.render("@language fr\n@page Accueil | /\n@footer Mon pied de page\n@hero Bonjour")[0][1]
        self.assertIn('lang="fr"', html)
        self.assertIn("Accueil", html)
        self.assertIn("Search this site", html)
        self.assertIn("Mon pied de page", html)
        self.assertNotIn("Creado con ScriptoBello", html)

    def test_native_comment_metric_and_details(self):
        html = self.render("# @details: FAQ\n# @metric: amount | Amount\n# @end\n", {"amount": 12})[0][1]
        self.assertIn("<summary>FAQ</summary>", html)
        self.assertIn('class="metric-value">12', html)

    def test_invalid_macros(self):
        for source, error in [
            ("@metric missing | Total", "Unknown Python name"),
            ("@metric total", "Metric syntax"),
            ("@details No close", "unclosed @details"),
            ("@details\n@end", "invalid directive"),
            ("@details Header\n@page Other\n@end", "not allowed inside"),
            ("@page Home | /\n@page One | /Docs/\n@page Other | /docs/", "Duplicate page route"),
            ("@page Home | /\n@page Reserved | /con/", "Invalid page route"),
        ]:
            with self.subTest(source=source), self.assertRaisesRegex(ValueError, error):
                self.render(source, {"total": 12})

    def test_reserved_ids_and_valid_cross_page_links(self):
        pages = self.render("""@hero Site
@section Main content
@section Theme toggle
@button Guide | /docs/intro/#cafe
@page Guide | /docs/intro/
@section Café
[Home](../../index.html#main-content)
[Same](#caf%65)
""")
        html = pages[0][1]
        self.assertIn('id="main-content-2"', html)
        self.assertIn('id="theme-toggle-2"', html)
        self.assertEqual(audit_site(pages), [])

    def test_link_audit_reports_all_local_issues_without_network(self):
        pages = self.render("""@hero Site
@button Missing | /missing/
@button Anchor | #missing-anchor
@button External | https://example.invalid/path
@button Email | mailto:hello@example.invalid
@button Relative | unseen.html
""")
        issues = audit_site(pages)
        self.assertEqual(len(issues), 3)
        self.assertTrue(any("missing-anchor" in issue for issue in issues))
        self.assertTrue(any("unseen.html" in issue for issue in issues))
        self.assertTrue(any("/missing/" in issue for issue in issues))
        self.assertEqual(audit_site([("", '<a href="#same">A</a><p id="same">B</p><p id="same">C</p>')]),
                         ["index.html: duplicate anchor #same"])

    def test_link_check_cli_exit_and_no_writes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "web.py"
            out = root / "public"
            path.write_text("@hero Welcome\n@button Home | #welcome\n")
            command = [sys.executable, "-m", "scriptobello", str(path), "--check-links", "--output", str(out)]
            good = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(good.returncode, 0, good.stderr)
            self.assertIn("local links", good.stdout)
            self.assertFalse(out.exists())
            path.write_text("@hero Welcome\n@button Home | #wrong\n")
            bad = subprocess.run(command, capture_output=True, text=True)
            self.assertNotEqual(bad.returncode, 0)
            self.assertIn("missing anchor #wrong", bad.stderr)
            self.assertFalse(out.exists())

    def test_structured_google_and_numpy_docstrings(self):
        def google(value, count=2):
            """A Google-style docstring.

            Args:
                value (str): A **safe** <value> to process.
                    This description continues.
                count (int): Number of repeats.

            Raises:
                ValueError: Invalid input.

            Returns:
                str: Result.
            """
        def numpy(value):
            """A NumPy-style docstring.

            Parameters
            ----------
            value : float
                A value.
                More detail.

            Returns
            -------
            float
                The result.
            """
        def fallback(value):
            """A nonstandard section.

            Args:
                Free-form text with no field syntax.
            """
        html = self.render("@language es\n@autodoc google\n@autodoc numpy\n@autodoc fallback",
                           {"google": google, "numpy": numpy, "fallback": fallback})[0][1]
        for piece in ('class="api-fields"', '<dt><code>value</code>', 'class="api-field-type">str',
                      '<strong>safe</strong> &lt;value&gt;', "This description continues.", "Number of repeats.",
                      "ValueError", "More detail.", "The result.", "Parámetros", "Excepciones",
                      "Parámetros de la firma", "Función",
                      '<pre class="docstring">Free-form text with no field syntax.'):
            self.assertIn(piece, html)
        self.assertNotIn("<value>", html)
