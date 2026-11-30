"""The pictures of ``proccoli --watch``: its own lines, drawn."""

import os
import struct
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "ui"))

try:
    import terminal_shot
except (ImportError, ValueError):      # no cairo or Pango
    terminal_shot = None


@unittest.skipIf(terminal_shot is None, "no cairo or Pango")
class TerminalShotTest(unittest.TestCase):
    def test_each_scene_is_the_watch_screen(self):
        from proccoli.watch.render import render
        lines = render(terminal_shot.watch_state("overview"), terminal_shot.COLUMNS,
                       terminal_shot.ROWS)
        text = ["".join(t for t, _ in line) for line in lines]
        self.assertIn("Demo Intel Graphics", "\n".join(text))
        self.assertEqual(len(lines), terminal_shot.ROWS)
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "watch.png")
            width, height = terminal_shot.draw(lines, path)
            with open(path, "rb") as f:
                head = f.read(24)
        self.assertEqual(head[:8], b"\x89PNG\r\n\x1a\n")
        self.assertEqual(struct.unpack(">II", head[16:24]), (width, height))
        self.assertGreater(width, terminal_shot.COLUMNS * 5)       # every column drawn

    def test_the_processes_scene(self):
        state = terminal_shot.watch_state("processes")
        self.assertEqual(state.tab, "processes")
        self.assertEqual(state.shown_processes()[0].name, "firefox")   # busiest first


if __name__ == "__main__":
    unittest.main()
