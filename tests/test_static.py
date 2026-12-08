"""Architecture and hygiene rules, checked mechanically over the source:

- OS access only through the injected System (dependency injection)
- no Gtk in the domain layers
- every settings key used exists in the schema, and every key is used
- every icon name exists
- every module is documented
"""

import ast
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
from helpers import read_file  # noqa: E402

from proccoli import GPU_ICON, MEMORY_ICON, MISSING_APP_ICON, PROCESSOR_ICON  # noqa: E402
from mamadingleberry_app.core.settings import SchemaSpec  # noqa: E402
from proccoli.core.settings import Settings, source_schema_path  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..")
SRC = os.path.join(ROOT, "src", "proccoli")
ADWAITA = "/usr/share/icons/Adwaita"


def _load_split():
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "split", os.path.join(os.path.dirname(__file__), "..", "packaging", "split.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


SPLIT = _load_split()


def modules():
    for dirpath, _dirs, files in os.walk(SRC):
        for name in files:
            if name.endswith(".py"):
                path = os.path.join(dirpath, name)
                yield os.path.relpath(path, SRC), read_file(path)


class DependencyInjectionTest(unittest.TestCase):
    # Only these modules may talk to the OS directly.
    ALLOWED = {
        "core/system.py",           # the injectable OS facade itself
        "core/runner.py",           # StreamReader: runs the child processes
        "core/settings.py",         # bootstraps before any System exists
        "core/privileged.py",       # locates the helper (os.access)
        "helper/proccoli_helper.py",  # standalone program, runs as root
    }
    FORBIDDEN = re.compile(
        r"\bos\.(kill|getpriority|setpriority|sched_getaffinity|sched_setaffinity|"
        r"geteuid|getxattr|sysconf|uname)\b|\bpwd\.|\bshutil\.(which|disk_usage)\b|\bsubprocess\.|"
        r"\bDesktopAppInfo\b|\bpciids\.load\(")

    def test_os_access_goes_through_system(self):
        offenders = []
        for rel, text in modules():
            if rel in self.ALLOWED or rel == "context.py":
                continue
            for n, line in enumerate(text.splitlines(), 1):
                code = line.split("#", 1)[0]
                if self.FORBIDDEN.search(code) and not code.strip().startswith(('"', "'")):
                    offenders.append(f"{rel}:{n}: {line.strip()}")
        self.assertEqual(offenders, [])


class LayeringTest(unittest.TestCase):
    DOMAIN = ("core/", "devices/", "gpu/", "processes/", "context.py")
    # Views shipped with the vendor backends (imported lazily by create_views).
    UI_IN_DOMAIN = SPLIT.GUI_IN_DOMAIN       # packaging/split.py: one list

    def test_domain_modules_import_no_gtk_at_module_level(self):
        offenders = []
        for rel, text in modules():
            if not rel.startswith(self.DOMAIN) or rel in self.UI_IN_DOMAIN:
                continue
            for node in ast.parse(text).body:
                if isinstance(node, ast.ImportFrom) and node.module == "gi.repository":
                    names = {a.name for a in node.names}
                    if names & {"Gtk", "Adw", "Gdk"}:
                        offenders.append(rel)
                if isinstance(node, ast.ImportFrom) and (node.module or "").startswith(
                        ("ui", ".ui", "..ui", "...ui")) and node.level:
                    offenders.append(rel)
        self.assertEqual(offenders, [])

    def test_graphs_are_drawn_only_by_the_shared_chart_code(self):
        """One chart family: no module outside ui/ draws its own
        graph (a Gtk.DrawingArea subclass or a draw function)."""
        offenders = []
        for rel, text in modules():
            if rel.startswith("ui/"):
                continue
            for n, line in enumerate(text.splitlines(), 1):
                code = line.split("#", 1)[0]
                if "DrawingArea" in code or "set_draw_func" in code:
                    offenders.append(f"{rel}:{n}: {line.strip()}")
        self.assertEqual(offenders, [])

    def test_graph_preferences_come_through_chart_settings(self):
        """One chart family: only the library's ui.chart_settings applies the
        graph preferences to graphs (Preferences and the graph toolbar's
        items set them; domain code may read the time range to size
        histories)."""
        keys = re.compile(r"[\"'](show-graph-axes|show-graph-grids|graph-time-range)[\"']")
        # (preferences_layout only says which page each setting is on.)
        allowed = {"ui/dialogs/preferences.py",
                   "ui/preferences_layout.py", "ui/toolbar_items.py"}
        offenders = []
        for rel, text in modules():
            is_view = rel.startswith("ui/") or (rel.startswith("gpu/")
                                                and rel.endswith("views.py"))
            if not is_view or rel in allowed:
                continue
            for n, line in enumerate(text.splitlines(), 1):
                if keys.search(line.split("#", 1)[0]):
                    offenders.append(f"{rel}:{n}: {line.strip()}")
        self.assertEqual(offenders, [])

    def test_vendor_views_build_only_chart_cards(self):
        """GPU detail tabs build charts from ChartCard and ChartGrid only,
        so every tab looks and behaves the same."""
        widgets = re.compile(r"\b(Graph|GraphBox|GraphPane|LegendChart|DoubleGraphBox)\(")
        offenders = []
        for rel, text in modules():
            if not rel.startswith("gpu/"):
                continue
            for n, line in enumerate(text.splitlines(), 1):
                if widgets.search(line.split("#", 1)[0]):
                    offenders.append(f"{rel}:{n}: {line.strip()}")
        self.assertEqual(offenders, [])

    def test_every_module_has_a_docstring(self):
        missing = [rel for rel, text in modules()
                   if rel != "__main__.py" and ast.get_docstring(ast.parse(text)) is None]
        self.assertEqual(missing, [])


class SettingsKeysTest(unittest.TestCase):
    CALL = re.compile(r"""\b(?:settings|self\.settings|_settings)\.(?:get|set|reset|bind|"""
                      r"""connect_changed)\(\s*["']([a-z0-9-]+)["']""")

    def setUp(self):
        self.keys = set(SchemaSpec.parse(source_schema_path()).keys)

    def literal_keys(self):
        found = set()
        for _rel, text in modules():
            found |= set(self.CALL.findall(text))
        return found

    def generated_keys(self):
        from proccoli.ui.dialogs.preferences import APP_COLUMNS, PROCESS_COLUMNS
        keys = {f"apps-show-{k}" for k, _ in APP_COLUMNS}
        keys |= {f"processes-show-{k}" for k, _ in PROCESS_COLUMNS}
        from proccoli.ui.pages import apps, processes
        settings = Settings.for_tests()
        keys |= {c.setting for c in apps._cols(settings) + processes._cols(settings)
                 if c.setting}
        keys |= {f"{p}-sort-by" for p in ("apps", "processes")}
        keys |= {f"{p}-sort-by-ascending" for p in ("apps", "processes")}
        from proccoli.ui.sidebar_style import STYLE_SETTING
        from proccoli.ui.sidebar_visibility import SETTING
        from proccoli.ui.toolbar_items import SETTING as TOOLBAR_SETTING, SHOW_SETTING
        from mamadingleberry_app.core.ticker import CUSTOM_KEY
        from proccoli.ui.sidebar_groups import GROUPED_SETTING, SINGLE_SETTING
        from proccoli.core.logs import SETTINGS_KEYS as LOG_SETTINGS
        from proccoli.ui.style import THEME_SETTINGS
        from mamadingleberry_app.ui.chart_settings import GRAPH_KEYS, UNIT_KEYS
        keys |= {SETTING, STYLE_SETTING, TOOLBAR_SETTING, SHOW_SETTING, CUSTOM_KEY,
                 GROUPED_SETTING, SINGLE_SETTING, *LOG_SETTINGS,
                 *THEME_SETTINGS.values(), *GRAPH_KEYS, *UNIT_KEYS}
        return keys

    def test_used_keys_exist(self):
        self.assertEqual((self.literal_keys() | self.generated_keys()) - self.keys, set())

    def test_every_key_is_used(self):
        unused = self.keys - self.literal_keys() - self.generated_keys()
        self.assertEqual(unused, set())

    def test_preferences_and_tables_agree_on_columns(self):
        from proccoli.ui.dialogs.preferences import APP_COLUMNS, PROCESS_COLUMNS
        from proccoli.ui.pages import apps, processes
        settings = Settings.for_tests()
        self.assertEqual({c.setting for c in apps._cols(settings) if c.setting},
                         {f"apps-show-{k}" for k, _ in APP_COLUMNS})
        self.assertEqual({c.setting for c in processes._cols(settings) if c.setting},
                         {f"processes-show-{k}" for k, _ in PROCESS_COLUMNS})


@unittest.skipUnless(os.path.isdir(ADWAITA), "Adwaita icon theme not installed")
class IconsTest(unittest.TestCase):
    ICON = re.compile(r"""["']([a-z0-9-]+-symbolic)["']""")

    def available(self):
        names = set()
        for base in (ADWAITA, os.path.join(ROOT, "data", "icons")):
            for _d, _s, files in os.walk(base):
                names |= {f.rsplit(".", 1)[0] for f in files}
        return names

    def test_every_icon_name_exists(self):
        used = set()
        for _rel, text in modules():
            used |= set(self.ICON.findall(text))
        used |= {PROCESSOR_ICON, MEMORY_ICON, GPU_ICON, MISSING_APP_ICON}
        self.assertEqual(used - self.available(), set())

    def test_our_symbolic_icons_are_solid(self):
        """Filled shapes in the recolorable symbolic gray: no outlines."""
        import xml.etree.ElementTree as ET
        folder = os.path.join(ROOT, "data", "icons", "hicolor", "symbolic", "apps")
        names = os.listdir(folder)
        self.assertIn(MISSING_APP_ICON + ".svg", names)
        for name in names:
            root = ET.parse(os.path.join(folder, name)).getroot()
            for el in root.iter():
                self.assertNotIn("stroke", el.attrib, name)
                if el.tag.endswith("path"):
                    self.assertEqual(el.get("fill"), "#222", name)



class TestSuiteTest(unittest.TestCase):
    def test_no_test_class_name_is_defined_twice_in_a_file(self):
        # A second class with the same name silently replaces the first, and
        # its tests never run (this hid six context-menu tests once).
        here = os.path.dirname(os.path.abspath(__file__))
        for name in sorted(os.listdir(here)):
            if not (name.startswith("test_") and name.endswith(".py")):
                continue
            tree = ast.parse(read_file(os.path.join(here, name)))
            seen = set()
            # Module level, including inside top-level ``if HAVE_DISPLAY:``
            # blocks; classes local to a test method may repeat.
            top = list(tree.body)
            top += [n for block in tree.body if isinstance(block, ast.If)
                    for n in block.body + block.orelse]
            for node in top:
                if isinstance(node, ast.ClassDef):
                    self.assertNotIn(node.name, seen, f"{name}: class {node.name} twice")
                    seen.add(node.name)



class PlatformFloorTest(unittest.TestCase):
    """Ubuntu 24.04 ships libadwaita 1.5: newer classes are used only behind
    a ``hasattr`` check (or through the library's ``ui.compat``). An unguarded
    ``Adw.Spinner()`` once crashed every GPU page there."""

    # Class -> the libadwaita version that added it (all newer than 1.5).
    NEWER = {
        "Spinner": "1.6", "SpinnerPaintable": "1.6", "ButtonRow": "1.6",
        "BottomSheet": "1.6", "MultiLayoutView": "1.6", "Layout": "1.6",
        "LayoutSlot": "1.6", "AccentColor": "1.6",
        "ToggleGroup": "1.7", "Toggle": "1.7", "WrapBox": "1.7", "WrapLayout": "1.7",
        "InlineViewSwitcher": "1.7",
        "ShortcutsDialog": "1.8", "ShortcutsSection": "1.8", "ShortcutsItem": "1.8",
        "ShortcutLabel": "1.8",
        "Sidebar": "1.9", "SidebarItem": "1.9", "SidebarSection": "1.9",
        "ViewSwitcherSidebar": "1.9",
    }

    def test_newer_libadwaita_classes_are_guarded(self):
        self.assertEqual(self.offenders(modules()), [])

    def offenders(self, files):
        offenders = []
        for rel, text in files:
            guarded = {self.NEWER[name] for name in
                       re.findall(r'hasattr\(\s*adw\s*,\s*"(\w+)"\s*\)', text, re.I)
                       if name in self.NEWER}
            for n, line in enumerate(text.splitlines(), 1):
                for name in re.findall(r"\bAdw\.(\w+)", line.split("#", 1)[0]):
                    # A guard for any class of the same release covers its siblings
                    # (ShortcutsSection behind hasattr(Adw, "ShortcutsDialog")).
                    if name in self.NEWER and self.NEWER[name] not in guarded:
                        offenders.append(f"{rel}:{n}: Adw.{name} needs libadwaita "
                                         f"{self.NEWER[name]}")
        return offenders

    def test_the_check_catches_an_unguarded_spinner(self):
        self.assertEqual(self.offenders([("x.py", "w = Adw.Spinner()\n")]),
                         ["x.py:1: Adw.Spinner needs libadwaita 1.6"])
        self.assertEqual(self.offenders([("x.py", 'if hasattr(Adw, "ShortcutsDialog"):\n'
                                                  '    Adw.ShortcutsItem()\n')]), [])


class UserTextTest(unittest.TestCase):
    """What users see never points at the project's planning documents."""

    FORBIDDEN = ("Milestone", "PLAN.md", "DESIGN.md")

    def test_no_planning_references_in_user_visible_strings(self):
        for rel, text in modules():
            tree = ast.parse(text)
            docstrings = set()
            for node in ast.walk(tree):
                if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef,
                                     ast.AsyncFunctionDef)) and node.body:
                    first = node.body[0]
                    if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant):
                        docstrings.add(id(first.value))
            for node in ast.walk(tree):
                if isinstance(node, ast.Constant) and isinstance(node.value, str) \
                        and id(node) not in docstrings:
                    for word in self.FORBIDDEN:
                        self.assertNotIn(word, node.value, f"{rel}: {node.value!r}")


    # British spellings, and the American word each one should be.
    BRITISH = {"colour": "color", "behaviour": "behavior", "favourite": "favorite",
               "start-up": "startup", "licence": "license", "grey": "gray"}

    def test_american_spelling(self):
        for rel, text in modules():
            for word, american in self.BRITISH.items():
                for m in re.finditer(rf"\b{re.escape(word)}", text, re.IGNORECASE):
                    line = text.count("\n", 0, m.start()) + 1
                    self.fail(f"{rel}:{line}: {m.group(0)!r}: spell it {american!r}")

    def test_empty_states_are_title_case(self):
        # A short "No ..." label or row title is a heading: GNOME's HIG
        # gives headings title case ("No Data", "No GPUs Found").
        small = {"a", "an", "and", "as", "at", "by", "for", "in", "of", "on", "or", "the", "to"}
        for rel, text in modules():
            for node in ast.walk(ast.parse(text)):
                if not isinstance(node, ast.keyword) or node.arg not in ("label", "title"):
                    continue
                value = node.value
                if not (isinstance(value, ast.Constant) and isinstance(value.value, str)):
                    continue
                words = value.value.split()
                if words[:1] != ["No"] or len(words) > 4 or value.value.endswith("."):
                    continue
                for w in words[1:]:
                    self.assertTrue(w in small or w[:1].isupper() or not w[:1].isalpha(),
                                    f"{rel}: {value.value!r}")

class InstallSplitTest(unittest.TestCase):
    """proccoli installs without the GUI, so nothing on
    its side imports the GUI side, Gtk, Gdk or Adw, at any level. The one
    way across is a GPU backend's ``create_views``, which only the window
    calls."""

    GTK = {"Gtk", "Gdk", "Adw", "GdkPixbuf", "Graphene", "Gsk", "Pango"}

    @staticmethod
    def targets(rel, node):
        """Source paths an import may load, relative to src/proccoli."""
        if isinstance(node, ast.Import):
            mods = [a.name for a in node.names]
        else:
            if node.level:
                base = rel.split("/")[:-1]
                base = base[:len(base) - (node.level - 1)] if node.level > 1 else base
                prefix = "/".join(base + ([node.module.replace(".", "/")] if node.module else []))
            else:
                if not (node.module or "").startswith("proccoli"):
                    return []
                prefix = node.module[len("proccoli"):].lstrip(".").replace(".", "/")
            mods = [prefix] + [f"{prefix}/{a.name}".strip("/") for a in node.names]
            return [m + suffix for m in mods for suffix in (".py", "/__init__.py")]
        return [m[len("proccoli."):].replace(".", "/") + ".py" for m in mods
                if m.startswith("proccoli.")]

    @staticmethod
    def imports_library_ui(node):
        """Whether an import loads the shared library's GTK half."""
        ui = "mamadingleberry_app.ui"
        if isinstance(node, ast.Import):
            return any(a.name == ui or a.name.startswith(ui + ".") for a in node.names)
        module = node.module or ""
        if node.level:
            return False
        if module == "mamadingleberry_app":
            return any(a.name == "ui" for a in node.names)
        return module == ui or module.startswith(ui + ".")

    def test_the_library_ui_check_sees_every_form(self):
        found = [self.imports_library_ui(ast.parse(code).body[0]) for code in (
            "import mamadingleberry_app.ui.style", "from mamadingleberry_app.ui import style",
            "from mamadingleberry_app import ui", "from mamadingleberry_app.ui.widgets import graph",
            "from mamadingleberry_app.core import units", "import mamadingleberry_app.core",
            "from mamadingleberry_app import core")]
        self.assertEqual(found, [True, True, True, True, False, False, False])

    def test_the_library_never_imports_the_gui(self):
        offenders = []
        for rel, text in modules():
            if SPLIT.part(rel) != "metrics":
                continue
            tree = ast.parse(text)
            allowed = {id(n) for f in ast.walk(tree)
                       if isinstance(f, ast.FunctionDef) and f.name == "create_views"
                       for n in ast.walk(f)}
            for node in ast.walk(tree):
                if not isinstance(node, (ast.Import, ast.ImportFrom)) or id(node) in allowed:
                    continue
                if isinstance(node, ast.ImportFrom) and node.module == "gi.repository" \
                        and {a.name for a in node.names} & self.GTK:
                    offenders.append(f"{rel}:{node.lineno} Gtk")
                if self.imports_library_ui(node):
                    offenders.append(f"{rel}:{node.lineno} mamadingleberry_app.ui")
                for target in self.targets(rel, node):
                    if os.path.exists(os.path.join(SRC, target)) and SPLIT.part(target) == "gui":
                        offenders.append(f"{rel}:{node.lineno} {target}")
        self.assertEqual(offenders, [])

    def test_every_source_file_is_in_one_install(self):
        everything = SPLIT.sources()
        metrics, gui = set(SPLIT.files("metrics")), set(SPLIT.files("gui"))
        self.assertEqual(metrics | gui, set(everything))
        self.assertEqual(metrics & gui, set())
        self.assertIn("metrics.py", metrics)
        self.assertIn("__init__.py", metrics)
        self.assertIn("app.py", gui)
        self.assertTrue(SPLIT.GUI_IN_DOMAIN <= gui)



class OneRecorderProtocolTest(unittest.TestCase):
    """The recorder and its readers speak only the documented protocol
    (``Describe``, ``Listen``, ``Message``): the calls and signals of the
    form before it stay gone. Page and group titles in ``ui/`` may use
    the same words."""

    OLD = {"Devices", "Subscribe", "Readings", "DeviceAdded", "DeviceRemoved"}

    def old_names(self, text: str) -> set:
        found = {n.value for n in ast.walk(ast.parse(text))
                 if isinstance(n, ast.Constant) and n.value in self.OLD}
        found |= {m for m in re.findall(r'name="(\w+)"', text) if m in self.OLD}
        return found

    def test_no_old_calls_or_signals(self):
        offenders = {rel: sorted(found) for rel, text in modules()
                     if not rel.startswith("ui/") and (found := self.old_names(text))}
        self.assertEqual(offenders, {})

    def test_the_check_catches_each_form(self):
        self.assertEqual(self.old_names('call("Subscribe")'), {"Subscribe"})
        self.assertEqual(self.old_names('X = \'<signal name="Readings"/>\''), {"Readings"})
        self.assertEqual(self.old_names('listen("Message")'), set())


class NoPlanningReferencesTest(unittest.TestCase):
    """Code, comments, docstrings and tests carry no planning metadata
    (milestone, idea, bug or step numbers, DESIGN.md / PLAN.md sections):
    that history lives in docs/PLAN.md and docs/DESIGN.md (CLAUDE.md)."""

    PATTERN = re.compile(r"\bM\d{1,3}(\.\d+)?\b|\bMilestones? \d+|\bIdeas? \d+[a-z]?\b"
                         r"|\bFeatures? \d+[a-z]?\b|\bReleases? v?\d+"
                         r"|\bBugs? \d+\b|DESIGN\.md|PLAN\.md|§ ?\d+")
    # The same words split over a line break ("(Idea\n    5)").
    WRAPPED = re.compile(r"\b(Milestones?|Ideas?|Features?|Bugs?)[ \t]*\n[\s#*\"']*\d+\b")
    # SVG path data ("M-2 -2 C…") isn't a milestone.
    EXEMPT = {("packaging/make-logo.py", "<path d=")}
    SUFFIXES = (".py", ".sh", ".service", ".in", ".xml", ".preset", ".desktop")

    def test_none_in_code(self):
        offenders = []
        for top in ("src", "tests", "packaging", "data"):
            for dirpath, _dirs, files in os.walk(os.path.join(ROOT, top)):
                if "fixtures" in dirpath or "__pycache__" in dirpath:
                    continue
                for name in files:
                    path = os.path.join(dirpath, name)
                    rel = os.path.relpath(path, ROOT)
                    if not name.endswith(self.SUFFIXES):
                        continue
                    text = read_file(path)
                    for match in self.WRAPPED.finditer(text):
                        n = text.count("\n", 0, match.start()) + 1
                        offenders.append(f"{rel}:{n}: {match.group()!r}")
                    if rel == "tests/test_static.py":
                        continue   # the patterns themselves name the words
                    for n, line in enumerate(text.splitlines(), 1):
                        if self.PATTERN.search(line) and not any(
                                rel == f and mark in line for f, mark in self.EXEMPT):
                            offenders.append(f"{rel}:{n}: {line.strip()[:90]}")
        self.assertEqual(offenders, [])

    def test_the_patterns_catch_each_form(self):
        for text in ("(Feature 26)", "Release v0.5", "Idea 19c", "Bug 8", "(M52)"):
            self.assertRegex(text, self.PATTERN)
        for text in ("(Idea\n        5)", "(Milestone\n51)", "Features\n# 3"):
            self.assertRegex(text, self.WRAPPED)
        for text in ("a feature flag", "release notes", "IdeaPad 5", "Bugs fixed:\n\n- the"):
            self.assertNotRegex(text, self.PATTERN)
            self.assertNotRegex(text, self.WRAPPED)


if __name__ == "__main__":
    unittest.main()


class MarkupTest(unittest.TestCase):
    """Widgets that read their text as Pango markup get dynamic text only
    through ``ui.markup.plain()`` (or, for rows, with markup off): text
    someone else chose (a process name, a device's model) must never turn
    into formatting or a link."""

    WIDGETS = {"ActionRow", "SwitchRow", "ExpanderRow", "ComboRow", "SpinRow", "EntryRow",
               "PreferencesGroup", "StatusPage"}
    ROWS = {"ActionRow", "SwitchRow", "ExpanderRow", "ComboRow", "SpinRow", "EntryRow"}
    TEXT = {"title", "subtitle", "description"}

    @staticmethod
    def literal(node) -> bool:
        if isinstance(node, ast.Constant):
            return True
        if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "plain":
            return True
        if isinstance(node, ast.BinOp):
            return MarkupTest.literal(node.left) and MarkupTest.literal(node.right)
        return False

    def test_dynamic_text_is_plain(self):
        from pathlib import Path
        problems = []
        src = Path(SRC)
        for path in sorted((src / "ui").rglob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                        and node.func.attr in self.WIDGETS):
                    continue
                kw = {k.arg: k.value for k in node.keywords if k.arg}
                no_markup = (node.func.attr in self.ROWS and "use_markup" in kw
                             and isinstance(kw["use_markup"], ast.Constant)
                             and kw["use_markup"].value is False)
                for name in self.TEXT & set(kw):
                    if not (no_markup or self.literal(kw[name])):
                        problems.append(f"{path.relative_to(src)}:{node.lineno} {name}=")
        self.assertEqual(problems, [])
