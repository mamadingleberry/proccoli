"""The user guide's Markdown as HTML, for the browser view.

Only what the guide uses: headings (with GitHub's anchors), paragraphs,
lists (nested, numbered), tables, block quotes, code blocks and spans,
bold, italic, links, pictures, and its ``<img src alt>`` lines. A
``mermaid`` flowchart becomes a list of its arrows, so it reads offline.

Every piece of text is escaped. Where a link or a picture goes is the
caller's choice (``link``, ``picture``): None leaves the text without a
link, or the picture as its description; a link the caller passes on
untouched is kept only as ``http``, ``https``, ``mailto`` or ``#anchor``.

Display-free: no GTK, nothing read from disk.
"""

from __future__ import annotations

import html
import re
from typing import Callable, NamedTuple, Optional

Mapper = Callable[[str], Optional[str]]

SAFE_SCHEMES = ("http://", "https://", "mailto:", "#")
_HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
_ITEM = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$")
_FENCE = re.compile(r"^(\s*)(```+|~~~+)\s*([\w-]*)")
_TABLE_RULE = re.compile(r"^\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?\s*$")
_IMG_TAG = re.compile(r"^\s*<img\s[^>]*>\s*$", re.I)
_ATTR = re.compile(r'(\w+)\s*=\s*"([^"]*)"')
_CODE = re.compile(r"(`+)(.+?)\1")
_PICTURE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
_LINK = re.compile(r"\[((?:[^\[\]]|\[[^\]]*\])+)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
_STRONG = re.compile(r"\*\*(.+?)\*\*")
_EM = re.compile(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])")
_SLOT = re.compile("\x00(\\d+)\x00")
_TAGS = re.compile(r"<[^>]+>")


class Page(NamedTuple):
    title: str          # the first heading's text, plain
    body: str           # the HTML


def safe(url: str) -> Optional[str]:
    """``url`` if it's a kind a page may follow, else None."""
    return url if url.lower().startswith(SAFE_SCHEMES) else None


def to_html(text: str, link: Mapper = safe, picture: Mapper = safe) -> Page:
    r = _Renderer(link, picture)
    body = r.blocks(text.splitlines())
    return Page(r.title, body)


def slug(text: str) -> str:
    """GitHub's anchor for a heading's plain text."""
    out = re.sub(r"[^\w\- ]", "", text.strip().lower())
    return out.replace(" ", "-")


def plain(fragment: str) -> str:
    """The text of an HTML fragment."""
    return html.unescape(_TAGS.sub("", fragment))


class _Renderer:
    def __init__(self, link: Mapper, picture: Mapper) -> None:
        self.link = link
        self.picture = picture
        self.title = ""
        self.anchors: dict[str, int] = {}

    # -- blocks -------------------------------------------------------------------------

    def blocks(self, lines: list[str], tight: bool = False) -> str:
        out: list[str] = []
        i = 0
        while i < len(lines):
            line = lines[i]
            if not line.strip():
                i += 1
            elif _FENCE.match(line):
                i = self._fence(lines, i, out)
            elif _HEADING.match(line):
                out.append(self._heading(_HEADING.match(line)))
                i += 1
            elif _ITEM.match(line):
                i = self._list(lines, i, out)
            elif line.lstrip().startswith(">"):
                i = self._quote(lines, i, out)
            elif line.lstrip().startswith("|") and i + 1 < len(lines) \
                    and _TABLE_RULE.match(lines[i + 1]):
                i = self._table(lines, i, out)
            elif _IMG_TAG.match(line):
                attrs = dict(_ATTR.findall(line))
                out.append(f"<p>{self._picture(attrs.get('alt', ''), attrs.get('src', ''))}</p>")
                i += 1
            else:
                i = self._paragraph(lines, i, out, tight)
        return "\n".join(out)

    def _starts_block(self, line: str) -> bool:
        return bool(not line.strip() or _FENCE.match(line) or _HEADING.match(line)
                    or _ITEM.match(line) or line.lstrip().startswith((">", "|"))
                    or _IMG_TAG.match(line))

    def _paragraph(self, lines, i, out, tight) -> int:
        start = i
        i += 1
        while i < len(lines) and not self._starts_block(lines[i]):
            i += 1
        text = self.inline("\n".join(l.strip() for l in lines[start:i]))
        out.append(text if tight else f"<p>{text}</p>")
        return i

    def _heading(self, match) -> str:
        level = len(match.group(1))
        inner = self.inline(match.group(2))
        text = plain(inner)
        if not self.title:
            self.title = text
        anchor = slug(text)
        n = self.anchors.get(anchor, 0)
        self.anchors[anchor] = n + 1
        if n:
            anchor = f"{anchor}-{n}"
        return f'<h{level} id="{html.escape(anchor)}">{inner}</h{level}>'

    def _fence(self, lines, i, out) -> int:
        indent, fence, lang = _FENCE.match(lines[i]).groups()
        body = []
        i += 1
        while i < len(lines) and not lines[i].strip().startswith(fence):
            body.append(lines[i][len(indent):] if lines[i].startswith(indent) else lines[i].lstrip())
            i += 1
        diagram = flowchart(body) if lang == "mermaid" else None
        if diagram:
            items = "".join(f"<li>{html.escape(edge)}</li>" for edge in diagram)
            out.append(f'<ul class="diagram">{items}</ul>')
        else:
            out.append(f"<pre><code>{html.escape(chr(10).join(body))}</code></pre>")
        return i + 1

    def _quote(self, lines, i, out) -> int:
        inner = []
        while i < len(lines) and lines[i].lstrip().startswith(">"):
            inner.append(re.sub(r"^\s*>\s?", "", lines[i]))
            i += 1
        out.append(f"<blockquote>{self.blocks(inner)}</blockquote>")
        return i

    def _table(self, lines, i, out) -> int:
        head = _cells(lines[i])
        rows = []
        i += 2
        while i < len(lines) and lines[i].lstrip().startswith("|"):
            rows.append(_cells(lines[i]))
            i += 1
        th = "".join(f"<th>{self.inline(c)}</th>" for c in head)
        body = "".join("<tr>" + "".join(f"<td>{self.inline(c)}</td>" for c in row) + "</tr>"
                       for row in rows)
        out.append(f"<table><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table>")
        return i

    def _list(self, lines, i, out) -> int:
        first = _ITEM.match(lines[i])
        indent = len(first.group(1))
        ordered = first.group(2)[0].isdigit()
        items: list[list[str]] = []
        loose = False
        while i < len(lines):
            m = _ITEM.match(lines[i])
            if m and len(m.group(1)) == indent and m.group(2)[0].isdigit() == ordered:
                items.append([m.group(3)])
                content = len(lines[i]) - len(m.group(3))
                i += 1
                continue
            line = lines[i]
            if not line.strip():
                nxt = next((l for l in lines[i + 1:] if l.strip()), "")
                if _indent(nxt) <= indent:
                    break
                loose = True
                items[-1].append("")
            elif _indent(line) > indent:
                items[-1].append(line[min(content, _indent(line)):])
            elif not self._starts_block(line):
                items[-1].append(line.strip())         # a lazy continuation
            else:
                break
            i += 1
        tag = "ol" if ordered else "ul"
        start = int(first.group(2)[:-1]) if ordered else 1
        opening = f'<ol start="{start}">' if ordered and start != 1 else f"<{tag}>"
        body = "".join(f"<li>{self.blocks(item, tight=not loose)}</li>" for item in items)
        out.append(f"{opening}{body}</{tag}>")
        return i

    # -- inline -------------------------------------------------------------------------

    def inline(self, text: str) -> str:
        slots: list[str] = []

        def keep(fragment: str) -> str:
            slots.append(fragment)
            return f"\x00{len(slots) - 1}\x00"

        text = _CODE.sub(lambda m: keep(f"<code>{html.escape(m.group(2).strip())}</code>"), text)
        text = _PICTURE.sub(lambda m: keep(self._picture(m.group(1), m.group(2))), text)
        text = _LINK.sub(lambda m: keep(self._link(m.group(1), m.group(2))), text)
        text = html.escape(text, quote=False)
        text = _STRONG.sub(r"<strong>\1</strong>", text)
        text = _EM.sub(r"<em>\1</em>", text)
        while _SLOT.search(text):
            text = _SLOT.sub(lambda m: slots[int(m.group(1))], text)
        return text

    def _link(self, label: str, url: str) -> str:
        inner = self.inline(label)
        target = self.link(url)
        if target is None or safe(target) is None and not target.startswith("/"):
            return inner
        external = target.startswith(("http://", "https://"))
        rel = ' rel="noopener noreferrer"' if external else ""
        return f'<a href="{html.escape(target)}"{rel}>{inner}</a>'

    def _picture(self, alt: str, url: str) -> str:
        target = self.picture(url)
        if target is None or safe(target) is None and not target.startswith("/"):
            return html.escape(alt)
        return f'<img src="{html.escape(target)}" alt="{html.escape(alt)}" loading="lazy">'


def _indent(line: str) -> int:
    return len(line) - len(line.lstrip(" "))


def _cells(line: str) -> list[str]:
    row = line.strip()
    if row.startswith("|"):
        row = row[1:]
    if row.endswith("|") and not row.endswith("\\|"):
        row = row[:-1]
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", row)]


# -- mermaid flowcharts, as words -----------------------------------------------------------

_NODE = re.compile(r'^\s*(\w+)\s*[\[(]+"([^"]*)"[\])]+\s*$')
_EDGE = re.compile(r'^\s*(\w+)\s*(?:(?:--|-\.|==)\s*"([^"]*)"\s*)?(?:-->|\.->|==>|-\.->)\s*(\w+)\s*$')


def flowchart(lines: list[str]) -> list[str]:
    """A flowchart's arrows, one line each ("the recorder → history: writes"),
    named by the first line of each box; [] when it isn't one."""
    if not lines or not lines[0].strip().startswith(("flowchart", "graph")):
        return []
    names: dict[str, str] = {}
    edges = []
    for line in lines[1:]:
        node = _NODE.match(line)
        if node:
            names[node.group(1)] = re.split(r"<br\s*/?>", node.group(2))[0].strip()
            continue
        edge = _EDGE.match(line)
        if edge:
            edges.append(edge.groups())
    out = []
    for a, label, b in edges:
        words = f"{names.get(a, a)} → {names.get(b, b)}"
        out.append(f"{words}: {label}" if label else words)
    return out
