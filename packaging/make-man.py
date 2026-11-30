#!/usr/bin/python3
"""Write the man pages, proccoli(1) and proccoli-gui(1), from the
programs' own options (``build_parser()``: the same help text as
``--help``) and a few sections of plain text below. Nothing in them
changes with the version, so they change only when the options or this
text do; ``tests/test_man.py`` fails when they're out of date.

    python3 packaging/make-man.py        # writes data/man/*.1
"""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
OUT = os.path.join(ROOT, "data", "man")

GUIDE = "https://github.com/mamadingleberry/proccoli/blob/main/docs/USER-GUIDE.md"

PAGES = {
    "proccoli": {
        "summary": "record Proccoli's history in the background",
        "description": [
            "proccoli is Proccoli's recorder. It reads the processor, memory, "
            "drives, network and graphics a few times a second, keeps their "
            "history, and sends the readings to the Proccoli window "
            "(proccoli-gui) over D-Bus. It needs no display.",
            "It normally runs as a systemd user service while you're logged "
            "in, started by itself; with --system, one recorder can record "
            "for the whole machine instead. Run by hand without options, it "
            "records in the foreground until stopped.",
        ],
        "files": [
            ("~/.local/state/proccoli/history.sqlite3",
             "the history: every reading for a day, minutes for 30 days, hours after that"),
            ("~/.local/state/proccoli/proccoli.log", "the recorder's log"),
            ("/var/lib/proccoli/history.sqlite3", "the history, with --system"),
            ("/etc/proccoli/recorder.conf", "the machine recorder's settings"),
        ],
        "see_also": ["proccoli-gui(1)", "systemctl(1)"],
    },
    "proccoli-gui": {
        "summary": "a system resource monitor for the GNOME desktop",
        "description": [
            "proccoli-gui is Proccoli's window: live charts of the processor, "
            "memory, drives, network and graphics, with their history, and "
            "the apps and processes using them. It shows what the recorder "
            "(proccoli) reads, and starts it when it isn't running.",
        ],
        "files": [
            ("~/.local/state/proccoli/proccoli-gui.log", "the window's log"),
            ("~/.local/state/proccoli/history.sqlite3", "the history it shows"),
        ],
        "see_also": ["proccoli(1)"],
    },
}


def roff(text: str) -> str:
    """Plain text made safe for roff: backslashes, a leading dot or quote,
    and hyphens in option names."""
    text = text.replace("\\", "\\e").replace("-", "\\-")
    return "\\&" + text if text[:1] in (".", "'") else text


def option_lines(parser) -> list[str]:
    out = []
    for action in parser._actions:
        if not action.option_strings or action.help == "==SUPPRESS==":
            continue
        name = ", ".join(f"\\fB{roff(o)}\\fR" for o in action.option_strings)
        if action.metavar or (action.nargs != 0 and action.type is not None):
            name += f" \\fI{roff(action.metavar or action.dest.upper())}\\fR"
        help_text = action.help or ""
        if action.option_strings == ["--help"] or action.option_strings == ["-h", "--help"]:
            help_text = "show the options and exit"
        elif action.option_strings == ["--version"]:
            help_text = "show the version and exit"
        help_text = help_text.replace("%(default)s", str(action.default))
        out += [".TP", name, roff(help_text[:1].upper() + help_text[1:]) + "."]
    return out


def man_page(name: str, parser) -> str:
    page = PAGES[name]
    title = roff(name.upper())        # no backslash inside an f-string (Python 3.10)
    lines = [f'.TH {title} 1 "" "Proccoli" "User Commands"',
             ".SH NAME", f"{roff(name)} \\- {roff(page['summary'])}",
             ".SH SYNOPSIS", f"\\fB{roff(name)}\\fR [\\fIOPTIONS\\fR]",
             ".SH DESCRIPTION"]
    for i, para in enumerate(page["description"]):
        lines += ([".PP"] if i else []) + [roff(para)]
    lines += [".SH OPTIONS"] + option_lines(parser)
    lines += [".SH FILES"]
    for path, what in page["files"]:
        lines += [".TP", f"\\fI{roff(path)}\\fR", roff(what[:1].upper() + what[1:]) + "."]
    lines += [".SH SEE ALSO", ", ".join(f"\\fB{roff(p.split('(')[0])}\\fR({p.split('(')[1]}"
                                        for p in page["see_also"]),
              # Unjustified, unhyphenated: the URL stays whole on its line.
              ".PP", ".na", ".nh", "The user guide:", ".br", roff(GUIDE)]
    return "\n".join(lines) + "\n"


def parsers() -> dict:
    sys.path.insert(0, os.path.join(ROOT, "src"))
    from proccoli.app import build_parser as window
    from proccoli.metrics import build_parser as recorder
    return {"proccoli": recorder(), "proccoli-gui": window()}


def pages() -> dict[str, str]:
    """``{file name: text}`` of every man page."""
    return {f"{name}.1": man_page(name, parser) for name, parser in parsers().items()}


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    for file_name, text in pages().items():
        path = os.path.join(OUT, file_name)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        print(os.path.normpath(path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
