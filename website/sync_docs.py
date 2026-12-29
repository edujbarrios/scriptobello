"""Generate the portable documentation document from versioned source files."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import re
import tomllib

ROOT = Path(__file__).resolve().parents[1]
WEBSITE = ROOT / "website"
OUTPUT = WEBSITE / "scriptobello_web.py"


def project_version(root: Path = ROOT) -> str:
    version = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    tree = ast.parse((root / "src/scriptobello/__init__.py").read_text(encoding="utf-8"))
    versions = [node.value.value for node in tree.body
                if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant)
                and any(isinstance(target, ast.Name) and target.id == "__version__" for target in node.targets)]
    if versions != [version]:
        raise ValueError("Project metadata and scriptobello.__version__ must match")
    return version


def source_revision(root: Path = ROOT) -> str:
    digest = hashlib.sha256()
    for path in sorted((root / "src/scriptobello").rglob("*.py")):
        # Normalize checkout line endings so Windows and Linux produce the same file.
        digest.update(path.relative_to(root).as_posix().encode("utf-8") + b"\0")
        digest.update(path.read_text(encoding="utf-8").encode("utf-8") + b"\0")
    for path in sorted((root / "src/scriptobello/assets").glob("*.png")):
        digest.update(path.relative_to(root).as_posix().encode("utf-8") + b"\0")
        digest.update(path.read_bytes() + b"\0")
    return digest.hexdigest()


def fragment_text(path: Path) -> str:
    """Only expand inert Markdown. Do not turn bare fragment macros into code."""
    text = path.read_text(encoding="utf-8").strip("\n")
    fence = 0
    for line in text.splitlines():
        match = re.fullmatch(r"(`{3,})([^`]*)", line)
        if match and not fence:
            fence = len(match[1])
        elif match and fence and len(match[1]) >= fence and not match[2].strip():
            fence = 0
        elif not fence and line.startswith("@"):
            raise ValueError(f"{path}: macros in fragments must be inside a fenced code example")
    if fence:
        raise ValueError(f"{path}: unclosed code fence")
    return text


def generate(root: Path = ROOT) -> str:
    website = root / "website"
    version = project_version(root)
    template = (website / "site.template").read_text(encoding="utf-8")
    revision = source_revision(root)
    status = json.loads((website / "release.json").read_text(encoding="utf-8"))
    source_status = ("**Unreleased development preview.** This checkout includes changes not yet available from PyPI."
                     if status.get("published_source_revision") != revision else "")
    template = template.replace("@@VERSION@@", version).replace("@@REVISION@@", revision).replace("@@SOURCE_STATUS@@", source_status)
    pieces = []
    for line in template.splitlines():
        if line.startswith("@include "):
            name = line.removeprefix("@include ").strip()
            if name == "CHANGELOG.md":
                # The release page already supplies its H1.
                content = fragment_text(root / name).removeprefix("# Changelog\n\n")
            elif re.fullmatch(r"content/[a-z-]+\.md", name):
                content = fragment_text(website / name)
            else:
                raise ValueError(f"Unexpected documentation fragment: {name}")
            pieces.append(content)
        else:
            pieces.append(line)
    return "\n".join(pieces).rstrip() + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail if the checked-in document needs regeneration")
    args = parser.parse_args()
    generated = generate()
    if args.check:
        if not OUTPUT.is_file() or OUTPUT.read_text(encoding="utf-8") != generated:
            parser.exit(1, "Official documentation is stale. Run python website/sync_docs.py and commit the regenerated file.\n")
        print(f"Official documentation is synchronized with ScriptoBello {project_version()}.")
    else:
        OUTPUT.write_text(generated, encoding="utf-8", newline="\n")
        print(f"Generated {OUTPUT.name} for ScriptoBello {project_version()}.")


if __name__ == "__main__":
    main()
