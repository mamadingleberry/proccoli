"""Pictures of ``proccoli --web``: the real server and page, fed the
made-up computer of the terminal's pictures (an hour of history, live
readings, the busiest processes), photographed by Firefox without a
window through its remote protocol (Marionette). Skipped, saying so,
where Firefox isn't installed."""

from __future__ import annotations

import base64
import json
import math
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path
from types import SimpleNamespace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "src"))
sys.path.insert(0, HERE)

import terminal_shot  # noqa: E402  the same made-up computer

WIDTH, HEIGHT = 1280, 1000
SCENES = {"browser-dashboard-light": "light"}
KINDS = {"cpu": "cpu", "memory": "memory", "gpu-demo": "gpu", "gpu-demo-amd": "gpu",
         "disk-nvme0n1": "drive", "net-eno1": "network"}
HISTORY_S = 3600
STEP_S = 5


def doc_names() -> list[str]:
    return sorted(SCENES)


def devices() -> list[dict]:
    return [dict(d, kind=KINDS[d["id"]]) for d in terminal_shot.DEVICES]


def usage_at(device_id: str, i: int) -> float:
    """A made-up, repeatable usage curve per device: its reading now,
    with a slow swell and a little ripple around it."""
    base = terminal_shot.READINGS[device_id].usage or 0.0
    seed = sum(map(ord, device_id))
    wave = 0.35 * math.sin(i / 37 + seed) + 0.15 * math.sin(i / 7.3 + seed * 2)
    return max(0.0, min(100.0, base * (1 + wave)))


def write_history(path: Path, now_ms: int) -> None:
    from proccoli.core.history_db import HistoryDb
    db = HistoryDb(path)
    for d in devices():
        if terminal_shot.READINGS[d["id"]].usage is None:
            continue                       # no usage percent: no line, as in the recorder
        tbl = db.ensure_device(d["id"], d["name"], d["kind"])
        (col, scale), = db.ensure_columns(tbl, {"usage": "%"}).values()
        for i in range(HISTORY_S // STEP_S):
            t = now_ms - HISTORY_S * 1000 + i * STEP_S * 1000
            db.insert(tbl, t, {col: round(usage_at(d["id"], i) * scale)})
    db.conn.commit()
    db.close()


def message(tick: int) -> str:
    """The recorder's ``readings`` message for one update."""
    from proccoli.protocol import messages
    out = {}
    for d in devices():
        r = terminal_shot.READINGS[d["id"]]
        usage = None if r.usage is None else round(usage_at(d["id"], HISTORY_S // STEP_S + tick), 1)
        out[d["id"]] = {"usage": usage, "usage_text": r.usage_text,
                        "detail_text": r.detail_text,
                        "values": {} if usage is None else {"usage": usage},
                        "units": {} if usage is None else {"usage": "%"}}
    return messages.dumps(messages.readings(int(time.time() * 1000), out))


class Processes:
    """The terminal pictures' processes, as a ``ProcessMonitor`` gives them."""

    def __init__(self):
        self.processes = {p.pid: SimpleNamespace(name=p.name, pid=p.pid, user=p.user,
                                                 cpu=p.cpu, memory=p.memory)
                          for p in terminal_shot.PROCESSES}

    def acquire(self):
        pass

    def release(self):
        pass

    def refresh(self, now):
        pass


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class Marionette:
    """Just enough of Firefox's remote protocol to load a page, run a
    line of script and take a picture."""

    def __init__(self, port: int):
        for _ in range(120):
            try:
                self.sock = socket.create_connection(("127.0.0.1", port))
                break
            except OSError:
                time.sleep(0.25)
        else:
            raise RuntimeError("Firefox didn't open its remote port")
        self.buf = b""
        self.next_id = 0
        self._receive()                      # its greeting

    def _receive(self):
        while b":" not in self.buf:
            self.buf += self.sock.recv(65536)
        size, _, rest = self.buf.partition(b":")
        size = int(size)
        while len(rest) < size:
            rest += self.sock.recv(1 << 20)
        self.buf = rest[size:]
        return json.loads(rest[:size])

    def call(self, name: str, params: dict):
        self.next_id += 1
        data = json.dumps([0, self.next_id, name, params]).encode()
        self.sock.sendall(str(len(data)).encode() + b":" + data)
        while True:
            message = self._receive()
            if message[0] == 1 and message[1] == self.next_id:
                if message[2]:
                    raise RuntimeError(f"{name}: {message[2]}")
                return message[3]

    def script(self, text: str):
        return self.call("WebDriver:ExecuteScript", {"script": text, "args": []})["value"]


def profile_dir() -> str:
    # Firefox from a snap can only use folders under its own.
    firefox = os.path.realpath(shutil.which("firefox") or "")
    if firefox.startswith("/snap/") or os.path.exists("/snap/bin/firefox"):
        base = Path.home() / "snap" / "firefox" / "common"
        base.mkdir(parents=True, exist_ok=True)
        return tempfile.mkdtemp(prefix="proccoli-shot-", dir=base)
    return tempfile.mkdtemp(prefix="proccoli-shot-")


def photograph(url: str, path: str, style: str) -> None:
    profile = profile_dir()
    port = free_port()
    with open(os.path.join(profile, "user.js"), "w") as f:
        f.write(f'user_pref("marionette.port", {port});\n')
        f.write('user_pref("layout.css.prefers-color-scheme.content-override", '
                f'{0 if style == "dark" else 1});\n')
        f.write('user_pref("browser.shell.checkDefaultBrowser", false);\n')
    firefox = subprocess.Popen(
        ["firefox", "--headless", "--marionette", "--no-remote", "--profile", profile,
         "--width", str(WIDTH), "--height", str(HEIGHT)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        m = Marionette(port)
        m.call("WebDriver:NewSession", {})
        m.call("WebDriver:SetWindowRect", {"width": WIDTH, "height": HEIGHT})
        m.call("WebDriver:Navigate", {"url": url})
        for _ in range(60):                  # tiles, chart and processes all in
            if m.script("return document.querySelectorAll('#processes tbody tr').length > 0"
                        " && document.querySelectorAll('.legend li').length > 0"
                        " && !document.querySelector('.tile .value') .textContent"
                        ".startsWith('–')"):
                break
            time.sleep(0.25)
        time.sleep(1.5)                      # a few live readings onto the chart
        shot = m.call("WebDriver:TakeScreenshot", {"full": True})
        Path(path).write_bytes(base64.b64decode(shot["value"]))
    finally:
        firefox.terminate()
        try:
            firefox.wait(10)
        except subprocess.TimeoutExpired:
            firefox.kill()
        shutil.rmtree(profile, ignore_errors=True)


def shoot(name: str, outdir: str) -> bool:
    if shutil.which("firefox") is None:
        print(f"skip {name} (Firefox isn't installed)")
        return True
    import gi
    gi.require_version("Soup", "3.0")
    from gi.repository import GLib

    from proccoli.core.history_db import HistoryDb
    from proccoli.web.access import Gate, page_url, read_or_create_token
    from proccoli.web.server import WebServer

    with tempfile.TemporaryDirectory() as tmp:
        history = Path(tmp) / "history.sqlite3"
        now_ms = int(time.time() * 1000)
        write_history(history, now_ms)
        token_file = Path(tmp) / "web-token"
        server = WebServer(Gate(0, token_file), history=lambda: HistoryDb(history, readonly=True),
                           processes=Processes())
        port = server.listen(0)
        server.gate = Gate(port, token_file)
        server.set_devices(devices())
        tick = [0]

        def update() -> bool:
            tick[0] += 1
            server.readings(int(time.time() * 1000), message(tick[0]))
            return True

        update()
        loop = GLib.MainLoop()
        GLib.timeout_add(1000, update)
        thread = threading.Thread(target=loop.run, daemon=True)
        thread.start()
        try:
            photograph(page_url(port, read_or_create_token(token_file)), os.path.join(outdir, f"{name}.png"),
                       SCENES[name])
        finally:
            GLib.idle_add(lambda: loop.quit() or False)
            thread.join(5)
            server.stop()
    print(f"ok   {name} ({WIDTH}×{HEIGHT})")
    return True


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out")
    os.makedirs(out, exist_ok=True)
    sys.exit(0 if all(shoot(n, out) for n in SCENES) else 1)
