"""What About Proccoli says: its text, links, credits, release notes and
troubleshooting details."""

import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))

from proccoli import __version__  # noqa: E402
from proccoli.ui import about_text  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]

METAINFO = """<component><releases>
  <release version="2.0.0"><description><p>Newer.</p></description></release>
  <release version="1.0.0" date="2026-01-01">
    <description>
      <p>A recorder &amp; a window.</p>
      <ul>
        <li>One</li>
        <li>Two</li>
      </ul>
    </description>
  </release>
</releases></component>"""


class ReleaseNotesTest(unittest.TestCase):
    def test_the_versions_description_as_markup(self):
        self.assertEqual(about_text.release_notes(METAINFO, "1.0.0"), about_text.ReleaseNotes(
            "1.0.0", "<p>A recorder &amp; a window.</p> <ul> <li>One</li> <li>Two</li> </ul>"))

    def test_nothing_for_an_unknown_version_or_bad_xml(self):
        self.assertEqual(about_text.release_notes(METAINFO, "9.9.9"), about_text.NO_NOTES)
        self.assertEqual(about_text.release_notes("<oops", "1.0.0"), about_text.NO_NOTES)
        self.assertFalse(about_text.NO_NOTES)

    def test_a_development_version_shows_the_newest_releases_notes(self):
        """Between releases the version is the next one's ``-dev``, which
        has no notes of its own: the newest release's are shown, under its
        own number."""
        self.assertEqual(about_text.release_notes(METAINFO, "2.1.0-dev"),
                         about_text.ReleaseNotes("2.0.0", "<p>Newer.</p>"))

    def test_this_release_has_notes_in_the_shipped_metainfo(self):
        notes = about_text.read_release_notes(
            __version__, about_text.metainfo_candidates(ROOT / "src" / "proccoli"))
        self.assertTrue(notes.markup.startswith("<p>"), notes)
        if "-" not in __version__:                     # a release names its own notes
            self.assertEqual(notes.version, __version__)

    def test_the_installed_metainfo_is_found_beside_the_package(self):
        candidates = about_text.metainfo_candidates(Path("/usr/share/proccoli/proccoli"))
        self.assertIn(Path("/usr/share/metainfo/io.github.mamadingleberry.Proccoli.metainfo.xml"),
                      candidates)


class DebugInfoTest(unittest.TestCase):
    def test_lines_in_order_without_empty_values(self):
        text = about_text.debug_info({"Version": "1.2.3", "GTK": "4.14.2", "Session": "",
                                      "Desktop": "GNOME"})
        self.assertEqual(text, "Proccoli 1.2.3\n\nGTK: 4.14.2\nDesktop: GNOME\n")

    def test_os_name(self):
        self.assertEqual(about_text.os_name('NAME="Ubuntu"\nPRETTY_NAME="Ubuntu 24.04.1 LTS"\n'),
                         "Ubuntu 24.04.1 LTS")
        self.assertEqual(about_text.os_name(None), "")

    def test_session_from_the_environment(self):
        self.assertEqual(about_text.session_facts({"XDG_SESSION_TYPE": "wayland",
                                                   "XDG_CURRENT_DESKTOP": "ubuntu:GNOME"}),
                         {"Session": "wayland", "Desktop": "ubuntu:GNOME"})


class ContentTest(unittest.TestCase):
    def test_who_and_where(self):
        self.assertEqual(about_text.DEVELOPER, "mamadingleberry")
        for _, url in about_text.LINKS:
            self.assertTrue(url.startswith(about_text.HOMEPAGE), url)
        self.assertTrue(about_text.ISSUES.startswith(about_text.HOMEPAGE))

    def test_the_project_files_the_links_name_exist(self):
        for _, url in about_text.LINKS:
            if "/blob/main/" in url:
                self.assertTrue((ROOT / url.split("/blob/main/", 1)[1]).is_file(), url)

    def test_says_it_was_written_with_claude(self):
        credited = " ".join(n for _, names in about_text.CREDITS for n in names)
        self.assertIn("Claude", credited)

    def test_every_chart_palette_is_acknowledged(self):
        from mamadingleberry_app.core.palette import PALETTES
        acknowledged = " ".join(dict(about_text.ACKNOWLEDGEMENTS)["Chart Palettes"]).lower()
        for palette in PALETTES:
            if palette.id == "system":            # the desktop's own accent color
                continue
            first = palette.name.split(" (")[0].split()[0].lower()
            self.assertIn(first, acknowledged, palette.name)


@unittest.skipUnless(os.environ.get("PROCCOLI_UI_TESTS") == "1", "no display")
class AboutDialogTest(unittest.TestCase):
    def test_the_dialog_shows_it_all(self):
        import gi
        gi.require_version("Gtk", "4.0")
        gi.require_version("Adw", "1")
        from gi.repository import Adw
        Adw.init()
        from proccoli.ui.dialogs.about import about_dialog, about_facts
        facts = about_facts("Full", "your own", env={"XDG_SESSION_TYPE": "wayland"})
        self.assertEqual(facts["Recorder"], "your own")
        self.assertEqual(facts["Session"], "wayland")
        self.assertTrue(facts["GTK"].startswith("4."))
        info = about_text.debug_info(facts)
        import getpass
        import socket
        for private in (getpass.getuser(), socket.gethostname(), os.path.expanduser("~")):
            self.assertNotIn(private, info)            # nothing that names the person
        notes = about_text.read_release_notes(
            __version__, about_text.metainfo_candidates(ROOT / "src" / "proccoli"))
        d = about_dialog(info, notes)
        self.assertEqual(d.get_developer_name(), "mamadingleberry")
        self.assertNotIn("contributors", d.get_developer_name())
        self.assertEqual(d.get_website(), about_text.HOMEPAGE)
        self.assertEqual(d.get_issue_url(), about_text.ISSUES)
        self.assertEqual(d.get_debug_info(), info)
        self.assertEqual(d.get_release_notes(), notes.markup)
        self.assertEqual(d.get_release_notes_version(), notes.version)
        self.assertTrue(notes.version)
        self.assertIn("Zero-Clause BSD", d.get_license())


if __name__ == "__main__":
    unittest.main()
