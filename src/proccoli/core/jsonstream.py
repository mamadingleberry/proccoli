"""Incremental decoding of a stream of concatenated JSON objects.

Tools like ``intel_gpu_top -J`` write one JSON object per period inside a
never-terminated array (``[ {...}, {...},``), so the output is never valid
JSON as a whole. Ported from intel_gpu_top_gui.

An object still unfinished after ``max_bytes`` is dropped: a stream that
opens ``{`` and never closes it (whoever sent it) can't grow memory, or
the time spent re-reading the buffer, without limit.
"""

from __future__ import annotations

import json


# intel_gpu_top's and the helper's objects are a few KiB each.
MAX_OBJECT_BYTES = 1024 * 1024


class JsonStreamParser:
    _SEPARATORS = " \t\r\n,[]"

    def __init__(self, max_bytes: int = MAX_OBJECT_BYTES) -> None:
        self._buf = ""
        self._decoder = json.JSONDecoder()
        self.max_bytes = max_bytes
        self.dropped = 0            # unfinished objects dropped for their size

    def feed(self, text: str) -> list[dict]:
        """Add text; return the objects that are now complete."""
        self._buf += text
        out = []
        while True:
            i, n = 0, len(self._buf)
            while i < n and self._buf[i] in self._SEPARATORS:
                i += 1
            self._buf = self._buf[i:]
            if not self._buf:
                break
            try:
                obj, end = self._decoder.raw_decode(self._buf)
            except json.JSONDecodeError:
                # Incomplete object: wait for more. Garbage that can never
                # decode is skipped up to the next "{".
                if self._buf[0] != "{":
                    nxt = self._buf.find("{")
                    self._buf = self._buf[nxt:] if nxt >= 0 else ""
                    continue
                if len(self._buf) > self.max_bytes:
                    # Too big to be real: drop it, and look for the next one.
                    self.dropped += 1
                    nxt = self._buf.find("{", 1)
                    self._buf = self._buf[nxt:] if nxt >= 0 else ""
                    continue
                break
            self._buf = self._buf[end:]
            if isinstance(obj, dict):
                out.append(obj)
        return out
