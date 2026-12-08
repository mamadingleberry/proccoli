"""ui.toolbar_items: Proccoli's graph toolbar items (the library tests
how a toolbar lists, shows and hides them)."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from proccoli.core.settings import Settings  # noqa: E402
from proccoli.ui.toolbar_items import ITEMS, SETTING, applies  # noqa: E402


class ItemsTest(unittest.TestCase):
    def setUp(self):
        self.settings = Settings.for_tests()

    def test_every_item_changes_a_real_setting(self):
        for item in ITEMS.items:
            with self.subTest(item.id):
                spec = self.settings.spec.keys[item.key]
                self.assertEqual(spec.type, "s" if item.kind == "menu" else "b")

    def test_every_menu_choice_is_a_schema_nick_with_a_label(self):
        for item in (i for i in ITEMS.items if i.kind == "menu"):
            with self.subTest(item.id):
                nicks = [n for n, _ in item.choices]
                schema = set(self.settings.spec.keys[item.key].choices)
                # The time range's "custom" is *Custom…*, a section of its own.
                self.assertEqual(set(nicks) | ({"custom"} if item.custom_key else set()),
                                 schema)
                self.assertTrue(all(label for _, label in item.choices))

    def test_preferences_offers_the_same_choices(self):
        from proccoli.ui.dialogs import preferences
        self.assertIs(preferences.GRAPH_TIME_RANGES, ITEMS.by_id["time-range"].choices)
        self.assertNotIn("update-interval", ITEMS.by_id)  # Preferences only: it isn't a view

    def test_default_setting_lists_the_users_items(self):
        self.assertEqual(ITEMS.shown(self.settings.get(SETTING)),
                         ["time-range", "axes", "grids"])
        self.assertEqual(ITEMS.fixed, ["logical-cpus"])

    def test_logical_cpus_only_on_the_processor_page(self):
        self.assertTrue(applies(ITEMS.by_id["logical-cpus"], "cpu", True))
        self.assertFalse(applies(ITEMS.by_id["logical-cpus"], "memory", True))
        self.assertTrue(applies(ITEMS.by_id["grids"], "drive", True))
        self.assertFalse(any(applies(item, "processes", False) for item in ITEMS.items))


class ToolbarShownTest(unittest.TestCase):
    """Pages show their own copy of a toolbar control only without it."""

    def test_shown_unless_turned_off_or_lightweight(self):
        from proccoli.core.profile import Profile, profile_settings
        from proccoli.ui.toolbar_items import toolbar_shown
        settings = Settings.for_tests()
        self.assertTrue(toolbar_shown(settings))
        settings.set("show-toolbar", False)
        self.assertFalse(toolbar_shown(settings))
        self.assertFalse(toolbar_shown(profile_settings(Settings.for_tests(),
                                                        Profile.lightweight())))


if __name__ == "__main__":
    unittest.main()
