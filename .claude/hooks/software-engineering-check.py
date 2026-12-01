#!/usr/bin/env python3
"""The project's own SessionStart hook for the software-engineering plugin.

Written by the plugin (``plugin_status.py install-hook``, or
``/software-engineering:upgrade``); it lives in the project, so it runs
even when the plugin isn't loaded, or isn't installed at all. It finds
the plugin's ``plugin_status.py`` (the installed copy, else the newest in
Claude Code's plugin cache, else a checkout of the plugin in this
project) and runs its ``hook``; with none, it says the plugin isn't
installed. Standard library only; it never stops a session from starting.
Turn it off with ``plugin.check_at_start: off`` in
``docs/project-engineer.yml``, or remove its entry from
``.claude/settings.json``.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

NAME = "software-engineering"
SCRIPT = Path("skills") / "project-engineer" / "scripts" / "plugin_status.py"


def key(v: str) -> tuple:
    m = re.match(r"v?(\d+)\.(\d+)\.(\d+)(-?)", v)
    return (int(m[1]), int(m[2]), int(m[3]), 0 if m[4] else 1) if m else (-1,)


def candidates(project: Path) -> list[Path]:
    home = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "plugins"
    out = []
    try:
        data = json.loads((home / "installed_plugins.json").read_text("utf-8"))
        for k, entries in (data.get("plugins") or {}).items():
            if k.split("@")[0] == NAME:
                out += [Path(e["installPath"]) / SCRIPT for e in entries
                        if e.get("scope") == "user"
                        or Path(e.get("projectPath", "")).resolve() == project.resolve()]
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        pass
    cached = sorted((home / "cache").glob(f"*/{NAME}/*/{SCRIPT.as_posix()}"),
                    key=lambda p: key(p.parents[3].name), reverse=True)
    return out + cached + [project / NAME / SCRIPT]


def main() -> int:
    raw = sys.stdin.read()
    try:
        event = json.loads(raw or "{}")
    except ValueError:
        event = {}
    project = Path(os.environ.get("CLAUDE_PROJECT_DIR") or event.get("cwd") or os.getcwd())
    script = next((p for p in candidates(project) if p.is_file()), None)
    if script is None:
        text = (f"Plugin check: the {NAME} plugin isn't installed on this machine, so its skills, "
                "commands and hooks are missing. Tell the user, and give them the install "
                "commands: `/plugin marketplace add mamadingleberry/mamadingleberry-claude-skills`, "
                f"`/plugin install {NAME}@mamadingleberry-claude-skills`, then `/reload-plugins`.")
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart",
                                                 "additionalContext": text}}))
        return 0
    try:
        run = subprocess.run([sys.executable, str(script), "hook"], input=raw,
                             capture_output=True, text=True, timeout=25)
        sys.stdout.write(run.stdout)
    except (OSError, subprocess.SubprocessError):
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
