"""What *About Proccoli* says: who makes it, what it does, what it's built
on, the release's notes and the details a bug report needs.

Display-free (no Gtk), so it's tested without a display; ``ui/dialogs/
about.py`` puts it in an ``Adw.AboutDialog``. The release notes come from
the app's metainfo file, the same text software centres show, so they
are written once.
"""

from __future__ import annotations

import os
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Iterable, Mapping, NamedTuple, Optional

from .. import APP_ID, APP_NAME

HOMEPAGE = "https://github.com/mamadingleberry/proccoli"
ISSUES = f"{HOMEPAGE}/issues"
DEVELOPER = "mamadingleberry"
DEVELOPER_URL = "https://github.com/mamadingleberry"

# Said word for word wherever Proccoli describes itself (the README, the guide, here).
AI_DISCLOSURE = """Proccoli was written with Claude (an AI assistant by Anthropic) in Claude Code, and is reviewed by its maintainer."""

COMMENTS = (
    "A system monitor for GNOME: processor, memory, graphics cards, drives, network "
    "and batteries, with the apps and processes using them. A recorder keeps the history "
    "in the background, for you or for the whole machine. Detailed statistics for Intel, "
    "NVIDIA and AMD graphics; a terminal view, proccoli --watch, for machines without a "
    "screen.\n\n" + AI_DISCLOSURE)

LINKS = (
    ("User Guide", f"{HOMEPAGE}/blob/main/docs/USER-GUIDE.md"),
    ("All Releases", f"{HOMEPAGE}/releases"),
    ("Security Policy", f"{HOMEPAGE}/blob/main/SECURITY.md"),
)

# (section, names): names may end with a URL, which the dialog links.
CREDITS = (
    ("Written With", ("Claude, Anthropic's AI assistant, and reviewed by its maintainer",)),
)

ACKNOWLEDGEMENTS = (
    ("Design", ("Resources by nokyan: the layout and behavior Proccoli mirrors "
                "https://github.com/nokyan/resources",)),
    ("Graphics Statistics", (
        "intel_gpu_top_gui: the detailed Intel graphics page",
        "intel_gpu_top from IGT GPU Tools https://gitlab.freedesktop.org/drm/igt-gpu-tools",
        "nvidia-smi and nvidia-settings from NVIDIA",
        "The amdgpu driver's statistics in sysfs and fdinfo",
    )),
    ("Built On", (
        "GTK and libadwaita", "PyGObject and GLib", "SQLite", "Cairo and Pango",
        "systemd, D-Bus and polkit", "NetworkManager",
        "The PCI ID Repository (pci.ids)", "dmidecode",
    )),
    ("Chart Palettes", (
        "Okabe–Ito (Masataka Okabe and Kei Ito)", "Paul Tol's Bright, Vibrant and Muted",
        "Viridis", "Tableau 10", "Matplotlib", "ColorBrewer (Cynthia Brewer)",
        "Catppuccin", "Gruvbox", "One", "Tokyo Night", "Nord", "Solarized",
        "GNOME and Tango", "The Linux console, XTerm and Rxvt",
    )),
    ("Color Blindness", (
        "Machado, Oliveira and Fernandes (2009): the simulation the logo's colors were "
        "checked with",
    )),
)


def metainfo_candidates(package_dir: Path) -> list[Path]:
    """Where the metainfo file is: beside a source checkout
    (``data/``), or in the install prefix's ``share/metainfo`` (the
    package lives in ``share/proccoli/proccoli``)."""
    name = f"{APP_ID}.metainfo.xml"
    package_dir = Path(package_dir).resolve()
    return [package_dir.parents[1] / "data" / name,
            package_dir.parents[1] / "metainfo" / name,
            Path("/usr/share/metainfo") / name]


class ReleaseNotes(NamedTuple):
    """A release's notes: the version they belong to, and the markup
    ``Adw.AboutDialog`` takes (paragraphs and lists). False when empty."""

    version: str
    markup: str

    def __bool__(self) -> bool:
        return bool(self.markup)


NO_NOTES = ReleaseNotes("", "")


def release_notes(metainfo: str, version: str) -> ReleaseNotes:
    """The ``<description>`` of ``version``'s ``<release>`` in the
    metainfo XML ``metainfo``; ``NO_NOTES`` if there's none.

    A development version between releases (``1.8.0-dev``) has no
    ``<release>`` of its own, so it gets the newest release's notes (the
    metainfo lists it first), under that release's number."""
    try:
        root = ET.fromstring(metainfo)
    except ET.ParseError:
        return NO_NOTES
    releases = list(root.iter("release"))
    chosen = next((r for r in releases if r.get("version") == version), None)
    if chosen is None and "-" in version and releases:
        chosen = releases[0]
    if chosen is None:
        return NO_NOTES
    description = chosen.find("description")
    if description is None:
        return NO_NOTES
    inner = "".join(ET.tostring(child, encoding="unicode") for child in description)
    return ReleaseNotes(chosen.get("version") or "", re.sub(r"\s+", " ", inner).strip())


def read_release_notes(version: str, candidates: Iterable[Path]) -> ReleaseNotes:
    """``release_notes`` from the first metainfo file found, or ``NO_NOTES``."""
    for path in candidates:
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            continue
        return release_notes(text, version)
    return NO_NOTES


def os_name(os_release: Optional[str]) -> str:
    """``PRETTY_NAME`` from ``/etc/os-release``'s text, or ""."""
    for line in (os_release or "").splitlines():
        if line.startswith("PRETTY_NAME="):
            return line.split("=", 1)[1].strip().strip('"')
    return ""


def debug_info(facts: Mapping[str, str]) -> str:
    """The *Troubleshooting* text: a title line, then ``Name: value``
    lines in the given order, empty values left out. Nothing that names
    the person or the machine (no user or host names, no paths in home)."""
    lines = [f"{APP_NAME} {facts.get('Version', '')}".strip(), ""]
    lines += [f"{name}: {value}" for name, value in facts.items()
              if name != "Version" and value]
    return "\n".join(lines) + "\n"


def session_facts(env: Mapping[str, str] = os.environ) -> dict[str, str]:
    """The desktop session, from the environment."""
    return {"Session": env.get("XDG_SESSION_TYPE", ""),
            "Desktop": env.get("XDG_CURRENT_DESKTOP", "")}
