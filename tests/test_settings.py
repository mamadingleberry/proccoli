import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from mamadingleberry_app.core.settings import SchemaSpec  # noqa: E402
from mamadingleberry_app.core.settings import Settings as LibrarySettings  # noqa: E402
from proccoli import APP_ID  # noqa: E402
from proccoli.core.settings import (  # noqa: E402
    Settings, compile_source_schema, installed_schema_path, source_schema_path)

HAVE_COMPILER = shutil.which("glib-compile-schemas") is not None


class SchemaFileTest(unittest.TestCase):
    def test_schema_matches_app_id(self):
        path = source_schema_path()
        self.assertIsNotNone(path)
        self.assertEqual(path.name, f"{APP_ID}.gschema.xml")
        schema = ET.parse(path).getroot().find("schema")
        self.assertEqual(schema.get("id"), APP_ID)
        self.assertEqual(schema.get("path"), "/" + APP_ID.replace(".", "/") + "/")

    @unittest.skipUnless(HAVE_COMPILER, "glib-compile-schemas not installed")
    def test_schema_compiles_strictly(self):
        r = subprocess.run(["glib-compile-schemas", "--strict", "--dry-run",
                            str(source_schema_path().parent)],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_defaults_are_valid(self):
        spec = SchemaSpec.parse(source_schema_path())
        self.assertIn("update-interval", spec.keys)
        for key in spec.keys.values():
            self.assertEqual(key.check(key.default), key.default, key.name)

    def test_keys_used_by_the_design_exist(self):
        spec = SchemaSpec.parse(source_schema_path())
        for k in ("window-width", "window-height", "is-maximized",
                  "base", "temperature-unit", "graph-time-range", "gpu-details-disabled", "gpu-view"):
            self.assertIn(k, spec.keys)
        self.assertNotIn("last-viewed-page", spec.keys)   # always the Overview


class ProccoliSchemaTest(unittest.TestCase):
    """Proccoli's ``Settings`` is the library's on Proccoli's schema; the
    stores themselves are the library's, and tested there."""

    def test_in_memory_settings_have_the_schema_and_overrides(self):
        s = Settings.for_tests({"update-interval": "5-seconds"})
        self.assertIsInstance(s, LibrarySettings)
        self.assertEqual(s.spec.id, APP_ID)
        self.assertFalse(s.persistent)
        self.assertEqual(s.get("update-interval"), "5-seconds")
        self.assertEqual(s.get("graph-time-range"), s.default("graph-time-range"))

    def test_the_installed_schema_is_found_where_gsettings_looks(self):
        with tempfile.TemporaryDirectory() as tmp:
            schemas = Path(tmp, "share", "glib-2.0", "schemas")
            schemas.mkdir(parents=True)
            self.assertIsNone(installed_schema_path({"XDG_DATA_DIRS": str(Path(tmp, "share"))}))
            shutil.copy(source_schema_path(), schemas)
            found = installed_schema_path({"XDG_DATA_DIRS": f"/nonexistent:{tmp}/share"})
            self.assertEqual(found, schemas / f"{APP_ID}.gschema.xml")
            self.assertEqual(installed_schema_path({"GSETTINGS_SCHEMA_DIR": str(schemas),
                                                    "XDG_DATA_DIRS": "/nonexistent"}), found)

    def test_without_a_checkout_in_memory_settings_read_the_installed_schema(self):
        with tempfile.TemporaryDirectory() as tmp:
            installed = Path(tmp, f"{APP_ID}.gschema.xml")
            shutil.copy(source_schema_path(), installed)
            with mock.patch("proccoli.core.settings.source_schema_path", return_value=None), \
                    mock.patch("proccoli.core.settings.installed_schema_path",
                               return_value=installed):
                self.assertEqual(Settings.in_memory().spec.id, APP_ID)
            with mock.patch("proccoli.core.settings.source_schema_path", return_value=None), \
                    mock.patch("proccoli.core.settings.installed_schema_path", return_value=None):
                with self.assertRaises(RuntimeError):
                    Settings.in_memory()


class MigrateTest(unittest.TestCase):
    """an old Refresh Speed carries over to Update Interval, once."""

    def test_each_old_speed(self):
        from proccoli.core.settings import migrate
        cases = [("very-slow", "5-seconds"), ("slow", "2-seconds"),
                 ("fast", "1-second"), ("very-fast", "1-second")]
        for old, new in cases:
            s = Settings.for_tests({"refresh-speed": old, "update-interval": "10-seconds"})
            self.assertEqual(len(migrate(s)), 1, old)
            self.assertEqual(s.get("update-interval"), new, old)
            self.assertEqual(s.get("refresh-speed"), "normal")          # reset: only once
            s.set("update-interval", "3-seconds")
            self.assertEqual(migrate(s), [])
            self.assertEqual(s.get("update-interval"), "3-seconds")

    def test_fresh_install_and_the_intel_interval(self):
        from proccoli.core.settings import migrate
        s = Settings.for_tests()
        self.assertEqual(migrate(s), [])
        self.assertEqual(s.get("update-interval"), "1-second")
        s = Settings.for_tests({"intel-gpu-top-interval": "very-fast"})
        self.assertEqual(migrate(s), ["intel-gpu-top-interval very-fast -> 1-second"])
        self.assertEqual(s.get("intel-gpu-top-interval"), "1-second")
        s.set("intel-gpu-top-interval", "")
        self.assertEqual(migrate(s), [])


@unittest.skipUnless(HAVE_COMPILER, "glib-compile-schemas not installed")
class GioSettingsTest(unittest.TestCase):
    def test_a_gio_store_on_the_compiled_source_schema(self):
        s = Settings.in_memory_gio(compile_source_schema())
        self.assertTrue(s.persistent)
        s.set("update-interval", "2-seconds")
        self.assertEqual(s.get("update-interval"), "2-seconds")

    def test_installed_schema_description_matches_xml(self):
        from gi.repository import Gio
        source = Gio.SettingsSchemaSource.new_from_directory(
            str(compile_source_schema()), None, False)
        from_gio = SchemaSpec.from_gio(source.lookup(APP_ID, False))
        from_xml = SchemaSpec.parse(source_schema_path())
        self.assertEqual(set(from_gio.keys), set(from_xml.keys))
        for name, key in from_xml.keys.items():
            other = from_gio.keys[name]
            self.assertEqual((other.type, other.default, other.choices, other.range),
                             (key.type, key.default, key.choices, key.range), name)


if __name__ == "__main__":
    unittest.main()
