"""Sections: the titled blocks every page's graphs are grouped in, and
the Overview's grid of them."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))

import gi  # noqa: E402

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gio, Gtk  # noqa: E402

from proccoli.core.settings import Settings  # noqa: E402
from mamadingleberry_app.core.units import Base  # noqa: E402
from mamadingleberry_app.ui.layout import (  # noqa: E402
    GridPlan, SectionChrome, SectionPlace, band_rows, block_width, pack_sections, plan_grid,
    plan_sections, section_card_width)
from proccoli.ui.page import PageKind  # noqa: E402
from proccoli.ui.sections import (  # noqa: E402
    GRAPHICS, NETWORK, OTHER, STORAGE, SYSTEM, TOTALS, section_for, sections_of, total_text,
    totals_for)

HAVE_DISPLAY = os.environ.get("PROCCOLI_UI_TESTS") == "1" and Gtk.init_check()
if HAVE_DISPLAY:
    Adw.init()
    from test_overview import FakePage
    from test_ui_shell import pump


class SectionOfKindTest(unittest.TestCase):
    """Which section a device's card goes in."""

    def test_system_graphics_storage_network(self):
        self.assertEqual(section_for(PageKind.CPU), SYSTEM)
        self.assertEqual(section_for(PageKind.MEMORY), SYSTEM)
        self.assertEqual(section_for(PageKind.BATTERY), SYSTEM)
        self.assertEqual(section_for(PageKind.GPU), GRAPHICS)
        self.assertEqual(section_for(PageKind.DRIVE), STORAGE)
        self.assertEqual(section_for(PageKind.NETWORK), NETWORK)

    def test_unknown_kinds_go_in_other(self):
        self.assertEqual(section_for(PageKind.APPS), OTHER)
        self.assertEqual(section_for("not-a-kind"), OTHER)

    def test_sections_follow_their_first_member(self):
        # The user moved a network connection above the memory.
        items = [("cpu", PageKind.CPU), ("wifi", PageKind.NETWORK), ("mem", PageKind.MEMORY),
                 ("sda", PageKind.DRIVE), ("eth", PageKind.NETWORK)]
        out = sections_of(items, lambda item: item[1])
        self.assertEqual([spec for spec, _ in out], [SYSTEM, NETWORK, STORAGE])
        self.assertEqual([[i for i, _ in members] for _, members in out],
                         [["cpu", "mem"], ["wifi", "eth"], ["sda"]])

    def test_no_items_no_sections(self):
        self.assertEqual(sections_of([], lambda item: item), [])


class SectionTotalsTest(unittest.TestCase):
    """A section's header adds up what can be added up."""

    def test_only_a_section_of_one_kind_with_totals(self):
        self.assertEqual(totals_for([PageKind.DRIVE, PageKind.DRIVE]), TOTALS[PageKind.DRIVE])
        self.assertEqual(totals_for([PageKind.NETWORK]), TOTALS[PageKind.NETWORK])
        self.assertIsNone(totals_for([PageKind.GPU, PageKind.GPU]))       # percentages
        self.assertIsNone(totals_for([PageKind.CPU, PageKind.MEMORY]))    # mixed
        self.assertIsNone(totals_for([]))
        self.assertIsNone(totals_for(["not-a-kind"]))

    def test_total_text(self):
        class Drive:
            def __init__(self, read, write):
                self.read_bps, self.write_bps = read, write
        text = total_text([Drive(1000, 0), Drive(500, None)], TOTALS[PageKind.DRIVE])
        self.assertEqual(text, "Read 1.5 kB/s · Write 0 B/s")
        self.assertEqual(total_text([Drive(2048, 0)], TOTALS[PageKind.DRIVE], Base.BINARY),
                         "Read 2.0 KiB/s · Write 0 B/s")


class PackSectionsTest(unittest.TestCase):
    """Blocks of sections on a grid of columns."""

    def test_small_sections_share_a_band(self):
        # System's three cards, then one each of Graphics, Storage, Network.
        places = pack_sections([3, 1, 1, 1], 3)
        self.assertEqual(places, [SectionPlace(0, 0, 0, 3, 1), SectionPlace(1, 1, 0, 1, 1),
                                  SectionPlace(2, 1, 1, 1, 1), SectionPlace(3, 1, 2, 1, 1)])
        self.assertEqual(band_rows(places), [1, 1])

    def test_a_big_section_takes_whole_bands(self):
        places = pack_sections([1, 5, 1], 2)
        self.assertEqual(places, [SectionPlace(0, 0, 0, 1, 1), SectionPlace(1, 1, 0, 2, 3),
                                  SectionPlace(2, 2, 0, 1, 1)])
        self.assertEqual(band_rows(places), [1, 3, 1])

    def test_a_section_that_doesnt_fit_starts_a_band(self):
        places = pack_sections([2, 2], 3)
        self.assertEqual([(p.band, p.column, p.span) for p in places], [(0, 0, 2), (1, 0, 2)])

    def test_one_column_stacks_everything(self):
        places = pack_sections([2, 1, 3], 1)
        self.assertEqual([(p.band, p.rows) for p in places], [(0, 2), (1, 1), (2, 3)])

    def test_empty_sections_get_no_block(self):
        self.assertEqual([p.section for p in pack_sections([0, 2, 0, 1], 3)], [1, 3])


class PlanSectionsTest(unittest.TestCase):
    """The Overview's grid, in sections."""
    CHROME_W, CHROME_H, SPACING = 24, 70, 12
    SECTION = SectionChrome(26, 55, 12)

    def plan(self, counts, width, height, section=SECTION, **kw):
        return plan_sections(counts, width, height, self.SPACING, self.CHROME_W,
                             self.CHROME_H, section, **kw)

    def test_one_section_without_chrome_is_the_plain_grid(self):
        none = SectionChrome(0, 0, 0)
        for count in range(1, 9):
            for width, height in ((400, 900), (1032, 1380), (1600, 530)):
                self.assertEqual(self.plan([count], width, height, none),
                                 plan_grid(count, width, height, self.SPACING,
                                           self.CHROME_W, self.CHROME_H))

    def test_block_widths_add_up(self):
        for columns in (1, 2, 3, 4):
            total = sum(block_width(1000, columns, 1, 12) for _ in range(columns)) \
                + 12 * (columns - 1)
            self.assertAlmostEqual(total, 1000)
            self.assertAlmostEqual(block_width(1000, columns, columns, 12), 1000)

    def test_cards_are_narrower_by_the_block(self):
        bare = section_card_width(1000, 2, 2, 12, SectionChrome(0, 0, 12))
        self.assertAlmostEqual(bare, (1000 - 12) / 2)
        self.assertAlmostEqual(section_card_width(1000, 2, 2, 12, self.SECTION),
                               (1000 - 26 - 12) / 2)

    def test_every_section_header_costs_height(self):
        one = self.plan([4], 1200, 700)
        two = self.plan([2, 2], 1200, 700)
        self.assertEqual((two.columns, two.rows), (2, 2))
        self.assertLess(two.chart_height, one.chart_height)

    def test_side_by_side_beats_stacking(self):
        # A laptop's 3 + 1 + 1 + 1 on a wide page: two bands of three, not
        # four bands.
        plan = self.plan([3, 1, 1, 1], 1100, 700)
        self.assertEqual((plan.columns, plan.rows), (3, 2))

    def test_charts_shorter_than_wide_in_every_block(self):
        for counts in ([3, 1, 1, 1], [2, 1, 1, 2], [1], [4, 2]):
            for width, height in ((480, 768), (976, 700), (1600, 530), (700, 2000)):
                plan = self.plan(counts, width, height)
                narrowest = min(section_card_width(width, plan.columns, p.span, self.SPACING,
                                                   self.SECTION)
                                for p in pack_sections(counts, plan.columns))
                self.assertLess(plan.chart_height, narrowest - self.CHROME_W,
                                (counts, width, height, plan))

    def test_nothing_to_plan(self):
        self.assertEqual(self.plan([], 800, 600), GridPlan(0, 0, 0))
        self.assertEqual(self.plan([0, 0], 800, 600), GridPlan(0, 0, 0))


if HAVE_DISPLAY:
    class KindPage(FakePage):
        """A fake device page of any kind."""

        def __init__(self, page_id, kind, title="Device"):
            super().__init__(page_id, title)
            self.kind = PageKind(kind)


@unittest.skipUnless(HAVE_DISPLAY, "no display")
class SectionWidgetTest(unittest.TestCase):
    def test_header_parts_show_only_when_set(self):
        from mamadingleberry_app.ui.widgets.section import Section
        section = Section("Storage")
        self.assertTrue(section.header.get_visible())
        self.assertFalse(section.summary_label.get_visible())
        self.assertFalse(section.description_label.get_visible())
        section.set_summary("Read 1 MB/s")
        self.assertEqual(section.summary, "Read 1 MB/s")
        section.set_summary("")
        self.assertEqual(section.summary, "")
        section.set_description("Counts your own processes only.")
        self.assertTrue(section.description_label.get_visible())
        self.assertEqual(section.get_accessible_role(), Gtk.AccessibleRole.GROUP)
        self.assertFalse(Section().header.get_visible())          # untitled: no header

    def test_list_section_takes_rows(self):
        from mamadingleberry_app.ui.widgets.info_row import InfoRow
        from mamadingleberry_app.ui.widgets.section import ListSection
        section = ListSection("Properties")
        row = InfoRow("Model", "X")
        section.add(row)
        self.assertIs(row.get_ancestor(ListSection), section)
        self.assertIs(row.get_ancestor(Adw.PreferencesGroup), section.group)
        section.remove(row)
        self.assertIsNone(row.get_ancestor(ListSection))

    def test_card_section_places_and_takes(self):
        from mamadingleberry_app.ui.widgets.section import CardSection
        a, b = CardSection("A"), CardSection("B")
        one, two = Gtk.Label(label="1"), Gtk.Label(label="2")
        a.place(one, 0)
        a.place(two, 0)
        self.assertEqual(a.cards(), [two, one])
        b.place(one, 0)                             # moves between sections
        self.assertEqual((a.cards(), b.cards()), ([two], [one]))
        b.take(one)
        self.assertEqual(b.count, 0)


@unittest.skipUnless(HAVE_DISPLAY, "no display")
class OverviewSectionsTest(unittest.TestCase):
    """The Overview's cards in sections."""

    @classmethod
    def setUpClass(cls):
        cls.app = Adw.Application(flags=Gio.ApplicationFlags.NON_UNIQUE)
        cls.app.register(None)

    def page(self):
        from proccoli.ui.pages.overview import OverviewPage
        page = OverviewPage(Settings.for_tests(), lambda _id: None)
        self.addCleanup(page.shutdown)
        return page

    def test_cards_go_in_their_kinds_sections(self):
        page = self.page()
        pages = [KindPage("cpu", PageKind.CPU), KindPage("gpu", PageKind.GPU),
                 KindPage("mem", PageKind.MEMORY), KindPage("sda", PageKind.DRIVE),
                 KindPage("bat", PageKind.BATTERY)]
        page.sync([(p, i) for i, p in enumerate(pages)])
        self.assertEqual(page.section_order(), ["System", "Graphics", "Storage"])
        self.assertEqual([c.page_id for c in page.sections["system"].cards()],
                         ["cpu", "mem", "bat"])
        self.assertEqual(page.order(), ["cpu", "mem", "bat", "gpu", "sda"])
        self.assertEqual(page.grid.sections, list(page.sections.values()))

    def test_a_section_goes_when_its_last_card_does(self):
        page = self.page()
        cpu, sda = KindPage("cpu", PageKind.CPU), KindPage("sda", PageKind.DRIVE)
        page.sync([(cpu, 0), (sda, 1)])
        storage = page.sections["storage"]
        page.sync([(cpu, 0)])
        self.assertEqual(page.section_order(), ["System"])
        self.assertIsNone(storage.get_parent())
        page.sync([(sda, 1), (cpu, 0)])                       # the user moved it up
        self.assertEqual(page.section_order(), ["Storage", "System"])

    def test_two_drives_show_their_total(self):
        class Snapshot:
            def __init__(self, read, write):
                self.read_bps, self.write_bps = read, write

        class Monitor:
            def __init__(self, latest):
                self.latest = latest
        page = self.page()
        a, b = KindPage("sda", PageKind.DRIVE), KindPage("sdb", PageKind.DRIVE)
        a.monitor, b.monitor = Monitor(Snapshot(1000, 0)), Monitor(Snapshot(500, 0))
        page.sync([(a, 0)])
        self.assertEqual(page.sections["storage"].summary, "")    # one drive: its card says it
        page.sync([(a, 0), (b, 1)])
        self.assertEqual(page.sections["storage"].summary, "Read 1.5 kB/s · Write 0 B/s")
        b.monitor.latest = Snapshot(2500, 0)
        b.set_usage(20.0)                                         # summary-changed
        self.assertEqual(page.sections["storage"].summary, "Read 3.5 kB/s · Write 0 B/s")

    def test_small_sections_sit_side_by_side(self):
        page = self.page()
        pages = [KindPage("cpu", PageKind.CPU), KindPage("mem", PageKind.MEMORY),
                 KindPage("bat", PageKind.BATTERY), KindPage("gpu", PageKind.GPU),
                 KindPage("sda", PageKind.DRIVE), KindPage("eth", PageKind.NETWORK)]
        page.sync([(p, i) for i, p in enumerate(pages)])
        win = Gtk.Window(child=page, default_width=1024, default_height=768)
        self.addCleanup(win.destroy)
        win.present()

        def bands():
            tops = {}
            for key, section in page.sections.items():
                ok, b = section.compute_bounds(page.box)
                tops.setdefault(round(b.get_y()) if ok else -1, []).append(key)
            return [tops[y] for y in sorted(tops)]
        wanted = [["system"], ["graphics", "storage", "network"]]
        pump(lambda: bands() == wanted, timeout=5.0)
        self.assertEqual(page.plan.columns, 3)
        self.assertEqual(bands(), wanted)


@unittest.skipUnless(HAVE_DISPLAY, "no display")
class DevicePagesInSectionsTest(unittest.TestCase):
    """Every device page's graphs are in sections."""

    @classmethod
    def setUpClass(cls):
        cls.app = Adw.Application(flags=Gio.ApplicationFlags.NON_UNIQUE)
        cls.app.register(None)

    def test_every_graph_has_a_section(self):
        from helpers import make_context
        from proccoli.ui.pages.device import DevicePage
        from mamadingleberry_app.ui.widgets.section import ListSection
        from proccoli.ui.window import MainWindow
        ctx = make_context(self, demo=True)
        ctx.start()
        ctx.devices.refresh(1.0)
        win = MainWindow(self.app, ctx)
        self.addCleanup(win.destroy)
        pages = [c.page for c in win.containers.values() if isinstance(c.page, DevicePage)]
        self.assertTrue(pages)
        for page in pages:
            for graph in page.graphs:
                with self.subTest(page=page.page_id):
                    self.assertIsNotNone(graph.get_ancestor(ListSection))


if __name__ == "__main__":
    unittest.main()
