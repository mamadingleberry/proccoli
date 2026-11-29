"""Text from devices, tools and other people, made safe for a terminal or
a log file.

A drive's model, a Wi-Fi network's name or a tool's message can carry
control characters: an escape sequence printed to a terminal can move
the cursor, clear the screen or change the window's title, and a newline
in a log line can fake another line. ``printable`` shows every control
character as ``\\xNN`` (keeping newlines and tabs, which a traceback
needs); ``single_line`` is for one-line output, so it turns those into
spaces first.
"""

from __future__ import annotations


def _visible(ch: str) -> str:
    code = ord(ch)
    if code < 0x20 or code == 0x7F or 0x80 <= code < 0xA0:
        return f"\\x{code:02x}"
    return ch


def printable(text: str) -> str:
    """``text`` with control characters (C0, DEL, C1) shown as ``\\xNN``,
    newlines and tabs kept."""
    if text.isprintable():
        return text
    return "".join(ch if ch in "\n\t" else _visible(ch) for ch in text)


def single_line(text: str) -> str:
    """``text`` on one line: line breaks and tabs as spaces, other control
    characters as ``\\xNN``."""
    for ch in "\r\n\t":
        text = text.replace(ch, " ")
    return printable(text)
