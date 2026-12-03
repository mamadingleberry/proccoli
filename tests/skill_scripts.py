"""Where the software-engineering plugin's scripts are: ``work_log.py``,
``project_overview_report.py`` and ``usage.py`` live in its ``software-project``
skill, outside this repository.

Looked for, first found wins: ``$SKILLS_DIR`` (the plugin's ``skills``
folder), the skills repository checked out beside this one
(``../mamadingleberry-claude-skills``), then Claude Code's installed copy
(``~/.claude/plugins``).

    python3 tests/skill_scripts.py project_overview_report.py   # prints its path
"""
from __future__ import annotations

import glob
import os
import sys
from typing import Optional

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = "mamadingleberry-claude-skills"


def scripts_dir() -> Optional[str]:
    """The ``software-project/scripts`` folder, or None."""
    candidates = []
    if os.environ.get("SKILLS_DIR"):
        candidates.append(os.path.join(os.environ["SKILLS_DIR"], "software-project", "scripts"))
    candidates.append(os.path.join(os.path.dirname(ROOT), REPO, "software-engineering",
                                   "skills", "software-project", "scripts"))
    installed = os.path.join(os.path.expanduser("~"), ".claude", "plugins")
    candidates += sorted(glob.glob(os.path.join(installed, "**", "software-engineering", "**",
                                                "software-project", "scripts"), recursive=True),
                         key=os.path.getmtime, reverse=True)
    for folder in candidates:
        if os.path.isfile(os.path.join(folder, "work_log.py")):
            return folder
    return None


if __name__ == "__main__":
    folder = scripts_dir()
    if folder is None:
        sys.exit("the software-engineering plugin's scripts weren't found: "
                 "install the plugin, or set SKILLS_DIR")
    print(os.path.join(folder, *sys.argv[1:2]))
