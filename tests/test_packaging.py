"""Packaging: data files validate, the polkit policy covers the helper, and
install.sh / build-deb.sh produce a complete, removable installation."""

import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(__file__))
from helpers import app_library_path, read_file  # noqa: E402

from proccoli import (APP_ID, GPU_ICON, MEMORY_ICON, MISSING_APP_ICON, OVERVIEW_ICON,  # noqa: E402
                     PROCESSOR_ICON, __version__)
from proccoli.core.privileged import INSTALLED_HELPERS  # noqa: E402
from proccoli.metrics import EXIT_SUPERSEDED  # noqa: E402
from proccoli.helper.proccoli_helper import COMMANDS  # noqa: E402

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), ".."))
DATA = os.path.join(ROOT, "data")


def data(name):
    return os.path.join(DATA, name)


class DataFilesTest(unittest.TestCase):
    @unittest.skipUnless(shutil.which("desktop-file-validate"), "no desktop-file-validate")
    def test_desktop_file_validates(self):
        r = subprocess.run(["desktop-file-validate", data(f"{APP_ID}.desktop")],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    @unittest.skipUnless(shutil.which("appstreamcli"), "no appstreamcli")
    def test_metainfo_validates(self):
        r = subprocess.run(["appstreamcli", "validate", "--no-net",
                            data(f"{APP_ID}.metainfo.xml")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_desktop_file_identity(self):
        entries = dict(line.split("=", 1)
                       for line in read_file(data(f"{APP_ID}.desktop")).splitlines()
                       if "=" in line)
        self.assertEqual(entries["Icon"].strip(), APP_ID)
        self.assertEqual(entries["StartupWMClass"].strip(), APP_ID)
        self.assertEqual(entries["Exec"].strip(), "proccoli-gui")

    def test_metainfo_identity(self):
        root = ET.parse(data(f"{APP_ID}.metainfo.xml")).getroot()
        self.assertEqual(root.findtext("id"), APP_ID)
        self.assertEqual(root.findtext("launchable"), f"{APP_ID}.desktop")
        self.assertEqual(root.findtext("project_license"), "0BSD")
        self.assertEqual(root.find("releases/release").get("version"), __version__)


class PolicyTest(unittest.TestCase):
    def setUp(self):
        self.actions = {a.get("id"): a for a in
                        ET.parse(data(f"{APP_ID}.policy")).getroot().findall("action")}

    def annotations(self, action):
        return {a.get("key").rsplit(".", 1)[1]: a.text for a in action.findall("annotate")}

    def test_every_helper_subcommand_has_an_action(self):
        for sub in COMMANDS:
            action = self.actions[f"{APP_ID}.{sub}"]
            ann = self.annotations(action)
            self.assertEqual(ann["argv1"], sub)
            self.assertEqual(ann["path"], "@LIBEXECDIR@/proccoli-helper")
            # Acting on processes asks every time: a kept password would let
            # other programs in the session act on any process too.
            # So does reading every process's I/O (a kept one could be reused).
            asks = "auth_admin" if sub in ("signal", "renice", "affinity", "processes") \
                else "auth_admin_keep"
            self.assertEqual(action.findtext("defaults/allow_active"), asks, sub)

    def test_only_the_helper_runs_as_root(self):
        # A Proccoli action for any other program would put Proccoli's name
        # on a prompt that runs it with whatever arguments the caller
        # chooses (intel_gpu_top -o writes files as root).
        for action_id, action in self.actions.items():
            ann = self.annotations(action)
            self.assertEqual(ann["path"], "@LIBEXECDIR@/proccoli-helper", action_id)
            self.assertIn(ann.get("argv1"), COMMANDS, action_id)

    def test_every_action_has_a_message(self):
        for action in self.actions.values():
            self.assertTrue(action.findtext("message"))
            self.assertTrue(action.findtext("description"))


class InstallTest(unittest.TestCase):
    def install(self, prefix="/usr", uninstall=False, parts=(), ok=True):
        env = dict(os.environ, DESTDIR=self.dest, PREFIX=prefix)
        args = [os.path.join(ROOT, "packaging", "install.sh")] + [f"--{p}" for p in parts]
        if uninstall:
            args.append("--uninstall")
        r = subprocess.run(args, env=env, capture_output=True, text=True)
        if ok:
            self.assertEqual(r.returncode, 0, r.stderr)
        else:
            self.assertNotEqual(r.returncode, 0)
        return r

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dest = tmp.name

    def files(self):
        out = set()
        for dirpath, _d, files in os.walk(self.dest):
            out |= {os.path.relpath(os.path.join(dirpath, f), self.dest) for f in files}
        return out

    def test_install_contents(self):
        self.install()
        files = self.files()
        for expected in (
                "usr/bin/proccoli-gui", "usr/libexec/proccoli/proccoli-helper",
                f"usr/share/applications/{APP_ID}.desktop",
                f"usr/share/metainfo/{APP_ID}.metainfo.xml",
                f"usr/share/glib-2.0/schemas/{APP_ID}.gschema.xml",
                f"usr/share/polkit-1/actions/{APP_ID}.policy",
                f"usr/share/icons/hicolor/scalable/apps/{APP_ID}.svg",
                f"usr/share/icons/hicolor/512x512/apps/{APP_ID}.png",
                f"usr/share/icons/hicolor/symbolic/apps/{PROCESSOR_ICON}.svg",
                f"usr/share/icons/hicolor/symbolic/apps/{GPU_ICON}.svg",
                f"usr/share/icons/hicolor/symbolic/apps/{MISSING_APP_ICON}.svg",
                f"usr/share/icons/hicolor/symbolic/apps/{MEMORY_ICON}.svg",
                f"usr/share/icons/hicolor/symbolic/apps/{OVERVIEW_ICON}.svg",
                "usr/share/proccoli/proccoli/app.py",
                "usr/share/proccoli/proccoli/gpu/intel_gpu_top/views.py",
                "usr/share/proccoli/guide/USER-GUIDE.md",
                "usr/share/proccoli/guide/user-guide/getting-started.md"):
            self.assertIn(expected, files)
        self.assertFalse([f for f in files if "__pycache__" in f])
        self.assertTrue(os.access(os.path.join(self.dest, "usr/libexec/proccoli/proccoli-helper"),
                                  os.X_OK))
        launcher = read_file(os.path.join(self.dest, "usr/bin/proccoli-gui"))
        self.assertIn('sys.path.insert(0, "/usr/share/proccoli")', launcher)

    def test_the_background_collector_and_its_unit(self):
        for prefix in ("/usr", "/usr/local"):
            with self.subTest(prefix):
                self.install(prefix)
                base = os.path.join(self.dest, prefix.lstrip("/"))
                unit = read_file(os.path.join(base, "lib/systemd/user/proccoli.service"))
                self.assertIn(f"ExecStart={prefix}/bin/proccoli", unit)
                self.assertNotIn("@BINDIR@", unit)
                self.assertIn("WantedBy=default.target", unit)
                # Restarted after any exit but the one that means another
                # recorder already serves.
                self.assertIn("Restart=always", unit)
                self.assertIn(f"RestartPreventExitStatus={EXIT_SUPERSEDED}", unit)
                self.assertIn(f"SuccessExitStatus={EXIT_SUPERSEDED}", unit)
                # Grouped with the window by the desktop's app slice.
                self.assertIn(f"Slice=app-{APP_ID}.slice", unit)
                self.assertNotIn("@APP_ID@", unit)
                # Always on, started on demand.
                dbus = read_file(os.path.join(base, f"share/dbus-1/services/{APP_ID}.Metrics.service"))
                self.assertIn(f"Name={APP_ID}.Metrics", dbus)
                self.assertIn(f"Exec={prefix}/bin/proccoli", dbus)
                self.assertIn("SystemdService=proccoli.service", dbus)
                preset = read_file(os.path.join(base, "lib/systemd/user-preset/90-proccoli.preset"))
                self.assertIn("enable proccoli.service", preset)
                launcher = os.path.join(base, "bin/proccoli")
                self.assertTrue(os.access(launcher, os.X_OK))
                self.assertIn("from proccoli.metrics import main", read_file(launcher))
                compile(read_file(launcher), "proccoli", "exec")

    @unittest.skipUnless(shutil.which("systemd-analyze"), "no systemd-analyze")
    def test_the_unit_verifies(self):
        self.install()
        unit = os.path.join(self.dest, "usr/lib/systemd/user/proccoli.service")
        r = subprocess.run(["systemd-analyze", "--user", "verify", unit],
                           capture_output=True, text=True)
        # The ExecStart path is /usr/bin (not this staging dir): only that may be reported.
        # Without a user session (some test runners) it can't find the
        # runtime directory: that's the environment, not the unit.
        # Warnings about other units on this machine aren't this unit's.
        problems = [l for l in (r.stdout + r.stderr).splitlines()
                    if l.strip() and "proccoli" not in l.split(":")[-1]
                    and not (re.match(r"/\S+\.(service|socket|target|timer):\d+:", l)
                             and "/proccoli.service:" not in l)
                    and "Command /usr/bin/proccoli" not in l
                    and "RuntimeDirectory" not in l and "runtime directory" not in l]
        self.assertEqual(problems, [], r.stderr)

    def test_policy_points_at_the_installed_helper(self):
        for prefix in ("/usr", "/usr/local"):
            self.install(prefix)
            policy = read_file(os.path.join(self.dest, prefix.lstrip("/"), "share/polkit-1/actions",
                                       f"{APP_ID}.policy"))
            self.assertNotIn("@LIBEXECDIR@", policy)
            path = f"{prefix}/libexec/proccoli/proccoli-helper"
            self.assertIn(path, policy)
            self.assertIn(path, INSTALLED_HELPERS)      # and the app looks there

    def test_installing_over_the_old_names_removes_them(self):
        # Before 0.5.0 the recorder was proccoli-metrics with a unit of that name.
        old = [os.path.join(self.dest, "usr/bin/proccoli-metrics"),
               os.path.join(self.dest, "usr/lib/systemd/user/proccoli-metrics.service")]
        for path in old:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as fh:
                fh.write("old\n")
        self.install()
        for path in old:
            self.assertFalse(os.path.exists(path), path)
        self.assertTrue(os.path.exists(os.path.join(self.dest, "usr/bin/proccoli")))
        self.assertTrue(os.path.exists(os.path.join(self.dest, "usr/bin/proccoli-gui")))

    def test_installed_launcher_runs(self):
        self.install()
        env = dict(os.environ)
        r = subprocess.run([sys.executable, os.path.join(self.dest, "usr/bin/proccoli-gui"),
                            "--version"], capture_output=True, text=True, env=env)
        # The launcher points at /usr/share (not the staging dir), so only
        # check that it is valid Python that reaches the import.
        self.assertIn(r.returncode, (0, 1))
        compile(read_file(os.path.join(self.dest, "usr/bin/proccoli-gui")), "proccoli-gui", "exec")

    def test_the_two_parts_split_the_install(self):
        """--metrics and --gui together are the whole install,
        with no file in both."""
        self.install()
        everything = self.files()
        self.install(uninstall=True)
        self.install(parts=("metrics",))
        metrics = self.files()
        self.install(parts=("gui",))
        gui = self.files() - metrics
        self.assertEqual(metrics | gui, everything)
        self.assertIn("usr/bin/proccoli", metrics)
        self.assertIn(f"usr/share/glib-2.0/schemas/{APP_ID}.gschema.xml", metrics)
        self.assertIn("usr/lib/systemd/user/proccoli.service", metrics)
        self.assertFalse([f for f in metrics if "/proccoli/ui/" in f or f.endswith("app.py")
                          or "polkit" in f or "applications" in f or "/icons/" in f])
        self.assertIn("usr/bin/proccoli-gui", gui)
        self.assertIn("usr/libexec/proccoli/proccoli-helper", gui)
        self.assertIn("usr/share/proccoli/proccoli/ui/window.py", gui)

    def test_the_window_needs_the_metrics_part(self):
        r = self.install(parts=("gui",), ok=False)
        self.assertIn("needs the metrics part", r.stderr)
        self.install()
        r = self.install(parts=("metrics",), uninstall=True, ok=False)
        self.assertIn("uninstall it first", r.stderr)
        self.install(parts=("gui",), uninstall=True)
        self.assertFalse(os.path.exists(os.path.join(self.dest, "usr/share/proccoli/proccoli/ui")))
        self.assertTrue(os.path.exists(os.path.join(self.dest,
                                                    "usr/share/proccoli/proccoli/metrics.py")))
        self.install(parts=("metrics",), uninstall=True)
        self.assertEqual(self.files(), set())

    def test_the_metrics_part_runs_without_gtk(self):
        """Installed alone, it builds the collector and reads a fixture
        machine with Gtk, Gdk and Adw unimportable."""
        self.install(parts=("metrics",))
        code = f"""
import importlib.abc, sys
class Block(importlib.abc.MetaPathFinder):
    def find_spec(self, name, path, target=None):
        if name in ("gi.repository.Gtk", "gi.repository.Gdk", "gi.repository.Adw") \\
                or name.startswith("proccoli.ui"):
            raise ImportError("blocked: " + name)
sys.meta_path.insert(0, Block())
sys.path.insert(0, {os.path.join(self.dest, "usr/share/proccoli")!r})
sys.path.append({app_library_path() or ""!r})
from proccoli import metrics
from proccoli.context import build_metrics_context
from proccoli.core import pciids
from proccoli.core.settings import Settings
from mamadingleberry_app.core.sysroot import SysRoot
ctx = build_metrics_context(metrics.metrics_settings(Settings.for_tests(
          schema_path={os.path.join(ROOT, "data", APP_ID + ".gschema.xml")!r})),
      sysroot=SysRoot({os.path.join(ROOT, "tests", "fixtures", "alderlake-laptop")!r}),
      pci=pciids.load({os.path.join(ROOT, "tests", "fixtures", "pci", "pci.ids")!r}),
      connection_name=None)
ctx.devices.start(); ctx.devices.refresh(1.0)
print(len(ctx.devices.monitors()), metrics.__file__)
"""
        env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PROCCOLI_UI_TESTS")}
        r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                           env=dict(env, DISPLAY="", WAYLAND_DISPLAY=""), cwd="/")
        self.assertEqual(r.returncode, 0, r.stderr)
        count, path = r.stdout.split()
        self.assertGreater(int(count), 3)
        self.assertTrue(path.startswith(self.dest))           # the installed copy

    def test_the_machine_recorder_and_its_unit(self):
        from proccoli.core.machine_config import DEFAULTS, read_machine_config
        from mamadingleberry_app.core.sysroot import SysRoot
        self.install()
        unit = read_file(os.path.join(self.dest, "usr/lib/systemd/system/proccoli-system.service"))
        self.assertIn("ExecStart=/usr/bin/proccoli --system", unit)
        for line in ("User=proccoli", "Group=proccoli", "StateDirectory=proccoli",
                     "StateDirectoryMode=0750", "UMask=0027", "ProtectSystem=strict",
                     "ProtectHome=yes", "NoNewPrivileges=yes", "WantedBy=multi-user.target",
                     f"RestartPreventExitStatus={EXIT_SUPERSEDED}"):
            self.assertIn(line, unit)
        self.assertNotIn("DynamicUser", unit)        # the group couldn't read its state
        # Its sandbox: no capabilities, no new namespaces, a system-call
        # allow-list, local sockets only, bounded memory.
        for line in ("CapabilityBoundingSet=\n", "AmbientCapabilities=\n",
                     "RestrictNamespaces=yes", "SystemCallArchitectures=native",
                     "SystemCallFilter=@system-service", "RestrictAddressFamilies=AF_UNIX AF_NETLINK",
                     "RemoveIPC=yes", "ProtectProc=invisible", "MemoryMax="):
            self.assertIn(line, unit)
        policy = read_file(os.path.join(self.dest,
                                        f"usr/share/dbus-1/system.d/{APP_ID}.Metrics.conf"))
        self.assertNotIn("@APP_ID@", policy)
        # Its settings file, with the defaults written out.
        self.assertEqual(read_machine_config(SysRoot(self.dest)), DEFAULTS)

    def test_the_machine_bus_policy(self):
        import xml.etree.ElementTree as ET
        self.install()
        path = os.path.join(self.dest, f"usr/share/dbus-1/system.d/{APP_ID}.Metrics.conf")
        root = ET.parse(path).getroot()
        rules = {(p.get("user") or p.get("group") or p.get("context"),
                  tuple(sorted((k, v) for k, v in a.attrib.items())))
                 for p in root.iter("policy") for a in p}
        name = f"{APP_ID}.Metrics"
        self.assertIn(("proccoli", (("own", name),)), rules)           # only its user owns it
        owners = [r for r in rules if dict(r[1]).get("own")]
        self.assertEqual(len(owners), 1)
        self.assertIn(("proccoli", (("send_destination", name), ("send_interface", name))),
                      rules)                                         # the group may call it
        self.assertFalse([r for r in rules if r[0] == "default"])    # nobody else
        # ... except handing it a detail stream, which only root may do: the
        # deny comes after the allow, so it wins.
        group = [(a.tag, a.attrib) for p in root.iter("policy") if p.get("group") == "proccoli"
                 for a in p]
        self.assertEqual(group[-1], ("deny", {"send_destination": name,
                                              "send_interface": name,
                                              "send_member": "AttachDetail"}))

    @unittest.skipUnless(shutil.which("dbus-daemon"), "no dbus-daemon")
    def test_dbus_daemon_reads_the_policy(self):
        self.install()
        policy = os.path.join(self.dest, f"usr/share/dbus-1/system.d/{APP_ID}.Metrics.conf")
        config = os.path.join(self.dest, "bus.conf")
        with open(config, "w", encoding="utf-8") as f:
            f.write(f"""<!DOCTYPE busconfig PUBLIC "-//freedesktop//DTD D-BUS Bus Configuration 1.0//EN"
 "http://www.freedesktop.org/standards/dbus/1.0/busconfig.dtd">
<busconfig><type>session</type><listen>unix:tmpdir={self.dest}</listen>
<auth>EXTERNAL</auth><policy context="default"><allow send_destination="*"/>
<allow own="*"/></policy><include>{policy}</include></busconfig>""")
        daemon = subprocess.Popen(["dbus-daemon", f"--config-file={config}", "--nofork",
                                   "--print-address"], stdout=subprocess.PIPE,
                                  stderr=subprocess.PIPE, text=True)
        try:
            address = daemon.stdout.readline().strip()
        finally:
            daemon.terminate()
            _out, err = daemon.communicate(timeout=5)
        self.assertTrue(address.startswith("unix:"), err)

    @unittest.skipUnless(shutil.which("systemd-analyze"), "no systemd-analyze")
    def test_the_machine_unit_verifies(self):
        self.install()
        unit = os.path.join(self.dest, "usr/lib/systemd/system/proccoli-system.service")
        r = subprocess.run(["systemd-analyze", "verify", unit], capture_output=True, text=True)
        # The ExecStart path and the proccoli user are the installed
        # system's; other units on this machine aren't this one's.
        problems = [l for l in (r.stdout + r.stderr).splitlines()
                    if l.strip() and "/proccoli-system.service" in l
                    and "Command /usr/bin/proccoli" not in l and "proccoli" != l.split()[-1]]
        self.assertEqual(problems, [], r.stdout + r.stderr)

    def test_uninstall_keeps_an_edited_machine_config(self):
        self.install()
        conf = os.path.join(self.dest, "etc/proccoli/recorder.conf")
        with open(conf, "a", encoding="utf-8") as f:
            f.write("history-max-size = 1024\n")
        self.install(uninstall=True)
        self.assertEqual(self.files(), {"etc/proccoli/recorder.conf"})

    def test_the_user_guide_goes_with_the_recorder_and_is_found_there(self):
        self.install(parts=("metrics",))
        appdir = os.path.join(self.dest, "usr/share/proccoli")
        guide_files = {f for f in self.files() if "/proccoli/guide/" in f}
        pictures = [f for f in guide_files if "/screenshots/" in f]
        self.assertTrue(pictures)
        shown = sum(1 for f in os.listdir(os.path.join(ROOT, "docs", "screenshots")))
        self.assertLess(len(pictures), shown)          # only the ones the guide shows
        from proccoli.web import guide
        package = os.path.join(appdir, "proccoli")
        found = guide.find(guide.candidates(package))
        self.assertEqual(str(found), os.path.join(os.path.realpath(appdir), "guide"))
        page = guide.Guide(found, "1").answer("/guide/devices").body.decode()
        address = page.split('src="/guide/screenshots/', 1)[1].split('"', 1)[0]
        self.assertIsNotNone(guide.Guide(found, "1").answer(f"/guide/screenshots/{address}"))
        readme = guide.Guide(found, "1").answer("/guide/readme").body.decode()
        self.assertIn('href="/guide/"', readme)
        address = readme.split('src="/guide/screenshots/', 1)[1].split('"', 1)[0]
        self.assertIsNotNone(guide.Guide(found, "1").answer(f"/guide/screenshots/{address}"))

    def test_uninstall_removes_everything(self):
        self.install()
        self.install(uninstall=True)
        self.assertEqual(self.files(), set())


def _files_in(folder: str) -> dict:
    """Each file in ``folder`` with its size and time: what a build changes."""
    if not os.path.isdir(folder):
        return {}
    return {name: (st.st_size, st.st_mtime_ns)
            for name in os.listdir(folder)
            for st in [os.stat(os.path.join(folder, name))]}


@unittest.skipUnless(shutil.which("dpkg-deb"), "no dpkg-deb")
class DebTest(unittest.TestCase):
    """Two packages: proccoli (the recorder, no GTK) and proccoli-gui (the
    window, which brings the recorder with it)."""

    @classmethod
    def setUpClass(cls):
        # The release's version, whatever state the checkout is in, built
        # into a folder of its own: dist/ may hold the release's packages.
        cls.dist_before = _files_in(os.path.join(ROOT, "dist"))
        cls.out = tempfile.mkdtemp(prefix="proccoli-deb-")
        cls.addClassCleanup(shutil.rmtree, cls.out, ignore_errors=True)
        cls.env = {**os.environ, "PROCCOLI_DEB_VERSION": __version__,
                   "PROCCOLI_DEB_DIST": cls.out}
        r = subprocess.run([os.path.join(ROOT, "packaging", "build-deb.sh")],
                           capture_output=True, text=True, env=cls.env)
        assert r.returncode == 0, r.stderr
        cls.debs = {name: os.path.join(cls.out, f"{name}_{__version__}_all.deb")
                    for name in ("proccoli", "proccoli-gui")}

    def test_a_test_build_leaves_dist_alone(self):
        self.assertEqual(_files_in(os.path.join(ROOT, "dist")), self.dist_before)
        self.assertTrue(all(os.path.exists(p) for p in self.debs.values()))

    def field(self, name, key):
        return subprocess.run(["dpkg-deb", "-f", self.debs[name], key], capture_output=True,
                              text=True).stdout.strip()

    def test_the_same_commit_builds_the_same_bytes(self):
        import hashlib
        first = {n: hashlib.sha256(open(p, "rb").read()).hexdigest() for n, p in self.debs.items()}
        r = subprocess.run([os.path.join(ROOT, "packaging", "build-deb.sh")],
                           capture_output=True, text=True, env=self.env)
        self.assertEqual(r.returncode, 0, r.stderr)
        again = {n: hashlib.sha256(open(p, "rb").read()).hexdigest() for n, p in self.debs.items()}
        self.assertEqual(first, again)

    def test_every_file_belongs_to_root(self):
        for name in self.debs:
            out = subprocess.run(["dpkg-deb", "-c", self.debs[name]], capture_output=True,
                                 text=True).stdout
            owners = {line.split()[1] for line in out.splitlines()}
            self.assertEqual(owners, {"root/root"}, name)

    def control_script(self, name, script):
        """A maintainer script (``postinst``, ``prerm``) of the ``name`` deb."""
        import io
        import tarfile
        ctrl = subprocess.run(["dpkg-deb", "--ctrl-tarfile", self.debs[name]],
                              capture_output=True).stdout
        with tarfile.open(fileobj=io.BytesIO(ctrl)) as tar:
            return tar.extractfile(f"./{script}").read().decode()

    def contents(self, name):
        out = subprocess.run(["dpkg-deb", "-c", self.debs[name]], capture_output=True,
                             text=True).stdout
        return {line.split()[5]: line[:10] for line in out.splitlines()
                if not line.split()[5].endswith("/")}

    def test_metrics_needs_no_gtk(self):
        depends = self.field("proccoli", "Depends")
        self.assertIn("python3-gi", depends)
        for gtk in ("gtk", "adw", "cairo", "pkexec"):
            self.assertNotIn(gtk, depends)
        files = self.contents("proccoli")
        self.assertIn("./usr/bin/proccoli", files)
        self.assertIn("./usr/lib/systemd/user/proccoli.service", files)
        self.assertIn("./usr/share/proccoli/proccoli/metrics.py", files)
        self.assertFalse([f for f in files if "/proccoli/ui/" in f or f.endswith("/app.py")])

    def test_gui_needs_the_same_metrics(self):
        depends = self.field("proccoli-gui", "Depends")
        self.assertIn(f"proccoli (= {__version__})", depends)
        self.assertIn("gir1.2-adw-1 (>= 1.5)", depends)
        self.assertIn("pkexec", depends)
        files = self.contents("proccoli-gui")
        self.assertIn("./usr/libexec/proccoli/proccoli-helper", files)
        self.assertEqual(files["./usr/libexec/proccoli/proccoli-helper"], "-rwxr-xr-x")
        self.assertIn("./usr/share/proccoli/proccoli/ui/window.py", files)

    def test_both_need_the_app_library(self):
        with open(os.path.join(ROOT, "packaging", "app-library-version")) as f:
            needed = f.read().strip()
        for name in self.debs:
            self.assertIn(f"mamadingleberry-app (>= {needed})", self.field(name, "Depends"), name)

    def test_no_file_in_two_packages(self):
        metrics, gui = set(self.contents("proccoli")), set(self.contents("proccoli-gui"))
        shared = {f for f in metrics & gui if "/doc/" not in f}
        self.assertEqual(shared, set())

    def test_two_packages_and_the_window_brings_the_recorder(self):
        built = sorted(f for f in os.listdir(self.out)
                       if f.endswith(f"_{__version__}_all.deb"))
        self.assertEqual(built, [f"proccoli-gui_{__version__}_all.deb",
                                 f"proccoli_{__version__}_all.deb"])
        self.assertTrue(self.field("proccoli-gui", "Depends").startswith(
            f"proccoli (= {__version__}), "))

    def test_the_recorder_replaces_the_old_proccoli_metrics_package(self):
        # Its files move over, and apt removes the old package.
        self.assertEqual(self.field("proccoli", "Conflicts"), "proccoli-metrics")
        self.assertEqual(self.field("proccoli", "Replaces"),
                         "proccoli-metrics, proccoli-gui (<< 0.5.0)")
        self.assertEqual(self.field("proccoli", "Breaks"), "proccoli-gui (<< 0.5.0)")
        self.assertEqual(self.field("proccoli-gui", "Replaces"), "")

    def test_the_programs_are_proccoli_and_proccoli_gui(self):
        self.assertIn("./usr/bin/proccoli", self.contents("proccoli"))
        self.assertIn("./usr/bin/proccoli-gui", self.contents("proccoli-gui"))
        self.assertNotIn("./usr/bin/proccoli", self.contents("proccoli-gui"))

    def test_the_old_unit_is_turned_off_on_upgrade(self):
        postinst = self.control_script("proccoli", "postinst")
        self.assertIn("systemctl --global disable proccoli-metrics.service", postinst)

    def test_metrics_is_on_for_everyone_after_installing(self):
        postinst = self.control_script("proccoli", "postinst")
        prerm = self.control_script("proccoli", "prerm")
        self.assertIn("systemctl --global enable proccoli.service", postinst)
        self.assertIn("systemctl --global disable proccoli.service", prerm)
        files = self.contents("proccoli")
        self.assertIn(f"./usr/share/dbus-1/services/{APP_ID}.Metrics.service", files)
        self.assertIn("./usr/lib/systemd/user-preset/90-proccoli.preset", files)

    def test_checksums_for_every_package(self):
        import hashlib
        sums = os.path.join(self.out, f"proccoli_{__version__}_SHA256SUMS")
        with open(sums, encoding="utf-8") as f:
            lines = dict(reversed(line.split()) for line in f if line.strip())
        for name, deb in self.debs.items():
            with open(deb, "rb") as f:
                self.assertEqual(lines[os.path.basename(deb)], hashlib.sha256(f.read()).hexdigest())

    @unittest.skipUnless(shutil.which("systemd-analyze"), "no systemd-analyze")
    def test_the_machine_unit_scores_well(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        subprocess.run([os.path.join(ROOT, "packaging", "install.sh"), "--metrics"],
                       env=dict(os.environ, DESTDIR=tmp.name, PREFIX="/usr"),
                       capture_output=True, check=True)
        unit = os.path.join(tmp.name, "usr/lib/systemd/system/proccoli-system.service")
        out = subprocess.run(["systemd-analyze", "security", "--offline=yes", unit],
                             capture_output=True, text=True).stdout
        score = float(re.search(r"Overall exposure level for \S+: ([0-9.]+)", out).group(1))
        self.assertLess(score, 4.0, out[-400:])

    def test_the_machine_recorder_is_packaged_off(self):
        files = self.contents("proccoli")
        self.assertIn("./usr/lib/systemd/system/proccoli-system.service", files)
        self.assertIn(f"./usr/share/dbus-1/system.d/{APP_ID}.Metrics.conf", files)
        self.assertIn("./etc/proccoli/recorder.conf", files)
        self.assertEqual(self.control_script("proccoli", "conffiles").split(),
                         ["/etc/proccoli/recorder.conf"])
        postinst = self.control_script("proccoli", "postinst")
        self.assertIn("adduser --system --group", postinst)
        self.assertNotIn("enable proccoli-system", postinst)      # off until enabled
        self.assertIn("disable --now proccoli-system.service",
                      self.control_script("proccoli", "prerm"))
        self.assertIn("adduser", self.field("proccoli", "Depends"))
        self.assertNotIn("./usr/lib/systemd/system/proccoli-system.service",
                         self.contents("proccoli-gui"))

    def test_metrics_stops_collectors_before_removal(self):
        prerm = self.control_script("proccoli", "prerm")
        self.assertIn("systemctl --user -M", prerm)
        self.assertIn("stop proccoli.service", prerm)
        self.assertIn('"$1" = remove', prerm)


class IconsTest(unittest.TestCase):
    def logo(self):
        import importlib.util
        path = os.path.join(os.path.dirname(__file__), "..", "packaging", "make-logo.py")
        spec = importlib.util.spec_from_file_location("make_logo", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def test_icon_is_the_generated_logo(self):
        # the SVG comes from packaging/make-logo.py, unedited,
        # and the same on every run (seeded buds).
        logo = self.logo()
        with open(data(f"icons/hicolor/scalable/apps/{APP_ID}.svg"), encoding="utf-8") as fh:
            self.assertEqual(fh.read(), logo.svg())
        self.assertEqual(logo.svg(), logo.svg())

    def test_logo_stays_inside_the_canvas(self):
        import xml.etree.ElementTree as ET
        logo = self.logo()
        root = ET.fromstring(logo.svg())
        self.assertEqual(root.get("viewBox"), "0 0 128 128")
        self.assertEqual(root.find("{http://www.w3.org/2000/svg}title").text, "Proccoli")
        # The dial and its bottom edge fit with a margin.
        cx, cy = logo.CENTER
        self.assertLessEqual(cy + 3 + logo.DIAL_R, 128)
        self.assertGreaterEqual(cx - logo.DIAL_R, 4)
        # The broccoli's crown (scaled, turned to READING) stays on the canvas.
        import math
        angle = math.radians(logo.scale_angle(logo.READING))
        px, py = logo.PIVOT
        for x, y, r in logo.CLUSTERS:
            x, y = x * logo.BROCCOLI_SCALE, y * logo.BROCCOLI_SCALE
            gx = px + x * math.cos(angle) - y * math.sin(angle)
            gy = py + x * math.sin(angle) + y * math.cos(angle)
            rr = r * logo.BROCCOLI_SCALE
            self.assertTrue(4 <= gx - rr and gx + rr <= 124 and 4 <= gy - rr, (gx, gy))

    def test_colors_stay_apart_with_color_blindness(self):
        """The scale and the sparkline stay distinguishable from the
        broccoli's greens (where the two meet: its mid and dark greens and
        its underside) for protanopia, deuteranopia and tritanopia,
        simulated with Machado et al. (2009) at full severity: CIE76 delta E
        of 20 or more everywhere along the scale."""
        logo = self.logo()

        def rgb(h):
            return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))

        def lin(c):
            c /= 255
            return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

        def enc(v):
            v = min(max(v, 0.0), 1.0)
            return round(255 * (12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055))

        def simulate(c, m):
            lc = [lin(x) for x in c]
            return tuple(enc(sum(m[i][j] * lc[j] for j in range(3))) for i in range(3))

        def lab(c):
            r, g, b = (lin(x) for x in c)
            x = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047
            y = 0.2126 * r + 0.7152 * g + 0.0722 * b
            z = (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883

            def f(t):
                return t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
            return 116 * f(y) - 16, 500 * (f(x) - f(y)), 200 * (f(y) - f(z))

        def delta_e(a, b):
            return sum((p - q) ** 2 for p, q in zip(lab(a), lab(b))) ** 0.5

        machado = {
            "protanopia": ((0.152286, 1.052583, -0.204868), (0.114503, 0.786281, 0.099216),
                           (-0.003882, -0.048116, 1.051998)),
            "deuteranopia": ((0.367322, 0.860646, -0.227968), (0.280085, 0.672501, 0.047413),
                             (-0.011820, 0.042940, 0.968881)),
            "tritanopia": ((1.255528, -0.076749, -0.178779), (-0.078411, 0.930809, 0.147602),
                           (0.004733, 0.691367, 0.303900)),
        }
        stops = [rgb(c) for _, c in logo.SCALE_STOPS]
        along = [tuple(round(a + (b - a) * t / 8) for a, b in zip(stops[i], stops[i + 1]))
                 for i in range(len(stops) - 1) for t in range(8)] + [stops[-1]]
        ours = along + [rgb(logo.SPARK)]
        greens = [rgb(c) for c in logo.CROWN[1:]] + [rgb(logo.UNDERSIDE)]
        for kind, m in machado.items():
            for a in ours:
                for g in greens:
                    self.assertGreaterEqual(delta_e(simulate(a, m), simulate(g, m)), 20,
                                            (kind, a, g))

    def test_pngs_match_the_svg(self):
        import gi
        gi.require_version("GdkPixbuf", "2.0")
        from gi.repository import GdkPixbuf
        svg = GdkPixbuf.Pixbuf.new_from_file_at_size(
            data(f"icons/hicolor/scalable/apps/{APP_ID}.svg"), 64, 64)
        png = GdkPixbuf.Pixbuf.new_from_file(data(f"icons/hicolor/64x64/apps/{APP_ID}.png"))
        # Re-rendered after edits. librsvg versions round a few channels
        # differently (Ubuntu 24.04's is off by one here and there), so allow
        # tiny differences; a forgotten re-render changes far more.
        a, b = svg.get_pixels(), png.get_pixels()
        self.assertEqual(len(a), len(b))
        diffs = [abs(x - y) for x, y in zip(a, b) if x != y]
        self.assertLessEqual(max(diffs, default=0), 2)
        self.assertLess(len(diffs), len(a) // 200)

    def test_png_sizes(self):
        import gi
        gi.require_version("GdkPixbuf", "2.0")
        from gi.repository import GdkPixbuf
        for size in (16, 24, 32, 48, 64, 128, 256, 512):
            path = data(f"icons/hicolor/{size}x{size}/apps/{APP_ID}.png")
            pix = GdkPixbuf.Pixbuf.new_from_file(path)
            self.assertEqual((pix.get_width(), pix.get_height()), (size, size))



class DebVersionTest(unittest.TestCase):
    """Only the clean, tagged release is called by its version; any other
    build gets its own, so apt replaces both packages together."""

    def setUp(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "deb_version", os.path.join(ROOT, "packaging", "deb_version.py"))
        self.dv = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.dv)
        from datetime import datetime, timezone
        self.now = datetime(2026, 11, 28, 15, 46, tzinfo=timezone.utc)

    def test_the_tagged_clean_release(self):
        self.assertEqual(self.dv.deb_version("0.6.0", "v0.6.0", False, "2fd9db0", self.now),
                         "0.6.0")

    def test_work_in_progress_gets_its_own_version(self):
        for tag, dirty in (("v0.6.0", True), (None, False), ("v0.5.0", False)):
            with self.subTest(tag=tag, dirty=dirty):
                self.assertEqual(self.dv.deb_version("0.6.0", tag, dirty, "ba1e13d", self.now),
                                 "0.6.0+dev.20261128T1546.ba1e13d")

    def test_it_sorts_between_releases(self):
        import shutil
        if not shutil.which("dpkg"):
            self.skipTest("no dpkg")
        dev = self.dv.deb_version("0.6.0", None, True, "ba1e13d", self.now)
        for older, newer in (("0.6.0", dev), (dev, "0.6.1")):
            r = subprocess.run(["dpkg", "--compare-versions", older, "lt", newer])
            self.assertEqual(r.returncode, 0, (older, newer))

    def test_the_base_is_the_package_version(self):
        self.assertEqual(self.dv.base_version(), __version__)


if __name__ == "__main__":
    unittest.main()
