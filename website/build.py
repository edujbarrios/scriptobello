"""Build the official docs with ScriptoBello, privately unless approved."""
import argparse
import importlib.metadata
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import venv

ROOT = Path(__file__).resolve().parent


def pinned_version(root: Path = ROOT) -> str:
    lines = [line.strip() for line in (root / "requirements.txt").read_text(encoding="utf-8").splitlines()
             if line.strip() and not line.lstrip().startswith("#")]
    if len(lines) != 1 or not (match := re.fullmatch(r"scriptobello==([A-Za-z0-9._+-]+)", lines[0])):
        raise ValueError("Pin exactly one published ScriptoBello version in requirements.txt")
    return match[1]


def verify_release(root: Path = ROOT, *, verify_installed=False) -> str:
    version = pinned_version(root)
    status = json.loads((root / "release.json").read_text(encoding="utf-8"))
    if (not isinstance(status, dict) or status.get("approved_version") != version or
            any(status.get(key) is not True for key in ("pypi_verified", "legal_reviewed", "public_site_approved"))):
        raise ValueError(
            "Public documentation build is blocked. Approve this exact PyPI release, "
            "review the legal documents and explicitly authorize the site in release.json.")
    document = root / "scriptobello_web.py"
    source = document.read_text(encoding="utf-8")
    if f'expected_version = "{version}"' not in source.splitlines():
        raise ValueError("The documentation entry point must match the pinned release version")
    required = ("release-status.md", "copyright.md", "terms.md", "privacy.md")
    if not all((root / "content" / name).is_file() for name in required):
        raise ValueError("Required launch documents are missing")
    drafts = [path.name for path in [document, *(root / "content").glob("*.md")]
              if "DRAFT —" in path.read_text(encoding="utf-8")]
    if drafts:
        raise ValueError(f"Public documentation build is blocked by draft content: {', '.join(sorted(drafts))}")
    if "@robots noindex" in source.split("@page Home | /", 1)[0].splitlines():
        raise ValueError("Review and remove the private noindex directive before public launch")
    if verify_installed:
        distribution = importlib.metadata.distribution("scriptobello")
        if distribution.version != version or distribution.read_text("direct_url.json") is not None:
            raise ValueError("Public build requires the exact pinned, non-local PyPI installation of ScriptoBello")
    return version



def hosting_mode(root: Path = ROOT, *, verify_installed=False) -> str:
    """Select the explicitly approved development preview or the PyPI release."""
    status = json.loads((root / "release.json").read_text(encoding="utf-8"))
    if not isinstance(status, dict):
        raise ValueError("Invalid documentation release status")
    if status.get("public_site_approved") is True:
        verify_release(root, verify_installed=verify_installed)
        return "release"
    if status.get("public_preview_approved") is not True:
        raise ValueError("Public development preview has not been approved")
    source = (root / "scriptobello_web.py").read_text(encoding="utf-8")
    if ("@robots noindex" not in source.split("@page Home | /", 1)[0].splitlines()
            or "DRAFT — for review before the final release." not in source):
        raise ValueError("A public development preview must retain legal draft notices and noindex")
    if verify_installed:
        # The development build must use the exact checked-out, editable package.
        distribution = importlib.metadata.distribution("scriptobello")
        installed_from = json.loads(distribution.read_text("direct_url.json") or "{}")
        if (installed_from.get("url") != root.parent.resolve().as_uri() or
                installed_from.get("dir_info", {}).get("editable") is not True):
            raise ValueError("Development hosting requires an editable installation of this checkout")
        subprocess.run([sys.executable, str(root / "sync_docs.py"), "--check"],
                       check=True, cwd=root.parent)
    return "preview"


def install_hosting(root: Path = ROOT):
    """Use a clean virtual environment and one explicitly approved source."""
    mode = hosting_mode(root)
    # Vercel's managed Python can lack a working ensurepip. Use uv's
    # virtual environment and pip-compatible editable install there.
    environment = root.parent / ".vercel-venv"
    python = environment / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
    uv = shutil.which("uv")
    if uv:
        subprocess.run([uv, "venv", "--clear", "--python", sys.executable, str(environment)],
                       check=True, cwd=root.parent)
        command = [uv, "pip", "install", "--python", str(python), "--index-url", "https://pypi.org/simple"]
    else:
        venv.EnvBuilder(with_pip=True, clear=True).create(environment)
        command = [str(python), "-m", "pip", "--isolated", "install", "--index-url", "https://pypi.org/simple"]
    if mode == "preview":
        subprocess.run([*command, "-e", str(root.parent)], check=True, cwd=root.parent)
    else:
        subprocess.run([*command, "--only-binary=:all:", "-r", str(root / "requirements.txt")],
                       check=True, cwd=root.parent)
    print(f"Installed documentation dependencies for approved {mode} build.")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--vercel-install", action="store_true", help="Install the approved hosting package into .vercel-venv")
    mode.add_argument("--hosting-build", action="store_true", help="Build an explicitly approved preview or PyPI release")
    mode.add_argument("--release-check", action="store_true", help="Check launch approvals before installing")
    mode.add_argument("--release", action="store_true", help="Build only after launch approvals and exact package validation")
    parser.add_argument("--output", type=Path, default=ROOT / "public")
    args = parser.parse_args()
    try:
        if args.vercel_install:
            install_hosting()
            return
        if args.hosting_build:
            print(f"Building approved hosted {hosting_mode(verify_installed=True)}.")
        if args.release_check or args.release:
            verify_release(verify_installed=args.release)
    except (OSError, ValueError, subprocess.CalledProcessError, importlib.metadata.PackageNotFoundError) as exc:
        parser.exit(1, f"{exc}\n")
    if args.release_check:
        print("Documentation release gate passed.")
        return
    command = [sys.executable, "-m", "scriptobello", str(ROOT / "scriptobello_web.py")]
    subprocess.run([*command, "--build", "--strict", "--output", str(args.output.resolve())],
                   check=True, cwd=ROOT)


if __name__ == "__main__":
    main()
