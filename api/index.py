"""Vercel's Python WSGI entrypoint; the entire website lives in one document."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from website.runtime import create_official_app

app = create_official_app()
