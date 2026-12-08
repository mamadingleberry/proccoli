"""The version the README, the user guide, SECURITY.md and the metainfo
name: the newest release.

That's ``__version__`` itself, except between releases, when
``__version__`` is the next one's ``X.Y.Z-dev`` and the newest release is
the highest ``docs/plan/releases/vX.Y.Z.md``.
"""

import glob
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from proccoli import __version__  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def newest_release() -> str:
    """``__version__``, or during development the newest released one."""
    if "-" not in __version__:
        return __version__
    found = []
    for path in glob.glob(os.path.join(ROOT, "docs", "plan", "releases", "v*.md")):
        m = re.fullmatch(r"v(\d+)\.(\d+)\.(\d+)\.md", os.path.basename(path))
        if m:
            found.append(tuple(int(n) for n in m.groups()))
    return ".".join(str(n) for n in max(found))
