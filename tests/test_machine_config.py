"""The machine recorder's settings file, read without a display."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))

from helpers import FakeRoot  # noqa: E402

from proccoli.core.machine_config import CONFIG_PATH, DEFAULTS, read_machine_config  # noqa: E402


class MachineConfigTest(unittest.TestCase):
    def read(self, text):
        return read_machine_config(FakeRoot(self, {CONFIG_PATH: text}).sysroot)

    def test_no_file_gives_the_defaults(self):
        self.assertEqual(read_machine_config(FakeRoot(self, {}).sysroot), DEFAULTS)

    def test_values_from_the_file(self):
        config = self.read("[Recorder]\nupdate-interval = 5-seconds\n"
                           "history-max-size = 2048\nhistory-detail-hours = 48\n")
        self.assertEqual(config, {"update-interval": "5-seconds",
                                  "history-max-size": 2048, "history-detail-hours": 48})

    def test_a_missing_key_keeps_its_default(self):
        config = self.read("[Recorder]\nhistory-max-size = 64\n")
        self.assertEqual(config["history-max-size"], 64)
        self.assertEqual(config["update-interval"], DEFAULTS["update-interval"])

    def test_bad_values_are_logged_and_replaced(self):
        with self.assertLogs("proccoli", level="WARNING") as logs:
            config = self.read("[Recorder]\nupdate-interval = sometimes\n"
                               "history-max-size = 99999\nhistory-detail-hours = lots\n")
        self.assertEqual(config, DEFAULTS)
        self.assertEqual(len(logs.records), 3)
        self.assertIn("update-interval", logs.output[0])

    def test_a_broken_file_gives_the_defaults(self):
        with self.assertLogs("proccoli", level="WARNING"):
            self.assertEqual(self.read("update-interval = 5-seconds\n"), DEFAULTS)


if __name__ == "__main__":
    unittest.main()
