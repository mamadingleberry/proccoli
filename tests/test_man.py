"""The man pages: written from the programs' own options, current, and
installed with their programs; and every option is in the user guide."""

import importlib.util
import os
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))

_spec = importlib.util.spec_from_file_location(
    "make_man", os.path.join(ROOT, "packaging", "make-man.py"))
make_man = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(make_man)


def options(parser):
    return [o for a in parser._actions for o in a.option_strings
            if o.startswith("--") and o != "--help"]


class ManPageTest(unittest.TestCase):
    def test_the_pages_are_current(self):
        for name, text in make_man.pages().items():
            with self.subTest(page=name):
                with open(os.path.join(ROOT, "data", "man", name), encoding="utf-8") as f:
                    self.assertEqual(f.read(), text, "run make man")

    def test_every_option_is_in_its_page(self):
        pages = make_man.pages()
        for program, parser in make_man.parsers().items():
            for option in options(parser):
                with self.subTest(option=option):
                    self.assertIn(option.replace("-", "\\-"), pages[f"{program}.1"])

    def test_every_option_is_in_the_user_guide(self):
        sys.path.insert(0, os.path.dirname(__file__))
        from test_meta import read_guide
        guide = read_guide()
        for program, parser in make_man.parsers().items():
            for option in options(parser):
                with self.subTest(program=program, option=option):
                    found = re.search(re.escape(option) + r"\b", guide)
                    self.assertIsNotNone(found, f"{program} {option} isn't in the user guide")

    def test_roff_text_is_escaped(self):
        self.assertEqual(make_man.roff(".hidden"), "\\&.hidden")
        self.assertEqual(make_man.roff("a\\b-c"), "a\\eb\\-c")

    def test_installed_with_their_programs(self):
        with tempfile.TemporaryDirectory() as dest:
            env = dict(os.environ, DESTDIR=dest, PREFIX="/usr")
            subprocess.run([os.path.join(ROOT, "packaging", "install.sh"), "--metrics"],
                           cwd=ROOT, env=env, check=True, capture_output=True)
            man1 = os.path.join(dest, "usr", "share", "man", "man1")
            self.assertEqual(sorted(os.listdir(man1)), ["proccoli.1"])
            subprocess.run([os.path.join(ROOT, "packaging", "install.sh"), "--gui"],
                           cwd=ROOT, env=env, check=True, capture_output=True)
            self.assertEqual(sorted(os.listdir(man1)), ["proccoli-gui.1", "proccoli.1"])
            subprocess.run([os.path.join(ROOT, "packaging", "install.sh"), "--uninstall"],
                           cwd=ROOT, env=env, check=True, capture_output=True)
            self.assertFalse(os.path.exists(os.path.join(man1, "proccoli.1")))


if __name__ == "__main__":
    unittest.main()
