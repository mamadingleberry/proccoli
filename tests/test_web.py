"""The browser view: who gets in, what the API answers, the server over
real HTTP on 127.0.0.1, the window's Open in Browser, and the page's own
files (nothing loaded from another site). No display needed; the server
tests skip where libsoup 3 isn't installed."""

import http.client
import json
import os
import re
import stat
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, os.path.dirname(__file__))
from helpers import FakeSystem  # noqa: E402

from proccoli.web import access, api  # noqa: E402
from proccoli.web.guide import Guide  # noqa: E402
from proccoli.web.opener import NO_SYSTEMCTL, SOCKET_UNIT, BrowserView  # noqa: E402
from proccoli.web.run import activated_fd, print_url, show_url, soup_available  # noqa: E402

HAVE_SOUP = soup_available()
ROOT = Path(__file__).resolve().parent.parent
STATIC = ROOT / "src" / "proccoli" / "web" / "static"


def temp_dir(test) -> Path:
    tmp = tempfile.TemporaryDirectory()
    test.addCleanup(tmp.cleanup)
    return Path(tmp.name)


class TokenTest(unittest.TestCase):
    def test_made_once_readable_only_by_you_and_kept(self):
        path = temp_dir(self) / "state" / "web-token"
        token = access.read_or_create_token(path)
        self.assertGreaterEqual(len(token), 40)
        self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)
        self.assertEqual(access.read_or_create_token(path), token)

    def test_a_file_others_can_read_is_made_private_again(self):
        path = temp_dir(self) / "web-token"
        path.write_text("secret\n")
        path.chmod(0o644)
        self.assertEqual(access.read_or_create_token(path), "secret")
        self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)

    def test_an_empty_file_gets_a_new_token(self):
        path = temp_dir(self) / "web-token"
        path.write_text("")
        self.assertTrue(access.read_or_create_token(path))

    def test_it_lives_in_the_state_folder_and_the_address_carries_it(self):
        self.assertEqual(access.token_path({"XDG_STATE_HOME": "/s"}),
                         Path("/s/proccoli/web-token"))
        self.assertEqual(access.page_url(8737, "abc"), "http://127.0.0.1:8737/#abc")


class GateTest(unittest.TestCase):
    def setUp(self):
        self.token_file = temp_dir(self) / "web-token"
        self.token_file.write_text("tok\n")
        self.clock = [1000.0]
        self.gate = access.Gate(8737, self.token_file, monotonic=lambda: self.clock[0])
        self.cookie = f"other=1; {self.sign_in()}"
        self.token_file.write_text("tok\n")

    def sign_in(self) -> str:
        """A session's cookie, as ``name=value``."""
        return self.gate.start_session().split(";")[0]

    def check(self, path="/", method="GET", **headers):
        headers.setdefault("host", "127.0.0.1:8737")
        return self.gate.check(method, path, {k.replace("_", "-"): v for k, v in headers.items()})

    def test_only_reads(self):
        for method in ("POST", "PUT", "DELETE", "OPTIONS", "PATCH"):
            self.assertEqual(self.check(method=method).status, 405, method)
        self.assertEqual(self.check(method="HEAD").status, 200)

    def test_only_this_computers_names(self):
        self.assertEqual(self.check().status, 200)
        self.assertEqual(self.check(host="localhost:8737").status, 200)
        # DNS rebinding: another name pointed at 127.0.0.1
        self.assertEqual(self.check(host="evil.example:8737").status, 403)
        self.assertEqual(self.check(host="127.0.0.1:9999").status, 403)
        self.assertEqual(self.gate.check("GET", "/", {}).status, 403)

    def test_no_other_site_may_ask(self):
        self.assertEqual(self.check(origin="http://127.0.0.1:8737").status, 200)
        self.assertEqual(self.check(origin="https://evil.example").status, 403)
        self.assertEqual(self.check(origin="null").status, 403)

    def test_the_page_is_open_and_the_readings_need_the_cookie(self):
        self.assertEqual(self.check("/static/app.js").status, 200)
        self.assertEqual(self.check("/api/devices").status, 401)
        self.assertEqual(self.check("/api/devices", cookie="proccoli=wrong").status, 401)
        self.assertEqual(self.check("/api/devices", cookie=self.cookie).status, 200)

    def test_the_session_needs_the_token_not_the_cookie(self):
        self.assertEqual(self.check("/api/session").status, 401)
        self.assertEqual(self.check("/api/session", cookie=self.cookie).status, 401)
        self.assertEqual(self.check("/api/session", x_proccoli_token="nope").status, 401)
        self.assertEqual(self.check("/api/session", x_proccoli_token="tok").status, 200)

    def test_the_cookie_is_not_the_token_and_stays_on_this_site(self):
        cookie = self.gate.start_session()
        self.assertNotIn("tok", cookie.split(";")[0].split("=", 1)[1])
        for part in ("HttpOnly", "SameSite=Strict", "Path=/", f"Max-Age={access.SESSION_S}"):
            self.assertIn(part, cookie)

    def test_a_token_lets_a_page_in_once(self):
        # A token caught from a browser's command line or history is
        # worth nothing once the page it opened has signed in.
        self.assertEqual(self.check("/api/session", x_proccoli_token="tok").status, 200)
        self.gate.start_session()
        self.assertEqual(self.check("/api/session", x_proccoli_token="tok").status, 401)
        fresh = access.read_or_create_token(self.token_file)
        self.assertNotEqual(fresh, "tok")
        self.assertEqual(stat.S_IMODE(self.token_file.stat().st_mode), 0o600)
        self.assertEqual(self.check("/api/session", x_proccoli_token=fresh).status, 200)

    def test_each_sign_in_gets_a_random_cookie_of_its_own(self):
        # Not derived from the token: a cookie sent to another port on
        # 127.0.0.1 tells nothing about the next one.
        first, second = self.sign_in(), self.sign_in()
        self.assertNotEqual(first, second)
        for cookie in (first, second):
            self.assertEqual(self.check("/api/devices", cookie=cookie).status, 200)

    def test_a_cookie_stops_working_when_its_time_is_up(self):
        self.clock[0] += access.SESSION_S - 1
        self.assertEqual(self.check("/api/devices", cookie=self.cookie).status, 200)
        self.clock[0] += 2
        self.assertEqual(self.check("/api/devices", cookie=self.cookie).status, 401)

    def test_a_cookie_from_an_earlier_run_is_refused(self):
        self.gate = access.Gate(8737, self.token_file)
        self.assertEqual(self.check("/api/devices", cookie=self.cookie).status, 401)

    def test_a_refusal_never_names_a_token_or_cookie(self):
        # The reason goes to the log: neither a guess nor the real code
        # may end up there.
        real, secret = "Rea1-c0de", "s3cret-guess"
        self.token_file.write_text(real + "\n")
        for verdict in (self.check("/api/session", x_proccoli_token=secret),
                        self.check("/api/devices", cookie=f"proccoli={secret}"),
                        self.check("/api/session", host=f"{secret}:8737",
                                   x_proccoli_token=secret)):
            self.assertNotEqual(verdict.status, 200)
            for word in (secret, real, self.cookie.split("=", 1)[1]):
                self.assertNotIn(word, verdict.reason)


class ActivationTest(unittest.TestCase):
    def test_only_a_socket_meant_for_us(self):
        self.assertEqual(activated_fd({"LISTEN_PID": "7", "LISTEN_FDS": "1"}, 7), 3)
        self.assertIsNone(activated_fd({"LISTEN_PID": "8", "LISTEN_FDS": "1"}, 7))
        self.assertIsNone(activated_fd({"LISTEN_PID": "7", "LISTEN_FDS": "0"}, 7))
        self.assertIsNone(activated_fd({"LISTEN_PID": "7", "LISTEN_FDS": "x"}, 7))
        self.assertIsNone(activated_fd({}, 7))


class ApiTest(unittest.TestCase):
    def test_an_event_keeps_every_line_as_data(self):
        self.assertEqual(api.event("x", "a\nb"), b"event: x\ndata: a\ndata: b\n\n")

    def test_readings_pass_through_as_they_came(self):
        text = '{"protocol":[1,0],"type":"readings","time":5,"devices":{"cpu":{"usage":3}}}'
        body = api.readings_event(text).decode().split("data: ", 1)[1]
        self.assertEqual(json.loads(body), json.loads(text))

    def test_ranges(self):
        self.assertEqual(api.range_seconds("5m"), 300)
        self.assertEqual(api.range_seconds("7d"), 7 * 86400)
        self.assertEqual(api.range_seconds("nonsense"), 3600)
        self.assertEqual(api.range_seconds(None), 3600)

    def test_no_history_yet_is_empty_not_an_error(self):
        out = json.loads(api.history_json(None, 1_000_000, 300, points=10))
        self.assertEqual((out["start"], out["step"], out["devices"]), (700_000, 30_000, {}))

    def test_history_averages_with_gaps(self):
        from proccoli.core.history_db import HistoryDb
        path = temp_dir(self) / "h.sqlite3"
        db = HistoryDb(path)
        tbl = db.ensure_device("cpu", "Processor", "cpu")
        (col, scale), = db.ensure_columns(tbl, {"usage": "%"}).values()
        now = 10_000_000
        for t, v in ((now - 290_000, 10), (now - 280_000, 30), (now - 50_000, 80)):
            db.insert(tbl, t, {col: round(v * scale)})
        db.conn.commit()
        db.close()
        ro = HistoryDb(path, readonly=True)
        self.addCleanup(ro.close)
        out = json.loads(api.history_json(ro, now, 300, points=10))
        values = out["devices"]["cpu"]["values"]
        self.assertEqual(out["devices"]["cpu"]["name"], "Processor")
        self.assertEqual(len(values), 10)
        self.assertEqual(values[0], 20.0)         # 10 and 30 in the first 30 s
        self.assertEqual(values[8], 80.0)
        self.assertEqual(values[1:8], [None] * 7)  # nothing recorded: a gap

    def test_busiest_processes_first(self):
        p = lambda pid, cpu, mem: SimpleNamespace(name=f"p{pid}", pid=pid, user="u",  # noqa: E731
                                                  cpu=cpu, memory=mem)
        out = json.loads(api.processes_json([p(1, 1.0, 5), p(2, 9.04, 1), p(3, 1.0, 9)],
                                            {2: 40.0}, count=2))["processes"]
        self.assertEqual([r["pid"] for r in out], [2, 3])
        self.assertEqual((out[0]["cpu"], out[0]["gpu"], out[1]["gpu"]), (9.0, 40.0, None))


class OpenerTest(unittest.TestCase):
    def setUp(self):
        self.opened = []
        self.results = []
        self.env = {"XDG_STATE_HOME": str(temp_dir(self))}

    def view(self, system):
        return BrowserView(system, self.opened.append, env=self.env, port=8737)

    def test_starts_the_socket_then_opens_the_address_with_the_token(self):
        system = FakeSystem(programs={"systemctl": "/usr/bin/systemctl"})
        self.view(system).open(self.results.append)
        self.assertEqual(system.runs, [["systemctl", "--user", "start", SOCKET_UNIT]])
        self.assertEqual(self.results, [None])
        token = access.read_or_create_token(access.token_path(self.env))
        self.assertEqual(self.opened, [f"http://127.0.0.1:8737/#{token}"])

    def test_says_why_when_it_cant_start(self):
        system = FakeSystem(programs={"systemctl": "/usr/bin/systemctl"})
        system.run_results.append((5, "", "Unit proccoli-web.socket not found.\n"))
        self.view(system).open(self.results.append)
        self.assertEqual(self.opened, [])
        self.assertIn("couldn't start the browser view", self.results[0])
        self.assertIn("not found", self.results[0])

    def test_without_systemctl(self):
        system = FakeSystem()
        self.view(system).open(self.results.append)
        self.assertEqual((self.results, system.runs, self.opened), ([NO_SYSTEMCTL], [], []))

    def test_help_opens_the_guide_without_the_token(self):
        system = FakeSystem(programs={"systemctl": "/usr/bin/systemctl"})
        self.view(system).open(self.results.append, guide=True)
        self.assertEqual(system.runs, [["systemctl", "--user", "start", SOCKET_UNIT]])
        self.assertEqual((self.results, self.opened), ([None], ["http://127.0.0.1:8737/guide/"]))


class UrlTest(unittest.TestCase):
    """``proccoli --url`` starts the browser view, so the address it
    prints opens, and says why when it can't."""

    def setUp(self):
        self.env = {"XDG_STATE_HOME": str(temp_dir(self))}

    def address(self, port=8737):
        return f"http://127.0.0.1:{port}/#" + access.read_or_create_token(
            access.token_path(self.env))

    def test_url_starts_the_browser_view(self):
        system = FakeSystem(programs={"systemctl": "/usr/bin/systemctl"})
        url, why = show_url(8737, system, self.env)
        self.assertEqual(system.runs, [["systemctl", "--user", "start", SOCKET_UNIT]])
        self.assertEqual((url, why), (self.address(), None))

    def test_still_gives_the_address_and_says_why_when_it_cant_start(self):
        system = FakeSystem(programs={"systemctl": "/usr/bin/systemctl"})
        system.run_results.append((5, "", "Unit proccoli-web.socket not found.\n"))
        url, why = show_url(8737, system, self.env)
        self.assertEqual(url, self.address())
        self.assertIn("not found", why)
        self.assertIn("proccoli --web", why)

    def test_without_systemctl(self):
        system = FakeSystem()
        url, why = show_url(8737, system, self.env)
        self.assertEqual((url, system.runs), (self.address(), []))
        self.assertIn(NO_SYSTEMCTL, why)

    def test_the_terminal_gets_the_address_and_the_reason_apart(self):
        import io
        out, err = io.StringIO(), io.StringIO()
        self.assertEqual(print_url(8737, FakeSystem(), self.env, out, err), 1)
        self.assertEqual(out.getvalue(), self.address() + "\n")
        self.assertIn(NO_SYSTEMCTL, err.getvalue())
        out = io.StringIO()
        system = FakeSystem(programs={"systemctl": "/usr/bin/systemctl"})
        self.assertEqual(print_url(8737, system, self.env, out, err), 0)

    def test_another_port_isnt_started_and_says_how_to_serve_it(self):
        system = FakeSystem(programs={"systemctl": "/usr/bin/systemctl"})
        url, why = show_url(9000, system, self.env)
        self.assertEqual((url, system.runs), (self.address(9000), []))
        self.assertIn("proccoli --web --port 9000", why)


class PageFilesTest(unittest.TestCase):
    """The page loads nothing from another site, and puts no text it was
    sent into the page as HTML."""

    def files(self):
        return {p.name: p.read_text(encoding="utf-8") for p in STATIC.iterdir() if p.is_file()}

    def test_the_files(self):
        self.assertEqual(sorted(self.files()), ["app.js", "chart.js", "guide.css", "index.html", "style.css"])

    def test_nothing_from_another_site(self):
        for name, text in self.files().items():
            self.assertEqual(re.findall(r"(?:https?:)?//[a-z0-9.-]+\.[a-z]{2,}", text, re.I), [],
                             name)
            self.assertNotIn("@import", text, name)

    def test_text_only_never_html(self):
        for name in ("app.js", "chart.js"):
            text = self.files()[name]
            for unsafe in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write",
                           "eval(", "new Function"):
                self.assertNotIn(unsafe, text, f"{name}: {unsafe}")

    def test_the_page_names_only_its_own_files(self):
        html = self.files()["index.html"]
        self.assertEqual(sorted(re.findall(r'(?:src|href)="([^"]+)"', html)),
                         ["/static/app.js", "/static/style.css"])
        self.assertNotIn("<script>", html)          # no inline script: the policy forbids it

    def test_the_chart_has_a_height_of_its_own(self):
        # The chart sizes its drawing buffer from the canvas's shown
        # size; without a height in the style sheet that size follows the
        # buffer's shape, and a wide page gets a chart a screen tall.
        rule = re.search(r"(?m)^canvas\s*\{([^}]*)\}", self.files()["style.css"])
        self.assertIsNotNone(rule)
        self.assertRegex(rule.group(1), r"(?<![-\w])height\s*:")

    def test_no_two_devices_share_a_color_up_to_seven(self):
        js = self.files()["app.js"]
        for scheme in ("light", "dark"):
            colors = re.findall(r"#[0-9a-f]{6}",
                                re.search(scheme + r": \[([^\]]*)\]", js).group(1))
            self.assertGreaterEqual(len(set(colors)), 7, scheme)


class UnitsTest(unittest.TestCase):
    def test_the_socket_listens_on_this_computer_only(self):
        text = (ROOT / "data" / "proccoli-web.socket").read_text()
        self.assertEqual(re.findall(r"^ListenStream=(.*)$", text, re.M),
                         [f"127.0.0.1:{access.DEFAULT_PORT}"])

    def test_the_service_runs_the_web_view(self):
        text = (ROOT / "data" / "proccoli-web.service").read_text()
        self.assertIn("ExecStart=@BINDIR@/proccoli --web", text)
        self.assertIn("Requires=proccoli-web.socket", text)
        self.assertNotIn("[Install]", text)         # only ever started by its socket


@unittest.skipUnless(HAVE_SOUP, "libsoup 3 isn't installed")
class ServerTest(unittest.TestCase):
    """Real HTTP to 127.0.0.1; the GLib loop runs on a thread of its own
    while each test asks from this one."""

    def setUp(self):
        from gi.repository import GLib

        from proccoli.web.server import WebServer
        self.GLib = GLib
        self.ctx = GLib.MainContext.new()
        self.ctx.push_thread_default()
        self.clock = [1000.0]
        self.timers = []
        self.idle = []
        self.monitor = FakeProcesses()
        self.token_file = temp_dir(self) / "web-token"
        self.token_file.write_text("tok\n")
        self.server = WebServer(
            access.Gate(0, self.token_file), history=lambda: None, processes=self.monitor,
            guide=Guide(ROOT / "docs", "1.4.1"), now_ms=lambda: 1_000_000, monotonic=lambda: self.clock[0],
            timeout_add=lambda s, f: self.timers.append(f) or len(self.timers),
            source_remove=lambda _id: None, idle_s=60, on_idle=lambda: self.idle.append(1))
        self.port = self.server.listen(0)
        self.server.gate = access.Gate(self.port, self.token_file, monotonic=lambda: self.clock[0])
        self.server.start()
        self.ctx.pop_thread_default()
        self.running = True
        self.thread = threading.Thread(target=self.loop, daemon=True)
        self.thread.start()
        self.addCleanup(self.finish)
        self.host = f"127.0.0.1:{self.port}"

    def loop(self):
        self.ctx.push_thread_default()
        while self.running:
            self.ctx.iteration(True)
        self.ctx.pop_thread_default()

    def on_loop(self, fn):
        """Run ``fn`` on the server's thread and wait for it."""
        done = threading.Event()

        def call():
            fn()
            done.set()
            return False
        source = self.GLib.idle_source_new()
        source.set_callback(lambda *_: call())
        source.attach(self.ctx)
        self.assertTrue(done.wait(5))

    def finish(self):
        self.on_loop(self.server.stop)
        self.running = False
        self.ctx.wakeup()
        self.thread.join(5)

    def get(self, path, headers=None, method="GET"):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        self.addCleanup(c.close)
        c.request(method, path, headers={"Host": self.host, **(headers or {})})
        r = c.getresponse()
        return r, r.read()

    def cookie(self):
        r, _ = self.get("/api/session", {"X-Proccoli-Token": "tok"})
        self.assertEqual(r.status, 204)
        return r.getheader("Set-Cookie").split(";")[0]

    def test_the_guide_needs_no_sign_in_and_keeps_the_protections(self):
        r, body = self.get("/guide/")
        self.assertEqual(r.status, 200)
        self.assertIn(b"<h1", body)
        self.assertIn("default-src 'none'", r.getheader("Content-Security-Policy"))
        self.assertNotIn(b"<script", body)
        r, body = self.get("/guide/devices")
        self.assertEqual(r.status, 200)
        picture = re.search(rb'src="(/guide/screenshots/[^"]+)"', body).group(1).decode()
        r, body = self.get(picture)
        self.assertEqual((r.status, r.getheader("Content-Type")), (200, "image/png"))
        self.assertTrue(body.startswith(b"\x89PNG"))
        r, _ = self.get("/static/guide.css")
        self.assertEqual(r.status, 200)

    def test_the_guide_serves_only_its_own_files(self):
        for path in ("/guide/nothing", "/guide/../README.md", "/guide/screenshots/../USER-GUIDE.md",
                     "/guide/user-guide/getting-started.md", "/guide/screenshots/none.png"):
            r, _ = self.get(path)
            self.assertEqual(r.status, 404, path)
        r, _ = self.get("/guide")
        self.assertEqual((r.status, r.getheader("Location")), (301, "/guide/"))
        r, _ = self.get("/guide/", {"Host": "evil.example:80"})
        self.assertEqual(r.status, 403)
        r, _ = self.get("/guide/", method="POST")
        self.assertEqual(r.status, 405)

    def test_without_the_guide_it_says_so(self):
        self.server.guide = None
        r, body = self.get("/guide/")
        self.assertEqual(r.status, 404)
        self.assertIn(b"isn't installed", body)

    def test_the_page_with_its_protections(self):
        r, body = self.get("/")
        self.assertEqual(r.status, 200)
        self.assertIn(b"<title>Proccoli</title>", body)
        self.assertIn("default-src 'none'", r.getheader("Content-Security-Policy"))
        self.assertEqual(r.getheader("X-Frame-Options"), "DENY")
        r, _ = self.get("/static/app.js")
        self.assertEqual((r.status, r.getheader("Content-Type").split(";")[0]),
                         (200, "text/javascript"))

    def test_refusals(self):
        self.assertEqual(self.get("/api/devices")[0].status, 401)
        self.assertEqual(self.get("/", {"Host": "evil.example"})[0].status, 403)
        self.assertEqual(self.get("/", method="POST")[0].status, 405)
        self.assertEqual(self.get("/static/../server.py")[0].status, 404)
        self.assertEqual(self.get("/static/nothing.js")[0].status, 404)
        self.assertEqual(self.get("/nowhere")[0].status, 404)

    def test_the_token_buys_a_cookie_that_reads(self):
        cookie = self.cookie()
        self.on_loop(lambda: self.server.set_devices([{"id": "cpu", "name": "Processor"}]))
        r, body = self.get("/api/devices", {"Cookie": cookie})
        self.assertEqual(r.status, 200)
        self.assertEqual(json.loads(body), {"running": True,
                                            "devices": [{"id": "cpu", "name": "Processor"}]})
        r, body = self.get("/api/history?range=5m", {"Cookie": cookie})
        self.assertEqual(json.loads(body)["devices"], {})
        r, body = self.get("/api/processes", {"Cookie": cookie})
        self.assertEqual(json.loads(body)["processes"][0]["name"], "busy")
        self.assertEqual(self.monitor.held, 1)

    def test_the_stream_sends_the_devices_then_each_reading(self):
        cookie = self.cookie()
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        self.addCleanup(c.close)
        c.request("GET", "/api/live", headers={"Host": self.host, "Cookie": cookie})
        r = c.getresponse()
        self.assertEqual(r.getheader("Content-Type").split(";")[0], "text/event-stream")
        seen = b""
        while b"event: devices" not in seen:
            seen += r.fp.readline()
        self.on_loop(lambda: self.server.readings(42, '{"protocol":[1,0],"type":"readings",'
                                                      '"time":42,"devices":{"cpu":{"usage":7}}}'))
        while not seen.endswith(b"\n\n") or b"event: readings" not in seen:
            seen += r.fp.readline()
        line = [x for x in seen.split(b"\n") if x.startswith(b'data: {"protocol"')][0]
        self.assertEqual(json.loads(line[6:])["devices"]["cpu"]["usage"], 7)

    def test_leaves_when_nobody_has_looked_for_a_while(self):
        self.get("/")
        housekeeping = self.timers[0]
        self.on_loop(housekeeping)
        self.assertEqual(self.idle, [])
        self.clock[0] += 61
        self.on_loop(housekeeping)
        self.assertEqual(self.idle, [1])

    def test_refused_requests_dont_keep_it_running(self):
        # Another user's requests, turned away, aren't anyone looking.
        housekeeping = self.timers[0]
        for _ in range(3):
            self.clock[0] += 30
            self.assertEqual(self.get("/api/devices")[0].status, 401)
            self.assertEqual(self.get("/", {"Host": "evil.example:80"})[0].status, 403)
        self.on_loop(housekeeping)
        self.assertEqual(self.idle, [1])

    def test_the_process_table_is_let_go_when_no_page_asks(self):
        cookie = self.cookie()
        self.get("/api/processes", {"Cookie": cookie})
        self.clock[0] += 31
        self.on_loop(self.timers[0])
        self.assertEqual(self.monitor.held, 0)


class FakeProcesses:
    def __init__(self):
        self.held = 0
        self.processes = {1: SimpleNamespace(name="busy", pid=1, user="u", cpu=5.0, memory=1)}

    def acquire(self):
        self.held += 1

    def release(self):
        self.held -= 1

    def refresh(self, now):
        pass


if __name__ == "__main__":
    unittest.main()
