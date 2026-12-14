#!/usr/bin/env python3
"""Copy the runtime site into dist/ for a clean Pages upload.

Keeps documentation, scripts and caches out of the public deployment.

    python scripts/package_site.py
"""
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
FILES = ["index.html", "404.html", "_headers", "site.webmanifest", "robots.txt", "sitemap.xml"]
DIRS = ["data", "assets"]


def main():
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir()
    for name in FILES:
        src = ROOT / name
        if src.exists():
            shutil.copy2(src, DIST / name)
    for name in DIRS:
        shutil.copytree(
            ROOT / name,
            DIST / name,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"),
        )
    files = [p for p in DIST.rglob("*") if p.is_file()]
    total = sum(p.stat().st_size for p in files)
    print(f"packaged {len(files)} files, {total / 1024:.0f} KB -> {DIST}")


if __name__ == "__main__":
    main()
