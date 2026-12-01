"""The user guide, served by the browser view at ``/guide/``.

The guide is the docs' own Markdown (``USER-GUIDE.md``, ``user-guide/``)
and the pictures it shows (``screenshots/``), installed beside the
program in the same layout, so its relative links still resolve. The
README is installed with it (``README.md`` in the guide's folder; a
checkout's is beside ``docs/``) and shown as one more page, so *Help*
needs no network for it either. Pages
are made into HTML when asked for (``markdown``) and wrapped in a small
page of their own, with no script.

Addresses: ``/guide/`` is the index, ``/guide/<page>`` a topic page,
``/guide/readme`` the README, ``/guide/screenshots/<file>`` a picture.
A link to another page of the guide becomes its address; a link to
anything else in the repository (``SECURITY.md``, ``LICENSE``) goes to
GitHub at the installed version's tag. Only files
found when the guide was opened are served, by name, so no address
reaches anything else.

Display-free; the folder is passed in (``find``).
"""

from __future__ import annotations

import html
import posixpath
from pathlib import Path
from typing import Iterable, NamedTuple, Optional

from . import markdown

INDEX = "USER-GUIDE.md"
PAGES = "user-guide"
PICTURES = "screenshots"
PREFIX = "/guide/"
README = "README.md"
README_PAGE = "readme"
README_HERE = ".."          # where the README sits, relative to docs/
REPOSITORY = "https://github.com/mamadingleberry/proccoli"


def candidates(package_dir: Path) -> list[Path]:
    """Where the guide is: installed beside the package (it lives in
    ``share/proccoli/proccoli``, the guide in ``share/proccoli/guide``),
    or a source checkout's ``docs/``."""
    package_dir = Path(package_dir).resolve()
    return [package_dir.parent / "guide", package_dir.parents[1] / "docs"]


def find_readme(root: Path) -> Optional[Path]:
    """The README: installed in the guide's folder, or a checkout's,
    beside ``docs/``."""
    return next((p for p in (root / README, root.parent / README) if p.is_file()), None)


def find(places: Iterable[Path]) -> Optional[Path]:
    """The first of ``places`` that holds the guide."""
    return next((p for p in places if (p / INDEX).is_file()), None)


class Answer(NamedTuple):
    content_type: str
    body: bytes


class Guide:
    """``root``: the folder with ``USER-GUIDE.md``; ``version``: the
    installed version, for links to the rest of the repository."""

    def __init__(self, root: Path, version: str) -> None:
        self.root = Path(root)
        self.version = version
        self.pages = {"": self.root / INDEX}
        self.pages.update({p.stem: p for p in sorted((self.root / PAGES).glob("*.md"))})
        readme = find_readme(self.root)
        if readme:
            self.pages[README_PAGE] = readme
        self.pictures = {p.name: p for p in sorted((self.root / PICTURES).glob("*.png"))}

    def answer(self, path: str) -> Optional[Answer]:
        """What ``/guide/…`` gets: a page, a picture, or None (not found)."""
        if not path.startswith(PREFIX):
            return None
        name = path[len(PREFIX):]
        if name.startswith(PICTURES + "/"):
            picture = self.pictures.get(name[len(PICTURES) + 1:])
            return Answer("image/png", picture.read_bytes()) if picture else None
        if name not in self.pages:
            return None
        return Answer("text/html; charset=utf-8", self.render(name).encode())

    def render(self, name: str) -> str:
        """Page ``name`` ("" for the index) as a whole HTML document."""
        source = self.pages[name]
        here = README_HERE if name == README_PAGE else posixpath.dirname(self._docs_path(source))
        page = markdown.to_html(source.read_text(encoding="utf-8"),
                                link=lambda url: self.link(here, url),
                                picture=lambda url: self.picture(here, url))
        return TEMPLATE.format(title=html.escape(page.title or "User guide"),
                               version=html.escape(self.version), body=page.body)

    def _docs_path(self, path: Path) -> str:
        return path.relative_to(self.root).as_posix()

    def link(self, here: str, url: str) -> Optional[str]:
        """Where a link in a page in ``here`` (relative to ``docs/``) goes."""
        if markdown.safe(url):
            return url
        target, _, anchor = url.partition("#")
        repo_path = _repo_path(here, target)
        anchor = f"#{anchor}" if anchor else ""
        if repo_path is None:
            return None
        if repo_path == README and README_PAGE in self.pages:
            return PREFIX + README_PAGE + anchor
        path = _in_docs(repo_path)
        if path == INDEX:
            return PREFIX + anchor
        folder, _, file = (path or "").rpartition("/")
        if folder == PAGES and file.endswith(".md") and file[:-3] in self.pages:
            return PREFIX + file[:-3] + anchor
        if folder == PICTURES:
            return self.picture(here, url)
        return f"{REPOSITORY}/blob/v{self.version}/{repo_path}{anchor}"

    def picture(self, here: str, url: str) -> Optional[str]:
        """A picture's address, when the guide has it."""
        path = _in_docs(_repo_path(here, url) or "") or ""
        folder, _, file = path.rpartition("/")
        if folder == PICTURES and file in self.pictures:
            return f"{PREFIX}{PICTURES}/{file}"
        return None


def _repo_path(here: str, url: str) -> Optional[str]:
    """``url``, written in a page in ``here`` (relative to ``docs/``), as a
    path from the repository's top; None when it leaves the repository."""
    path = posixpath.normpath(posixpath.join("docs", here, url))
    return None if path.startswith(("..", "/")) else path


def _in_docs(repo_path: str) -> Optional[str]:
    """A repository path relative to ``docs/``, or None outside it."""
    return repo_path[len("docs/"):] if repo_path.startswith("docs/") else None


def used_pictures(root: Path) -> list[str]:
    """The pictures the guide's pages show, relative to ``root``, sorted:
    what an install copies."""
    guide = Guide(root, "")
    used = set()
    for name in guide.pages:
        for line in guide.render(name).split('src="')[1:]:
            address = html.unescape(line.split('"', 1)[0])
            if address.startswith(f"{PREFIX}{PICTURES}/"):
                used.add(f"{PICTURES}/{address.rsplit('/', 1)[1]}")
    return sorted(used)


TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · Proccoli</title>
<link rel="stylesheet" href="/static/guide.css">
</head>
<body class="guide">
<header><a class="home" href="/guide/">Proccoli user guide</a>
<span class="status">version {version}</span></header>
<main>
{body}
</main>
</body>
</html>
"""
