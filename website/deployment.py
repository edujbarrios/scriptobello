"""Keep production on the last verified PyPI source; build branch previews locally."""
import argparse
import json
import os
from pathlib import Path

from .build import pinned_version
from .sync_docs import ROOT, project_version, source_revision


def matches_published(root: Path = ROOT) -> bool:
    """Only an independently verified, exact package revision is deployable."""
    website = root / "website"
    status = json.loads((website / "release.json").read_text(encoding="utf-8"))
    version = pinned_version(website)
    return (status.get("pypi_verified") is True
            and status.get("approved_version") == version == project_version(root)
            and status.get("published_source_revision") == source_revision(root))


def ignore_production(root: Path = ROOT, *, environment: str = "") -> bool:
    """A production build with unreleased code must leave the live alias alone."""
    return environment == "production" and not matches_published(root)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ignore", action="store_true", required=True)
    parser.parse_args()
    if ignore_production(environment=os.environ.get("VERCEL_ENV", "")):
        print("Unreleased source: leaving the current production deployment unchanged.")
        raise SystemExit(0)  # Vercel ignored build step
    raise SystemExit(1)  # Build normally


if __name__ == "__main__":
    main()
