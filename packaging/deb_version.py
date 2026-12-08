#!/usr/bin/env python3
"""The version a package build gets.

The tagged release, built from a clean tree, is ``__version__`` (0.6.0).
Anything else (work in progress, an untagged commit, local changes) gets
its own: ``0.6.0+dev.20261128T1546.2fd9db0``. Debian sorts that after
0.6.0 and before 0.6.1, so apt replaces both packages together, and
``proccoli-gui``'s ``Depends: proccoli (= version)`` keeps them matched;
two builds both called 0.6.0 let apt keep an older ``proccoli`` under a
newer window.

Between releases ``__version__`` is the next one's ``0.7.0-dev``. Debian
reads a ``-`` as a package revision, which sorts ``0.7.0-dev`` after
``0.7.0``, so a build spells it ``0.7.0~dev.20261128T1546.2fd9db0``: after
0.6.0 and before 0.7.0.

    packaging/deb_version.py           # prints the version
    PROCCOLI_DEB_VERSION=1.2.3 …       # forces one
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from typing import Optional

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def base_version(root: str = ROOT) -> str:
    with open(os.path.join(root, "src", "proccoli", "__init__.py"), encoding="utf-8") as f:
        return re.search(r'^__version__ = "([^"]+)"', f.read(), re.M).group(1)


def deb_version(base: str, tag: Optional[str], dirty: bool, commit: Optional[str],
                now: datetime) -> str:
    """``base`` for the clean, tagged release; otherwise a dev version."""
    if tag == f"v{base}" and not dirty:
        return base
    stamp = now.astimezone(timezone.utc).strftime("%Y%m%dT%H%M")
    release, _, prerelease = base.partition("-")
    joint = f"~{prerelease}." if prerelease else "+dev."
    return f"{release}{joint}{stamp}" + (f".{commit}" if commit else "")


def git(*args: str) -> Optional[str]:
    try:
        r = subprocess.run(["git", "-C", ROOT, *args], capture_output=True, text=True,
                           timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.stdout.strip() if r.returncode == 0 else None


def main() -> int:
    forced = os.environ.get("PROCCOLI_DEB_VERSION")
    if forced:
        print(forced)
        return 0
    base = base_version()
    commit = git("rev-parse", "--short", "HEAD")
    if commit is None:                     # not a git checkout (a source tarball)
        print(base)
        return 0
    tag = git("describe", "--tags", "--exact-match", "HEAD")
    dirty = bool(git("status", "--porcelain", "--untracked-files=no"))
    print(deb_version(base, tag, dirty, commit, datetime.now(timezone.utc)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
