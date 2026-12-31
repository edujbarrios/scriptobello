"""Build and smoke-test a wheel in an isolated environment; never upload it."""
import argparse
from pathlib import Path
import subprocess
import shutil
import sys
import tempfile
import venv


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-build-isolation", action="store_true",
                        help="Use locally installed build tools (offline development)")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory(prefix=".scriptobello-check-") as directory:
        work = Path(directory).resolve()
        wheel_args = [sys.executable, "-m", "pip", "wheel", "--no-deps", "--wheel-dir", str(work)]
        if args.no_build_isolation:
            wheel_args.extend(["--no-build-isolation", "--no-index"])
        subprocess.run(wheel_args + [str(root)], check=True, cwd=work)
        (wheel,) = work.glob("scriptobello-*.whl")
        environment = work / "venv"
        venv.EnvBuilder(with_pip=True).create(environment)
        scripts = environment / ("Scripts" if sys.platform == "win32" else "bin")
        python = str(scripts / ("python.exe" if sys.platform == "win32" else "python"))
        command = str(scripts / ("scriptobello.exe" if sys.platform == "win32" else "scriptobello"))
        subprocess.run([python, "-m", "pip", "install", "--no-index", "--no-deps", "--force-reinstall", str(wheel)],
                       check=True, cwd=work)
        subprocess.run([python, "-c",
                        "import scriptobello, importlib.metadata as m; "
                        "assert scriptobello.__version__ == m.version('scriptobello'); "
                        "print('Installed version:', scriptobello.__version__)"],
                       check=True, cwd=work)
        starter = work / "starter.py"
        subprocess.run([command, str(starter), "--init", "--template", "report"], check=True, cwd=work)
        subprocess.run([command, str(starter), "--check-source"], check=True, cwd=work)
        subprocess.run([command, str(starter), "--build", "--strict", "--output", str(work / "starter")],
                       check=True, cwd=work)
        output = work / "site"
        subprocess.run([command, str(root / "examples" / "portfolio.py"),
                        "--build", "--output", str(output)], check=True, cwd=work)
        for page in ("index.html", "reference/index.html"):
            html = (output / page).read_text(encoding="utf-8")
            assert 'data-theme="dark"' in html
            assert 'id="site-search-data"' in html
            assert 'scriptobello-live-reload' not in html
        subprocess.run([python, "-m", "scriptobello", "--help"], check=True, cwd=work)
        subprocess.run([command, "--version"], check=True, cwd=work)
        subprocess.run([command, "--schema"], check=True, cwd=work, stdout=subprocess.DEVNULL)
        subprocess.run([command, str(starter), "--diagnose"], check=True, cwd=work, stdout=subprocess.DEVNULL)
        subprocess.run([command, str(root / "examples" / "landing.py"), "--check"],
                       check=True, cwd=work)
        landing = work / "landing"
        subprocess.run([command, str(root / "examples" / "landing.py"), "--build",
                        "--output", str(landing)], check=True, cwd=work)
        assert 'class="card"' in (landing / "index.html").read_text(encoding="utf-8")
        dashboard = work / "dashboard"
        example = str(root / "examples" / "readme_advanced.py")
        subprocess.run([command, example, "--check-links"], check=True, cwd=work)
        subprocess.run([command, example, "--build", "--output", str(dashboard)], check=True, cwd=work)
        html = (dashboard / "index.html").read_text(encoding="utf-8")
        for marker in ('lang="es"', 'class="metric-value">75%', '<details class="details">', 'Copiar código'):
            assert marker in html, marker
        # The documentation entry point must work with ONLY the installed wheel and copied file.
        doc = work / "scriptobello_web.py"
        shutil.copyfile(root / "website/scriptobello_web.py", doc)
        docs_output = work / "documentation"
        subprocess.run([command, str(doc), "--check-links"], check=True, cwd=work)
        subprocess.run([command, str(doc), "--build", "--output", str(docs_output)], check=True, cwd=work)
        assert len(list(docs_output.rglob("index.html"))) == 11
        assert 'class="brand-logo"' in (docs_output / "index.html").read_text(encoding="utf-8")
        assert 'class="footer-copyright"' in (docs_output / "terms/index.html").read_text(encoding="utf-8")
        print(f"Wheel {wheel.name}: clean installation, entry point, link audit and static export passed. No upload.")


if __name__ == "__main__":
    main()
