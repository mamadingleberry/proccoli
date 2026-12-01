#!/usr/bin/env python3
"""The user guide's files an install copies, relative to ``docs/``: its
index, its topic pages and the pictures they show (not every picture in
``docs/screenshots``). The browser view serves them at ``/guide/``.

    python3 packaging/guide_files.py   # the files, one per line
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOCS = HERE.parent / "docs"
sys.path.insert(0, os.fspath(HERE.parent / "src"))

from proccoli.web import guide  # noqa: E402


def files(docs: Path = DOCS) -> list[str]:
    pages = [guide.INDEX] + sorted(f"{guide.PAGES}/{p.name}"
                                   for p in (docs / guide.PAGES).glob("*.md"))
    return pages + guide.used_pictures(docs)


if __name__ == "__main__":
    print("\n".join(files()))
